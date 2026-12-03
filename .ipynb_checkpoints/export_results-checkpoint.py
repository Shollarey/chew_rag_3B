"""Export the experiment JSONL log to a simple Excel workbook.

Usage:
    python export_results.py

Writes an .xlsx next to the results file, with two sheets:
    Results   one row per vignette: the question, then the baseline
              answer and the RAG answer side by side
    Summary   run ids, counts, settings actually used

Keeps only the most recent *successful* record for each
(vignette_id, arm) pair, so re-runs and failed attempts in the
log do not produce duplicate or empty rows.

Reads the flat contract in prompts.RESPONSE_SCHEMA: condition, severity,
red_flags, disposition, eligibility, actions, evidence. A record whose
eligibility is null is the no-reference-context arm answering on its own, and
is labelled that way. classifications[] is still read as a fallback so records
written under the older nested schema remain exportable.
"""

import json
from datetime import datetime

import config

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from responses import check_evidence, looks_truncated, parse_json_response


OUT_PATH = config.RESULT_FILE.with_suffix(".xlsx")
BASELINE_FILL = PatternFill("solid", fgColor="4472C4")
RAG_FILL = PatternFill("solid", fgColor="548235")
SHARED_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Arial", size=10)
BOLD_FONT = Font(name="Arial", size=10, bold=True)
WRAP = Alignment(vertical="top", wrap_text=True)
TOP = Alignment(vertical="top", wrap_text=False)
CENTRE = Alignment(vertical="top", horizontal="center", wrap_text=True)


# ----------------------------------------------------------------------
# PARSING
# ----------------------------------------------------------------------

def field(data, key, default=""):
    if not data:
        return default
    value = data.get(key)
    if value is None:
        return default
    if isinstance(value, (list, tuple)):
        lines = []
        for i, item in enumerate(value, 1):
            if isinstance(item, dict):
                text = item.get("text") or item.get("condition") or \
                    json.dumps(item, ensure_ascii=False)
                unit = item.get("unit_id")
                lines.append(f"{i}. {text}" + (f"  [{unit}]" if unit else ""))
            else:
                lines.append(f"{i}. {item}")
        return "\n".join(lines)
    return str(value).strip()


def answer_cells(record, failure):
    """The seven answer columns for one arm."""
    if record is None:
        return [f"[FAILED] {failure or 'no record'}", "", "", "", "", "", "No"]

    raw = (record.get("response") or "").strip()
    if not raw:
        return ["[empty response]", "", "", "", "", "", "No"]

    data = parse_json_response(raw)
    if data is None:
        why = "truncated" if looks_truncated(raw) else "unparsed"
        return [f"[{why}] {raw[:300]}", "", "", "", raw, "", "No"]

    # Flat contract first. classifications[] is only a fallback for records
    # written before the prompt was flattened.
    legacy = [r for r in (data.get("classifications") or [])
              if isinstance(r, dict)]

    def joined(key):
        values = [str(r.get(key)).strip() for r in legacy if r.get(key)]
        return "; ".join(values)

    condition = data.get("condition") or joined("condition")
    severity = data.get("severity") or joined("severity")
    disposition = (data.get("disposition")
                   or data.get("overall_disposition")
                   or joined("disposition"))

    return [
        condition,
        severity,
        disposition,
        field(data, "red_flags").replace("\n", ", "),
        field(data, "actions"),
        field(data, "evidence").replace("\n", ", "),
        "Yes",
    ]


# ----------------------------------------------------------------------
# AUDIT COLUMNS
# ----------------------------------------------------------------------

def evidence_summary(record):
    """How many citations resolved, and against what.

    Records written before the check existed are scored here on the fly, so
    an earlier run can be re-exported without regenerating anything.
    """
    if not record:
        return ""

    parsed = parse_json_response(record.get("response"))
    if not isinstance(parsed, dict):
        return "unparsed"

    check = record.get("evidence_check")
    if not check:
        units = [
            passage.get("unit_id", "")
            for passage in record.get("retrieved_passages") or []
        ]
        try:
            check = check_evidence(parsed, units)
        except Exception as error:
            return f"check failed: {error}"

    total = (check or {}).get("total", 0)
    if not total:
        return "no citations"

    resolved = check.get("resolved", 0)
    label = f"{resolved}/{total} resolved"
    if check.get("exact"):
        label += f" ({check['exact']} exact)"
    if check.get("unmatched"):
        label += " | invented: " + ", ".join(str(u) for u in check["unmatched"][:3])
    return label


