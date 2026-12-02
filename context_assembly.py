"""Evidence-block rendering and budget-aware context assembly.

Split out of experiment.py so it can be imported and tested without Ollama,
llama_index or pandas installed. Nothing here talks to a model; it decides
which passages the model is allowed to see and how much of the window they
cost, which is precisely the part the audited run got wrong.
"""

import config

CHARS_PER_TOKEN = 3.5


def estimate_tokens(text):
    return int(len(text) / CHARS_PER_TOKEN) + 1


def _render_block(unit, passage_number):
    """One evidence block, header and provenance included."""
    if unit.is_conflict_expansion:
        header = "[CONFLICTING PASSAGE]"
    else:
        header = f"[Passage {passage_number}]"

    meta = unit.metadata

    location = " | ".join(
        part
        for part in (
            f"Chapter {meta.get('chapter_id')}" if meta.get("chapter_id") else None,
            f"row {meta.get('row_id')}" if meta.get("row_id") else None,
            f"printed page {meta.get('page_start')}" if meta.get("page_start") else None,
            meta.get("block_type"),
        )
        if part
    )

    lines = [header, f"Source: {location}"]
    # The unit id is what the model has to copy into "evidence". It was
    # previously only implied by the Source line, so every record invented its
    # own format; printing it verbatim makes the contract copyable.
    lines.append(f"Unit id: {unit.unit_id}")

    if meta.get("variant"):
        lines.append(f"Variant: {meta['variant']}")

    if meta.get("severity_raw"):
        lines.append(f"Severity as printed: {meta['severity_raw']}")

    if meta.get("referral_modality"):
        lines.append(f"Referral modality: {meta['referral_modality']}")

    if meta.get("dose_unresolved"):
        lines.append(
            "Note: the source prints no dose quantity for this row."
        )

    if meta.get("conflict_group"):
        register = meta.get("unresolved_register_item")
        label = "The transcription flags this row as disputed"
        if register:
            label += f" (regulator register {register}, unresolved)"
        lines.append(f"Note: {label}.")

    lines.append("Content:")
    lines.append(unit.text)

    return "\n".join(lines)


def _keep_priority(unit):
    """How much this unit is worth keeping when the window is short.

    A chapter overview answers no clinical question on its own, a conflict
    sibling exists to show a disagreement, and a decision row is the thing
    being asked for -- so that is the order in which they are sacrificed.
    """
    if unit.block_type == "chapter_context":
        return 0
    if unit.is_conflict_expansion:
        return 1
    return 2


def assemble_context(retrieved_units, budget_tokens=None):
    """Render evidence blocks, dropping the weakest until they fit.

    Returning (context, dropped_unit_ids). With budget_tokens=None nothing is
    dropped, which is the behaviour the audited run had -- and is why three
    vignettes were assembled past the window and silently truncated by Ollama.
    """
    units = list(retrieved_units)
    numbers = {}
    counter = 0
    for unit in units:
        if not unit.is_conflict_expansion:
            counter += 1
            numbers[unit.unit_id] = counter
        else:
            # Conflict siblings are rendered under their own header, so the
            # number is unused -- but the key has to exist for render().
            numbers[unit.unit_id] = counter

    def render(chosen):
        blocks = [
            _render_block(unit, numbers[unit.unit_id])
            for unit in chosen
        ]
        return "\n\n".join(blocks)

    kept = list(units)
    dropped = []

    if budget_tokens is not None:
        while len(kept) > 1:
            context = render(kept)
            if estimate_tokens(context) <= budget_tokens:
                break
            # Weakest first: lowest keep priority, and within a priority the
            # last one in the list, since selection order is relevance order.
            victim = sorted(
                kept,
                key=lambda unit: (_keep_priority(unit), -kept.index(unit)),
            )[0]
            kept.remove(victim)
            dropped.append(victim.unit_id)

    return render(kept), dropped


def build_reference_context(retrieved_units, budget_tokens=None):
    """Render retrieved units as labelled evidence blocks."""
    context, _dropped = assemble_context(
        retrieved_units, budget_tokens=budget_tokens
    )
    return context


