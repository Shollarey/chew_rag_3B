"""A/B the rerank policies over every vignette, with no generation.

The four-vignette pool dump showed the cross-encoder demoting the correct
chapter in SRC18, SRC29 and SRC32. Four cases is enough to justify changing a
default, not enough to settle the question, so this runs the same retrieval
under each policy and reports what differs.

There is still no gold set, so this does not compute recall@k. What it does
compute is checkable without one:

  agreement   how often two policies select the identical top-k
  dilution    how many distinct chapters the top-k spans (a focused answer
              draws from one or two; a scattered one is the retriever
              answering several questions at once)
  target rank where a target keyword group is known, the best rank the
              matching row achieved, and whether it reached the window

Usage:
    python compare_rerank.py
    python compare_rerank.py --modes off full window
    python compare_rerank.py --top-k 4 --candidate-k 20
"""

import argparse
import itertools
import json
from datetime import datetime

import pandas as pd

import config
from diagnose_candidates import DEFAULT_TARGETS
from ranking import MODES
from retrieval import get_retriever

OUT_PATH = config.RESULTS_DIRECTORY / "rerank_ab.jsonl"


def load_vignettes():
    frame = pd.read_excel(config.VIGNETTES_FILE)
    frame["vignette_id"] = frame["vignette_id"].astype(str).str.strip()
    frame["vignette"] = frame["vignette"].astype(str).str.strip()
    return [
        (row.vignette_id, row.vignette)
        for row in frame.itertuples(index=False)
    ]


def target_rank(pool, keywords):
    """Best rank of a row containing every keyword in any group."""
    groups = [[word.lower() for word in group] for group in keywords]
    best = None
    for group in groups:
        for unit in pool:
            if all(word in unit.text.lower() for word in group):
                if best is None or unit.order < best:
                    best = unit.order
    return best


def chapters(units):
    return {unit.metadata.get("chapter_id") for unit in units}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--modes",
        nargs="+",
        choices=MODES,
        default=["off", "full"],
        help="Policies to compare (default: off vs full).",
    )
    parser.add_argument("--top-k", type=int, default=config.TOP_K)
    parser.add_argument("--candidate-k", type=int, default=config.CANDIDATE_K)
    args = parser.parse_args()

    if len(args.modes) < 2:
        raise SystemExit("Compare at least two modes.")

    vignettes = load_vignettes()
    # Load the weights even though the default policy is "off": comparing
    # policies in one process is the whole point of this script.
    retriever = get_retriever(use_reranker=True, force_reranker=True)

    print("\nCHEW RAG - RERANK POLICY A/B")
    print("=" * 70)
    print(f"Vignettes:    {len(vignettes)}")
    print(f"Modes:        {', '.join(args.modes)}")
    print(f"top_k:        {args.top_k}   candidate_k: {args.candidate_k}")
    print("=" * 70)

    rows = []
    for vignette_id, question in vignettes:
        record = {"vignette_id": vignette_id, "modes": {}}

        for mode in args.modes:
            pool = retriever.candidate_pool(
                question,
                candidate_k=args.candidate_k,
                rerank_mode=mode,
            )
            selected = retriever.retrieve(
                question,
                top_k=args.top_k,
                candidate_k=args.candidate_k,
                rerank_mode=mode,
            )
            record["modes"][mode] = {
                "selected": [unit.unit_id for unit in selected],
                "chapters": sorted(
                    chapter for chapter in chapters(selected) if chapter
                ),
                "target_rank": target_rank(
                    pool, DEFAULT_TARGETS.get(vignette_id, [])
                ),
            }

        rows.append(record)

    # ---- summary -------------------------------------------------------
    print("\nAGREEMENT")
    for first, second in itertools.combinations(args.modes, 2):
        same = sum(
            1 for record in rows
            if record["modes"][first]["selected"]
            == record["modes"][second]["selected"]
        )
        print(
            f"  {first:<7} vs {second:<7} identical top-{args.top_k}: "
            f"{same}/{len(rows)}"
        )

    print("\nDILUTION (distinct chapters in the selected window, lower is tighter)")
    for mode in args.modes:
        counts = [len(record["modes"][mode]["chapters"]) for record in rows]
        print(f"  {mode:<7} mean {sum(counts)/len(counts):.2f}  max {max(counts)}")

    targeted = [
        record for record in rows
        if any(
            record["modes"][mode]["target_rank"] is not None
            for mode in args.modes
        )
    ]
    if targeted:
        print("\nTARGET ROW RANK (where a target is known)")
        for record in targeted:
            cells = []
            for mode in args.modes:
                found = record["modes"][mode]
                rank = found["target_rank"]
                cells.append(
                    f"{mode}={rank if rank is not None else 'absent'}"
                )
            print(f"  {record['vignette_id']:<7} " + "  ".join(cells))

    print("\nPER-VIGNETTE SELECTION")
    for record in rows:
        print(f"\n{record['vignette_id']}")
        for mode in args.modes:
            found = record["modes"][mode]
            print(f"  {mode:<7} {' '.join(found['selected'])}")
            print(f"          chapters {', '.join(found['chapters']) or '-'}")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as handle:
        header = {
            "timestamp": datetime.now().astimezone().isoformat(),
            "modes": args.modes,
            "top_k": args.top_k,
            "candidate_k": args.candidate_k,
            "rerank_model": config.RERANK_MODEL,
            "rerank_window": config.RERANK_WINDOW,
        }
        handle.write(json.dumps(header, default=str) + "\n")
        for record in rows:
            handle.write(json.dumps(record, default=str) + "\n")

    print(f"\nCompared selections written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