def eligibility_summary(record):
    """What the model did with the applied row's admission criteria.

    An empty criteria_unmet list is the pass condition. A populated one means
    the model applied a row whose preconditions it had itself recorded as not
    met, which is the SRC3/SRC25/SRC30 failure in one cell. A null eligibility
    is the no-context arm, which has no row to cite by design.
    """
    if not record:
        return ""

    parsed = parse_json_response(record.get("response"))
    if not isinstance(parsed, dict):
        return ""

    gate = parsed.get("eligibility")

    if isinstance(gate, dict):
        unmet = gate.get("criteria_unmet") or []
        if isinstance(unmet, str):
            unmet = [unmet]
        row = str(gate.get("row", "")).strip()
        if unmet:
            return f"row {row}: NOT MET - " + "; ".join(str(i) for i in unmet[:3])
        met = gate.get("criteria_met") or []
        if isinstance(met, str):
            met = [met]
        return f"row {row}: all criteria met ({len(met)})"

    if "eligibility" in parsed and gate is None:
        return "none (no reference context)"

    # Older nested schema: infer from the per-row criteria the model recorded.
    rows = [r for r in (parsed.get("classifications") or []) if isinstance(r, dict)]
    if not rows:
        return "no row applied"

    parts = []
    for row in rows:
        name = str(row.get("row") or "").strip()
        if not name:
            parts.append("own judgement (no row)")
            continue

        unknown = row.get("unknown") or []
        absent = row.get("absent") or []
        met = row.get("met") or []
        if isinstance(unknown, str):
            unknown = [unknown]
        if isinstance(absent, str):
            absent = [absent]
        if isinstance(met, str):
            met = [met]

        if unknown:
            parts.append(f"{name}: {len(unknown)} unverified")
        elif absent:
            parts.append(f"{name}: {len(absent)} denied")
        else:
            parts.append(f"{name}: all met ({len(met)})")

    return "; ".join(parts[:3])


# ----------------------------------------------------------------------
# LOAD
# ----------------------------------------------------------------------

def load_records():
    """Most recent successful record per (vignette_id, arm)."""
    if not config.RESULT_FILE.exists():
        raise SystemExit(
            f"No results file at {config.RESULT_FILE}. Run experiment.py first."
        )

    best, failures, run_ids, questions = {}, {}, [], {}

    with open(config.RESULT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            run_id = record.get("run_id")
            if run_id and run_id not in run_ids:
                run_ids.append(run_id)

            vignette_id = str(record.get("vignette_id"))
            if record.get("vignette"):
                questions[vignette_id] = record["vignette"]

            key = (vignette_id, record.get("arm"))

            # success alone is not enough: older records were written with
            # success true and json_valid false, and exporting those puts an
            # unparsed reply in the sheet as if it were an answer.
            usable = (
                record.get("success") is True
                and record.get("json_valid") is True
            )

            if usable:
                best[key] = record
                failures.pop(key, None)
            elif key not in best:
                failures[key] = record.get("error") or "generation failed"

    return best, failures, run_ids, questions


def ordered_vignette_ids(best, failures):
    ids = []
    for vignette_id, _ in list(best) + list(failures):
        if vignette_id not in ids:
            ids.append(vignette_id)
    return ids


# ----------------------------------------------------------------------
# SHEETS
# ----------------------------------------------------------------------

COLUMNS = [
    # (header, width, alignment)
    ("Vignette", 10, CENTRE),
    ("Question (vignette)", 58, WRAP),
    ("Condition", 24, WRAP),
    ("Severity", 9, CENTRE),
    ("Disposition", 15, WRAP),
    ("Red flags", 24, WRAP),
    ("Actions", 46, WRAP),
    ("Evidence cited", 22, WRAP),
    ("JSON", 8, CENTRE),
    ("Condition", 24, WRAP),
    ("Severity", 9, CENTRE),
    ("Disposition", 15, WRAP),
    ("Red flags", 24, WRAP),
    ("Actions", 46, WRAP),
    ("Evidence cited", 22, WRAP),
    ("JSON", 8, CENTRE),
    ("Units retrieved (RAG)", 36, WRAP),
    ("B secs", 8, CENTRE),
    ("R secs", 8, CENTRE),
    ("RAG evidence check", 22, WRAP),
    ("RAG eligibility gate", 30, WRAP),
]


def build_results_sheet(sheet, best, failures, questions, vignette_ids):
    last_column = get_column_letter(len(COLUMNS))

    # Row 1: group bands
    groups = [
        (1, 2, "VIGNETTE", SHARED_FILL),
        (3, 9, "BASELINE  (no reference context)", BASELINE_FILL),
        (10, 16, "RAG  (retrieved reference context)", RAG_FILL),
        (17, len(COLUMNS), "RETRIEVAL / TIMING", SHARED_FILL),
    ]
    for first, last, label, fill in groups:
        start = get_column_letter(first)
        end = get_column_letter(last)
        sheet.merge_cells(f"{start}1:{end}1")
        cell = sheet[f"{start}1"]
        cell.value = label
        cell.fill = fill
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Row 2: column headers
    for column, (header, width, _) in enumerate(COLUMNS, start=1):
        cell = sheet.cell(row=2, column=column, value=header)
        cell.fill = SHARED_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )
        sheet.column_dimensions[get_column_letter(column)].width = width

    sheet.row_dimensions[1].height = 20
    sheet.row_dimensions[2].height = 30
    sheet.freeze_panes = "C3"

    row = 3
    for vignette_id in vignette_ids:
        baseline = best.get((vignette_id, "baseline"))
        rag = best.get((vignette_id, "rag"))

        values = [vignette_id, questions.get(vignette_id, "")]
        values += answer_cells(baseline, failures.get((vignette_id, "baseline")))
        values += answer_cells(rag, failures.get((vignette_id, "rag")))

        units = [
            passage.get("unit_id", "")
            for passage in (rag or {}).get("retrieved_passages") or []
        ]
        values.append(", ".join(units))

        for record in (baseline, rag):
            seconds = (record or {}).get("execution_time_seconds")
            values.append(
                round(seconds, 1) if isinstance(seconds, (int, float)) else ""
            )

        values.append(evidence_summary(rag))
        values.append(eligibility_summary(rag))

        for column, value in enumerate(values, start=1):
            cell = sheet.cell(row=row, column=column, value=value)
            cell.font = BODY_FONT
            cell.alignment = COLUMNS[column - 1][2]

        sheet.cell(row=row, column=1).font = BOLD_FONT
        row += 1

    sheet.auto_filter.ref = f"A2:{last_column}{row - 1}"


