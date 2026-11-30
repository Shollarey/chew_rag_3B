"""Score retrieval before you score generation.

You cannot tell whether a bad answer came from the retriever or the 1.5B
model by reading the answer. This script isolates the retriever, so an
experiment can report two separate numbers: did we retrieve the right row,
and did the model use it. Without that split, "the RAG arm is only slightly
better" is uninterpretable -- it might mean retrieval never surfaced the
right row, or that it did and the model ignored it.

Gold labels live in data/retrieval_gold.jsonl, one object per vignette:

    {"vignette_id": "V01",
     "relevant_unit_ids": ["2.5::base::row1::ii", "2.5::base::row3::iii"],
     "relevant_chapters": ["2.5"]}

Unit IDs carry the row's position within its chapter (row1, row2, ...)
followed by the printed label, because the printed labels repeat and skip.

Only relevant_unit_ids and relevant_chapters are read; extra keys are
ignored. Either key may be omitted.

Bootstrapping labels: run with --dump to write results/retrieval_dump.csv,
which lists the top candidates per vignette with their text. Mark the
relevant ones by hand, and that becomes your gold file. Do this once and it
serves every future experiment.
"""

import argparse
import csv
import json
import math
from pathlib import Path

import pandas as pd

import config
from retrieval import get_retriever


def load_gold(path=None):
    path = Path(path or config.GOLD_FILE)

    gold = {}

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            item = json.loads(line)
            gold[str(item["vignette_id"])] = {
                "unit_ids": set(item.get("relevant_unit_ids") or []),
                "chapter_ids": set(item.get("relevant_chapters") or []),
            }

    if not gold:
        raise ValueError(f"No gold labels found in {path}.")

    return gold


def load_vignettes(path=None):
    path = Path(path or config.VIGNETTES_FILE)

    frame = pd.read_excel(path)
    frame["vignette_id"] = frame["vignette_id"].astype(str).str.strip()
    frame["vignette"] = frame["vignette"].astype(str).str.strip()

    return frame


def is_relevant(unit, gold_entry):
    """A retrieved unit counts if it is a labelled unit, or if it comes from
    a labelled chapter.

    Chapter-level matching is deliberately generous: if the vignette is a
    pneumonia case in 2.5, then any row of 2.5 is defensibly relevant
    evidence even if the annotator only marked one row. Unit-level labels
    give the sharper measurement; chapter labels stop the metric punishing a
    retriever that walked one row over in the same decision table.
    """
    if unit.unit_id in gold_entry["unit_ids"]:
        return True
    chapter_id = unit.metadata.get("chapter_id")
    return bool(chapter_id) and chapter_id in gold_entry["chapter_ids"]


# --------------------------------------------------
# METRICS
# --------------------------------------------------

def recall_at_k(ranking, gold_entry, k):
    if not ranking:
        return 0.0
    hits = sum(1 for unit in ranking[:k] if is_relevant(unit, gold_entry))
    return 1.0 if hits else 0.0


def precision_at_k(ranking, gold_entry, k):
    if not ranking:
        return 0.0
    hits = sum(1 for unit in ranking[:k] if is_relevant(unit, gold_entry))
    return hits / min(k, len(ranking))


def reciprocal_rank(ranking, gold_entry):
    for position, unit in enumerate(ranking, start=1):
        if is_relevant(unit, gold_entry):
            return 1.0 / position
    return 0.0


def ndcg_at_k(ranking, gold_entry, k):
    gains = [
        1.0 if is_relevant(unit, gold_entry) else 0.0
        for unit in ranking[:k]
    ]

    dcg = sum(
        gain / math.log2(position + 2)
        for position, gain in enumerate(gains)
    )

    ideal_hits = min(len(gold_entry["unit_ids"]) or 1, k)
    idcg = sum(
        1.0 / math.log2(position + 2)
        for position in range(ideal_hits)
    )

    return dcg / idcg if idcg else 0.0


# --------------------------------------------------
# DUMP FOR LABELLING
# --------------------------------------------------

