#!/usr/bin/env python3
"""R43C synthetic, offline cross-LMS evidence/coverage test. Python 3.9+, stdlib only.

Run: python R43C_tournament.py --test
     python R43C_tournament.py --demo
No school accounts, LMS endpoints, network or subscriptions used.
"""
from __future__ import annotations
import argparse
import json
import unittest
from collections import Counter, defaultdict

# These are DEMONSTRATION records, not observed records or LMS API response shapes.
CHANNELS = {
    "canvas": ("assignments", "modules", "announcements", "calendar", "submissions"),
    "moodle": ("timeline", "course_activities", "forums", "calendar", "submissions"),
    "teams": ("assignments", "classwork", "channel_posts", "files", "submissions"),
    "blackboard": ("activity_stream", "course_content", "announcements", "calendar", "gradebook"),
    "schoology": ("assignments", "updates", "course_materials", "calendar", "submissions"),
    "classroom": ("classwork", "stream", "comments", "attachments", "student_work"),
}


def evidence(provider, course, object_id, channel, title, *, due=None, status="assigned", receipt=False):
    assert provider in CHANNELS and channel in CHANNELS[provider]
    return dict(provider=provider, course=course, object_id=object_id,
                channel=channel, title=title, due=due, status=status,
                receipt=receipt, synthetic=True)


def audit(records, coverage):
    """Never equate an unchecked channel with an empty one; no title-based merging."""
    groups = defaultdict(list)
    for r in records:
        assert r["synthetic"] is True
        groups[(r["provider"], r["course"], r["object_id"])].append(r)
    tasks = []
    for (provider, course, oid), rows in sorted(groups.items()):
        # 'submitted' in metadata without receipt cannot become a confirmed hand-in.
        states = sorted({r["status"] for r in rows})
        dues = sorted({r["due"] for r in rows if r["due"]})
        channels = sorted({r["channel"] for r in rows})
        confirmed = any(r["receipt"] and r["status"] == "submitted" for r in rows)
        tasks.append(dict(provider=provider, course=course, object_id=oid,
            title=rows[0]["title"], channels=channels, dates=dues,
            conflict=len(dues)>1 or len(states)>1,
            status="verified_submitted" if confirmed else (
                "disputed" if len(states)>1 else ("unverified_"+states[0] if states[0]=="submitted" else states[0])),
            source_count=len(rows), undated=not dues))
    coverage_report = {}
    for provider, required in CHANNELS.items():
        observations = coverage.get(provider, {})
        bad = {ch: observations.get(ch, "not_checked") for ch in required
               if observations.get(ch) != "checked"}
        coverage_report[provider] = {
            "complete": not bad,
            "gaps": bad,
            "checked": sum(observations.get(ch)=="checked" for ch in required),
            "total": len(required),
        }
    return {"tasks": tasks, "coverage": coverage_report,
            "unresolved": sum(t["conflict"] for t in tasks),
            "verified_handins": sum(t["status"]=="verified_submitted" for t in tasks)}


def fixture():
    data = [
        evidence("canvas", "C1", "a1", "assignments", "Write analysis", due="2026-11-01", status="assigned"),
        evidence("canvas", "C1", "a2", "announcements", "Prepare presentation"),
        evidence("moodle", "M1", "m1", "timeline", "Quiz", due="2026-11-02"),
        evidence("moodle", "M1", "m2", "course_activities", "Forum contribution"),
        evidence("teams", "T1", "t1", "assignments", "Upload group file", status="submitted"),
        evidence("blackboard", "B1", "b1", "activity_stream", "Exam", status="missing"),
        evidence("blackboard", "B1", "b1", "gradebook", "Exam", status="submitted", receipt=True),
        evidence("schoology", "S1", "s1", "updates", "Bring physical project"),
    ]
    # Synthetic analog of the count-based, de-identified Classroom baseline.
    for n in range(48):
        data.append(evidence("classroom", "CL", f"formal-{n}", "classwork",
                        f"Formal work {n}", due="2026-11-03" if n % 3 else None,
                        status="missing" if n < 14 else "assigned"))
    data.append(evidence("classroom", "CL", "stream-only", "stream", "Extra essay"))
    data.append(evidence("classroom", "CL", "formal-14", "student_work", "Formal work 14", status="submitted", receipt=True))
    data.append(evidence("classroom", "CL", "formal-14", "classwork", "Formal work 14", status="missing"))
    coverage = {p: {ch:"checked" for ch in CHANNELS[p]} for p in CHANNELS}
    coverage["canvas"]["modules"] = "not_checked"
    coverage["moodle"]["forums"] = "not_checked"
    coverage["teams"]["files"] = "permission_denied"
    coverage["blackboard"]["announcements"] = "stale"
    coverage["schoology"]["assignments"] = "auth_401"
    coverage["classroom"]["attachments"] = "permission_denied"
    return data, coverage


class TestEvidenceRules(unittest.TestCase):
    def setUp(self):
        self.report = audit(*fixture())
        self.tasks = self.report["tasks"]

    def one(self, provider, oid):
        return next(t for t in self.tasks if t["provider"]==provider and t["object_id"]==oid)

    def test_baseline_48_plus_hidden_stream(self):
        self.assertEqual(sum(t["provider"]=="classroom" for t in self.tasks), 49)
        self.assertEqual(sum(t["provider"]=="classroom" and t["status"]=="missing" for t in self.tasks),14)

    def test_announcement_survives_without_assignment_card(self):
        self.assertTrue(self.one("canvas", "a2")["undated"])

    def test_moodle_course_item_survives_without_timeline_date(self):
        self.assertEqual(self.one("moodle", "m2")["channels"],["course_activities"])

    def test_teams_ui_submit_not_receipt(self):
        self.assertEqual(self.one("teams", "t1")["status"],"unverified_submitted")

    def test_blackboard_conflict_does_not_disappear(self):
        self.assertTrue(self.one("blackboard", "b1")["conflict"])

    def test_classroom_conflict_preserves_both_channels(self):
        self.assertEqual(self.one("classroom", "formal-14")["source_count"],3)
        self.assertTrue(self.one("classroom", "formal-14")["conflict"])

    def test_all_incomplete_sources_are_explicit(self):
        self.assertEqual(len([p for p in self.report["coverage"].values() if not p["complete"]]), 6)
        self.assertEqual(self.report["coverage"]["schoology"]["gaps"], {"assignments":"auth_401"})

    def test_title_collision_not_merged(self):
        a=evidence("canvas","C","id1","assignments","Report")
        b=evidence("canvas","C","id2","announcements","Report")
        self.assertEqual(len(audit([a,b],{})["tasks"]),2)

    def test_conflicting_due_dates_flagged(self):
        a=evidence("moodle","M","id1","calendar","Task",due="2026-11-01")
        b=evidence("moodle","M","id1","course_activities","Task",due="2026-11-02")
        self.assertTrue(audit([a,b],{})["tasks"][0]["conflict"])

    def test_silent_empty_is_not_checked(self):
        self.assertFalse(audit([], {})["coverage"]["canvas"]["complete"])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test",action="store_true")
    parser.add_argument("--demo",action="store_true")
    args=parser.parse_args()
    if args.demo:
        report=audit(*fixture())
        print(json.dumps({"task_count":len(report["tasks"]),"unresolved":report["unresolved"],
                          "verified_handins":report["verified_handins"], "coverage":report["coverage"]},indent=2))
    else:
        unittest.main(argv=[__file__],verbosity=2)