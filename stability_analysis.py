
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from responses import parse_json_response


RESULTS_DIR = Path("results")

RUN_FILES = {
    1: RESULTS_DIR / "exp_v2_results.jsonl",
    2: RESULTS_DIR / "qwen3_8b_run_02.jsonl",
    3: RESULTS_DIR / "qwen3_8b_run_03.jsonl",
    4: RESULTS_DIR / "qwen3_8b_run_04.jsonl",
    5: RESULTS_DIR / "qwen3_8b_run_05.jsonl",
}

OUTPUT_FILE = RESULTS_DIR / "qwen3_8b_stability_analysis.xlsx"

ARMS = ["baseline", "rag"]
FIELDS = [
    "condition",
    "severity",
    "disposition",
    "red_flags",
    "actions",
    "evidence",
]

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(bold=True, color="FFFFFF")
WRAP = Alignment(vertical="top", wrap_text=True)


def load_run(path):
    """Load the most recent successful response per vignette and arm."""

    records = {}
    failures = {}

    if not path.exists():
        return records, failures

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            key = (
                str(record.get("vignette_id")),
                record.get("arm")
            )

            if record.get("success") is True:
                records[key] = record
                failures.pop(key, None)
            else:
                if key not in records:
                    failures[key] = record.get("error", "Unknown error")

    return records, failures


def normalise(value):
    """Convert structured values into comparable strings."""

    if value is None:
        return ""

    if isinstance(value, (list, tuple)):
        return " | ".join(str(x).strip().lower() for x in value)

    if isinstance(value, dict):
        return json.dumps(value, sort_keys=True, ensure_ascii=False)

    return str(value).strip().lower()


def get_data(record):
    if record is None:
        return None
    return parse_json_response(record.get("response"))


def modal_agreement(values):
    """Return proportion agreeing with the most frequent non-empty answer."""

    values = [normalise(v) for v in values if normalise(v)]

    if not values:
        return "", 0, 0

    counts = Counter(values)
    mode, frequency = counts.most_common(1)[0]

    return mode, frequency, len(values)


def mean_sd(values):
    values = [
        float(v) for v in values
        if isinstance(v, (int, float))
    ]

    if not values:
        return "", ""

    mean = statistics.mean(values)
    sd = statistics.stdev(values) if len(values) > 1 else 0.0

    return round(mean, 2), round(sd, 2)


def add_header(sheet, headers):
    sheet.append(headers)

    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True
        )

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions


