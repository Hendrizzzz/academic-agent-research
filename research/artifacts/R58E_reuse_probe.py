#!/usr/bin/env python3
"""R58E offline/synthetic comparison; no LMS login, real student data or paid model.
Run: python research/artifacts/R58E_reuse_probe.py
"""
import hashlib
import unittest

def fixture():
    cards = [
        {"id": f"card-{i:02}", "course": f"Course {((i-1)%8)+1}",
         "channel": "coursework", "title": f"Formal task {i:02}",
         "todo_state": "missing" if i <= 14 else "assigned",
         "detail_state": "turned_in" if i == 1 else None,
         "group_uploader": "another_member" if i == 2 else None}
        for i in range(1, 49)
    ]
    return {
        "coursework": cards,
        "announcements": [
            {"id": "stream-only", "channel": "announcements",
             "title": "One-page essay mentioned only in a post"}
        ],
        "pdf_milestones": [
            {"id": "pdf-stage", "channel": "pdf",
             "title": "Project future stage inside a PDF",
             "requirements": "Submit staged prototype after peer review."}
        ],
        "coverage": {
            "coursework": {"state": "complete", "records": 48},
            "announcements": {"state": "complete", "records": 1},
            "pdf": {"state": "partial", "records": 1},
            "linked_drive": {"state": "blocked", "records": 0}
        }
    }

def baseline(data):
    """Conventional formal-card-only todo."""
    items = [{"id": c["id"], "status": c["todo_state"]}
             for c in data["coursework"]]
    return {"items": items,
            "all_clear": not any(c["todo_state"] == "missing"
                                 for c in data["coursework"])}

def status(card):
    if card["detail_state"] and card["detail_state"] != card["todo_state"]:
        return "conflict_verify_on_lms"
    if card["group_uploader"]:
        return "team_receipt_needed"
    return card["todo_state"]

def audit(data):
    """Source-aware UI contract, not an API client or semantic-extraction model."""
    items, seen = [], set()
    for channel in ("coursework", "announcements", "pdf_milestones"):
        for entry in data[channel]:
            assert entry["id"] not in seen, "synthetic IDs must be unique"
            seen.add(entry["id"])
            items.append({"id": entry["id"], "channel": entry["channel"],
                          "status": status(entry) if channel == "coursework"
                              else "candidate_needs_source_verification"})
    holes = [k for k, v in data["coverage"].items()
             if v["state"] != "complete"]
    needs = {"missing", "conflict_verify_on_lms", "team_receipt_needed",
             "candidate_needs_source_verification"}
    return {"items": items, "holes": holes,
            "all_clear": not holes and not any(i["status"] in needs for i in items)}

def fingerprint(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def dirty_dependencies(old, new):
    return ["project-outline"] if fingerprint(old) != fingerprint(new) else []

class SyntheticTests(unittest.TestCase):
    def setUp(self):
        self.d = fixture()
    def test_48_formal_14_missing_eight_courses(self):
        self.assertEqual(len(self.d["coursework"]), 48)
        self.assertEqual(sum(c["todo_state"] == "missing"
                             for c in self.d["coursework"]), 14)
        self.assertEqual(len({c["course"] for c in self.d["coursework"]}), 8)
    def test_naive_omits_post_and_pdf(self):
        got = baseline(self.d)
        self.assertEqual(len(got["items"]), 48)
        self.assertFalse(any(x["id"] in {"stream-only", "pdf-stage"}
                             for x in got["items"]))
    def test_hybrid_includes_noncard_candidates_with_provenance(self):
        got = audit(self.d)
        self.assertEqual(len(got["items"]), 50)
        self.assertEqual({x["channel"] for x in got["items"]
                          if x["id"] in {"stream-only", "pdf-stage"}},
                         {"announcements", "pdf"})
    def test_todo_conflict_requires_verification(self):
        x = {v["id"]: v["status"] for v in audit(self.d)["items"]}
        self.assertEqual(x["card-01"], "conflict_verify_on_lms")
    def test_group_only_upload_not_personal_missing(self):
        x = {v["id"]: v["status"] for v in audit(self.d)["items"]}
        self.assertEqual(x["card-02"], "team_receipt_needed")
    def test_blocked_feed_never_promises_empty(self):
        self.assertIn("linked_drive", audit(self.d)["holes"])
        self.assertFalse(audit(self.d)["all_clear"])
        d = {k: [] if isinstance(v, list) else v for k, v in self.d.items()}
        d["coverage"] = {k: {"state": "complete", "records": 0}
                         for k in self.d["coverage"]}
        d["coverage"]["linked_drive"]["state"] = "blocked"
        self.assertTrue(baseline(d)["all_clear"])
        self.assertFalse(audit(d)["all_clear"])
    def test_idempotent_repoll_and_changed_pdf(self):
        req = self.d["pdf_milestones"][0]["requirements"]
        self.assertEqual(dirty_dependencies(req, req), [])
        self.assertEqual(dirty_dependencies(req, req + " Revised rubric."),
                         ["project-outline"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
