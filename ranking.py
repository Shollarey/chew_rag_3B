"""How the reranker is allowed to reorder the fused candidate list.

Kept free of numpy, BM25 and sentence-transformers so the ordering policy can
be unit-tested without a model, an index or Ollama.

Why this module exists at all. The 4-vignette candidate-pool dump showed the
cross-encoder doing worse than doing nothing: in SRC18, SRC29 and SRC32 the
fusion order had the right chapter's rows in the top 4 and the reranked order
did not. SRC29 is the clearest -- fusion put the two malnutrition rows at ranks
1 and 2, the reranker pushed both past rank 10 and the run applied an
ear-nose-throat row to a child with kwashiorkor. So reranking is no longer a
yes/no switch that always runs; it has a rank authority, and that authority is
now explicit.
"""

import config

MODES = ("off", "window", "full")


def apply_rerank(query, candidates, rerank_fn=None, mode=None, window=None):
    """Reorder fused candidates according to the configured rerank mode.

    candidates are in fusion order and carry no rerank information yet.

    off     fusion order is final. The reranker is not consulted.
    window  only the first `window` fused candidates are reranked; everything
            behind that window keeps its fusion position. The reranker can
            shuffle the head of the list but cannot promote something from
            outside it, which is where it was doing the most damage.
    full    the whole candidate list is reranked, which is what the audited
            run did.
    """
    mode = mode or getattr(config, "RERANK_MODE", "full")
    if mode not in MODES:
        raise ValueError(f"Unknown RERANK_MODE {mode!r}; expected one of {MODES}")

    ordered = sorted(candidates, key=lambda unit: unit.order)

    if mode == "off" or rerank_fn is None:
        return ordered

    if mode == "full":
        return rerank_fn(ordered)

    depth = int(window if window is not None else config.RERANK_WINDOW)
    depth = max(1, min(depth, len(ordered)))
    head = rerank_fn(ordered[:depth])
    return head + ordered[depth:]
