#!/usr/bin/env python3
import unittest
from datetime import datetime, timezone

from NIN08_recovery_planner import WorkItem, plan
from NIN08_completion_gate import Evidence, evaluate


class RecoveryPlannerTests(unittest.TestCase):
    def test_incident_freezes_optional(self):
        now = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
        items = [
            WorkItem("a", "Required essay", "2026-10-25T01:30:00+00:00", 60, 5, 1.0, False),
            WorkItem("b", "Optional enrichment", "2026-10-26T12:00:00+00:00", 30, 1, 1.0, True),
        ]
        out = plan(items, now)
        self.assertTrue(out["freeze_optional"])
        self.assertEqual(out["actions"][0]["action"], "START_NOW_AND_REPLAN_DOWNSTREAM")
        self.assertTrue(any(x["action"] == "DEFER_OPTIONAL" for x in out["actions"]))

    def test_low_confidence_adds_buffer(self):
        now = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
        item = WorkItem("a", "Lab", "2026-10-25T05:00:00+00:00", 100, 3, 0.5, False)
        out = plan([item], now)
        self.assertEqual(out["actions"][0]["slack_min"], 75)


class CompletionGateTests(unittest.TestCase):
    def test_receipt_required_for_closed_loop(self):
        e = Evidence("x", True, True, False, {"rubric_checked": True}, 1.0)
        out = evaluate(e)
        self.assertEqual(out["state"], "SUBMITTED_UNCONFIRMED")
        self.assertFalse(out["can_close"])

    def test_all_checks_close(self):
        e = Evidence("x", True, True, True, {"rubric_checked": True}, 1.0)
        out = evaluate(e)
        self.assertEqual(out["state"], "CLOSED")
        self.assertTrue(out["can_close"])

    def test_low_confidence_becomes_exception(self):
        e = Evidence("x", True, True, True, {"rubric_checked": True}, 0.4)
        out = evaluate(e)
        self.assertEqual(out["state"], "EXCEPTION")


if __name__ == "__main__":
    unittest.main()
