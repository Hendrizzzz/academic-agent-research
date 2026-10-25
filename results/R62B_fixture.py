"""R62B synthetic, read-only ingestion contract tests. No credentials or student data.
Run: python3 results/R62B_fixture.py
"""
import unittest
from collections import defaultdict

FORMAL = {"coursework", "assignment", "quiz", "question"}
CUE = ("submit", "write", "prepare", "upload", "complete", "due")

def normalize(raw):
    required = ("lms", "account", "course", "source_id", "channel")
    for field in required:
        if not raw.get(field):
            raise ValueError(f"Missing scope: {field}")
    channel = raw["channel"]
    text = raw.get("text", "")
    return {
        "key": tuple(raw[k] for k in ("lms", "account", "course", "source_id")),
        "channel": channel,
        "formal": channel in FORMAL,
        "candidate": channel in FORMAL or any(x in text.lower() for x in CUE),
        "source_text": text,
        "due": raw.get("due"),  # Preserve None; don't infer from access/availability.
        "due_precision": raw.get("due_precision", "unknown"),
        "state": raw.get("state", "unknown"),
        "receipt": raw.get("receipt", False),
        "actor": raw.get("actor", "unknown"),
        "source_link": raw.get("source_link"),
    }

def reconcile(items):
    buckets = defaultdict(list)
    for item in items:
        buckets[item["key"]].append(item)
    output = []
    for key, group in buckets.items():
        states = {g["state"] for g in group if g["state"] != "unknown"}
        review = len(states) > 1 or any(g["actor"] == "group" for g in group)
        verified = any(g["state"] == "submitted" and g["receipt"] for g in group)
        output.append({
            "key": key,
            "candidate": any(g["candidate"] for g in group),
            "conflict": len(states) > 1,
            "needs_human_review": review,
            "verified_submitted": verified and not review,
        })
    return output

def coverage(checks):
    # A successful assignments endpoint says nothing about announcements, PDFs,
    # comments or external portals unless those were checked separately.
    blocked = [channel for channel, state in checks.items()
               if state != "checked"]
    return {"complete": not blocked, "unverified_channels": blocked}

def fixture(lms="classroom", account="school-a", course="course-1",
            source_id="item-1", channel="coursework", **extra):
    return normalize(dict(lms=lms, account=account, course=course,
                          source_id=source_id, channel=channel, **extra))

class IngestionContractTests(unittest.TestCase):
    def test_announcement_imperative_is_candidate_not_formal(self):
        x = fixture(channel="announcement", text="Write a reflection by Friday")
        self.assertTrue(x["candidate"])
        self.assertFalse(x["formal"])

    def test_pdf_milestone_is_not_automatically_formal(self):
        x = fixture(channel="pdf", text="Prepare demo for phase two",
                    due="2026-11-03", due_precision="date-only")
        self.assertTrue(x["candidate"])
        self.assertIsNone(x["source_link"])
        self.assertEqual(x["due_precision"], "date-only")

    def test_same_card_conflicting_views_are_disputed(self):
        a = fixture(state="missing")
        b = fixture(state="submitted", receipt=True)
        result = reconcile([a,b])[0]
        self.assertTrue(result["conflict"])
        self.assertFalse(result["verified_submitted"])

    def test_team_file_not_individual_submission_proof(self):
        result = reconcile([fixture(state="submitted", receipt=True,
                                   actor="group")])[0]
        self.assertTrue(result["needs_human_review"])
        self.assertFalse(result["verified_submitted"])

    def test_external_form_without_receipt_is_unverified(self):
        x = reconcile([fixture(channel="form", text="Complete the form",
                               state="submitted", receipt=False)])[0]
        self.assertFalse(x["verified_submitted"])

    def test_ics_success_is_not_full_coverage(self):
        out = coverage({"calendar_ics":"checked", "modules":"unchecked",
                        "announcements":"unchecked", "submissions":"unchecked"})
        self.assertFalse(out["complete"])
        self.assertEqual(len(out["unverified_channels"]),3)

    def test_permission_error_is_not_no_assignments(self):
        self.assertFalse(coverage({"assignments":"permission-denied"})["complete"])

    def test_cross_account_identifiers_do_not_merge(self):
        a=fixture(account="school-a")
        b=fixture(account="school-b")
        self.assertEqual(len(reconcile([a,b])),2)

    def test_teams_summary_null_instructions_remain_unknown(self):
        x=fixture(lms="teams", channel="assignment", text="", due=None)
        self.assertTrue(x["formal"])
        self.assertIsNone(x["due"])
        self.assertFalse(reconcile([x])[0]["verified_submitted"])

    def test_missing_source_scope_rejected(self):
        with self.assertRaises(ValueError):
            normalize({"lms":"canvas", "course":"c", "source_id":"1",
                       "channel":"assignment"})

if __name__ == "__main__":
    unittest.main(verbosity=2)
