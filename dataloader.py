"""Load and normalise retrieval units into one uniform record shape.

Downstream code (indexing, BM25, merging, evaluation) assumes every unit is a
dict with these canonical keys:

    unit_id          str        required, must be unique
    text             str        required, what the LLM reads
    embed_text       str        what gets embedded; defaults to text
    section_title    str|None
    breadcrumb       str|None
    parent_doc_id    str|None   groups units that came from one source block
    unit_index       int|None   1-based position within parent_doc_id
    block_type       str|None
    source_chunk_ids str|None   comma-separated provenance back to the raw file
    page_start       int|None
    page_end         int|None

Your new chunker's field names almost certainly differ, which is why the
mapping is concentrated in ALIASES and nowhere else. Edit ALIASES, run
`python dataloader.py`, and the rest of the pipeline follows.
"""

import json
from pathlib import Path

import config

# canonical name -> candidate names your chunker might have used, in priority
# order. The canonical name itself is always accepted automatically.
ALIASES = {
    "unit_id": ["unit_id", "chunk_id", "doc_id", "id"],
    "text": ["text", "content", "chunk_text", "body"],
    "embed_text": ["embed_text", "embedding_text", "embed_input"],
    "section_title": ["section_title", "section", "heading", "title"],
    "breadcrumb": ["breadcrumb", "path", "hierarchy"],
    "parent_doc_id": ["parent_doc_id", "parent_id", "source_doc_id", "node_id"],
    "unit_index": ["unit_index", "part", "index", "position", "chunk_index"],
    "block_type": ["block_type", "type", "kind"],
    "source_chunk_ids": ["source_chunk_ids", "source_ids", "chunk_ids"],
    "page_start": ["page_start", "page", "page_from"],
    "page_end": ["page_end", "page_to"],
}

CANONICAL_FIELDS = list(ALIASES)

# Fields that must be present and non-empty or the unit is unusable.
REQUIRED_FIELDS = ("unit_id", "text")

# Fields whose absence merely degrades quality. Reported as a warning so you
# can see what you will lose before you run a full experiment.
IMPORTANT_FIELDS = ("parent_doc_id", "unit_index", "section_title")


def _resolve(raw: dict, field: str):
    for candidate in ALIASES[field]:
        if candidate in raw and raw[candidate] is not None:
            return raw[candidate]
    return None


def _normalise(raw: dict) -> dict:
    # Start from the raw record, not from a whitelist of canonical fields.
    # The chunker emits provenance the pipeline genuinely needs downstream:
    # chapter_id drives chapter-level gold matching, conflict_group and
    # unresolved_register_item drive conflict expansion, and severity_raw /
    # referral_modality / dose_unresolved appear in the reference context.
    # A whitelist silently drops all of it, and the loss shows up much later
    # as an empty CSV column rather than as an error here.
    unit = dict(raw)
    unit.update({field: _resolve(raw, field) for field in CANONICAL_FIELDS})

    # Guard before stringifying: str(None) is "None", which is truthy and
    # would sail through the required-field check below as a real unit_id.
    if unit["unit_id"] is None:
        unit["unit_id"] = ""
    else:
        # Spreadsheet IDs arrive as floats, e.g. 2.0 -> "2".
        unit["unit_id"] = str(unit["unit_id"]).strip()

    if unit["text"] is None:
        unit["text"] = ""
    else:
        unit["text"] = str(unit["text"]).strip()

    # Fall back to the visible text when the chunker has no separate
    # embedding field. This is the common case and is correct.
    if unit["embed_text"] is None or not str(unit["embed_text"]).strip():
        unit["embed_text"] = unit["text"]
    else:
        unit["embed_text"] = str(unit["embed_text"]).strip()

    if unit["unit_index"] is not None:
        try:
            unit["unit_index"] = int(unit["unit_index"])
        except (TypeError, ValueError):
            unit["unit_index"] = None

    if isinstance(unit["source_chunk_ids"], (list, tuple)):
        unit["source_chunk_ids"] = ", ".join(str(v) for v in unit["source_chunk_ids"])

    # Keep every metadata value scalar and JSON-safe. Anything that is not a
    # string already (and is not a number or bool we want to keep typed) gets
    # stringified, so chapter_id "2.1" never arrives as 2.1 and joins break.
    for field, value in list(unit.items()):
        if value is None or isinstance(value, str):
            continue
        if isinstance(value, (int, float, bool)):
            continue
        unit[field] = str(value)

    return unit


def load_units(path: Path = None, verbose: bool = True) -> list:
    path = Path(path or config.UNITS_FILE)

    if not path.exists():
        raise FileNotFoundError(
            f"Retrieval unit file not found: {path}\n"
            "Run build_retrieval_units.py first."
        )

    units = []
    skipped = 0
    missing = {field: 0 for field in IMPORTANT_FIELDS}

    with open(path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                raw = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"{path}:{line_number} is not valid JSON: {error}"
                ) from error

            unit = _normalise(raw)

            if any(not unit[field] for field in REQUIRED_FIELDS):
                skipped += 1
                continue

            for field in IMPORTANT_FIELDS:
                if unit[field] is None:
                    missing[field] += 1

            units.append(unit)

    if not units:
        raise ValueError(f"No usable units were loaded from {path}.")

    seen = set()
    duplicates = set()
    for unit in units:
        if unit["unit_id"] in seen:
            duplicates.add(unit["unit_id"])
        seen.add(unit["unit_id"])

    if duplicates:
        sample = ", ".join(sorted(duplicates)[:5])
        raise ValueError(
            f"{len(duplicates)} duplicate unit_id values, e.g. {sample}. "
            "Unit IDs must be unique because they are the chroma primary key."
        )

    if verbose:
        _report(units, skipped, missing)

    return units


def _report(units, skipped, missing):
    print(f"Loaded {len(units)} retrieval units.")

    if skipped:
        print(f"  skipped {skipped} rows with no id or no text")

    for field, count in missing.items():
        if count:
            print(
                f"  warning: {count} units have no '{field}'."
            )

    lengths = sorted(len(unit["text"]) for unit in units)
    if lengths:
        median = lengths[len(lengths) // 2]
        print(
            f"  text length: median {median} chars, "
            f"max {lengths[-1]}, min {lengths[0]}"
        )

    # bge-small truncates its input at 512 tokens. A unit far past that is
    # silently losing its tail at embedding time.
    very_long = [unit for unit in units if len(unit["embed_text"]) > 2000]
    if very_long:
        print(
            f"  warning: {len(very_long)} units exceed ~2000 chars and will be "
            "truncated by the embedder. Consider splitting them."
        )


if __name__ == "__main__":
    load_units()
