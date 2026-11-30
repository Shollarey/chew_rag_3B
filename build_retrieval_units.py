"""Build retrieval units from the Section Two knowledge-base JSON.

Replaces build_retrieval_document.py + build_retrieval_unit.py. Those two
scripts made sense for the old flat chunk dumps, but the new JSON is a typed
graph that publishes its own retrieval guidance:

    "chunking": "Chunk per decision row. Each row is self-contained:
                 findings, judgement, actions, page. Do not chunk across
                 rows or chapters."

So this script does not split text at all. It assembles one unit per decision
row, plus one context unit per chapter. Re-splitting a decision row with
SentenceSplitter -- which is what the old pipeline did at 450 tokens -- cuts
the findings away from the actions they route to, and the row stops being
interpretable.

Two unit types are produced:

    row              one per decision row. The primary retrieval target.
                     Self-contained: chapter title, findings, logic,
                     judgement, every action, page.

    chapter_context  one per chapter. The overview plus the printed HISTORY
                     and EXAMINATION boxes. Rows reference these boxes rather
                     than restating them ("No abnormality found on checking
                     child health card"), so a row retrieved alone can be
                     uninterpretable without its chapter's checklists.

Exclusions applied here, and recorded in every unit's metadata so the choice
is auditable:

    * Chapters with variant 'draft' or 'draft_continued' are dropped.
      Regulator ruling R-1 is SETTLED: "The numbered_revision chapter object
      is authoritative for retrieval; the draft and draft_continued objects
      are retained but marked superseded and must not be used for clinical
      routing." Set EXCLUDE_SUPERSEDED = False to keep them for an ablation.

    * Chapter 'defects' blocks are never embedded. retrieval_guidance says a
      downstream system must be able to suppress them: they are editorial
      annotations about the transcription, not source content.

    * regulator_register entries are not embedded as answerable content, but
      an open register item that blocks a conflict group is attached to that
      group's rows as metadata, so the generator can say "the source does not
      resolve this" instead of inventing an answer.
"""

import json
import re

import config

# R-1 is SETTLED: the numbered revision governs, drafts are superseded.
EXCLUDE_SUPERSEDED = True
SUPERSEDED_VARIANTS = {"draft", "draft_continued"}

# Referral urgency ordering, used to collapse a row's actions down to the one
# referral modality the row should be filtered on. retrieval_guidance says
# routing decisions must read referral_modality, not the severity word,
# because severity is not monotonic in this manual.
REFERRAL_PRECEDENCE = ["immediate", "if_not_removable", "conditional"]


# --------------------------------------------------
# SMALL FORMATTING HELPERS
# --------------------------------------------------

def _clean(value):
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def _bullet_list(items):
    lines = []
    for index, item in enumerate(items, start=1):
        text = _clean(item)
        if text:
            lines.append(f"{index}. {text}")
    return "\n".join(lines)


def _format_dose_rule(rule):
    dose = _clean(rule.get("dose")) or "(no quantity printed)"

    low = rule.get("age_min_months")
    high = rule.get("age_max_months")
    weight_low = rule.get("weight_min_kg")
    weight_high = rule.get("weight_max_kg")

    if low is not None or high is not None:
        band = f"{low if low is not None else '?'}-{high if high is not None else '?'} months"
    elif weight_low is not None or weight_high is not None:
        band = f"{weight_low if weight_low is not None else '?'}-{weight_high if weight_high is not None else '?'} kg"
    else:
        band = "all ages"

    parts = [f"{band}: {dose}"]

    if rule.get("duration_days"):
        parts.append(f"for {rule['duration_days']} days")
    if rule.get("interval_hours"):
        parts.append(f"every {rule['interval_hours']} hours")

    return " ".join(parts)


def _action_has_quantity(action):
    """Does this action state a quantity anywhere the CHEW could read it?

    dose_unresolved in the source means "no structured dose_rules", not "no
    number printed". Chapter 2.5 row V prints "Give first dose of oral
    Amoxicillin 250mg" in the action text with an empty dose_rules list, so
    trusting the flag alone would tell the model the source gives no dose
    when it plainly does. Look in the structured fields and the prose.
    """
    if action.get("dose_rules"):
        return True
    if _clean(action.get("strength")):
        return True
    return bool(re.search(r"\d", _clean(action.get("text")) or ""))


