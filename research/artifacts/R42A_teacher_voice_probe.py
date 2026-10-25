"""R42A synthetic teacher-voice reconciliation probe; no LMS credentials or network.
Run: python R42A_teacher_voice_probe.py
Inputs deliberately use human-labeled claims: this tests reconciliation, not NLP.
"""
import hashlib
import json
import unittest


def digest(claim):
    """Hash material facts, excluding volatile API timestamps."""
    value = {k: v for k, v in claim.items() if k not in ("updateTime", "seen_at")}
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def reconcile(records, coverage, earlier=()):
    """Return corroborated cards, provisional Stream tasks, conflicts, and gaps."""
    prior = {r["id"]: digest(r) for r in earlier}
    cards = {r["id"]: r for r in records if r["channel"] == "coursework"}
    candidates = []
    conflicts = []
    changes = []
    for record in records:
        channel, rid = record["channel"], record["id"]
        if rid in prior and prior[rid] != digest(record):
            changes.append(rid)
        if channel == "announcement" and record.get("actionable"):
            candidates.append({"id": rid, "status": "unverified_noncard_task"})
        if channel == "comment" and record.get("target") in cards:
            card = cards[record["target"]]
            if record.get("due") and record["due"] != card.get("due"):
                conflicts.append({"target": card["id"], "source": rid,
                                  "dates": sorted([card["due"], record["due"]])})
    gaps = sorted(ch for ch, status in coverage.items() if status != "checked")
    return {"formal_count": len(cards), "noncard": candidates,
            "conflicts": conflicts, "changed": changes,
            "coverage_gaps": gaps, "all_clear": not (candidates or conflicts or gaps)}


class SyntheticCases(unittest.TestCase):
    def setUp(self):
        self.card = {"id": "cw1", "channel": "coursework", "due": "2026-10-29",
                     "updateTime": "2026-10-25T01:00:00Z"}
        self.post = {"id": "post1", "channel": "announcement", "actionable": True,
                     "text": "Write a page; upload to external portal 2026-10-30"}
        self.ok = {"coursework": "checked", "announcements": "checked",
                   "comments": "checked", "materials": "checked"}

    def test_stream_only_instruction_not_formal_card(self):
        r = reconcile([self.card, self.post], self.ok)
        self.assertEqual(r["formal_count"], 1)
        self.assertEqual(r["noncard"][0]["status"], "unverified_noncard_task")
        self.assertFalse(r["all_clear"])

    def test_comment_overrides_create_conflict_not_silent_change(self):
        c = {"id": "reply1", "channel": "comment", "target": "cw1", "due": "2026-10-31"}
        r = reconcile([self.card, c], self.ok)
        self.assertEqual(r["conflicts"][0]["dates"], ["2026-10-29", "2026-10-31"])

    def test_unreachable_pdf_and_unreadable_comments_block_all_clear(self):
        coverage = dict(self.ok, comments="unsupported", materials="permission_denied")
        r = reconcile([self.card], coverage)
        self.assertEqual(r["coverage_gaps"], ["comments", "materials"])
        self.assertFalse(r["all_clear"])

    def test_timestamp_bump_is_not_content_change(self):
        newer = dict(self.card, updateTime="2026-10-25T02:00:00Z")
        self.assertEqual(reconcile([newer], self.ok, [self.card])["changed"], [])

    def test_rubric_clause_change_invalidates_cached_check(self):
        old = {"id": "rub1", "channel": "rubric", "criteria": ["cite 2 sources"]}
        new = dict(old, criteria=["cite 3 sources"])
        self.assertEqual(reconcile([new], self.ok, [old])["changed"], ["rub1"])

    def test_unmodified_formal_work_has_no_extra_task(self):
        result = reconcile([self.card], self.ok)
        self.assertEqual(result["noncard"], [])
        self.assertTrue(result["all_clear"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