def build_summary_sheet(sheet, best, failures, run_ids):
    sheet.column_dimensions["A"].width = 34
    sheet.column_dimensions["B"].width = 60

    rows = [("Generated", datetime.now().strftime("%Y-%m-%d %H:%M"))]
    rows.append(("Result file", str(config.RESULT_FILE)))
    rows.append(("Runs found in log", len(run_ids)))
    for run_id in run_ids:
        rows.append(("  run_id", run_id))

    for arm in ("baseline", "rag"):
        done = len({k for k in best if k[1] == arm})
        failed = len({k for k in failures if k[1] == arm} - set(best))
        rows.append((f"{arm.title()} completed", done))
        rows.append((f"{arm.title()} failed", failed))

    # Three counts, not one. A record can be a completed generation, valid
    # JSON, or neither -- and clinical evaluation is a separate, later pass.
    completed = sum(
        1 for record in best.values()
        if record.get("generation_success", record.get("success"))
    )
    valid = sum(
        1 for record in best.values()
        if record.get("json_valid",
                      parse_json_response(record.get("response")) is not None)
    )
    scored = sum(
        1 for record in best.values()
        if record.get("clinical_evaluation_complete")
    )
    rows.append(("Generations completed", f"{completed} of {len(best)}"))
    rows.append(("Responses with valid JSON", f"{valid} of {len(best)}"))
    rows.append(("Clinically scored", f"{scored} of {len(best)}"))

    model = next(iter(best.values()), {}).get("model_settings") or {}
    rows.append(("Model", model.get("model", "")))
    rows.append(("num_ctx", model.get("context_window", "")))

    retrieval = next(
        (r.get("retrieval_settings") for r in best.values() if r.get("arm") == "rag"),
        None,
    )
    if retrieval:
        mode = retrieval.get("rerank_mode", "n/a")
        rows.append(("Retriever", retrieval.get("retriever", "")))
        rows.append(("top_k", retrieval.get("top_k", "")))
        rows.append((
            "Reranker",
            f"{retrieval.get('rerank_model') or 'none'} (mode {mode})"
            if mode != "off" else "off",
        ))
        rows.append(("Parent context", retrieval.get("parent_context_mode", "")))
        rows.append(("Multi-query", retrieval.get("multi_query_enabled", "")))
        rows.append(("MMR", retrieval.get("mmr_enabled", "")))
        rows.append(("Token counter", retrieval.get("token_counter", "")))
        rows.append((
            "Prompt budget (tokens)",
            retrieval.get("assembly_budget_tokens", ""),
        ))

    for offset, (label, value) in enumerate(rows, start=1):
        key_cell = sheet.cell(row=offset, column=1, value=label)
        key_cell.font = BOLD_FONT
        key_cell.alignment = TOP
        value_cell = sheet.cell(row=offset, column=2, value=value)
        value_cell.font = BODY_FONT
        value_cell.alignment = WRAP


# ----------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------

def save_workbook(workbook, path):
    """Save, falling back to a timestamped name if Excel has the file open."""
    try:
        workbook.save(path)
        return path
    except PermissionError:
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
        fallback = path.with_name(f"{path.stem}_{stamp}{path.suffix}")
        workbook.save(fallback)
        print(f"  {path.name} is locked (still open in Excel?).")
        print(f"  Wrote {fallback.name} instead.")
        return fallback


def main():
    best, failures, run_ids, questions = load_records()
    vignette_ids = ordered_vignette_ids(best, failures)

    if not vignette_ids:
        raise SystemExit(f"No records found in {config.RESULT_FILE}.")

    workbook = Workbook()

    results_sheet = workbook.active
    results_sheet.title = "Results"
    build_results_sheet(results_sheet, best, failures, questions, vignette_ids)

    build_summary_sheet(workbook.create_sheet("Summary"), best, failures, run_ids)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    written = save_workbook(workbook, OUT_PATH)

    print(f"Wrote {written}")
    print(
        f"  {len(vignette_ids)} vignettes, "
        f"{len(best)} of {len(vignette_ids) * 2} responses completed"
    )


if __name__ == "__main__":
    main()