def main():

    all_runs = {}
    all_failures = {}
    vignette_questions = {}

    # --------------------------------------------------
    # LOAD ALL FIVE RUNS
    # --------------------------------------------------

    for run_number, path in RUN_FILES.items():

        records, failures = load_run(path)

        all_runs[run_number] = records
        all_failures[run_number] = failures

        for record in records.values():
            if record.get("vignette"):
                vignette_questions[
                    str(record.get("vignette_id"))
                ] = record["vignette"]

        print(
            f"Run {run_number}: "
            f"{len(records)} successful records, "
            f"{len(failures)} failures"
        )

    vignette_ids = sorted({
        key[0]
        for run in all_runs.values()
        for key in run
    } | {
        key[0]
        for run in all_failures.values()
        for key in run
    })

    if not vignette_ids:
        raise SystemExit("No experiment records found.")

    workbook = Workbook()

    # --------------------------------------------------
    # SHEET 1: RUN-LEVEL DATA
    # --------------------------------------------------

    sheet = workbook.active
    sheet.title = "Run-level data"

    headers = [
        "Run",
        "Vignette ID",
        "Arm",
        "Success",
        "Valid JSON",
        "Condition",
        "Severity",
        "Disposition",
        "Red flags",
        "Actions",
        "Evidence",
        "Execution time (sec)",
        "Retrieved units",
        "Error",
    ]

    add_header(sheet, headers)

    for run_number in RUN_FILES:

        for vignette_id in vignette_ids:

            for arm in ARMS:

                key = (vignette_id, arm)
                record = all_runs[run_number].get(key)

                if record is None:
                    error = all_failures[run_number].get(key, "No record")
                    values = [
                        run_number, vignette_id, arm,
                        "No", "No",
                        "", "", "", "", "", "",
                        "", "", error
                    ]

                else:
                    data = get_data(record)

                    retrieved = [
                        p.get("unit_id", "")
                        for p in record.get("retrieved_passages") or []
                    ]

                    values = [
                        run_number,
                        vignette_id,
                        arm,
                        "Yes",
                        "Yes" if data is not None else "No",
                        normalise(data.get("condition")) if data else "",
                        normalise(data.get("severity")) if data else "",
                        normalise(data.get("disposition")) if data else "",
                        normalise(data.get("red_flags")) if data else "",
                        normalise(data.get("actions")) if data else "",
                        normalise(data.get("evidence")) if data else "",
                        record.get("execution_time_seconds", ""),
                        ", ".join(retrieved),
                        "",
                    ]

                sheet.append(values)

    # --------------------------------------------------
    # SHEET 2: STABILITY BY VIGNETTE AND ARM
    # --------------------------------------------------

    stability = workbook.create_sheet("Stability by vignette")

    headers = [
        "Vignette ID",
        "Arm",
        "Successful runs",
        "Valid JSON runs",
        "JSON validity (%)",
    ]

    for field in FIELDS:
        headers.extend([
            f"{field} agreement (%)",
            f"Most common {field}",
        ])

    headers.extend([
        "Mean execution time (sec)",
        "SD execution time (sec)",
        "Execution time CV (%)",
        "Mean retrieved-unit agreement (%)",
    ])

    add_header(stability, headers)

    for vignette_id in vignette_ids:

        for arm in ARMS:

            records = [
                all_runs[r].get((vignette_id, arm))
                for r in RUN_FILES
            ]

            successful = [r for r in records if r is not None]
            parsed = [get_data(r) for r in successful]
            valid = [d for d in parsed if d is not None]

            row = [
                vignette_id,
                arm,
                len(successful),
                len(valid),
                round(100 * len(valid) / 5, 1),
            ]

            for field in FIELDS:

                values = [
                    d.get(field)
                    for d in valid
                    if field in d
                ]

                mode, frequency, count = modal_agreement(values)

                agreement = (
                    round(100 * frequency / count, 1)
                    if count else 0
                )

                row.extend([agreement, mode])

            times = [
                r.get("execution_time_seconds")
                for r in successful
            ]

            mean, sd = mean_sd(times)

            cv = (
                round(100 * sd / mean, 2)
                if isinstance(mean, (int, float))
                and mean != 0
                and isinstance(sd, (int, float))
                else ""
            )

            # Jaccard similarity of retrieved passage unit IDs
            unit_sets = [
                set(
                    p.get("unit_id", "")
                    for p in r.get("retrieved_passages") or []
                    if p.get("unit_id")
                )
                for r in records if r is not None and arm == "rag"
            ]

            similarities = []

            for i in range(len(unit_sets)):
                for j in range(i + 1, len(unit_sets)):
                    union = unit_sets[i] | unit_sets[j]
                    intersection = unit_sets[i] & unit_sets[j]

                    if union:
                        similarities.append(
                            len(intersection) / len(union) * 100
                        )

            retrieval_agreement = (
                round(statistics.mean(similarities), 1)
                if similarities else ""
            )

            row.extend([
                mean,
                sd,
                cv,
                retrieval_agreement,
            ])

            stability.append(row)

    # --------------------------------------------------
    # SHEET 3: OVERALL SUMMARY
    # --------------------------------------------------

    summary = workbook.create_sheet("Overall summary")

    add_header(summary, ["Metric", "Baseline", "RAG"])

    for arm in ARMS:

        total = 0
        success_count = 0
        valid_json_count = 0
        times = []

        for run_number in RUN_FILES:

            for vignette_id in vignette_ids:

                total += 1
                record = all_runs[run_number].get(
                    (vignette_id, arm)
                )

                if record is None:
                    continue

                success_count += 1

                if get_data(record) is not None:
                    valid_json_count += 1

                time_value = record.get("execution_time_seconds")

                if isinstance(time_value, (int, float)):
                    times.append(time_value)

        success_rate = (
            round(100 * success_count / total, 1)
            if total else 0
        )

        json_rate = (
            round(100 * valid_json_count / success_count, 1)
            if success_count else 0
        )

        mean, sd = mean_sd(times)

        if arm == "baseline":
            baseline_values = [
                success_rate, json_rate, mean, sd
            ]
        else:
            rag_values = [
                success_rate, json_rate, mean, sd
            ]

    summary.append([
        "Successful response rate (%)",
        baseline_values[0],
        rag_values[0]
    ])

    summary.append([
        "Valid JSON among successful responses (%)",
        baseline_values[1],
        rag_values[1]
    ])

    summary.append([
        "Mean execution time (sec)",
        baseline_values[2],
        rag_values[2]
    ])

    summary.append([
        "Execution time SD (sec)",
        baseline_values[3],
        rag_values[3]
    ])

    summary.append([
        "Vignettes included",
        len(vignette_ids),
        len(vignette_ids)
    ])

    summary.append([
        "Runs planned",
        len(RUN_FILES),
        len(RUN_FILES)
    ])

    summary.append([
        "Workbook generated",
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        ""
    ])

    # --------------------------------------------------
    # FORMATTING AND SAVE
    # --------------------------------------------------

    for ws in workbook.worksheets:

        ws.sheet_view.showGridLines = False

        for column in ws.columns:
            letter = get_column_letter(column[0].column)

            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            ws.column_dimensions[letter].width = min(
                max(max_length + 2, 12),
                45
            )

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = WRAP

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(OUTPUT_FILE)

    print("\nSTABILITY ANALYSIS COMPLETED")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Vignettes: {len(vignette_ids)}")
    print(f"Runs: {len(RUN_FILES)}")
    print("Sheets: Run-level data, Stability by vignette, Overall summary")


if __name__ == "__main__":
    main()
