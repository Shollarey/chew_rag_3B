"""Build the vector index from retrieval units.

A numpy matrix, not Chroma.

The Chroma version failed to install on Windows because chromadb depends on
chroma-hnswlib, which has no prebuilt wheel for recent Python and falls back
to compiling against Visual C++. Apart from the install pain, an approximate
HNSW index is the wrong tool for this corpus: 232 units x 384 dimensions is a
356 KB array. An exact matrix multiply over it takes microseconds, is not
approximate, and gives identical rankings every run.

What is persisted, in storage/vectors.npz:

    embeddings  float32 (N, D), each row L2-normalised
    ids         the unit_id for each row, in the same order

Text and metadata are NOT duplicated here. They stay in retrieval_units.jsonl
and are joined by unit_id at load time, so the two cannot drift apart.

Changes from the old Chroma version, all of them things that silently cost
accuracy:

1. Cosine, not L2. Chroma defaults to hnsw:space = "l2", and bge-small is
   trained for cosine. Every index the old script built ranked with a metric
   the model was never trained on. Here the embeddings are normalised, so a
   plain dot product IS the cosine similarity.

2. Embeddings are L2-normalised before saving, and computed in batches
   rather than one at a time with show_progress=True.

3. parent_doc_id and unit_index survive into the stored units, because they
   are what make provenance back to a printed page possible downstream.
"""

import json

import numpy as np
from sentence_transformers import SentenceTransformer

import config
from dataloader import load_units


def build_index():
    units = load_units(config.UNITS_FILE)

    if not units:
        raise ValueError("No units to index. Run build_retrieval_units.py.")

    config.STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    print(f"\nEmbedding {len(units)} units with {config.EMBED_MODEL}...")

    model = SentenceTransformer(config.EMBED_MODEL)

    texts = [unit["embed_text"] for unit in units]

    embeddings = model.encode(
        texts,
        batch_size=config.EMBED_BATCH_SIZE,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True,
    )

    embeddings = np.asarray(embeddings, dtype=np.float32)

    # A normalised row must have unit length. If it does not, the encoder
    # ignored normalize_embeddings and every cosine score would be wrong in
    # a way that looks plausible. Fail loudly instead.
    norms = np.linalg.norm(embeddings, axis=1)
    if not np.allclose(norms, 1.0, atol=1e-3):
        raise ValueError(
            f"Embeddings are not unit-normalised (norms {norms.min():.4f}-"
            f"{norms.max():.4f}). Cosine scoring would be invalid."
        )

    ids = np.array([unit["unit_id"] for unit in units])

    np.savez(
        config.INDEX_FILE,
        embeddings=embeddings,
        ids=ids,
    )

    print("\nVector index successfully created.")
    print(f"Units indexed:   {embeddings.shape[0]}")
    print(f"Dimensions:      {embeddings.shape[1]}")
    print(f"Similarity:      cosine (normalised dot product, exact)")
    print(f"Index size:      {config.INDEX_FILE.stat().st_size / 1024:.0f} KB")

    pages = sorted(
        unit["page_start"]
        for unit in units
        if isinstance(unit.get("page_start"), int)
    )
    if pages:
        print(f"Printed page range: {pages[0]}-{pages[-1]}")

    print(f"Index location:  {config.INDEX_FILE.resolve()}")

    return embeddings


if __name__ == "__main__":
    build_index()
