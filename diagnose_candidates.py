"""Dump the candidate pool for vignettes whose correct row went missing.

The audit found four vignettes (SRC18, SRC19, SRC29, SRC32) where the decision
row the vignette needed never appeared in the selected passages. That symptom
has two completely different causes and they need opposite fixes:

  * the row is in the pool but below the cut -> ranking/selection, and a
    wider window or a better reranker can help;
  * the row is not in the pool at all -> index or query construction, and no
    amount of k will ever surface it.

retrieve() only returns what was selected, so it cannot tell those apart.
This script stops one step earlier and shows the whole pool.

Usage:
    python diagnose_candidates.py
    python diagnose_candidates.py --all
    python diagnose_candidates.py --vignette SRC18 --keywords dehydration oresol
    python diagnose_candidates.py --no-rerank --candidate-k 40

Writes results/candidate_pool.jsonl and prints a readable table.
"""

import argparse
import json
from datetime import datetime

import pandas as pd

import config
from ranking import MODES
from retrieval import get_retriever

# One keyword group per missing row, from the audit. A row counts as "found"
# when its text contains every keyword in the group, which is loose enough to
# catch a reworded row and tight enough not to match the chapter overview.
DEFAULT_TARGETS = {
    "SRC18": [["dehydration"], ["plan c"], ["plan b"]],
    "SRC19": [["pneumonia"], ["fast breathing"], ["chest indrawing"]],
    "SRC29": [["kwashiorkor"], ["oedema"], ["malnutrition"]],
    "SRC32": [["severe acute malnutrition"], ["marasmic"], ["complicated"]],
}

OUT_PATH = config.RESULTS_DIRECTORY / "candidate_pool.jsonl"


def load_vignettes():
    frame = pd.read_excel(config.VIGNETTES_FILE)
    frame["vignette_id"] = frame["vignette_id"].astype(str).str.strip()
    frame["vignette"] = frame["vignette"].astype(str).str.strip()
    return {
        row.vignette_id: row.vignette
        for row in frame.itertuples(index=False)
    }


def verdict_for(matches, selected_ids, pool_size):
    """Which fix the evidence points at, for one vignette."""
    found_any = [m for m in matches if m["found"]]
    if not found_any:
        return (
            "ABSENT FROM POOL - the row was never a candidate, so raising "
            "TOP_K cannot help. Suspect the index or query construction."
        )

    best_rank = min(rank for m in found_any for rank in m["ranks"])
    if best_rank <= config.TOP_K:
        if any(unit_id in selected_ids for m in found_any for unit_id in m["unit_ids"]):
            return (
                f"IN THE WINDOW (best rank {best_rank}) - retrieval worked; "
                "the failure is downstream in selection or application."
            )
        return (
            f"IN POOL, INSIDE THE CUT (rank {best_rank}) but not selected - "
            "a selection rule (context cap or demotion) removed it."
        )

    return (
        f"IN POOL, BELOW THE CUT (best rank {best_rank} of {pool_size}) - "
        "ranking is the constraint, not the index. A wider window or a "
        "better reranker can recover it."
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vignette", action="append", default=None)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--keywords", nargs="+", default=None)
    parser.add_argument("--candidate-k", type=int, default=config.CANDIDATE_K)
    parser.add_argument("--no-rerank", action="store_true")
    parser.add_argument(
        "--rerank-mode",
        choices=MODES,
        default=None,
        help="off | window | full. Defaults to config.RERANK_MODE.",
    )
    args = parser.parse_args()

    vignettes = load_vignettes()

    if args.vignette:
        wanted = args.vignette
    elif args.all:
        wanted = sorted(vignettes)
    else:
        wanted = sorted(DEFAULT_TARGETS)

    targets = {}
    for vignette_id in wanted:
        if vignette_id not in vignettes:
            print(f"[skip] {vignette_id}: not in {config.VIGNETTES_FILE}")
            continue
        if args.keywords:
            targets[vignette_id] = [list(args.keywords)]
        else:
            targets[vignette_id] = DEFAULT_TARGETS.get(vignette_id, [])

    if not targets:
        print("Nothing to diagnose.")
        return

    print("\nCHEW RAG - CANDIDATE POOL DIAGNOSTIC")
    print("=" * 68)
    print(f"Vignettes:   {', '.join(sorted(targets))}")
    print(f"Candidate k: {args.candidate_k}")
    print(f"Rerank mode: {'off (flag)' if args.no_rerank else rerank_mode}")
    print(f"TOP_K:       {config.TOP_K}")
    print("=" * 68)

    rerank_mode = args.rerank_mode or config.RERANK_MODE

    retriever = get_retriever(use_reranker=not args.no_rerank)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as handle:
        for vignette_id in sorted(targets):
            question = vignettes[vignette_id]
            keyword_groups = targets[vignette_id]

            described = retriever.describe_pool(
                question,
                candidate_k=args.candidate_k,
                keywords=keyword_groups,
                rerank_mode=rerank_mode,
            )
            selected = retriever.retrieve(
                question,
                candidate_k=args.candidate_k,
                rerank_mode=rerank_mode,
            )
            selected_ids = [unit.unit_id for unit in selected]

            record = {
                "timestamp": datetime.now().astimezone().isoformat(),
                "vignette_id": vignette_id,
                "vignette": question,
                "candidate_k": args.candidate_k,
                "top_k": config.TOP_K,
                "rerank_mode": "off" if args.no_rerank else rerank_mode,
                "selected_unit_ids": selected_ids,
                "pool": described["pool"],
                "keyword_matches": described["keyword_matches"],
            }
            handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")

            print(f"\n{vignette_id}")
            print("-" * 68)
            print(f"Vignette: {question[:160]}{'...' if len(question) > 160 else ''}")
            print(f"Selected: {', '.join(selected_ids) or '(none)'}")

            for match in described["keyword_matches"]:
                label = " + ".join(match["keywords"])
                if match["found"]:
                    print(
                        f"  [{label}] ranks {match['ranks']} -> "
                        f"{', '.join(match['unit_ids'])}"
                    )
                else:
                    print(f"  [{label}] not present anywhere in the pool")

            print(f"  Verdict: {verdict_for(described['keyword_matches'], selected_ids, len(described['pool']))}")

            print(f"\n  {'rank':>4}  {'rerank':>8}  {'vec':>4}  {'bm25':>4}  {'type':<16} unit")
            for row in described["pool"]:
                rerank = row.get("rerank_score")
                rerank_text = f"{rerank:.3f}" if isinstance(rerank, (int, float)) else "-"
                print(
                    f"  {row['candidate_rank']:>4}  {rerank_text:>8}  "
                    f"{str(row.get('vector_rank') or '-'):>4}  "
                    f"{str(row.get('bm25_rank') or '-'):>4}  "
                    f"{str(row.get('unit_type'))[:16]:<16} {row['unit_id']}"
                )

    print(f"\nPool dumps written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
