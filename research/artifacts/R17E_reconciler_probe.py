#!/usr/bin/env python3
"""R17E synthetic probe: deterministic academic evidence reconciliation.

No network, LMS, model, or private student data is used.
Run: python research/artifacts/R17E_reconciler_probe.py
"""
from dataclasses import dataclass
from collections import defaultdict
from typing import Optional

@dataclass(frozen=True)
class Evidence:
    eid: str
    task_key: Optional[str]
    source: str
    kind: str
    value: str
    ts: int

FIXTURE = [
    Evidence("e1", "essay", "stream", "requirement", "Write one-page essay; due Oct 30", 1),
    Evidence("e2", "project", "classwork", "requirement", "Final project", 1),
    Evidence("e3", "project", "pdf", "milestone", "Prototype checkpoint Nov 10", 2),
    Evidence("e4", "exam", "todo", "status", "MISSING", 1),
    Evidence("e5", "exam", "detail", "status", "TURNED_IN", 2),
    Evidence("e6", "groupdeck", "classwork", "status", "TURNED_IN", 2),
    Evidence("e7", "groupdeck", "comment", "group_receipt", "teammate_uploaded", 3),
    Evidence("e8", "survey", "classwork", "requirement", "Complete external form", 1),
    Evidence("e9", "survey", "external", "receipt", "UNVERIFIED", 2),
    Evidence("e10", "report", "classwork", "due", "Oct 28", 1),
    Evidence("e11", "report", "comment", "due", "Oct 30", 2),
    Evidence("e12", "reading", "classwork", "attachment", "DRIVE_UNREADABLE", 1),
]

EXPECT = {
    ("essay", "requirement"),
    ("project", "milestone"),
    ("exam", "conflict"),
    ("groupdeck", "group"),
    ("survey", "unverified"),
    ("report", "latest_due"),
    ("reading", "blocked"),
}

def reconcile(evidence):
    by_task = defaultdict(list)
    unlinked = []
    for e in evidence:
        (by_task[e.task_key] if e.task_key else unlinked).append(e)

    state = {}
    for task, evs in by_task.items():
        evs = sorted(evs, key=lambda x: x.ts)
        row = {
            "requirements": [e.value for e in evs if e.kind in ("requirement", "milestone")],
            "due": None,
            "status": "open",
            "flags": [],
            "sources": sorted({e.source for e in evs}),
        }
        dues = [e for e in evs if e.kind == "due"]
        if dues:
            row["due"] = dues[-1].value

        statuses = {e.value for e in evs if e.kind == "status"}
        if len(statuses) > 1:
            row["status"] = "conflict"
            row["flags"].append("status_conflict")
        elif statuses == {"TURNED_IN"}:
            row["status"] = "submitted"
        elif statuses == {"MISSING"}:
            row["status"] = "missing"

        if any(e.kind == "group_receipt" for e in evs):
            row["flags"].append("group_work")
        if any(e.kind == "receipt" and e.value == "UNVERIFIED" for e in evs):
            row["flags"].append("external_unverified")
        if any(e.kind == "attachment" and e.value == "DRIVE_UNREADABLE" for e in evs):
            row["flags"].append("attachment_unreadable")
        state[task] = row
    return state, unlinked

def measure(evidence):
    state, unlinked = reconcile(evidence)
    observed = set()
    if state.get("essay", {}).get("requirements"):
        observed.add(("essay", "requirement"))
    if any("checkpoint" in x.lower() for x in state.get("project", {}).get("requirements", [])):
        observed.add(("project", "milestone"))
    if state.get("exam", {}).get("status") == "conflict":
        observed.add(("exam", "conflict"))
    if "group_work" in state.get("groupdeck", {}).get("flags", []):
        observed.add(("groupdeck", "group"))
    if "external_unverified" in state.get("survey", {}).get("flags", []):
        observed.add(("survey", "unverified"))
    if state.get("report", {}).get("due") == "Oct 30":
        observed.add(("report", "latest_due"))
    if "attachment_unreadable" in state.get("reading", {}).get("flags", []):
        observed.add(("reading", "blocked"))
    false_closed = int(state.get("exam", {}).get("status") == "submitted")
    return {
        "found": len(observed),
        "total": len(EXPECT),
        "missed": sorted(EXPECT - observed),
        "unlinked": [e.eid for e in unlinked],
        "false_closed": false_closed,
    }

def main():
    scenarios = {
        "full": FIXTURE,
        "drop_stream": [e for e in FIXTURE if e.source != "stream"],
        "drop_pdf": [e for e in FIXTURE if e.source != "pdf"],
        "unlinked_stream_alias": [
            Evidence(e.eid, None if e.eid == "e1" else e.task_key, e.source, e.kind, e.value, e.ts)
            for e in FIXTURE
        ],
    }
    for name, data in scenarios.items():
        m = measure(data)
        print(
            f"{name}: {m['found']}/{m['total']} expectations; "
            f"false_closed={m['false_closed']}; missed={m['missed']}; unlinked={m['unlinked']}"
        )

    assert measure(scenarios["full"])["found"] == 7
    assert measure(scenarios["full"])["false_closed"] == 0
    assert measure(scenarios["drop_stream"])["found"] == 6
    assert measure(scenarios["drop_pdf"])["found"] == 6
    assert measure(scenarios["unlinked_stream_alias"])["found"] == 6
    print("PASS: expected failure modes reproduced.")

if __name__ == "__main__":
    main()
