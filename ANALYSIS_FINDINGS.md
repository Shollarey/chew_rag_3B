# CHEW RAG: what the 32-vignette run actually failed on, and what changed

Scope: the qwen2.5:14b comparison run (32 vignettes, baseline and RAG arm,
~64 records) plus the 8B run over the same vignettes. Both raw result files
carry `"top_k": 4` and `"candidate_k": 20` in `retrieval_settings`, so every
number below is measured at k=4. The earlier question about lowering TOP_K
from 5 to 4 is therefore already answered by the data: the runs were at 4, and
any 63% versus 72% comparison was between runs, not within one.

No new models were pulled and no generation was re-run for this analysis. It
is post-hoc reading of records already on disk, plus pure-Python checks of the
changed code.

## The two failures are not the same failure

Retrieval is deterministic and model-independent: `retrieved_passages` is
byte-identical across the 14B and 8B runs for every vignette, down to the
fusion scores and the prompt token estimate. That makes the split clean.
Whatever differs between arms is application-side, because both arms saw the
same evidence.

Across the 32 vignettes the correct decision row was retrieved in 28. In 11 of
those it was there but outranked by a row for a different presentation (8, 11,
12, 13, 17, 20, 21, 24, 30, with 25 and 28 partly). In 3 more it was only
partly covered (10, 14, 27). In 4 the row was absent entirely: SRC18
(dehydration), SRC19 (pneumonia), SRC29 (malnutrition/kwashiorkor) and SRC32
(SAM with complication, plus pneumonia). In 3 of those 4 absences the RAG arm
did worse than baseline.

The dominant harm, though, was not retrieval at all. It was precondition
skipping: the model applied a row's action block without checking the row's
admission criteria. SRC3 classified uncomplicated malaria although the mRDT was
not done, reading "mRDT positive" out of the criteria cell as though it were
the patient's result. SRC30 gave AL two tablets from a row whose criteria
require no complication and good appetite, for a child whose mRDT was
negative. SRC25 (14B) applied the Hb 7-10 row to a patient with Hb 11. SRC22
and SRC23 missed "REFER if child is less than 12 months" in all four arms.
SRC30 against SRC31 is the clean control: the drug knowledge is intact and only
the gating is missing.

Two mechanical problems were also inflating the apparent failure rate. Six of
32 RAG records were over the context budget (`prompt_truncation_risk: true`,
3,614 to 3,736 estimated tokens against a 3,481 budget), and all six were the
conflict-expansion vignettes, which at k=4 plus two siblings assemble six
passages; the same three vignettes are the ones that came back with broken
schemas, including one that was not valid JSON. And evidence ids were wrong in
essentially every record: `2.3::rowII::I`, `2.8::base::row1::I`,
`2.6::row I::I::Chapter 2.6 DIARRHOEA`, `2.5::row I::I::decision_row I::I`, and
one id that does not exist at all, `1.1::base::row1::I`. That is a formatting
contract failure being scored as an evidence failure.

## What was changed

Six changes, each tied to something measured above.

Conflict expansion is now capped at one sibling (`MAX_CONFLICT_SIBLINGS = 1`
in `config.py`, enforced in `HybridRetriever._expand_open_conflicts`). One
sibling still shows the generator that the source disagrees with itself; two
was a quota of noise competing with the decision row that classifies the
patient, and it was what pushed three vignettes past the window.

Chapter overviews are demoted rather than counted (`DEMOTE_CHAPTER_CONTEXT`).
`MAX_CONTEXT_UNITS` still caps how many get in, but a decision row now always
outranks an overview, so the overview survives only when a slot is genuinely
spare. Measured: overviews are 34 of 222 units, median 492 tokens and up to
960, they carry no decision row, and they ranked position 1 in eight of the 32
vignettes.

Context assembly is budget-aware (`context_assembly.py`, a new module split out
of `experiment.py` so it can be tested without Ollama or pandas). The old code
counted only the passage block, never the system prompt plus vignette, so the
passages fitted while the assembled prompt did not, and Ollama resolved that by
deleting the front of the prompt, which is the grounding rules. Assembly now
computes what is left of the window after the system prompt and vignette, then
drops the weakest passage until it fits, in the order chapter overview,
conflict sibling, decision row, and never drops the last one. Dropped unit ids
are recorded on the record as `passages_dropped_for_budget` and flagged per
passage, so truncation can no longer be silent.

The output contract gained an eligibility gate (`prompts.py`, rule 8 and an
`eligibility` object with `row`, `criteria_met` and `criteria_unmet`). The
model is told to copy the row's admission findings and mark which the vignette
does not support before it writes actions, and that a negative result rules out
the rows written for the positive case. `LLM_MAX_OUTPUT_TOKENS` went from 512
to 768 because the extra block does not fit in 512.

Evidence ids are printed in the passage header (`Unit id: ...`) and repaired on
read (`canonicalise_unit_id` and `check_evidence` in `responses.py`). Repair is
exact, then case/spacing normalisation, then chapter-plus-row matching, and each
entry records which method resolved it, so a strict scoring pass can count only
`exact` if it wants to. The check separates two things that were being
conflated: an id that resolves to no real unit (formatting or hallucination)
and an id that resolves but names a passage that was never retrieved
(provenance).

The exporter now reports both, in two new columns (`RAG evidence check` and
`RAG eligibility gate`), and the duplicate private JSON parser that shadowed
the shared one is gone.

## What was verified, and what was not

`tests/test_audit_fixes.py` runs with no model, no index and no Ollama
(`python tests/test_audit_fixes.py`). 29 checks pass. They cover the five
malformed evidence formats the run actually produced, the difference between an
invented id and an unretrieved one, budget trimming order and the guarantee
that a passage is never dropped to nothing, and the presence of the new config
contract.

The normaliser was also run against all 222 real unit ids: every id resolves to
itself on the `exact` path, with no drift onto a neighbouring row.

What could not be verified here is anything that needs the models: the
retriever, the reranker and the 14B generator all live on the Windows machine,
and `.venv` is a Windows environment. So the retrieval-side changes are
compile-checked and logic-tested, not run. The first real run should be treated
as the measurement.

## How to re-run

Run `python diagnose_candidates.py` first. It dumps the top-20 candidate pool
for SRC18, SRC19, SRC29 and SRC32 with vector rank, BM25 rank, fusion score and
rerank score, and states a verdict per vignette: absent from the pool means the
index or query construction is at fault and no value of k will help; in the pool
but below the cut means ranking is the constraint and a wider window or a
better reranker can recover it. This is one pass, no generation, no new models.

Then re-run the RAG arm only. The fixes change the prompt, so the arms are not
comparable to the audited records and `config.RESULT_FILE` should be pointed at
a fresh file rather than appended to. Expect, in order of confidence:
truncation to go to zero, schema breakage to fall with it, eligibility failures
to become visible as `criteria_unmet` entries rather than as wrong drugs, and
only then any change in the retrieval-side misses.

Two things remain open and are not fixed by any of the above. There is still no
gold retrieval set (`data/retrieval_gold.jsonl` does not exist), and the results
workbook has 420 rows over 20 test vignettes with `in_gold` NaN throughout, so
recall@k and MRR cannot be computed yet; until there is one, "retrieval quality"
can only be judged vignette by vignette as it was here. And the reranker remains
weak on this corpus: compressed scores from about -1 to -8 with little
separation, and chapter overviews outranking the decision rows from their own
chapter. Demotion compensates for it, but it does not repair it, and a
cross-encoder fine-tuned or at least evaluated on this corpus is the honest fix.
