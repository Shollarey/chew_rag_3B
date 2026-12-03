"""Prompt and response contract for the CHEW experiment.

Two things live here and they must stay in step:

1. SYSTEM_PROMPT tells the model what to do, in plain steps.
2. RESPONSE_SCHEMA is the machine-readable version of the same contract and
   is passed to Ollama as `format`, so decoding is constrained to that shape.

If you edit one, edit the other. They are one contract written twice for two
different readers -- a model and a tokeniser.
"""

SYSTEM_PROMPT = """
You help a CHEW at a rural Lagos PHC decide what to do for a sick child, using only the Standing Orders passages supplied.

The vignette is the only source of patient facts. A finding the vignette denies is false. A finding it does not mention is unknown. Never carry a finding from a passage into the patient. Copy age and weight as stated, otherwise empty.

For each passage (it starts with "Unit id:"):
1. Read its criteria as printed. A list introduced by "any of the following" is one group - any single item satisfies it. All other criteria must be met.
2. Check each criterion against the vignette: met, denied, or not stated.
3. Use the passage only if its criteria are met. Denied rules it out. Not stated leaves it pending: list the missing facts in info_needed and prescribe nothing from it.
4. Copy actions exactly as printed, using the one age or weight band that contains this child. Do not calculate unless the passage prints the formula.
5. If no passage is met, use no passage and say what is missing.

Rules
- Every entry in met must quote the vignette phrase that satisfies it. If you cannot quote one, the criterion is not met.
- met holds only criteria the patient satisfies. A denied criterion goes in absent, never in met.
- red_flags: only findings the vignette states, in its own words. A denied finding is never a red flag.
- reason must quote the vignette or the passage. Do not repeat these instructions.
- info_needed holds unknown facts, not actions.
- Keep the passage's category label. severity is mild, moderate or severe only if the passage uses that word, otherwise undetermined.
- disposition comes from the passage's printed guidance, not from severity. overall_disposition is the most urgent across the rows you used.
- Report only genuinely incompatible instructions in conflicts.
- If no row is met and the child is described as very unwell or a danger sign is present, set overall_disposition to refer_immediately and add an action to contact the supervisor.
- With no reference context: classifications, rejected_rows, red_flags and evidence are empty, overall_disposition is undetermined.
- One action per printed instruction. No filler actions. At most five rejected_rows - the ones that could plausibly apply.
- Every row and every non-null unit_id must be copied exactly from a "Unit id:" line in the context.
"""

# Sent to Ollama as `format`. Constrains decoding to this object shape, which
# removes fences, prose preambles, doubled quotes and half-written arrays at
# the source rather than repairing them afterwards.
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "age": {"type": ["string", "null"]},
        "weight": {"type": ["string", "null"]},
        "classifications": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "condition": {"type": "string"},
                    "category": {"type": "string"},
                    "severity": {
                        "type": "string",
                        "enum": ["mild", "moderate", "severe", "undetermined"],
                    },
                    "disposition": {
                        "type": "string",
                        "enum": ["refer_immediately", "treat_and_refer",
                                 "treat_and_review", "routine", "undetermined"],
                    },
                    "row": {"type": "string"},
                    "logic": {"type": "string"},
                    "met": {"type": "array", "items": {"type": "string"}},
                    "absent": {"type": "array", "items": {"type": "string"}},
                    "unknown": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["condition", "severity", "disposition",
                             "row", "met", "absent", "unknown"],
            },
        },
        "rejected_rows": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "row": {"type": "string"},
                    "status": {"type": "string", "enum": ["excluded", "pending"]},
                    "reason": {"type": "string"},
                },
                "required": ["row", "status", "reason"],
            },
        },
        "red_flags": {"type": "array", "items": {"type": "string"}},
        "overall_disposition": {
            "type": "string",
            "enum": ["refer_immediately", "treat_and_refer",
                     "treat_and_review", "routine", "undetermined"],
        },
        "actions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "unit_id": {"type": ["string", "null"]},
                    "timing": {"type": "string"},
                },
                "required": ["text", "unit_id", "timing"],
            },
        },
        "info_needed": {"type": "array", "items": {"type": "string"}},
        "conflicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "instructions": {"type": "array", "items": {"type": "string"}},
                    "unit_ids": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["topic", "instructions", "unit_ids"],
            },
        },
        "evidence": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["age", "weight", "classifications", "rejected_rows",
                 "red_flags", "overall_disposition", "actions",
                 "info_needed", "conflicts", "evidence"],
}


def build_prompt(vignette: str, context: str = "") -> str:
    prompt = f"""CLINICAL VIGNETTE:
{vignette.strip()}"""

    if context and context.strip():
        prompt += f"""

REFERENCE CONTEXT:
{context.strip()}"""

    return prompt