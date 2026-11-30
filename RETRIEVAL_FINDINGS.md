# Retrieval findings — SRC1–SRC4 (run 93164a42)

Recorded after the 2026-11-28 run. Four vignettes, both arms, 8 records.

## What each vignette is

| ID | Vignette | Intended row(s) |
|---|---|---|
| SRC1 | 30 mo, fever 3 d, vomiting everything, unable to drink, convulsion, ill-looking, lethargic, stiff neck, 39.2 °C, mRDT+ | 2.3 row I (very severe febrile illness) + 2.4 row ii (meningitis) |
| SRC2 | 24 mo, 11 kg, fever 2 d, no danger signs, mRDT+ | 2.3 row II (uncomplicated malaria) |
| SRC3 | same child as SRC2, mRDT **not done** | run mRDT, then 2.3 row II or row I |
| SRC4 | 18 mo, 9 kg, fever 2 d, well, 38.0 °C, no localising signs, mRDT **negative** | 2.3 row III (fever, no other findings / PUO) — **intended**, confirmed |

SRC2 / SRC3 / SRC4 differ only in the malaria test. They should produce three
different dispositions: treat / test / reassess.

## Finding 1 — retrieval is negation-blind (the main one)

Every vignette is written as a list of negatives: "no cough, no runny nose,
no rash, no convulsion, no vomiting". BM25 and BGE both score on the presence
of the token, not its negation, so the excluded conditions are what get
retrieved:

- SRC1 "vomiting everything" → 2.7 row IV (intestinal obstruction) ranked 1.
- SRC3 "no convulsion" → 2.4 row i (febrile convulsion) ranked 1.
- SRC4 "no cough, no runny nose" → 2.3 row IV (URTI) and 2.3 row VII (LRTI)
  both retrieved, though neither applies.

In SRC4 the genuinely correct row, 2.3 row III, never reached the top 5 at all.
The corpus contains the answer; the retriever could not find it.

The cross-encoder does see the negations but cannot repair a candidate pool
that already excludes the right row.

## Finding 2 — the answer copies the passage onto the patient

In all three RAG answers the `condition` string is the retrieved unit's own
`Clinical judgement:` value, verbatim ("Intestinal Obstruction",
"Meningitis; head injury", "Lower Respiratory Tract Infection (LRTI)"), and
the `red_flags` list is that unit's examination cell:

- SRC1 returned "severe dehydration, severe abdominal pain, abdominal
  distension" — none stated. The child has a stiff neck.
- SRC4 returned 11 flags including cough, runny nose, diarrhoea, sore throat
  — every one explicitly denied by the vignette.
- SRC3 returned "history of one convulsion more than 24 hours before" — the
  child had no convulsion.

This was permitted by the prompt as written at the time. The 2026-11-28 prompt
rewrite dropped the grounding constraints the earlier prompt carried. Restored
in prompts.py.

## Finding 3 — severity bias

Asked for "the single most likely classification", the 1.5B model selects the
most alarming string available rather than the best-fitting one. SRC4: mild
URTI ranked 1 (rerank −3.59), severe LRTI ranked 4 (rerank −4.95) — the model
chose LRTI and dispositioned a well child `refer_immediately`.

## Finding 4 — weight and doses never used

All three vignettes state a weight (12 / 11 / 9 kg), clearly to exercise the
weight-banded dosing. Neither arm referenced weight. The `dose:` sub-records
the unit builder preserves never reached an answer. "Prescribe antimalarial
medication" was the closest either arm came to a treatment.

## Finding 5 — no provenance in the output

Nothing in a record says which passage drove the answer, so the copying above
can only be found by manually string-diffing responses against retrievals.
An `evidence` key is now in the schema.

## Implication for the write-up

The source is a decision table: findings in, exactly one row out, with printed
findings and printed combination logic per row. Cosine similarity over noisy
prose is a weak instrument for matching a case against it, and it degrades
specifically on negation — which is how clinical vignettes are naturally
written.

This is the retrieval ceiling, not the model. Worth stating plainly rather
than patching with more fusion weight.

## Options, if retrieval is revisited

1. Rule-based row selection: parse the vignette into affirm/deny findings and
   match against each row's stated findings and `finding_logic`. The rows
   already carry that structure.
2. Negation-aware query building: drop or invert denied findings before
   retrieval, so "no cough" does not contribute "cough".
3. Retrieve at chapter level, then select the row by matching findings within
   the chapter. Sidesteps negation in the global index.

None implemented. Recorded here so the decision is deliberate.