def _format_action(action):
    step = action.get("step")
    kind = _clean(action.get("kind")) or "action"
    text = _clean(action.get("text")) or ""

    header = f"  {step}. [{kind}]" if step is not None else f"  [{kind}]"

    details = []
    drug = _clean(action.get("drug"))
    if drug:
        details.append(drug)

    strength = _clean(action.get("strength"))
    form = _clean(action.get("form"))
    route = _clean(action.get("route"))
    if strength or form:
        details.append(" ".join(p for p in (strength, form) if p))
    if route:
        details.append(route)

    line = header
    if details:
        line += " " + ", ".join(details)
    line += f": {text}"

    if action.get("dose_unresolved") and not _action_has_quantity(action):
        line += "  [DOSE NOT STATED IN SOURCE]"

    modality = _clean(action.get("referral_modality"))
    target = _clean(action.get("referral_target"))
    if modality:
        line += f"  [referral: {modality}" + (f" -> {target}]" if target else "]")

    for rule in action.get("dose_rules") or []:
        line += f"\n      dose: {_format_dose_rule(rule)}"

    return line


def _row_referral_modality(row):
    found = {
        _clean(action.get("referral_modality")).lower()
        for action in row.get("actions") or []
        if _clean(action.get("referral_modality"))
    }
    for modality in REFERRAL_PRECEDENCE:
        if modality in found:
            return modality
    return sorted(found)[0] if found else None


# --------------------------------------------------
# UNIT CONSTRUCTION
# --------------------------------------------------

def _chapter_label(chapter):
    chapter_id = chapter.get("chapter_id")
    title = _clean(chapter.get("title")) or ""
    label = f"Chapter {chapter_id} {title}".strip()
    pages = _clean(chapter.get("source_pages"))
    if pages:
        label += f" (printed pages {pages})"
    return label


def _build_row_unit(chapter, row, position):
    """One self-contained decision row.

    position is the row's 1-based place within its chapter, and it is part of
    the unit_id because the printed labels are not unique. Register item R-5
    records non-contiguous labels in 2.12, 2.13, 2.16.3, 2.20 revision, 2.21
    and 2.23, and chapter 2.16 genuinely prints two rows labelled II. A key
    built from the printed label alone collides, so position disambiguates
    while the label stays visible in the text and in row_id metadata.
    """

    chapter_id = chapter.get("chapter_id")
    variant = chapter.get("variant")
    row_id = row.get("row_id")

    unit_id = f"{chapter_id}::{variant or 'base'}::row{position}::{row_id}"

    lines = [_chapter_label(chapter)]
    lines.append(
        f"Decision row {row_id}"
        + (f" ({_clean(row.get('row_id_note'))})" if _clean(row.get("row_id_note")) else "")
    )

    page = row.get("page")
    if page is not None:
        lines.append(f"Printed page: {page}")

    severity_raw = _clean(row.get("severity_raw"))
    severity = _clean(row.get("severity"))
    if severity_raw or severity:
        lines.append(f"Severity as printed: {severity_raw or severity}")

    conditions = [c for c in (_clean(x) for x in row.get("conditions") or []) if c]
    if conditions:
        lines.append("Clinical judgement: " + "; ".join(conditions))

    history = [h for h in (_clean(x) for x in row.get("history_findings") or []) if h]
    if history:
        lines.append("Findings on history:")
        lines.append(_bullet_list(history))

    exam = [e for e in (_clean(x) for x in row.get("exam_findings") or []) if e]
    if exam:
        lines.append("Findings on examination:")
        lines.append(_bullet_list(exam))

    logic = row.get("logic") or {}
    mode = _clean(logic.get("mode"))
    if mode and mode.upper() != "ALL":
        detail = f"Finding logic: {mode}"
        if logic.get("min_count"):
            detail += f" (at least {logic['min_count']})"
        if _clean(logic.get("note")):
            detail += f" - {_clean(logic['note'])}"
        lines.append(detail)

    actions = row.get("actions") or []
    if actions:
        lines.append("Actions:")
        lines.extend(_format_action(action) for action in actions)
    elif row.get("action_blank_in_source"):
        lines.append("Actions: none printed in the source (action cell is blank).")

    modality = _row_referral_modality(row)
    if modality:
        lines.append(f"Referral modality: {modality}")

    # Row-level flag drives the "no dose is printed for this row" note in the
    # reference context, so it must mean what it says: at least one drug
    # action lacks a quantity, and that quantity really is absent.
    unresolved = any(
        a.get("dose_unresolved") and not _action_has_quantity(a)
        for a in actions
    )

    return {
        "unit_id": unit_id,
        "text": "\n".join(lines),
        "embed_text": _embed_text_for_row(chapter, row),
        "block_type": "row",
        "chapter_id": chapter_id,
        "variant": variant,
        "row_id": row_id,
        "page_start": page,
        "page_end": page,
        "section_title": _clean(chapter.get("title")),
        "breadcrumb": f"Chapter {chapter_id}" + (f" ({variant})" if variant else ""),
        "parent_doc_id": unit_id,
        "unit_index": position,
        "source_chunk_ids": unit_id,
        "referral_modality": modality,
        "severity_raw": severity_raw or severity,
        "dose_unresolved": bool(unresolved),
        "action_blank_in_source": bool(row.get("action_blank_in_source")),
    }


