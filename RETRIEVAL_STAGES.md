# The pipeline, split into stages, and what changed

The audit kept running into the same confusion because one function was doing
four jobs: choosing candidates, ranking them, picking evidence, and deciding
what context the generator needs. They are now separate, and each has a flag
that the comparison scripts can flip without editing code.

| Stage | Setting | Current default |
|---|---|---|
| Candidate retrieval | `CANDIDATE_K` | 20 |
| Query formulations | `MULTI_QUERY_ENABLED`, `MULTI_QUERY_MAX_QUERIES` | on, 3 |
| Reranking authority | `RERANK_MODE`, `RERANK_WINDOW` | `off` |
| Evidence selection | `TOP_K`, `MMR_ENABLED`, `MMR_LAMBDA` | 4-5, off, 0.7 |
| Context expansion | `PARENT_CONTEXT_MODE`, `PARENT_CONTEXT_MAX_CHAPTERS`, `PARENT_CONTEXT_MAX_TOKENS`, `EXPAND_OPEN_CONFLICTS`, `MAX_CONFLICT_SIBLINGS` | attach, 1, 350, on, 1 |
| Budget | `LLM_MAX_OUTPUT_TOKENS`, `ASSEMBLY_SAFETY_TOKENS`, `BUDGET_AWARE_ASSEMBLY` | 768, 128, on |

## 1. Parent-child contextual retrieval (done)

Decision rows stay the searchable units. Chapter overviews no longer compete
for a slot: in `PARENT_CONTEXT_MODE = "attach"` they are removed from the
candidate pool and the overview of whichever chapter the winning rows belong to
is attached afterwards, capped at one chapter and 350 tokens, truncated on a
line boundary. The block is labelled `[PARENT SECTION - orientation only]`,
carries a note that its findings are not this patient's, and names the rows it
is parent to.

Two details matter. A conflict sibling never drags a parent in, because hanging
a disputed row under a settled section heading would present a disagreement as
resolved. And when the window is tight the parent is shrunk before it is
dropped -- orientation you can only half fit is still worth more than none --
which is why `assemble_context` now retries a trim rather than going straight
to eviction.

This is also why chapter overviews stopped appearing in the audited selections
altogether: they held a slot in the top-4 for eight vignettes and answered no
clinical question in any of them.

## 2. Reranker (unchanged, and now switchable)

`RERANK_MODE` stayed `off` on the evidence from the 32-vignette A/B: the
cross-encoder and the fused order disagree on 30 of 32 vignettes, and it pulls
the window towards vomiting and ENT while away from malnutrition.

Benchmarking `BAAI/bge-reranker-base` and `bge-reranker-v2-m3` is a two-line
change (`RERANK_MODEL`, `RERANK_MODE = "full"` or `"window"`) but it needs the
weights downloaded on the machine that runs it, so it is left for you to start.
Measure inference time as well as accuracy: v2-m3 is several times the cost of
the MiniLM on CPU, and this pipeline is CPU-only.

## 3. Controlled multi-query retrieval (done)

`query_expansion.py` maps phrases the vignette already contains onto the
guideline's vocabulary: "lower chest in-drawing" also searches "lower chest wall
indrawing" and "pneumonia classification respiratory distress"; "MUAC" also
searches "severe acute malnutrition marasmic wasting". All formulations are
fused through RRF, so agreement between phrasings raises a unit and no single
rephrasing decides the order. The original query stays first and is the only
text the model sees.

The guard rails are explicit, because this is where a retrieval trick turns
into a clinical error. Expansions fire only on positive findings, and a cue
preceded by a negation is skipped -- SRC32 says "No oedema", and an unguarded
rule would have searched for kwashiorkor in a child whose notes rule it out.
The vignette remains the source of truth; nothing is added to it.

This is the one lever that reaches SRC19's pneumonia row, which sits at rank 17
of 20 under every ordering of the single-query pool.

## 4. MMR evidence selection (implemented, off)

`MMR_ENABLED` runs maximal marginal relevance over the selected candidates,
using the corpus embeddings the retriever already holds and rank position as the
relevance term (the reranker's scores are not comparable between queries).
Off by default: it should be measured as its own experiment, not assumed.

## Evaluation and budget (done)

`success` conflated three things, so records now carry them separately:

    generation_success          the model replied
    json_valid                  the reply parsed as JSON
    clinical_evaluation_complete  None until scored; never assumed

The exporter reports all three counts, and `success` is kept as an alias so old
records still read.

The budget no longer shaves 15% off the window and calls the remainder prompt
room. It is `LLM_CONTEXT_WINDOW - LLM_MAX_OUTPUT_TOKENS - ASSEMBLY_SAFETY_TOKENS`,
and tokens are counted with a real tokenizer when one is installed
(`tiktoken`'s cl100k_base, a proxy for qwen2.5's own encoding) and with
characters/3.5 only as a fallback. `tokens.counter_name()` is written onto every
record, so an estimate can never be mistaken for a measurement again.

## Running the experiments

    R0  RERANK_MODE=off, MULTI_QUERY_ENABLED=False, PARENT_CONTEXT_MODE=compete
    R1  R0 + PARENT_CONTEXT_MODE=attach
    R2  R0 + RERANK_MODE=full with RERANK_MODEL=bge-reranker-base
    R3  R0 + MULTI_QUERY_ENABLED=True
    R4  R0 + MMR_ENABLED=True
    R5  best of the above + adaptive re-retrieval (not implemented)

The retrieval-only stages (R1, R3, R4) can be compared without spending a single
generation, by passing the flags to `retriever.retrieve(..., multi_query=,
parent_context=)` or by extending `compare_rerank.py`, which already loads the
retriever once and reports per-vignette selections. Generation runs should use a
fresh `config.RESULT_FILE`, since every one of these changes the prompt.

## What is tested, and what is not

`tests/test_audit_fixes.py` is 66 checks and needs no model, index or Ollama:
query-expansion guards including the negation case, parent-section rendering and
labelling, the shrink-before-drop rule, truncation on line boundaries, evidence
id repair, budget trimming order, rerank authority, and the config contract.

Nothing in this file has been run against the corpus: the retriever, the
reranker and the generator all live on your machine, and the sandbox has no
`sentence-transformers`, no BM25 index and no model weights. The first real run
is the measurement, and the pieces most likely to need adjustment are
`PARENT_CONTEXT_MAX_TOKENS` (350 may be too generous once two chapters attach)
and `MULTI_QUERY_MAX_QUERIES` (three formulations is a cost decision, not a
clinical one).

## Still open

No gold retrieval set, so every comparison above is a difference between
configurations rather than a measurement of correctness. SRC19's pneumonia row
should now surface through multi-query -- that is the first thing to check when
you re-run -- and if it does not, the remaining problem is in the corpus or the
query wording, not the ranking.
