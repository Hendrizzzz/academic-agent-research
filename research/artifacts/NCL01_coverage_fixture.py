#!/usr/bin/env python3
"""NCL01: offline, synthetic, eight-course source coverage and fault injection.

No network, account credentials, school links, or third-party dependencies.
Run: python3 NCL01_coverage_fixture.py       # JSON demonstration
     python3 NCL01_coverage_fixture.py --test # unittest assertions
Counts mirror a dated, sanitized scenario; all individual records are invented.
This checks extraction *protocol*, not live Google Classroom or model understanding.
"""
import argparse
import json
import unittest
from collections import defaultdict

COURSES = {"C01": 0, "C02": 3, "C03": 20, "C04": 2,
           "C05": 9, "C06": 5, "C07": 9, "C08": 0}
MISSING = {"C03": 8, "C04": 2, "C05": 2, "C06": 1, "C07": 3}
CHANNELS = ("coursework", "announcements", "materials", "comments",
            "submissions", "attachments", "external")


def pagify(items, page_size=6):
    """Simulate list endpoints with explicit page tokens and stable page keys."""
    return {str(i // page_size): {"items": items[i:i + page_size],
            "nextPageToken": str(i // page_size + 1) if i + page_size < len(items) else ""}
            for i in range(0, len(items) or 1, page_size)}


def build_synthetic_feeds():
    feeds = {}
    for course, count in COURSES.items():
        works = []
        for n in range(1, count + 1):
            wid = f"{course}-W{n:02d}"
            works.append({"id": wid, "kind": "formal", "label": f"Synthetic work {n}",
                          "due": None if wid == "C06-W01" else "2027-02-15",
                          "updated": "2027-01-11", "source": f"coursework:{wid}"})
        submissions = [{"work_id": w["id"], "state": (
                       "MISSING" if n < MISSING.get(course, 0) else "TURNED_IN")}
                       for n, w in enumerate(works)]
        if course == "C05":
            submissions[0]["state"] = "GRADED"
            submissions[0]["todo_preview"] = "NOT_TURNED_IN"  # contradiction
        if course == "C07":
            submissions[0]["state"] = "TURNED_IN"
            submissions[0]["student_attachment"] = False
            submissions[0]["teammate_upload_reported"] = True  # not direct proof
        announcements, materials, comments, attachments, external = [], [], [], [], []
        if course == "C07":
            announcements += [
                {"id": "C07-A1", "kind": "actionable", "obligation_id": "C07-ESSAY",
                 "label": "One-page topical essay; external originality-check upload",
                 "due": "2027-03-10", "source": "stream:C07-A1"},
                {"id": "C07-A2", "kind": "notice", "label": "Project presentation sequence may change"}]
            comments.append({"id": "C07-CO1", "kind": "amendment", "target": "C07-W03",
                             "label": "Add deployment considerations", "source": "comment:C07-CO1"})
        if course == "C05":
            materials.append({"id": "C05-M1", "kind": "linked_pdf", "ref": "file:synthetic-1",
                              "label": "Project guide", "source": "material:C05-M1"})
            attachments.append({"id": "file:synthetic-1", "kind": "pdf", "milestones": [
                {"id": "C05-MS1", "label": "Proposal approval before implementation"},
                {"id": "C05-MS2", "label": "Mid-project research sections"},
                {"id": "C05-MS3", "label": "Prototype and final defense"}]})
            comments.append({"id": "C05-CO1", "kind": "amendment", "target": "C05-W02",
                             "label": "Revised quiz date", "source": "comment:C05-CO1"})
        if course == "C04":
            announcements.append({"id": "C04-A1", "kind": "amendment", "target": "C04-W01",
                                  "label": "New presentation slot timing", "source": "stream:C04-A1"})
        if course == "C06":
            external.append({"id": "C06-EX1", "kind": "form", "target": "C06-W01",
                             "label": "Off-platform quiz form", "source": "external:C06-EX1"})
        if course == "C02":
            # Same obligation appears twice; this must NOT make a second task.
            announcements.append({"id": "C02-A1", "kind": "reminder", "obligation_id": "C02-W01",
                                  "label": "Reminder about synthetic work 1", "source": "stream:C02-A1"})
        feeds[course] = {"coursework": pagify(works),
                         "announcements": pagify(announcements),
                         "materials": pagify(materials),
                         "comments": pagify(comments),
                         "submissions": pagify(submissions),
                         "attachments": {a["id"]: a for a in attachments},
                         "external": {e["id"]: e for e in external}}
    return feeds


def collect_pages(pages, fault=None):
    """Exhaust nextPageToken; reject missing pages and repeated tokens."""
    token, seen, output = "0", set(), []
    while True:
        if token in seen:
            raise ValueError("pagination-cycle")
        seen.add(token)
        if fault == "drop_page" and token == "1":
            raise ValueError("missing-page")
        response = pages.get(token)
        if response is None:
            raise ValueError("missing-page")
        output.extend(response["items"])
        token = response.get("nextPageToken", "")
        if fault == "token_cycle" and token == "":
            token = "0"
        if not token:
            return output


def audit(faults=(), pdf_witness=False, comments_complete=False, form_witness=False):
    """Return provenance-aware tasks, source coverage, and non-conflated status conflicts."""
    faults = set(faults)
    feeds = build_synthetic_feeds()
    tasks = {}
    coverage = defaultdict(dict)
    conflicts, flags = [], []

    def attach(task_id, typ, label, source, due=None):
        if task_id not in tasks:
            tasks[task_id] = {"type": typ, "label": label, "due": due, "sources": []}
        if source not in tasks[task_id]["sources"]:
            tasks[task_id]["sources"].append(source)

    for course, streams in feeds.items():
        gathered = {}
        for channel in ("coursework", "announcements", "materials", "comments", "submissions"):
            if channel == "announcements" and "skip_stream" in faults:
                coverage[course][channel] = "not_scanned"
                gathered[channel] = []
                continue
            if channel == "comments" and not comments_complete:
                coverage[course][channel] = "partial_browser_view"
            elif channel == "comments" and "comment_denied" in faults:
                coverage[course][channel] = "denied"
                gathered[channel] = []
                continue
            try:
                fault = None
                if channel == "coursework" and course == "C03" and "drop_page" in faults:
                    fault = "drop_page"
                if channel == "coursework" and course == "C03" and "token_cycle" in faults:
                    fault = "token_cycle"
                gathered[channel] = collect_pages(streams[channel], fault)
                coverage[course].setdefault(channel, "exhausted")
            except ValueError as e:
                coverage[course][channel] = str(e)
                gathered[channel] = []  # fail closed; no partial page claimed complete
        for work in gathered["coursework"]:
            attach(work["id"], "formal", work["label"], work["source"], work["due"])
        for post in gathered["announcements"]:
            if post["kind"] in ("actionable", "reminder"):
                attach(post["obligation_id"], "informal" if post["kind"] == "actionable" else "formal",
                       post["label"], post["source"], post.get("due"))
            elif post["kind"] == "amendment":
                attach(post["target"], "formal", post["label"], post["source"])
        for c in gathered["comments"]:
            if c["kind"] == "amendment":
                attach(c["target"], "formal", c["label"], c["source"])
        for material in gathered["materials"]:
            if material["kind"] == "linked_pdf":
                file = streams["attachments"].get(material["ref"])
                if pdf_witness and "drive_404" not in faults and file:
                    for m in file["milestones"]:
                        attach(m["id"], "milestone", m["label"], material["source"] + "/" + file["id"])
                else:
                    coverage[course]["attachments"] = "blocked_linked_pdf"
                    flags.append(f"{course}: linked PDF unreadable; hidden milestones possible")
        coverage[course].setdefault("attachments", "exhausted_no_unread_links")
        for sub in gathered["submissions"]:
            sid = sub["work_id"]
            if sid in tasks:
                tasks[sid]["submission_state"] = sub["state"]
            if sub.get("todo_preview") and sub["todo_preview"] != sub["state"]:
                conflicts.append({"work_id": sid, "detailed_state": sub["state"],
                                  "todo_preview": sub["todo_preview"], "resolution": "retain_both_use_detailed"})
            if sub.get("teammate_upload_reported"):
                flags.append(f"{sid}: reported teammate upload is not student attachment proof")
        if streams["external"] and not form_witness:
            coverage[course]["external"] = "unverified_off_platform"
            flags.append(f"{course}: external form destination unverified")
        else:
            coverage[course]["external"] = "exhausted_or_witnessed"
    required_issues = [{"course": c, "channel": ch, "state": state}
                       for c in COURSES for ch in CHANNELS
                       if (state := coverage[c][ch]) not in ("exhausted", "exhausted_no_unread_links",
                                                            "exhausted_or_witnessed")]
    return {"formal_tasks": sum(t["type"] == "formal" for t in tasks.values()),
            "informal_tasks": sum(t["type"] == "informal" for t in tasks.values()),
            "missing_states": sum(t.get("submission_state") == "MISSING" for t in tasks.values()),
            "milestones": sum(t["type"] == "milestone" for t in tasks.values()),
            "undated": [k for k, v in tasks.items() if v["type"] == "formal" and v["due"] is None],
            "coverage": dict(coverage), "active_modeled_sources_exhausted": not required_issues,
            "coverage_debt": required_issues,
            "status_conflicts": conflicts, "flags": flags,
            "archived": {"listed": 47, "deep_scanned": 1, "unscanned": 46,
                         "historical_coverage": "partial"},
            "gmail": {"scope": "two previously scoped searches", "result": "no_matching_mail",
                      "asserts_notification_absence": False},
            "tasks": tasks}


class ProtocolTests(unittest.TestCase):
    def test_baseline_reports_coverage_debt_not_fake_all_clear(self):
        r = audit()
        self.assertEqual((r["formal_tasks"], r["informal_tasks"], r["milestones"]), (48, 1, 0))
        self.assertFalse(r["active_modeled_sources_exhausted"])
        self.assertIn("blocked_linked_pdf", {d["state"] for d in r["coverage_debt"]})
        self.assertEqual(r["archived"]["unscanned"], 46)

    def test_all_synthetic_feeds_witnessed(self):
        r = audit(pdf_witness=True, comments_complete=True, form_witness=True)
        self.assertEqual((r["formal_tasks"], r["informal_tasks"], r["milestones"], r["missing_states"]), (48, 1, 3, 14))
        self.assertTrue(r["active_modeled_sources_exhausted"])
        self.assertEqual(len(r["status_conflicts"]), 1)
        self.assertEqual(r["status_conflicts"][0]["detailed_state"], "GRADED")
        self.assertIn("C06-W01", r["undated"])
        self.assertEqual(len(r["tasks"]["C02-W01"]["sources"]), 2)

    def test_missing_coursework_page_fails_closed(self):
        r = audit(faults=["drop_page"], pdf_witness=True, comments_complete=True, form_witness=True)
        self.assertEqual(r["coverage"]["C03"]["coursework"], "missing-page")
        self.assertLess(r["formal_tasks"], 48)
        self.assertFalse(r["active_modeled_sources_exhausted"])

    def test_cycle_does_not_hang_or_certify(self):
        r = audit(faults=["token_cycle"], pdf_witness=True, comments_complete=True, form_witness=True)
        self.assertEqual(r["coverage"]["C03"]["coursework"], "pagination-cycle")
        self.assertFalse(r["active_modeled_sources_exhausted"])

    def test_stream_omission_hides_essay_but_surfaces_debt(self):
        r = audit(faults=["skip_stream"], pdf_witness=True, comments_complete=True, form_witness=True)
        self.assertEqual(r["informal_tasks"], 0)
        self.assertEqual(r["coverage"]["C07"]["announcements"], "not_scanned")
        self.assertFalse(r["active_modeled_sources_exhausted"])

    def test_drive_denial_blocks_pdf_milestones(self):
        r = audit(faults=["drive_404"], pdf_witness=True, comments_complete=True, form_witness=True)
        self.assertEqual(r["milestones"], 0)
        self.assertEqual(r["coverage"]["C05"]["attachments"], "blocked_linked_pdf")
        self.assertFalse(r["active_modeled_sources_exhausted"])

    def test_comments_unloaded_is_visible_debt(self):
        r = audit(pdf_witness=True, comments_complete=False, form_witness=True)
        self.assertEqual(r["coverage"]["C05"]["comments"], "partial_browser_view")
        self.assertFalse(r["active_modeled_sources_exhausted"])

    def test_external_form_not_verifiably_done(self):
        r = audit(pdf_witness=True, comments_complete=True, form_witness=False)
        self.assertEqual(r["coverage"]["C06"]["external"], "unverified_off_platform")
        self.assertFalse(r["active_modeled_sources_exhausted"])
        self.assertNotIn("SUBMITTED", str(r["tasks"]["C06-W01"]))

    def test_submission_not_equivalent_to_teammate_attachment(self):
        r = audit(pdf_witness=True, comments_complete=True, form_witness=True)
        self.assertEqual(r["tasks"]["C07-W01"]["submission_state"], "TURNED_IN")
        self.assertTrue(any("not student attachment proof" in flag for flag in r["flags"]))

    def test_gmail_empty_is_not_global_negative_proof(self):
        self.assertFalse(audit()["gmail"]["asserts_notification_absence"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        unittest.main(argv=[__file__], verbosity=2)
    else:
        result = audit()
        print(json.dumps({k: v for k, v in result.items() if k not in ("tasks", "coverage")}, indent=2))