def _embed_text_for_row(chapter, row):
    """Compact text for embedding only.

    The full unit text is what the LLM reads. Embedding it whole is wasteful
    because action steps carry a lot of boilerplate ("Record findings and
    management in child's home-based record"). bge-small truncates at 512
    tokens anyway, so lead with the terms a clinician's question would share:
    chapter title, the conditions, then the findings.
    """
    parts = [
        _clean(chapter.get("title")) or "",
        f"Chapter {chapter.get('chapter_id')}",
    ]

    conditions = [c for c in (_clean(x) for x in row.get("conditions") or []) if c]
    if conditions:
        parts.append("; ".join(conditions))

    history = [h for h in (_clean(x) for x in row.get("history_findings") or []) if h]
    exam = [e for e in (_clean(x) for x in row.get("exam_findings") or []) if e]

    if history:
        parts.append("History: " + "; ".join(history))
    if exam:
        parts.append("Examination: " + "; ".join(exam))

    severity = _clean(row.get("severity_raw")) or _clean(row.get("severity"))
    if severity:
        parts.append(f"Severity: {severity}")

    drugs = [
        _clean(action.get("drug"))
        for action in row.get("actions") or []
        if _clean(action.get("drug"))
    ]
    if drugs:
        parts.append("Actions: " + "; ".join(dict.fromkeys(drugs)))

    return " | ".join(part for part in parts if part)


def _build_chapter_context_unit(chapter):
    """Overview + the printed HISTORY and EXAMINATION boxes for one chapter."""

    chapter_id = chapter.get("chapter_id")
    variant = chapter.get("variant")
    unit_id = f"{chapter_id}::{variant or 'base'}::context"

    lines = [_chapter_label(chapter)]

    overview = _clean(chapter.get("overview"))
    if overview:
        lines.append("Overview:")
        lines.append(overview)

    history = [
        _clean(item.get("text"))
        for item in chapter.get("history_questions") or []
        if _clean(item.get("text"))
    ]
    if history:
        lines.append("HISTORY questions the CHEW should ask:")
        lines.append(_bullet_list(history))

    exam = [
        _clean(item.get("text"))
        for item in chapter.get("examination_items") or []
        if _clean(item.get("text"))
    ]
    if exam:
        lines.append("EXAMINATION items the CHEW should check:")
        lines.append(_bullet_list(exam))

    education = chapter.get("health_education")
    if isinstance(education, str) and _clean(education):
        lines.append("Health education:")
        lines.append(_clean(education))
    elif isinstance(education, list) and education:
        lines.append("Health education:")
        lines.append(_bullet_list(education))

    cross_refs = [
        _clean(ref.get("text") if isinstance(ref, dict) else ref)
        for ref in chapter.get("cross_references") or []
    ]
    cross_refs = [ref for ref in cross_refs if ref]
    if cross_refs:
        lines.append("Cross-references:")
        lines.append(_bullet_list(cross_refs))

    if len(lines) <= 1:
        return None

    pages = _clean(chapter.get("source_pages"))

    return {
        "unit_id": unit_id,
        "text": "\n".join(lines),
        "embed_text": " | ".join(
            part
            for part in (
                _clean(chapter.get("title")),
                f"Chapter {chapter_id}",
                _clean(chapter.get("overview")),
            )
            if part
        ),
        "block_type": "chapter_context",
        "chapter_id": chapter_id,
        "variant": variant,
        "row_id": None,
        "page_start": pages,
        "page_end": pages,
        "section_title": _clean(chapter.get("title")),
        "breadcrumb": f"Chapter {chapter_id}" + (f" ({variant})" if variant else ""),
        "parent_doc_id": unit_id,
        "unit_index": 1,
        "source_chunk_ids": unit_id,
    }


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def _load_json(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Knowledge base not found: {path}\n"
            "Set config.KNOWLEDGE_BASE_FILE to your Section Two JSON."
        )

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def _conflict_group_index(knowledge):
    """Map (chapter_id, variant, row_id) -> conflict group id."""
    index = {}
    for group in knowledge.get("conflict_groups") or []:
        group_id = group.get("id")
        for member in group.get("members") or []:
            key = (
                member.get("chapter_id"),
                member.get("variant"),
                member.get("row_id"),
            )
            index[key] = group_id
    return index


