"""Evidence-block rendering and budget-aware context assembly.

Split out of experiment.py so it can be imported and tested without Ollama,
llama_index or pandas installed. Nothing here talks to a model; it decides
which passages the model is allowed to see and how much of the window they
cost, which is precisely the part the audited run got wrong.

Rendering note. Each decision row's text field already begins with its own
header -- "Chapter 2.3 FEVER (printed pages 53-56)", "Decision row I",
"Printed page: 53", "Severity as printed: ...". The outer block used to print
the page and the severity again on top of that, so every passage paid twice
for both. At four passages that was ~80 wasted tokens; at six it is worth
removing. The text itself is never altered, because the prompt requires the
model to copy actions exactly as printed.
"""

import config
from tokens import count_tokens, truncate_to_tokens

# The audited runs sized prompts with characters/3.5. count_tokens uses a real
# tokenizer where one is installed; the alias keeps old call sites working and
# the two names are intentionally the same function.
estimate_tokens = count_tokens


def _render_block(unit, passage_number):
    """One evidence block, header and provenance included."""
    if unit.is_conflict_expansion:
        header = "[CONFLICTING PASSAGE]"
    elif getattr(unit, "is_parent_context", False):
        header = "[PARENT SECTION - orientation only]"
    else:
        header = f"[Passage {passage_number}]"

    meta = unit.metadata

    # Page is deliberately absent: the row text prints "Printed page: N"
    # itself, a few lines below this header.
    location = " | ".join(
        part
        for part in (
            f"Chapter {meta.get('chapter_id')}" if meta.get("chapter_id") else None,
            f"row {meta.get('row_id')}" if meta.get("row_id") else None,
            meta.get("block_type"),
        )
        if part
    )

    lines = [header, f"Source: {location}"]

    if getattr(unit, "is_parent_context", False):
        attached = ", ".join(getattr(unit, "parent_of", None) or [])
        lines.append(
            "Note: this is the chapter overview, not this patient's findings. "
            "It is here so the rows above can be read against their section "
            "heading and classification. Do not copy anything from it into "
            "red_flags or condition."
        )
        if attached:
            lines.append(f"Parent of: {attached}")
        if getattr(unit, "parent_truncated", False):
            lines.append("Note: the section text is truncated for length.")

    # The unit id is what the model has to copy into "evidence". It was
    # previously only implied by the Source line, so every record invented its
    # own format; printing it verbatim makes the contract copyable.
    lines.append(f"Unit id: {unit.unit_id}")

    if meta.get("variant"):
        lines.append(f"Variant: {meta['variant']}")

    # Printed only for units whose text does not already carry the same line.
    severity = meta.get("severity_raw")
    if severity and "Severity as printed" not in (unit.text or ""):
        lines.append(f"Severity as printed: {severity}")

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
    if getattr(unit, "is_parent_context", False):
        return -1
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
        if unit.is_conflict_expansion or getattr(unit, "is_parent_context", False):
            # Both render under their own header, so the passage number is
            # unused -- but the key has to exist for render().
            numbers[unit.unit_id] = counter
        else:
            counter += 1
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

            # A parent section is orientation, so half of it is still worth
            # more than none: shrink it to the room left before considering
            # dropping it, and only drop it if even that does not help.
            if getattr(victim, "is_parent_context", False):
                others = [unit for unit in kept if unit is not victim]
                room = budget_tokens - estimate_tokens(render(others))
                # The block's own header, notes and "Parent of:" line cost
                # tokens too, so measure them rather than guessing an
                # allowance -- and add the line that trimming itself inserts.
                overhead = (
                    estimate_tokens(render([victim]))
                    - estimate_tokens(victim.text)
                )
                if not victim.parent_truncated:
                    overhead += 16
                # A few tokens of margin: the separator and the counter's own
                # rounding are not free, and landing exactly on the budget
                # puts the loop back here to drop what it just kept.
                target = room - overhead - 8
                if target > 56:
                    shorter, cut = truncate_to_tokens(victim.text, target)
                    if cut and estimate_tokens(shorter) < estimate_tokens(victim.text):
                        victim.text = shorter
                        victim.parent_truncated = True
                        continue

            kept.remove(victim)
            dropped.append(victim.unit_id)

    return render(kept), dropped


def build_reference_context(retrieved_units, budget_tokens=None):
    """Render retrieved units as labelled evidence blocks."""
    context, _dropped = assemble_context(
        retrieved_units, budget_tokens=budget_tokens
    )
    return context