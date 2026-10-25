#!/usr/bin/env python3
"""R27E QuietProof: stdlib-only SYNTHETIC observability harness, no LMS I/O.
Run: python3 R27E_quietproof.py ; python3 R27E_quietproof.py --demo
"""
from __future__ import annotations
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from typing import Optional
import json
import sys
import unittest

NOW = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
CHANNELS = ("cards", "stream", "materials")

@dataclass(frozen=True)
class Scan:
    course: str
    channel: str
    result: str  # complete | blocked | error | pending
    at: datetime
    pages_seen: int = 1
    pages_expected: int = 1

@dataclass(frozen=True)
class Obligation:
    key: str
    course: str
    source: str
    title: str
    due: Optional[datetime] = None
    state: str = "assigned"  # assigned | missing | turned_in | graded
    changed: str = "v1"
    conflicting_detail_state: Optional[str] = None
    depends_on: tuple[str, ...] = ()
    proof: Optional[str] = None  # teacher-confirmed remote readback, not inferred

@dataclass(frozen=True)
class Verdict:
    label: str
    reasons: tuple[str, ...]
    unsafe_channels: tuple[str, ...]
    fingerprint: str


def coverage_gaps(scans: list[Scan], courses: list[str], at: datetime, max_age: timedelta = timedelta(hours=24)) -> list[str]:
    by_key = {(s.course, s.channel): s for s in scans}
    gaps = []
    for c in courses:
        for channel in CHANNELS:
            s = by_key.get((c, channel))
            why = None
            if s is None:
                why = "not scanned"
            elif s.result != "complete":
                why = s.result
            elif s.pages_seen != s.pages_expected:
                why = "partial pagination"
            elif s.at > at or at - s.at > max_age:
                why = "stale or invalid clock"
            if why:
                gaps.append(f"{c}/{channel}: {why}")
    return gaps


def evaluate(scans: list[Scan], tasks: list[Obligation], courses: list[str], at: datetime = NOW) -> Verdict:
    gaps = coverage_gaps(scans, courses, at)
    reasons = []
    lookup = {t.key: t for t in tasks}
    # Never interpret absence of a file or a due date as a submitted/closed task.
    for t in tasks:
        if t.state == "missing":
            reasons.append(f"MISSING: {t.key} ({t.source})")
        if t.conflicting_detail_state is not None and t.conflicting_detail_state != t.state:
            reasons.append(f"CONFLICT: {t.key} list={t.state} detail={t.conflicting_detail_state}")
        if t.state == "assigned" and t.due is not None and at <= t.due <= at + timedelta(days=7):
            reasons.append(f"UPCOMING: {t.key} ({t.source})")
        if t.proof == "local-file-only" and t.state == "turned_in":
            reasons.append(f"UNVERIFIED REMOTE RECEIPT: {t.key}")
        for dep in t.depends_on:
            if dep not in lookup or lookup[dep].changed != t.changed:
                reasons.append(f"DEPENDENCY DRIFT: {t.key} -> {dep}")
    label = "ATTENTION" if reasons else ("UNCERTAIN" if gaps else "QUIET_WITHIN_SCOPE")
    # Hash semantic alerts and gaps, not poll timestamps (same data means no repeat alert).
    stable = json.dumps({"label": label, "reasons": sorted(set(reasons)), "gaps": sorted(gaps)}, sort_keys=True)
    return Verdict(label, tuple(sorted(set(reasons))), tuple(gaps), sha256(stable.encode()).hexdigest()[:16])


def base_scans(courses=("A",), at=NOW):
    return [Scan(c, channel, "complete", at) for c in courses for channel in CHANNELS]


def baseline():
    # Based ONLY on de-identified aggregates; all items here are fabricated placeholders.
    sizes = (20, 3, 2, 9, 5, 9, 0, 0)
    missing = (8, 0, 2, 1, 1, 2, 0, 0)
    courses = list("ABCDEFGH")
    cards = [Obligation(f"{c}-{i+1}", c, "cards", f"Synthetic card {i+1}",
                         state="missing" if i < m else "turned_in")
             for c, n, m in zip(courses, sizes, missing) for i in range(n)]
    # Add examples not counted among the 48 formal cards.
    synthetic = [
        Obligation("A-stream-only", "A", "stream", "Synthetic stream-only essay",
                   due=NOW + timedelta(days=5)),
        Obligation("D-PDF-milestone", "D", "materials", "Synthetic future PDF milestone",
                   due=NOW + timedelta(days=9)),
        Obligation("E-detail-mismatch", "E", "cards", "Synthetic list/detail disagreement",
                   state="turned_in", conflicting_detail_state="missing"),
        Obligation("F-group", "F", "cards", "Synthetic group shared upload",
                   state="turned_in", proof="local-file-only"),
    ]
    return courses, base_scans(courses), cards + synthetic