def _open_register_items(knowledge):
    """Regulator items still marked open."""
    return [
        item
        for item in knowledge.get("regulator_register") or []
        if str(item.get("status", "")).lower() == "open"
    ]


def build_units(knowledge):
    units = []
    conflicts = _conflict_group_index(knowledge)
    open_items = _open_register_items(knowledge)

    open_by_group = {}
    for item in open_items:
        for group_id in item.get("blocks") or []:
            open_by_group[group_id] = item.get("id")

    superseded_skipped = 0

    for chapter in knowledge.get("chapters") or []:
        variant = chapter.get("variant")

        if EXCLUDE_SUPERSEDED and variant in SUPERSEDED_VARIANTS:
            superseded_skipped += 1
            continue

        context_unit = _build_chapter_context_unit(chapter)
        if context_unit:
            units.append(context_unit)

        seen_labels = set()

        for position, row in enumerate(chapter.get("decision_rows") or [], start=1):
            unit = _build_row_unit(chapter, row, position)

            label = row.get("row_id")
            if label in seen_labels:
                unit["duplicate_row_label"] = True
            seen_labels.add(label)

            key = (chapter.get("chapter_id"), variant, row.get("row_id"))
            group_id = conflicts.get(key)
            if group_id:
                unit["conflict_group"] = group_id
                if group_id in open_by_group:
                    unit["unresolved_register_item"] = open_by_group[group_id]

            units.append(unit)

    return units, superseded_skipped


def main():
    knowledge = _load_json(config.KNOWLEDGE_BASE_FILE)
    units, superseded_skipped = build_units(knowledge)

    seen = set()
    for unit in units:
        if unit["unit_id"] in seen:
            raise ValueError(f"Duplicate unit_id: {unit['unit_id']}")
        seen.add(unit["unit_id"])

    empty = [unit["unit_id"] for unit in units if not unit["text"].strip()]
    if empty:
        raise ValueError(f"{len(empty)} units have empty text, e.g. {empty[:3]}")

    config.UNITS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(config.UNITS_FILE, "w", encoding="utf-8") as file:
        for unit in units:
            file.write(json.dumps(unit, ensure_ascii=False) + "\n")

    rows = [u for u in units if u["block_type"] == "row"]
    contexts = [u for u in units if u["block_type"] == "chapter_context"]
    unresolved = [u for u in rows if u.get("dose_unresolved")]
    blank = [u for u in rows if u.get("action_blank_in_source")]
    in_conflict = [u for u in rows if u.get("conflict_group")]
    open_register = [u for u in rows if u.get("unresolved_register_item")]
    duplicated = [u for u in rows if u.get("duplicate_row_label")]

    print("=" * 62)
    print("RETRIEVAL UNIT BUILD COMPLETE")
    print("=" * 62)

    print(f"Chapters in source:      {len(knowledge.get('chapters') or [])}")
    if superseded_skipped:
        print(f"Superseded chapters:     {superseded_skipped} (excluded, R-1 settled)")

    print(f"\nRow units:               {len(rows)}")
    print(f"Chapter context units:   {len(contexts)}")
    print(f"Total units:             {len(units)}")

    print(f"\nRows with no dose printed:   {len(unresolved)}")
    print(f"Rows with blank action cell: {len(blank)}")
    print(f"Rows in a conflict group:    {len(in_conflict)}")
    print(f"Rows blocked by open register item: {len(open_register)}")
    print(f"Rows whose printed label repeats in its chapter: {len(duplicated)}")

    lengths = sorted(len(u["text"]) for u in units)
    print(
        f"\nUnit length: median {lengths[len(lengths)//2]} chars, "
        f"max {lengths[-1]}, min {lengths[0]}"
    )

    print(f"\nOutput: {config.UNITS_FILE}")


if __name__ == "__main__":
    main()
