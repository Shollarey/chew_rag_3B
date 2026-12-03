"""Shared parsing for the model's JSON replies.

Kept in one place because the experiment annotates each record at write
time and the exporter reads the records back; both must agree exactly on
what counts as a parsed response.
"""

import json
import re

decoder = json.JSONDecoder()


def looks_truncated(text):
    """True when the reply opens an object and never closes it."""
    if not text:
        return False
    cleaned = str(text).strip()
    return cleaned.count("{") > cleaned.count("}")


def parse_json_response(text):
    """Return the first complete JSON object in the reply, or None.

    Scans every "{" and tries a real decode from there. The previous version
    sliced first-"{"-to-last-"}" and called loads once, which failed whenever
    the reply held two objects or had been cut off mid-array -- and a cut-off
    reply is the common case when rejected_rows enumerates a whole chapter.
    """
    if not text:
        return None

    cleaned = str(text).strip()
    cleaned = re.sub(r"```(?:json)?", "", cleaned).strip()

    for match in re.finditer(r"\{", cleaned):
        try:
            data, _end = decoder.raw_decode(cleaned[match.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict):
            return data

    return None


# --------------------------------------------------
# EVIDENCE IDS
# --------------------------------------------------
# Unit ids are "chapter::variant::row::suffix", e.g. 2.3::base::row1::i.
# Across the audited run the model produced 2.3::rowII::I, 2.8::base::row1::I,
# 2.6::row I::I::Chapter 2.6 DIARRHOEA and 1.1::base::row1::I -- four different
# wrong formats and one id that does not exist. None of that is a retrieval
# failure, so scoring it as "the model cited nothing" understates the RAG arm.
# These helpers repair the citation on read and keep the original on the
# record, so the repair is auditable rather than hidden.

_FENCE_RE = re.compile(r"```(?:json)?")
_SEGMENT_SPLIT = re.compile(r"::")
_ALNUM = re.compile(r"[^a-z0-9]")


def _key(text):
    """Comparison key: case, spacing and punctuation are all noise here."""
    return _ALNUM.sub("", str(text).lower())


def _parse_id(raw):
    """Best-effort (chapter, row_token, suffix) from any of the seen formats."""
    parts = [part.strip() for part in _SEGMENT_SPLIT.split(str(raw).strip()) if part.strip()]
    if not parts:
        return None

    chapter = _key(parts[0])

    row_token = None
    suffix = None
    for part in parts[1:]:
        low = part.lower()
        if low.startswith("row"):
            remainder = part[3:].strip()
            if remainder:
                row_token = _key(remainder)
            continue
        if row_token is None and _key(part) in {"i", "ii", "iii", "iv", "v", "a", "b", "c"}:
            # A bare severity that arrived before any row token, e.g. the
            # chapter-only id "2.6::base::I" seen in the audit.
            continue
        if row_token is not None and suffix is None:
            suffix = _key(part.split()[0])

    if row_token is None:
        # "2.3::rowII::I" puts the row inside the segment the loop already
        # consumed, and "2.6::row I" leaves it in a segment with a space.
        for part in parts[1:]:
            token = _key(part)
            if token.startswith("row"):
                row_token = token[3:]
                break

    return chapter, row_token, suffix


def canonicalise_unit_id(raw, valid_ids):
    """Map one evidence id onto a real unit id.

    Returns (unit_id or None, method). method is one of "exact", "normalised",
    "row_match" or "unmatched", so a reviewer can see how much repair was done
    and a strict scoring pass can count only "exact" if it wants to.
    """
    if raw is None:
        return None, "unmatched"

    text = str(raw).strip().strip("\"'").strip()
    if not text:
        return None, "unmatched"

    valid = list(valid_ids)

    if text in valid:
        return text, "exact"

    by_key = {}
    for unit_id in valid:
        by_key.setdefault(_key(unit_id), unit_id)

    key = _key(text)
    if key in by_key:
        return by_key[key], "normalised"

    parsed = _parse_id(text)
    if not parsed:
        return None, "unmatched"

    chapter, row_token, suffix = parsed
    if not chapter or not row_token:
        return None, "unmatched"

    # The row can be named by its position ("row2") or by the label printed in
    # its own cell ("ii"), and the model used both. Matching on either is still
    # a match on chapter and row; matching on neither is not.
    def lexical():
        """Rows whose printed label matches the id's row token."""
        hits = []
        for unit_id in valid:
            unit_chapter, unit_row, unit_suffix = _parse_id(unit_id) or (None, None, None)
            if unit_chapter != chapter:
                continue
            names = {token for token in (unit_row, unit_suffix) if token}
            if row_token in names:
                hits.append(unit_id)
        return hits

    def positional():
        """Rows whose position matches the id's trailing label."""
        if not suffix:
            return []
        hits = []
        for unit_id in valid:
            unit_chapter, _unit_row, unit_suffix = _parse_id(unit_id) or (None, None, None)
            if unit_chapter != chapter:
                continue
            if unit_suffix == suffix:
                hits.append(unit_id)
        return hits

    # Order matters. "2.3::rowII::I" carries both a row label ("ii") and a
    # severity ("I"); treating them as interchangeable made every such id
    # ambiguous, because a row label can equal another row's severity. The row
    # label is the stronger signal, so it is tried first and on its own.
    candidates = lexical()
    if len(candidates) != 1:
        candidates = positional()

    if len(candidates) == 1:
        return candidates[0], "row_match"

    # Two rows in one chapter share a row token when the model dropped the
    # variant; picking one would be inventing a citation, so report the
    # ambiguity instead.
    return None, "ambiguous" if candidates else "unmatched"


def check_evidence(parsed, context_unit_ids=(), normalise=True, corpus_unit_ids=None):
    """Resolve the evidence list against the units actually in the prompt.

    Two different failures get counted separately: an id that cannot be
    resolved to any real unit (a formatting or hallucination problem) and an
    id that resolves but names a passage that was never retrieved (a
    provenance problem). They have different causes and different fixes.
    """
    in_context = [str(unit_id) for unit_id in context_unit_ids]
    # Resolution runs against the whole corpus when it is known, so that an id
    # that is real but was never retrieved is reported as a provenance problem
    # rather than being confused with an id that does not exist at all.
    valid = [str(unit_id) for unit_id in (corpus_unit_ids or in_context)]
    context_set = set(in_context)
    result = {
        "total": 0,
        "resolved": 0,
        "exact": 0,
        "not_in_context": [],
        "unmatched": [],
        "entries": [],
    }

    if not isinstance(parsed, dict):
        return result

    evidence = parsed.get("evidence")
    if isinstance(evidence, str):
        evidence = [part for part in re.split(r"[\n,;]+", evidence) if part.strip()]
    if not isinstance(evidence, (list, tuple)):
        return result

    for raw in evidence:
        given = str(raw).strip()
        if not given:
            continue

        result["total"] += 1
        resolved, method = canonicalise_unit_id(given, valid)
        if not normalise:
            method = "exact" if given in valid else "unmatched"
            resolved = given if given in valid else None

        entry = {"given": given, "resolved": resolved, "method": method}
        result["entries"].append(entry)

        if resolved is None:
            result["unmatched"].append(given)
            continue

        result["resolved"] += 1
        if method == "exact":
            result["exact"] += 1
        if resolved not in context_set:
            result["not_in_context"].append(given)

    return result
