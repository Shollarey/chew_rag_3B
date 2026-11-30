"""Fixture test for build_retrieval_units. Not part of the pipeline.

Runs with the standard library only -- no Chroma, no torch, no Ollama -- so
you can confirm the unit builder is behaving before downloading 200 MB of
models. Delete it once you are satisfied.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import build_retrieval_units as builder

FIXTURE = {
    "conflict_groups": [
        {
            "id": "CG-1",
            "members": [
                {"chapter_id": "2.20", "variant": "draft", "row_id": "III"},
                {"chapter_id": "2.20", "variant": "numbered_revision", "row_id": "XVI"},
            ],
        }
    ],
    "regulator_register": [
        {"id": "R-1", "status": "settled", "blocks": ["CG-2"]},
        {"id": "R-3", "status": "open", "blocks": ["CG-1"]},
    ],
    "chapters": [
        {
            "chapter_id": "2.5",
            "title": "ACUTE RESPIRATORY INFECTION",
            "source_pages": "57-62",
            "variant": None,
            "overview": "Cough and difficulty in breathing.",
            "history_questions": [
                {"n": 1, "text": "How long has the child been coughing?"},
            ],
            "examination_items": [
                {"n": 1, "text": "Respiratory rate, note if 50/min or more"},
            ],
            "decision_rows": [
                {
                    "row_id": "ii",
                    "row_id_note": None,
                    "page": 58,
                    "history_findings": ["Cough for 3 days"],
                    "exam_findings": ["RR 52/min", "chest indrawing"],
                    "logic": {"mode": "ALL", "min_count": None, "note": None},
                    "severity_raw": "Moderate",
                    "severity": "moderate",
                    "conditions": ["Pneumonia"],
                    "actions": [
                        {
                            "step": 1, "kind": "drug",
                            "text": "Give amoxicillin 5 days.",
                            "drug": "amoxicillin", "form": "syrup",
                            "strength": "125mg/5ml", "route": "oral",
                            "dose_rules": [
                                {"age_min_months": 2, "age_max_months": 12,
                                 "dose": "62.5mg", "interval_hours": 8,
                                 "duration_days": 5},
                            ],
                            "dose_unresolved": False,
                            "referral_modality": None,
                            "referral_target": None,
                        },
                        {
                            "step": 2, "kind": "referral",
                            "text": "REFER immediately.",
                            "drug": None, "form": None, "strength": None,
                            "route": None, "dose_rules": [],
                            "dose_unresolved": False,
                            "referral_modality": "immediate",
                            "referral_target": "general hospital",
                        },
                    ],
                    "action_blank_in_source": False,
                    "notes": [],
                },
                {
                    "row_id": "iv",
                    "row_id_note": None,
                    "page": 59,
                    "history_findings": ["Bite wound"],
                    "exam_findings": [],
                    "logic": {"mode": "ALL", "min_count": None, "note": None},
                    "severity_raw": None,
                    "severity": None,
                    "conditions": ["Animal bite"],
                    "actions": [
                        {
                            "step": 1, "kind": "drug",
                            "text": "Give amoxicillin.",
                            "drug": "amoxicillin", "form": None,
                            "strength": None, "route": None,
                            "dose_rules": [],
                            "dose_unresolved": True,
                            "referral_modality": None,
                            "referral_target": None,
                        },
                    ],
                    "action_blank_in_source": False,
                    "notes": [],
                },
            ],
        },
        {
            "chapter_id": "2.20",
            "title": "EAR DISORDERS",
            "source_pages": "99-102",
            "variant": "draft",
            "overview": "Superseded draft.",
            "history_questions": [],
            "examination_items": [],
            "decision_rows": [
                {
                    "row_id": "III", "row_id_note": None, "page": 100,
                    "history_findings": ["Ear discharge > 14 days"],
                    "exam_findings": [], "logic": {"mode": "ALL"},
                    "severity_raw": "severe", "severity": "severe",
                    "conditions": ["Chronic ear infection"],
                    "actions": [], "action_blank_in_source": True, "notes": [],
                },
            ],
        },
        {
            "chapter_id": "2.20",
            "title": "EAR DISORDERS",
            "source_pages": "103-108",
            "variant": "numbered_revision",
            "overview": "Authoritative revision.",
            "history_questions": [],
            "examination_items": [],
            "decision_rows": [
                {
                    "row_id": "XVI", "row_id_note": None, "page": 108,
                    "history_findings": ["Ear discharge > 14 days"],
                    "exam_findings": [], "logic": {"mode": "ALL"},
                    "severity_raw": "moderate", "severity": "moderate",
                    "conditions": ["Chronic ear infection"],
                    "actions": [
                        {
                            "step": 1, "kind": "referral",
                            "text": "REFER immediately, no treatment.",
                            "drug": None, "form": None, "strength": None,
                            "route": None, "dose_rules": [],
                            "dose_unresolved": False,
                            "referral_modality": "immediate",
                            "referral_target": "ENT clinic",
                        },
                    ],
                    "action_blank_in_source": False,
                    "notes": [],
                },
            ],
        },
    ],
}


def main():
    units, skipped = builder.build_units(FIXTURE)

    ids = [u["unit_id"] for u in units]
    assert len(ids) == len(set(ids)), "duplicate unit ids"
    assert not any(not u["text"].strip() for u in units), "empty text"

    # R-1: the draft chapter must be excluded from retrieval.
    assert not any("draft" in uid for uid in ids), f"draft chapter leaked: {ids}"
    assert skipped == 1, f"expected 1 superseded chapter, got {skipped}"

    contexts = [u for u in units if u["block_type"] == "chapter_context"]
    rows = [u for u in units if u["block_type"] == "row"]

    assert len(contexts) == 2, f"expected 2 context units, got {len(contexts)}"
    assert len(rows) == 3, f"expected 3 rows, got {len(rows)}"

    pneumonia = next(u for u in rows if u["unit_id"] == "2.5::base::row1::ii")
    assert pneumonia["referral_modality"] == "immediate", pneumonia["referral_modality"]
    assert pneumonia["page_start"] == 58
    assert pneumonia["severity_raw"] == "Moderate"
    assert "62.5mg" in pneumonia["text"], "dose rule not rendered"
    assert "every 8 hours" in pneumonia["text"], "interval not rendered"

    bite = next(u for u in rows if u["unit_id"] == "2.5::base::row2::iv")
    assert bite["dose_unresolved"] is True
    assert "DOSE NOT STATED IN SOURCE" in bite["text"]

    conflict = next(u for u in rows if u["row_id"] == "XVI")
    assert conflict["conflict_group"] == "CG-1", conflict.get("conflict_group")
    assert conflict["unresolved_register_item"] == "R-3", conflict.get(
        "unresolved_register_item"
    )

    assert "examination_items" not in json.dumps(units), "raw fields leaked"

    print("FIXTURE CHECKS PASSED")
    print(f"  units: {len(units)} ({len(rows)} rows, {len(contexts)} contexts)")
    print(f"  superseded chapters excluded: {skipped}")
    print("\n--- sample row unit ---")
    print(pneumonia["text"])
    print("\n--- sample embed_text ---")
    print(pneumonia["embed_text"])


if __name__ == "__main__":
    main()