def dump_candidates(frame, gold, depth, path):
    retriever = get_retriever()

    config.RESULTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "vignette_id", "rank", "unit_id", "unit_type", "chapter_id",
            "row_id", "page", "severity_raw", "referral_modality",
            "in_gold", "text",
        ])

        for row in frame.itertuples(index=False):
            vignette_id = str(row.vignette_id)
            entry = gold.get(vignette_id, {"unit_ids": set(), "chapter_ids": set()})

            results = retriever.retrieve(
                str(row.vignette),
                top_k=depth,
                expand_conflicts=False,
            )

            for rank, unit in enumerate(results, start=1):
                writer.writerow([
                    vignette_id,
                    rank,
                    unit.unit_id,
                    unit.block_type,
                    unit.metadata.get("chapter_id"),
                    unit.metadata.get("row_id"),
                    unit.page,
                    unit.metadata.get("severity_raw"),
                    unit.metadata.get("referral_modality"),
                    "yes" if is_relevant(unit, entry) else "",
                    unit.text.replace("\n", " ")[:600],
                ])

    print(f"Wrote {path} for manual labelling.")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, nargs="+", default=[1, 3, 5, 10])
    parser.add_argument("--depth", type=int, default=20)
    parser.add_argument(
        "--modes", nargs="+",
        default=["vector", "bm25", "hybrid"],
        choices=["vector", "bm25", "hybrid"],
    )
    parser.add_argument("--no-rerank", action="store_true")
    parser.add_argument("--dump", action="store_true")
    args = parser.parse_args()

    frame = load_vignettes()

    gold_path = config.GOLD_FILE
    has_gold = gold_path.exists()
    gold = load_gold(gold_path) if has_gold else {}

    if args.dump:
        dump_candidates(
            frame,
            gold,
            args.depth,
            config.RESULTS_DIRECTORY / "retrieval_dump.csv",
        )
        return

    if not has_gold:
        raise FileNotFoundError(
            f"No gold labels at {gold_path}.\n"
            "Run this script with --dump first, mark the relevant rows in the "
            "CSV, and save the result as data/retrieval_gold.jsonl."
        )

    missing = {str(v) for v in frame["vignette_id"]} - set(gold)
    if missing:
        print(f"Warning: {len(missing)} vignettes have no gold labels: "
              f"{sorted(missing)[:5]}")

    retriever = get_retriever(use_reranker=not args.no_rerank)

    print("\nRETRIEVAL EVALUATION")
    print("=" * 66)
    print(f"Vignettes: {len(frame)}")
    print(f"Gold labels: {len(gold)}")
    print(f"Reranker: {'off' if args.no_rerank else 'on'}")
    print(f"Depth: {args.depth}")
    print("=" * 66)

    header = f"{'mode':<10}" + "".join(f"{'R@' + str(k):>8}" for k in args.k)
    header += f"{'MRR':>8}{'nDCG@' + str(args.depth):>12}{'P@' + str(args.depth):>10}"
    print("\n" + header)
    print("-" * len(header))

    summary = {}

    for mode in args.modes:
        metrics = {f"recall@{k}": [] for k in args.k}
        metrics["mrr"] = []
        metrics[f"ndcg@{args.depth}"] = []
        metrics[f"precision@{args.depth}"] = []

        misses = 0

        for row in frame.itertuples(index=False):
            vignette_id = str(row.vignette_id)
            if vignette_id not in gold:
                continue

            entry = gold[vignette_id]

            # expand_conflicts=False: the expansion appends units outside the
            # ranked list, which would quietly inflate recall and hide misses.
            # Evaluation must see the ranking the retriever actually produced.
            ranking = retriever.retrieve(
                str(row.vignette),
                top_k=args.depth,
                mode=mode,
                use_reranker=not args.no_rerank,
                expand_conflicts=False,
            )

            for k in args.k:
                metrics[f"recall@{k}"].append(recall_at_k(ranking, entry, k))

            metrics["mrr"].append(reciprocal_rank(ranking, entry))
            metrics[f"ndcg@{args.depth}"].append(ndcg_at_k(ranking, entry, args.depth))
            metrics[f"precision@{args.depth}"].append(
                precision_at_k(ranking, entry, args.depth)
            )

            if not any(is_relevant(unit, entry) for unit in ranking):
                misses += 1

        mean = {name: (sum(values) / len(values) if values else 0.0)
                for name, values in metrics.items()}
        mean["misses"] = misses
        summary[mode] = mean

        line = f"{mode:<10}"
        line += "".join(f"{mean[f'recall@{k}']:>8.3f}" for k in args.k)
        line += f"{mean['mrr']:>8.3f}"
        line += f"{mean[f'ndcg@{args.depth}']:>12.3f}"
        line += f"{mean[f'precision@{args.depth}']:>10.3f}"
        print(line)

    print("-" * len(header))
    print("\nMisses (no relevant unit anywhere in the top "
          f"{args.depth}):")
    for mode, mean in summary.items():
        print(f"  {mode:<10} {mean['misses']}")

    print(
        "\nR@k is 1 if any relevant unit appears in the top k. "
        "Read it together with MRR:\nR@5 = 0.9 with MRR = 0.2 means the right "
        "row is usually in the window but ranked low,\nwhich is a reranking "
        "problem rather than a retrieval-coverage problem."
    )

    export = config.RESULTS_DIRECTORY / "retrieval_eval.json"
    with open(export, "w", encoding="utf-8") as file:
        json.dump(
            {
                "depth": args.depth,
                "reranker": not args.no_rerank,
                "vignettes": len(frame),
                "results": summary,
            },
            file,
            indent=2,
        )
    print(f"\nSaved: {export}")


if __name__ == "__main__":
    main()
