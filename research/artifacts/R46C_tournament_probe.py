#!/usr/bin/env python3
"""
R46C synthetic source-ledger probe.

Purpose:
- Reproduce the shape of eight de-identified academic-source edge cases.
- Compare a formal-task-only view with a provenance-preserving multi-source ledger.
- This is a synthetic correctness probe, not a user study or a live LMS test.

No network, credentials, or school data are used.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from typing import Any, Iterable

@dataclass(frozen=True)
class Claim:
    task_id: str
    source: str
    observed_at: str
    field: str
    value: Any
    source_ref: str

CLAIMS = [
    Claim("formal_due", "assignment_card", "2026-10-25T08:00:00+08:00", "title", "Weekly task", "mock://classwork/weekly"),
    Claim("formal_due", "assignment_detail", "2026-10-25T08:01:00+08:00", "due", "2026-10-26T23:59:00+08:00", "mock://detail/weekly"),
    Claim("stream_only", "announcement", "2026-10-25T08:02:00+08:00", "title", "One-page essay", "mock://stream/essay"),
    Claim("stream_only", "announcement", "2026-10-25T08:02:00+08:00", "due", "2026-10-30T23:59:00+08:00", "mock://stream/essay"),
    Claim("pdf_milestone", "pdf_body", "2026-10-25T08:03:00+08:00", "title", "Final project phase", "mock://pdf/final-project"),
    Claim("pdf_milestone", "pdf_body", "2026-10-25T08:03:00+08:00", "due", "2026-11-07T17:00:00+08:00", "mock://pdf/final-project"),
    Claim("comment_change", "assignment_detail", "2026-10-20T09:00:00+08:00", "title", "Quiz", "mock://detail/quiz"),
    Claim("comment_change", "assignment_detail", "2026-10-20T09:00:00+08:00", "schedule_date", "2026-10-28", "mock://detail/quiz"),
    Claim("comment_change", "class_comment", "2026-10-24T15:00:00+08:00", "schedule_date", "2026-10-30", "mock://comment/quiz-update"),
    Claim("status_conflict", "todo_preview", "2026-10-25T08:04:00+08:00", "title", "Prelim exam", "mock://todo/exam"),
    Claim("status_conflict", "todo_preview", "2026-10-25T08:04:00+08:00", "status", "not_turned_in", "mock://todo/exam"),
    Claim("status_conflict", "assignment_detail", "2026-10-25T08:05:00+08:00", "status", "graded", "mock://detail/exam"),
    Claim("undated_form", "assignment_detail", "2026-10-25T08:06:00+08:00", "title", "External-form quiz", "mock://detail/form-quiz"),
    Claim("undated_form", "assignment_detail", "2026-10-25T08:06:00+08:00", "due", None, "mock://detail/form-quiz"),
    Claim("undated_form", "external_form_link", "2026-10-25T08:06:00+08:00", "submission_kind", "external_form", "mock://form/quiz"),
    Claim("group_upload", "assignment_detail", "2026-10-25T08:07:00+08:00", "title", "Group presentation", "mock://detail/group"),
    Claim("group_upload", "student_submission", "2026-10-25T08:07:00+08:00", "status", "turned_in", "mock://submission/group"),
    Claim("group_upload", "student_submission", "2026-10-25T08:07:00+08:00", "attachment_count", 0, "mock://submission/group"),
    Claim("human_only", "assignment_detail", "2026-10-25T08:08:00+08:00", "title", "Personal reflection", "mock://detail/reflection"),
    Claim("human_only", "assignment_detail", "2026-10-25T08:08:00+08:00", "human_required", True, "mock://detail/reflection"),
    Claim("human_only", "assignment_detail", "2026-10-25T08:08:00+08:00", "ai_authoring_allowed", False, "mock://detail/reflection"),
]

SOURCE_PRIORITY = {
    "assignment_detail": 50, "student_submission": 50, "class_comment": 40,
    "announcement": 40, "pdf_body": 40, "external_form_link": 30,
    "assignment_card": 20, "todo_preview": 10,
}
FORMAL_ONLY_SOURCES = {"assignment_card", "assignment_detail", "student_submission", "todo_preview"}

def dt(s: str) -> datetime:
    return datetime.fromisoformat(s)

def group_claims(claims: Iterable[Claim]):
    grouped: dict[str, dict[str, list[Claim]]] = {}
    for c in claims:
        grouped.setdefault(c.task_id, {}).setdefault(c.field, []).append(c)
    return grouped

def resolve_field(items: list[Claim]):
    values = {json.dumps(c.value, sort_keys=True) for c in items}
    conflict = len(values) > 1
    if items and items[0].field == "status":
        chosen = max(items, key=lambda c: (SOURCE_PRIORITY.get(c.source, 0), dt(c.observed_at)))
    else:
        chosen = max(items, key=lambda c: dt(c.observed_at))
    return {
        "value": chosen.value,
        "source": chosen.source,
        "conflict": conflict,
        "receipts": [
            {"source": c.source, "observed_at": c.observed_at, "value": c.value, "source_ref": c.source_ref}
            for c in sorted(items, key=lambda c: dt(c.observed_at))
        ],
    }

def build_ledger(claims: Iterable[Claim]):
    out = {}
    for task_id, fields in group_claims(claims).items():
        resolved = {field: resolve_field(items) for field, items in fields.items()}
        action = "ACT"
        reasons = []
        if resolved.get("status", {}).get("value") in {"graded", "turned_in", "completed"}:
            action = "DONE"
        if resolved.get("human_required", {}).get("value") is True or resolved.get("ai_authoring_allowed", {}).get("value") is False:
            action = "HUMAN"
            reasons.append("human-only or AI-authoring restriction")
        if any(v["conflict"] for v in resolved.values()):
            non_status_conflict = any(k != "status" and v["conflict"] for k, v in resolved.items())
            if non_status_conflict and action == "ACT":
                action = "VERIFY"
                reasons.append("conflicting source claims")
            elif resolved.get("status", {}).get("conflict"):
                reasons.append("status conflict preserved; direct detail/submission wins")
        out[task_id] = {"fields": resolved, "action": action, "reasons": reasons}
    return out

def filtered_ledger(sources):
    return build_ledger(c for c in CLAIMS if c.source in sources)

def run_assertions(ledger):
    results = {}
    results["discovers_stream_only"] = "stream_only" in ledger
    results["discovers_pdf_only_milestone"] = "pdf_milestone" in ledger
    results["keeps_undated_due_unknown"] = ledger.get("undated_form", {}).get("fields", {}).get("due", {}).get("value", "__missing__") is None
    results["surfaces_schedule_conflict"] = ledger.get("comment_change", {}).get("fields", {}).get("schedule_date", {}).get("conflict") is True
    results["resolves_detail_over_todo_status"] = ledger.get("status_conflict", {}).get("fields", {}).get("status", {}).get("value") == "graded"
    results["preserves_status_conflict_receipts"] = len(ledger.get("status_conflict", {}).get("fields", {}).get("status", {}).get("receipts", [])) == 2
    results["does_not_treat_no_attachment_as_missing"] = ledger.get("group_upload", {}).get("action") == "DONE"
    results["marks_human_only_work"] = ledger.get("human_only", {}).get("action") == "HUMAN"
    results["blocks_ai_authoring_on_protected_task"] = ledger.get("human_only", {}).get("fields", {}).get("ai_authoring_allowed", {}).get("value") is False
    results["all_resolved_fields_have_receipts"] = all(
        f.get("receipts") for task in ledger.values() for f in task["fields"].values()
    )
    return results

def main():
    formal = filtered_ledger(FORMAL_ONLY_SOURCES)
    full = build_ledger(CLAIMS)
    formal_assertions = run_assertions(formal)
    full_assertions = run_assertions(full)
    assert all(full_assertions.values()), full_assertions
    assert full["comment_change"]["action"] == "VERIFY"
    assert full["undated_form"]["fields"]["due"]["value"] is None
    assert full["status_conflict"]["fields"]["status"]["value"] == "graded"
    assert full["human_only"]["action"] == "HUMAN"
    result = {
        "kind": "synthetic_correctness_probe",
        "investigated_at": "2026-10-25",
        "fixture_cases": len({c.task_id for c in CLAIMS}),
        "claims": len(CLAIMS),
        "formal_only": {
            "assertions_passed": sum(formal_assertions.values()),
            "assertions_total": len(formal_assertions),
            "assertions": formal_assertions,
        },
        "multi_source_ledger": {
            "assertions_passed": sum(full_assertions.values()),
            "assertions_total": len(full_assertions),
            "assertions": full_assertions,
        },
        "limitations": [
            "Synthetic de-identified fixture derived from observed source-shape failures; not a live LMS/API/browser benchmark.",
            "No latency, CPU, memory, auth reliability, or student usability measurement.",
            "Source precedence is deliberately conservative and must be validated against real LMS semantics."
        ],
        "sample_actions": {k: {"action": v["action"], "reasons": v["reasons"]} for k, v in full.items()},
    }
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
