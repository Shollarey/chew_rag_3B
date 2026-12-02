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

## What the candidate-pool dump added (2 Dec)

`diagnose_candidates.py` was run on the four vignettes whose correct row went
missing. Because it prints the pool before selection, it settled the question
the audit could not: whether the right row was never retrieved or was retrieved
and lost. Neither, as it turns out — it was retrieved and then actively
demoted, by the reranker.

| Vignette | Top 4 by fusion | Top 4 as run |
|---|---|---|
| SRC18 | 2.6::row2::II (dehydration, Plan C), 2.6::row3::III, 2.6::row4::IV, 2.7::row2::II | 2.7::row4::IV (obstruction), 2.6::row4::IV (no dehydration), 2.7::row2::II, 2.6::row3::III |
| SRC19 | 2.6::row2::II, 2.6::row3::III, 2.6::row4::IV, 2.17::WATER::row8::II. | 2.7::row4::IV, 2.7::row6::VI, 2.7::row2::II, 2.6::row3::III |
| SRC29 | 2.10::row1::I (complicated SAM), 2.10::row2::II (SAM), 2.14::row3::III, 2.14::row1::i | 2.14::row3::III, 2.14::row1::i, 2.20::row12::XII (ENT, mild), 2.29::row3::iii |
| SRC32 | 2.11::row4::IV (SAM), 2.6::row10::X, 2.10::row2::II, 2.10::row1::I | 2.20::row12::XII (ENT, mild), 2.3::row4::IV (URTI), 2.6::row10::X, 2.10::row3::III |

Three of the four went the same way. In SRC18, SRC29 and SRC32 the fusion order
already held the right chapter in the top four and the cross-encoder removed
it; SRC29 is the clearest, where fusion ranked the two malnutrition rows first
and second, the reranker moved them to 7 and 11, and the run applied a row
labelled "mild condition" from the ear-nose-throat chapter to a child with
bilateral pitting oedema and a weight below the curve. SRC32 promoted the same
ENT row to rank 1 independently, for a different presentation. A model that
systematically prefers a minor ENT row over severe malnutrition is not a weak
signal, it is an inverted one — which is also what the "compressed scores, -1
to -8" observation was really reporting.

Every needed row was inside the 20-deep pool in all four vignettes, so this
also closes the TOP_K question for good: widening the window would only give
the cross-encoder more candidates to misorder.

SRC19 is the exception and does not fit that explanation. The pneumonia row
(2.5::base::row1::I) sits at fusion rank ~17 and rerank rank 17 of 20, so no
ordering ever had it. The vignette's diarrhoea findings dominate the query and
the respiratory findings never get a vote. That is query construction, and its
fix is a second retrieval pass keyed on the uncovered problem, not a better
ranker.

### The change

`ranking.py` makes the reranker's authority explicit: `RERANK_MODE` is `off`,
`window` or `full`, where `window` lets it reorder only the first
`RERANK_WINDOW` fused candidates and everything behind keeps its fusion
position. The default is `off`, because the evidence says the cross-encoder has
to earn its way back rather than keep its place by default. When the mode is
`off` the weights are not loaded at all, which removes ~90 MB and about half a
second per query.

Verified before wiring, against the SRC29 fusion order: `full` reproduces the
audited selection exactly, `off` reproduces the fusion order exactly, and
`window=8` still buries both malnutrition rows. That last result is why the
default is `off` and not a narrow window — a window wide enough to be worth
having is wide enough to recreate the failure.

### Result on all 32

`compare_rerank.py --modes off full` was run on 2 Dec. The two policies produce
the same result in 2 of 32 vignettes and a different selection in 30, so this
is not a marginal tuning choice — it decides most answers.

The clearest evidence is which chapters each policy spends its window on,
counted across all 32 vignettes:

| Chapter | off | full |
|---|---|---|
| 2.10 MALNUTRITION | 11 | 3 |
| 2.17 WATER (diarrhoea variant) | 6 | 1 |
| 2.7 VOMITING | 1 | 14 |
| 2.20 EAR, NOSE AND THROAT | 0 | 6 |
| 2.12 MEASLES | 5 | 7 |

That is a coherent bias, not noise: the cross-encoder pulls the window towards
vomiting and ENT and away from malnutrition and the water/diarrhoea variant. On
the four vignettes where the correct row is known from the audit, `off` places
it at positions 1, 4, 1 and 4 and `full` does not retrieve it at all in any of
the four.

Dilution is the same under both (2.53 versus 2.59 distinct chapters per
window), which matters for how the earlier finding is read: the reranker is not
scattering the answer across many chapters, it is substituting one wrong
chapter for the right one and doing so consistently. That is why its scores
looked like a weak model rather than an inverted one.

Neither policy is good in absolute terms — `off` is simply the fused order,
which was never tuned, and it still misses the target chapter in roughly a
third of the vignettes. The honest reading is that `off` is a better *base* to
improve on, not that it is correct. `RERANK_MODE = "off"` stays the default.

One containment worth trying before the reranker is abandoned permanently: cap
how far it may promote a unit relative to its fusion position
(`RERANK_MAX_PROMOTION`), so a row fused at 15 cannot land at 1. The attractor
rows in the dump all made jumps of that size, and a promotion cap would have
blocked every one of them while leaving the reranker free to reorder the head.

### How to settle it on all 32

`compare_rerank.py` runs the same retrieval under each policy and reports
agreement, chapter dilution and target-row ranks, with no generation:

    python compare_rerank.py --modes off full

It raises if fewer than two modes are given and loads the cross-encoder itself,
so no config edit is needed first. With no gold set, agreement and dilution are
proxies and the per-vignette selection table is what a reviewer reads; that is
still a better basis than four vignettes. `diagnose_candidates.py` also takes
`--rerank-mode off|window|full` for a per-query look.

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
