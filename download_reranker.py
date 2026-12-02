"""Fetch a cross-encoder reranker and check it actually works.

Running this is optional -- sentence-transformers downloads the weights itself
the first time a CrossEncoder is constructed -- but doing it deliberately has
three advantages: the download happens once instead of inside an experiment
run, you find out before a 64-call generation pass whether the model is usable
on this machine, and the CPU cost is measured rather than guessed.

    python download_reranker.py --model bge-reranker-base
    python download_reranker.py --model bge-reranker-v2-m3
    python download_reranker.py --model bge-reranker-base --mirror

Then set in config.py:

    RERANK_MODEL = "BAAI/bge-reranker-base"
    RERANK_MODE = "full"        # or "window" to cap how far it may reorder

Sizes are approximate and the machine is CPU-only in this project: the base
model is ~1.1 GB and roughly 0.5 s per 20-passage batch; v2-m3 is ~2.3 GB and
several times that, which is why the base model is the one to try first.
"""

import argparse
import os
import sys
import time

CATALOGUE = {
    "bge-reranker-base": "BAAI/bge-reranker-base",
    "bge-reranker-large": "BAAI/bge-reranker-large",
    "bge-reranker-v2-m3": "BAAI/bge-reranker-v2-m3",
    "minilm": "cross-encoder/ms-marco-MiniLM-L-6-v2",
}

# A query/passage pair the pipeline would actually produce, so the scores shown
# here are in the same range as the ones in config/scores during a real run.
SAMPLE_PAIRS = [
    (
        "An 11-month-old male with watery stools for four days, sunken eyes, "
        "mouth dry, skin pinch returns very slowly, lethargic.",
        "Severe condition - Suspect Some Dehydration. Plan B: give ORS. "
        "Refer if the child is lethargic or drinking poorly.",
    ),
    (
        "An 11-month-old male with watery stools for four days, sunken eyes, "
        "mouth dry, skin pinch returns very slowly, lethargic.",
        "Mild condition - No dehydration. Plan A: extra fluids at home, "
        "continue feeding, teach the mother when to return.",
    ),
]


def resolve_model(name):
    return CATALOGUE.get(name, name)


def folder_size(path):
    total = 0
    for root, _dirs, files in os.walk(path):
        for filename in files:
            try:
                total += os.path.getsize(os.path.join(root, filename))
            except OSError:
                pass
    return total


def human(megabytes):
    return f"{megabytes / 1024:.2f} GB" if megabytes >= 1024 else f"{megabytes:.0f} MB"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model",
        default="bge-reranker-base",
        help="A name from the catalogue, or any Hugging Face repo id.",
    )
    parser.add_argument(
        "--mirror",
        action="store_true",
        help="Use hf-mirror.com. Useful where huggingface.co is unreachable.",
    )
    parser.add_argument("--cache-dir", default=None, help="Override the HF cache.")
    parser.add_argument(
        "--max-length",
        type=int,
        default=512,
        help="Truncation length. The pipeline uses 512.",
    )
    args = parser.parse_args()

    repo_id = resolve_model(args.model)

    if args.mirror:
        os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
        print("Endpoint: https://hf-mirror.com")
    if args.cache_dir:
        os.environ["HF_HOME"] = args.cache_dir

    print(f"Model:    {repo_id}")
    print(f"Endpoint: {os.environ.get('HF_ENDPOINT', 'https://huggingface.co')}")
    print("-" * 62)

    # ---------------------------------------------------------------
    # 1. DOWNLOAD
    # ---------------------------------------------------------------
    print("Downloading (this is the slow part; it is resumable)...")

    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        print(
            "huggingface_hub is not installed. It ships with "
            "sentence-transformers, so try:\n"
            "  pip install sentence-transformers"
        )
        return 1

    try:
        path = snapshot_download(
            repo_id,
            cache_dir=args.cache_dir,
            resume_download=True,
        )
    except Exception as error:
        print(f"\nDownload failed: {error}\n")
        print("Things that usually help:")
        print("  * no internet from that shell  -> retry, or use --mirror")
        print("  * a proxy                      -> set HTTPS_PROXY first")
        print("  * disk full                    -> check free space, HF cache")
        print("    lives in ~/.cache/huggingface (Windows:")
        print("    C:\\Users\\<you>\\.cache\\huggingface)")
        return 1

    size = folder_size(path) / (1024 * 1024)
    print(f"Downloaded to: {path}")
    print(f"On disk:       {human(size)}")

    # ---------------------------------------------------------------
    # 2. LOAD
    # ---------------------------------------------------------------
    print("\nLoading through sentence-transformers...")

    try:
        from sentence_transformers import CrossEncoder
    except ImportError:
        print("sentence-transformers is not installed in this interpreter.")
        print("Use the project's virtualenv: .\\.venv\\Scripts\\python.exe")
        return 1

    started = time.perf_counter()
    try:
        model = CrossEncoder(repo_id, max_length=args.max_length)
    except Exception as error:
        print(f"Failed to load: {error}")
        print(
            "Some repos need a newer sentence-transformers. Check the version "
            "with: pip show sentence-transformers"
        )
        return 1
    load_seconds = time.perf_counter() - started
    print(f"Loaded in {load_seconds:.1f}s")

    # ---------------------------------------------------------------
    # 3. SCORE
    # ---------------------------------------------------------------
    print("\nSample scores (higher is more relevant):")
    scores = model.predict(SAMPLE_PAIRS, show_progress_bar=False)
    for (query, passage), score in zip(SAMPLE_PAIRS, scores):
        print(f"  {score:+8.4f}  {passage[:60]}...")

    separation = float(scores[0]) - float(scores[1])
    print(f"  separation: {separation:+.4f}")

    if separation <= 0:
        print(
            "\n  WARNING: the correct passage did not outscore the wrong one. "
            "This model will reorder your evidence in the wrong direction, "
            "which is exactly what the MiniLM reranker did on this corpus."
        )
    elif separation < 0.5:
        print(
            "\n  Note: the two passages are only slightly apart. Watch for the "
            "compressed-score pattern seen with the MiniLM model."
        )

    # ---------------------------------------------------------------
    # 4. CPU COST
    # ---------------------------------------------------------------
    print("\nCost on this machine (20 candidates is one CANDIDATE_K pass):")

    batch = [
        (SAMPLE_PAIRS[0][0], f"Passage {index}: " + SAMPLE_PAIRS[0][1])
        for index in range(20)
    ]
    started = time.perf_counter()
    model.predict(batch, batch_size=32, show_progress_bar=False)
    elapsed = time.perf_counter() - started
    print(f"  {elapsed:.2f}s per query at CANDIDATE_K=20")

    try:
        import psutil

        process = psutil.Process()
        print(f"  resident memory: {process.memory_info().rss / 1024 ** 3:.2f} GB")
    except ImportError:
        print("  resident memory: install psutil to measure (pip install psutil)")

    # ---------------------------------------------------------------
    # 5. NEXT STEPS
    # ---------------------------------------------------------------
    print("\nNext: set both lines in config.py")

    print(f'    RERANK_MODEL = "{repo_id}"')
    print('    RERANK_MODE = "full"      # or "window" for a capped reorder')
    print("\nThen compare it against the fused order before trusting it:")
    print("    .\\.venv\\Scripts\\python.exe compare_rerank.py --modes off full")
    print(
        "\nOn this corpus the MiniLM cross-encoder disagreed with fusion on "
        "30 of 32 vignettes and promoted off-topic rows. Judge the new model "
        "the same way -- by which chapters it spends the window on -- not by "
        "whether its scores look better separated."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