def shadow_canary(extractor):
    """Local assay positive control: synthetic stream item should appear; proves only fixture behavior."""
    payload = {"channel": "stream", "text": "Submit your sample essay by Friday", "id": "R27E_FAKE_CANARY"}
    return "R27E_FAKE_CANARY" in set(extractor([payload]))


class QuietProofTests(unittest.TestCase):
    def test_baseline_48_14_and_stream(self):
        courses, scans, tasks = baseline()
        self.assertEqual(sum(t.source == "cards" and t.title.startswith("Synthetic card ") for t in tasks), 48)
        self.assertEqual(sum(t.state == "missing" for t in tasks), 14)
        self.assertIn("A-stream-only", [t.key for t in tasks])
        v = evaluate(scans, tasks, courses)
        self.assertEqual(v.label, "ATTENTION")
        self.assertTrue(any("A-stream-only" in r for r in v.reasons))

    def test_no_false_all_clear_on_stream_access_denied(self):
        scans = [replace(s, result="blocked") if s.channel == "stream" else s for s in base_scans()]
        self.assertEqual(evaluate(scans, [], ["A"]).label, "UNCERTAIN")

    def test_truncated_page_is_not_success(self):
        scans = [replace(s, pages_seen=1, pages_expected=2) if s.channel == "cards" else s for s in base_scans()]
        self.assertIn("partial pagination", evaluate(scans, [], ["A"]).unsafe_channels[0])

    def test_stale_and_missing_distinct(self):
        scans = [replace(s, at=NOW-timedelta(hours=25)) if s.channel == "cards" else s for s in base_scans()]
        self.assertIn("stale", evaluate(scans, [], ["A"]).unsafe_channels[0])
        self.assertEqual(evaluate(scans, [], ["A"]).label, "UNCERTAIN")

    def test_disagreeing_submission_states_never_quiet(self):
        x = Obligation("x", "A", "cards", "Synthetic", state="turned_in", conflicting_detail_state="missing")
        self.assertTrue(any("CONFLICT" in r for r in evaluate(base_scans(), [x], ["A"]).reasons))

    def test_polling_no_alert_duplication(self):
        scans, tasks = base_scans(), [Obligation("x", "A", "stream", "Synthetic", due=NOW+timedelta(days=1))]
        a = evaluate(scans, tasks, ["A"])
        b = evaluate([replace(s, at=NOW+timedelta(minutes=1)) for s in scans], tasks, ["A"], NOW+timedelta(minutes=1))
        self.assertEqual(a.fingerprint, b.fingerprint)

    def test_changed_requirement_new_fingerprint(self):
        x = Obligation("x", "A", "stream", "Synthetic", due=NOW + timedelta(days=1))
        y = replace(x, due=NOW + timedelta(days=10))
        self.assertNotEqual(evaluate(base_scans(), [x], ["A"]).fingerprint,
                            evaluate(base_scans(), [y], ["A"]).fingerprint)

    def test_no_remote_receipt_inferred(self):
        x = Obligation("x", "A", "cards", "Synthetic", state="turned_in", proof="local-file-only")
        self.assertIn("UNVERIFIED REMOTE RECEIPT", evaluate(base_scans(), [x], ["A"]).reasons[0])

    def test_dependency_drift_invalidate(self):
        upstream = Obligation("u", "A", "materials", "Rubric version", changed="v2")
        draft = Obligation("d", "A", "cards", "Prepared draft", changed="v1", depends_on=("u",))
        self.assertTrue(any("DEPENDENCY DRIFT" in r for r in evaluate(base_scans(), [upstream,draft], ["A"]).reasons))

    def test_positive_control_detects_broken_extractor(self):
        self.assertTrue(shadow_canary(lambda rows: [r["id"] for r in rows if r["channel"] == "stream"]))
        self.assertFalse(shadow_canary(lambda rows: [r["id"] for r in rows if r["channel"] == "cards"]))

    def test_quiet_only_within_scope(self):
        self.assertEqual(evaluate(base_scans(), [], ["A"]).label, "QUIET_WITHIN_SCOPE")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        courses, scans, tasks = baseline()
        v = evaluate(scans, tasks, courses)
        print(json.dumps({"fixture": "synthetic de-identified 8-course aggregates", "state": v.label,
                          "alerts": len(v.reasons), "unknown_channels": len(v.unsafe_channels),
                          "fingerprint": v.fingerprint, "sample_reasons": v.reasons[:5]}, indent=2))
    else:
        unittest.main(verbosity=2)
