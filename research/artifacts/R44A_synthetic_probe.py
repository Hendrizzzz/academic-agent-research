"""R44A: synthetic state/coverage/guardian boundary probe; no live LMS access."""
from dataclasses import dataclass
import unittest

CHANNELS = ("classwork", "stream", "attachments", "submission_detail")

@dataclass(frozen=True)
class Evidence:
    channel: str
    task: str
    actionable: bool = False
    state: str = "unknown"
    owner: str = "individual"
    receipt: bool = False


def audit(scans, evidence, offline=False):
    """Toy decision model: accepts PRE-LABELED sources, does not extract text."""
    gaps = [channel for channel in CHANNELS if scans.get(channel) != "checked"]
    actions = sorted({e.task for e in evidence if e.actionable})
    by_task = {task: [e for e in evidence if e.task == task] for task in actions}
    output = {}
    for task, rows in by_task.items():
        states = {e.state for e in rows}
        if "missing" in states and ("submitted" in states or "graded" in states):
            state = "disputed-check-detail"
        elif any(e.owner == "group_only" for e in rows) and not any(e.receipt for e in rows):
            state = "needs-group-owner-proof"
        elif any(e.receipt and e.state == "submitted" for e in rows):
            state = "server-confirmed"
        elif "queued" in states:
            state = "pending-sync-not-submitted"
        else:
            state = "open-or-unverified"
        output[task] = state
    return {"tasks": output, "coverage": "incomplete" if gaps or offline else "scanned",
            "gaps": gaps, "last_sync_fresh": not offline}


def guardian_digest(audit_result, explicit_consent=False, permitted=False):
    if not (explicit_consent and permitted):
        return {"access": "off"}
    # No titles, grades, teacher identities, attachments or raw instruction excerpts.
    return {"access": "limited", "items_requiring_attention": sum(
        value != "server-confirmed" for value in audit_result["tasks"].values()),
        "coverage": audit_result["coverage"]}


class R44ATests(unittest.TestCase):
    def setUp(self):
        self.checked = {c: "checked" for c in CHANNELS}

    def test_stream_only_is_actionable(self):
        x = audit(self.checked, [Evidence("stream", "stream-essay", True)])
        self.assertIn("stream-essay", x["tasks"])

    def test_pdf_not_read_is_coverage_debt(self):
        scan = dict(self.checked, attachments="blocked")
        self.assertEqual(audit(scan, [])["coverage"], "incomplete")

    def test_conflicting_source_status_is_not_completed(self):
        x = audit(self.checked, [Evidence("classwork", "exam", True, "missing"),
                                 Evidence("submission_detail", "exam", True, "graded")])
        self.assertEqual(x["tasks"]["exam"], "disputed-check-detail")

    def test_group_only_is_not_personal_submission(self):
        x = audit(self.checked, [Evidence("classwork", "group", True, owner="group_only")])
        self.assertEqual(x["tasks"]["group"], "needs-group-owner-proof")

    def test_offline_action_is_not_submission(self):
        x = audit(self.checked, [Evidence("classwork", "upload", True, "queued")], offline=True)
        self.assertEqual(x["tasks"]["upload"], "pending-sync-not-submitted")
        self.assertFalse(x["last_sync_fresh"])

    def test_server_receipt_changes_state(self):
        x = audit(self.checked, [Evidence("submission_detail", "upload", True, "submitted", receipt=True)])
        self.assertEqual(x["tasks"]["upload"], "server-confirmed")

    def test_parent_has_no_implicit_access(self):
        x = audit(self.checked, [Evidence("stream", "personal-reflection", True)])
        self.assertEqual(guardian_digest(x), {"access": "off"})

    def test_parent_consent_is_coarse_and_hides_titles(self):
        x = audit(self.checked, [Evidence("stream", "personal-reflection", True)])
        v = guardian_digest(x, explicit_consent=True, permitted=True)
        self.assertEqual(v["items_requiring_attention"], 1)
        self.assertNotIn("personal-reflection", str(v))

    def test_stale_source_cannot_trigger_all_clear(self):
        x = audit(dict(self.checked, stream="stale"), [])
        self.assertEqual(x["coverage"], "incomplete")

    def test_network_down_cannot_trigger_fresh_claim(self):
        self.assertEqual(audit(self.checked, [], offline=True)["coverage"], "incomplete")

if __name__ == "__main__":
    unittest.main(verbosity=2)
