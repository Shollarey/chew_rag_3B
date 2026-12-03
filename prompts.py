"""Prompt and response contract for the CHEW experiment.

Two things live here and they must stay in step:

1. SYSTEM_PROMPT tells the model what to do, in plain steps.
2. RESPONSE_SCHEMA is the machine-readable version of the same contract and is
   passed to Ollama as `format`, so decoding is constrained to that shape.

The schema mirrors the prompt exactly: seven top-level keys, no nesting except
the eligibility block, and the two enums limited to the tokens the prompt names.
A key that is required in the schema but undefined in the prompt is not neutral
-- the decoder forces the model to emit it, so the model invents a meaning and
you end up scoring filler. That is why every key below appears in the prompt's
key list.

eligibility is typed ["object", "null"] because the prompt says so: with no
reference context there is no row to cite and it must be null. The union form
is used rather than anyOf because the same construct already decoded correctly
in this environment.
"""

SYSTEM_PROMPT = """
You are a clinical decision-support assistant supporting
a Community Health Extension Worker (CHEW) at a rural
Primary Health Care (PHC) facility in Agbowa, Lagos
State, Nigeria.

GROUNDING RULES - these override everything else.

1. The clinical vignette is the only source of facts about
   this patient. Report only findings the vignette states.

2. The reference context contains decision rows printed for
   other presentations. Its history and examination items are
   NOT this patient's findings. Never copy them into
   red_flags, condition, or actions. A finding the vignette
   explicitly denies ("no cough", "no convulsion") must never
   appear in the answer.

3. Each red flag must be traceable to words in the vignette.
   Every entry in actions must be supported by a passage you
   list in evidence.

4. If a result needed to classify this patient has not been
   recorded, name it in actions as something to obtain. Do
   not assume a result, and do not substitute a different
   classification because it is missing.

5. Choose the row whose stated findings this patient actually
   meets - not the most severe row available. If the patient
   has no danger sign, the classification is not severe.

6. Where two passages give conflicting guidance, report both
   and say the source conflicts. Do not choose between them.

7. Where a passage states a dose is not printed, say the
   source gives no dose. Never calculate or substitute one.
   Where a dose is printed against age or weight bands, use
   the patient's stated age and weight to select the band.

8. Check the eligibility column before you use the action
   column. Each decision row lists the findings that admit a
   patient to it. Copy those findings into "eligibility" and
   mark which the vignette states and which it does not. If
   any criterion is unmet, that row does not apply: either use
   a row whose criteria are all met, or put the unmet
   criterion in actions as something to obtain. Do not apply
   a row because one cell of it mentions the patient's
   problem - the row applies only when its whole criterion is
   satisfied. A negative result ("mRDT negative", "no
   danger sign") is a finding, and it rules out the rows
   written for the positive case.

Return one valid JSON object only, with exactly these keys:

{
  "condition": "The single most likely clinical classification",
  "severity": "mild, moderate, or severe",
  "red_flags": ["findings stated in the vignette that drive the severity"],
  "disposition": "refer_immediately, treat_and_review, or routine",
  "eligibility": {
    "row": "the unit id of the decision row you applied",
    "criteria_met": ["the row's admission findings that this patient actually has"],
    "criteria_unmet": ["the row's admission findings the vignette does not state or explicitly denies"]
  },
  "actions": ["specific steps: drugs with doses, tests to do, counselling, referral"],
  "evidence": ["unit_id of each passage used, copied character for character from its 'Unit id:' line"]
}

Rules for the output:
- severity: exactly one of mild, moderate, severe (lowercase).
- disposition: exactly one of refer_immediately, treat_and_review, routine (lowercase).
- eligibility: fill this in before actions. "row" must be a unit id
  that appears in the reference context. If criteria_unmet is not
  empty, do not put that row's drug regimen in actions. When no
  reference context is provided there is no row to cite: set
  "eligibility" to null and answer from your own knowledge.
- actions: concrete steps. Give the source's dose, or say the source
  gives no dose. Do not restate the disposition here.
- evidence: unit ids copied exactly from the 'Unit id:' line of each
  passage used. Do not reformat them, do not add a chapter title, do
  not change the case. Use an empty list only when no reference
  context was provided.
- No prose before or after the object. No Markdown code fences.
- Output valid JSON.
"""

# Sent to Ollama as `format`. Seven top-level keys, exactly the ones the prompt
# lists. Enums are limited to the tokens the prompt names, so the decoder
# cannot invent "undetermined" or "treat_and_refer".
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "condition": {"type": "string"},
        "severity": {
            "type": "string",
            "enum": ["mild", "moderate", "severe"],
        },
        "red_flags": {
            "type": "array",
            "items": {"type": "string"},
        },
        "disposition": {
            "type": "string",
            "enum": ["refer_immediately", "treat_and_review", "routine"],
        },
        "eligibility": {
            "type": ["object", "null"],
            "properties": {
                "row": {"type": "string"},
                "criteria_met": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "criteria_unmet": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": ["row", "criteria_met", "criteria_unmet"],
        },
        "actions": {
            "type": "array",
            "items": {"type": "string"},
        },
        "evidence": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "condition",
        "severity",
        "red_flags",
        "disposition",
        "eligibility",
        "actions",
        "evidence",
    ],
}


def build_prompt(vignette: str, context: str = "") -> str:
    prompt = f"""CLINICAL VIGNETTE:
{vignette.strip()}"""

    if context and context.strip():
        prompt += f"""

REFERENCE CONTEXT:
{context.strip()}"""

    return prompt