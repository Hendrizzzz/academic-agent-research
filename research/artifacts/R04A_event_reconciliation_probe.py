#!/usr/bin/env python3
"""
R04A synthetic event-reconciliation probe.

Purpose: exercise coverage logic implied by documented Google Classroom/Gmail
capabilities. This is NOT a live LMS test and does not claim notification
delivery rates. The fixture is de-identified and intentionally includes
event classes from the Oct. 25, 2026 Classroom reconnaissance.

Run:
    python research/artifacts/R04A_event_reconciliation_probe.py
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Change:
    name: str
    classroom_push: bool
    classroom_api_reconcile: bool
    gmail_hint_if_enabled: bool
    browser_or_manual_reconcile: bool

CHANGES = [
    Change("coursework_created_or_edited", True, True, True, True),
    Change("own_submission_or_grade_changed", True, True, True, True),
    Change("stream_announcement_with_task", False, True, True, True),
    Change("coursework_material_post_changed", False, True, True, True),
    # Classroom REST exposes no generic comments collection.
    Change("private_or_stream_comment_changed", False, False, True, True),
    # Same Classroom attachment can point to Drive bytes whose contents change.
    # Detectability depends on Drive access or browser/manual readback.
    Change("linked_drive_file_bytes_changed", False, False, False, True),
]

def covered(change: Change, policy: str) -> bool:
    if policy == "classroom_push_only":
        return change.classroom_push
    if policy == "gmail_hint_only":
        return change.gmail_hint_if_enabled
    if policy == "structured_api_reconciliation":
        return change.classroom_api_reconcile
    if policy == "hybrid_without_browser":
        return (
            change.classroom_push
            or change.classroom_api_reconcile
            or change.gmail_hint_if_enabled
        )
    if policy == "hybrid_with_last_resort_browser_or_manual":
        return (
            change.classroom_push
            or change.classroom_api_reconcile
            or change.gmail_hint_if_enabled
            or change.browser_or_manual_reconcile
        )
    raise ValueError(policy)

POLICIES = [
    "classroom_push_only",
    "gmail_hint_only",
    "structured_api_reconciliation",
    "hybrid_without_browser",
    "hybrid_with_last_resort_browser_or_manual",
]

if __name__ == "__main__":
    for policy in POLICIES:
        missed = [c.name for c in CHANGES if not covered(c, policy)]
        print(f"{policy}: covered={len(CHANGES)-len(missed)}/{len(CHANGES)}; missed={missed}")
    assert not covered(CHANGES[2], "classroom_push_only")
    assert not covered(CHANGES[4], "structured_api_reconciliation")
    assert not covered(CHANGES[5], "hybrid_without_browser")
    assert all(covered(c, "hybrid_with_last_resort_browser_or_manual") for c in CHANGES)
    print("PASS: documented-scope synthetic assertions hold.")
