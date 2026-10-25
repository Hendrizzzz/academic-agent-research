#!/usr/bin/env python3
"""R20C synthetic scheduling-policy probe. Run: python3 research/artifacts/R20C_scheduler_probe.py
No credentials, network, calendar writes, or live student data. Python 3.10+.
Fixture coverage is NOT task-extraction accuracy or a student-outcome result.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import unittest

MNL = ZoneInfo("Asia/Manila")
def t(day: int, hour: int, minute: int = 0):
    return datetime(2026, 10, day, hour, minute, tzinfo=MNL)
NOW = t(25, 9)

@dataclass(frozen=True)
class Commitment:
    id: str
    label: str
    source: str
    kind: str                   # async, window, in_class, verify
    due: datetime | None = None
    opens: datetime | None = None
    closes: datetime | None = None
    review_by: datetime | None = None
    minutes: int = 0
    depends: tuple[str, ...] = ()
    state: str = "open"         # open, disputed, done
    evidence: str = ""

# Synthetic analogues, NOT private Classroom records.
TASKS = [
    Commitment("weekly", "Weekly activity report", "formal", "async", t(26,23,59), minutes=25, evidence="fixture:F1"),
    Commitment("essay", "Essay from Stream", "stream", "async", t(30,23,59), minutes=90, evidence="fixture:S1"),
    Commitment("outline", "Outline prerequisite", "pdf", "async", t(27,20), minutes=80, evidence="fixture:P1"),
    Commitment("milestone", "Project milestone", "pdf", "async", t(29,17), minutes=60, depends=("outline",), evidence="fixture:P2"),
    Commitment("quiz", "20-minute quiz", "external", "window", opens=t(27,10), closes=t(27,10,20), minutes=20, evidence="fixture:W1"),
    Commitment("show", "Present in class", "schedule", "in_class", opens=t(28,9), closes=t(28,10), evidence="fixture:C1"),
    Commitment("research", "Reading without due date", "student", "async", review_by=t(29,19), minutes=50, evidence="fixture:N1"),
    Commitment("status", "Conflicting submission flags", "formal", "verify", review_by=t(26,18), state="disputed", evidence="fixture:X1"),
]

def native_calendar(items: list[Commitment]) -> set[str]:
    """Idealized formal-due-field-only coverage; NOT observed Calendar output."""
    return {x.id for x in items if x.source == "formal" and x.due and x.state != "done"}

def due_only(items: list[Commitment]) -> list[str]:
    """Idealized all-source deadline-only extraction."""
    return [x.id for x in sorted((x for x in items if x.due and x.state != "done"), key=lambda x:x.due)]

def triage(items: list[Commitment], now: datetime = NOW) -> list[tuple[str, str, str]]:
    lookup = {x.id:x for x in items}
    if len(lookup) != len(items): raise ValueError("duplicate IDs")
    def visit(task: Commitment, path: set[str], done: set[str]) -> None:
        if task.id in path: raise ValueError("dependency cycle")
        if task.id in done: return
        path.add(task.id)
        for dep in task.depends:
            if dep not in lookup: raise ValueError("missing dependency: " + dep)
            visit(lookup[dep], path, done)
        path.remove(task.id)
        done.add(task.id)
    visited: set[str] = set()
    for x in items: visit(x, set(), visited)

    def lane(x: Commitment) -> tuple[int, datetime, str]:
        if x.state == "disputed" or x.kind == "verify":
            return 1, x.review_by or now, "VERIFY conflicting status; do not mark submitted"
        if x.kind == "window":
            if x.opens is None or x.closes is None or x.opens >= x.closes:
                raise ValueError("invalid access window")
            if now >= x.closes:
                return 1, now, "VERIFY expired access window; do not claim still available"
            if x.opens <= now < x.closes:
                return 0, now, "ACT NOW inside actual access window"
            return 0, x.opens, "HOLD real access window, not a guessed deadline"
        if x.kind == "in_class":
            if x.closes and now >= x.closes:
                return 1, now, "VERIFY participation evidence after class"
            return 0, x.opens or now, "ATTEND/BRING; not an offline agent task"
        if x.due:
            if now > x.due:
                return 1, now, "RECOVER past deadline; check submission/late policy"
            prerequisite_minutes = sum(lookup[d].minutes for d in x.depends)
            latest_start = x.due - timedelta(minutes=x.minutes + prerequisite_minutes)
            return 2, latest_start, "DO with prerequisite slack" if x.depends else "DO before confirmed deadline"
        return 3, x.review_by or now + timedelta(days=7), "REVIEW undated item (not an invented due date)"

    entries = []
    for x in items:
        if x.state == "done": continue
        rank, when, why = lane(x)
        entries.append((rank, when, x.id, why))
    entries.sort(key=lambda z:(z[0],z[1],z[2]))
    return [(xid, why, when.isoformat()) for _,when,xid,why in entries]

class Tests(unittest.TestCase):
    def test_baselines(self):
        self.assertEqual(native_calendar(TASKS), {"weekly"})
        self.assertEqual(set(due_only(TASKS)), {"weekly","essay","outline","milestone"})
    def test_triage_coverage(self):
        self.assertEqual(set(x[0] for x in triage(TASKS)), {x.id for x in TASKS})
        self.assertEqual(len(triage(TASKS)), 8)
    def test_access_window_not_due(self):
        self.assertIn("HOLD real access window", dict((i,w) for i,w,_ in triage(TASKS))["quiz"])
        self.assertNotIn("quiz", due_only(TASKS))
    def test_in_class_not_homework(self):
        self.assertIn("ATTEND/BRING", dict((i,w) for i,w,_ in triage(TASKS))["show"])
    def test_no_deadline_not_invented(self):
        self.assertIn("REVIEW undated", dict((i,w) for i,w,_ in triage(TASKS))["research"])
    def test_dispute_not_marked_done(self):
        self.assertIn("VERIFY conflicting", dict((i,w) for i,w,_ in triage(TASKS))["status"])
    def test_dependency_rejected(self):
        with self.assertRaisesRegex(ValueError,"dependency cycle"):
            triage([Commitment("a","A","student","async",depends=("b",)),Commitment("b","B","student","async",depends=("a",))])
    def test_unknown_dependency_rejected(self):
        with self.assertRaisesRegex(ValueError,"missing dependency"):
            triage([Commitment("a","A","student","async",depends=("bad",))])
    def test_classroom_utc_mislocalization_8h(self):
        utc_due = datetime(2026,10,26,15,59,tzinfo=timezone.utc)
        correct = utc_due.astimezone(MNL)
        wrong = datetime(2026,10,26,15,59,tzinfo=MNL)
        self.assertEqual(correct,t(26,23,59))
        self.assertEqual((wrong.astimezone(timezone.utc)-utc_due).total_seconds(),-8*3600)
    def test_expired_window_not_proposed_as_hold(self):
        self.assertIn("expired access window",dict((i,w) for i,w,_ in triage(TASKS,t(27,11)))["quiz"])
    def test_overdue_uses_recovery_lane(self):
        self.assertIn("RECOVER past deadline",dict((i,w) for i,w,_ in triage(TASKS,t(27,9)))["weekly"])
    def test_invalid_window_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid access window"):
            triage([Commitment("bad","B","external","window",opens=t(27,10),closes=t(27,9))])

if __name__ == "__main__":
    print("R20C SYNTHETIC POLICY PROBE (NOT LIVE LMS DATA)",flush=True)
    print("Native formal-calendar modeled coverage:",len(native_calendar(TASKS)),"/ 8",flush=True)
    print("All-source deadline-only modeled coverage:",len(due_only(TASKS)),"/ 8",flush=True)
    print("Evidence-aware triage modeled coverage:",len(triage(TASKS)),"/ 8",flush=True)
    for xid, why, when in triage(TASKS):
        print(f"  {xid:10} | {when} | {why}",flush=True)
    unittest.main(argv=["R20C_scheduler_probe.py"],verbosity=2,exit=False)
