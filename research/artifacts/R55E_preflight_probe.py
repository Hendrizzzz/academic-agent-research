#!/usr/bin/env python3
"""R55E deterministic counterexample probe.

This is NOT a human usability test. It compares a deliberately simple formal-card-only
planner with a preflight compiler over eight de-identified synthetic fixtures derived
from observed task-pattern classes. The purpose is to falsify "a flat LMS to-do list is
enough," not to claim that the prototype is usable or complete.
"""
from dataclasses import dataclass
from typing import Optional, Dict

@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    formal_card: bool = True
    hidden_source: Optional[str] = None
    due: Optional[str] = None
    due_conflict: bool = False
    status_conflict: bool = False
    human_only: bool = False
    group_owner_unknown: bool = False
    unreadable_source: bool = False
    future_milestone: bool = False
    external_submission: bool = False

SCENARIOS = [
    Scenario("stream_only", "Stream-only essay", formal_card=False, hidden_source="Stream",
             due="2026-10-30", human_only=True, external_submission=True),
    Scenario("pdf_milestone", "Future project milestone in PDF", formal_card=False,
             hidden_source="PDF", due="2026-11-16", future_milestone=True),
    Scenario("status_conflict", "Exam status conflict", status_conflict=True, due="2026-10-20"),
    Scenario("group_submit", "One-uploader group submission", group_owner_unknown=True,
             due="2026-10-24"),
    Scenario("human_reflection", "Handwritten personal reflection", human_only=True,
             due="2026-10-30"),
    Scenario("undated_form", "External quiz with no due date", due=None, external_submission=True),
    Scenario("schedule_conflict", "Project guide vs later schedule", due="2026-11-03",
             due_conflict=True),
    Scenario("blocked_attachment", "Assignment with inaccessible linked source",
             due="2026-10-28", unreadable_source=True),
]

def flat_planner(s: Scenario) -> Dict:
    """Control: formal cards only; present cards are treated as actionable."""
    if not s.formal_card:
        return {"visible": False, "state": "ABSENT", "blocking": []}
    return {"visible": True, "state": "READY", "blocking": []}

def preflight(s: Scenario) -> Dict:
    blockers = []
    if s.due is None:
        blockers.append("deadline_unknown")
    if s.due_conflict:
        blockers.append("deadline_conflict")
    if s.status_conflict:
        blockers.append("status_conflict")
    if s.human_only:
        blockers.append("human_authorship_required")
    if s.group_owner_unknown:
        blockers.append("submission_owner_unresolved")
    if s.unreadable_source:
        blockers.append("source_unreadable")
    return {
        "visible": True,
        "state": "BLOCKED" if blockers else "READY",
        "blocking": blockers,
        "source": s.hidden_source or "formal_card",
        "future_milestone": s.future_milestone,
        "external_submission": s.external_submission,
    }

def main():
    flat_hidden = 0
    flat_false_ready = 0
    for s in SCENARIOS:
        f, p = flat_planner(s), preflight(s)
        flat_hidden += int(not f["visible"])
        flat_false_ready += int(f["visible"] and p["state"] == "BLOCKED")
        print(f"{s.id:18} flat={f['state']:6} preflight={p['state']:7} "
              f"blockers={','.join(p['blocking']) or '-'}")

    assert preflight(SCENARIOS[0])["visible"] and preflight(SCENARIOS[0])["state"] == "BLOCKED"
    assert preflight(SCENARIOS[1])["visible"] and preflight(SCENARIOS[1])["future_milestone"]
    for key in ("status_conflict", "group_submit", "human_reflection",
                "undated_form", "schedule_conflict", "blocked_attachment"):
        s = next(x for x in SCENARIOS if x.id == key)
        assert preflight(s)["state"] == "BLOCKED", key

    print(f"\nsynthetic scenarios={len(SCENARIOS)}")
    print(f"formal-card-only hidden obligations={flat_hidden}")
    print(f"formal-card-only READY where preflight blocks={flat_false_ready}")
    print("PASS: all declared preflight invariants hold")

if __name__ == "__main__":
    main()
