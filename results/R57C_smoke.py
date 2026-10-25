"""R57C offline evidence-reconciliation smoke test. Synthetic, not an LMS connector.
Run: python3 R57C_smoke.py
"""
from collections import defaultdict
import json
import unittest


def fixture():
    """Anonymous 8-course/48-card shape; NOT the student's real data."""
    data = [
        dict(course=f"course-{i % 8 + 1}", key=f"formal-{i:02}",
             origin="classwork", status="MISSING" if i < 14 else "ASSIGNED",
             kind="formal") for i in range(48)
    ]
    data += [
        dict(course="course-1", key="formal-00", origin="detail", status="TURNED_IN", kind="formal"),
        dict(course="course-7", key="stream-essay", origin="announcement", kind="potential_task"),
        dict(course="course-6", key="pdf-phase", origin="pdf", kind="potential_milestone"),
        dict(course="course-5", key="formal-20", origin="teacher_note", kind="group_one_uploader"),
        dict(course="course-2", key="formal-21", origin="external_form", kind="requires_external_receipt"),
    ]
    return data


def reconcile(observations):
    by_key = defaultdict(list)
    for row in observations:
        by_key[(row["course"], row["key"])].append(row)
    out = []
    for (course, key), rows in sorted(by_key.items()):
        statuses = {r.get("status") for r in rows if r.get("status")}
        kinds = {r["kind"] for r in rows}
        origin = sorted({r["origin"] for r in rows})
        # Deliberately never assert submission from missing/assigned/todo labels.
        # An independently checked, task-specific official receipt is required.
        receipts = [r for r in rows if r.get("verified_receipt") is True]
        if len(statuses) > 1:
            decision = "CONFLICT_REVIEW"
        elif "potential_task" in kinds or "potential_milestone" in kinds:
            decision = "CANDIDATE_REVIEW"
        elif "group_one_uploader" in kinds or "requires_external_receipt" in kinds:
            decision = "OWNERSHIP_OR_EXTERNAL_REVIEW"
        elif receipts and statuses == {"TURNED_IN"}:
            decision = "SUBMITTED_VERIFIED"
        elif statuses == {"MISSING"}:
            decision = "MISSING_DISPLAYED_NOT_PROVEN"
        else:
            decision = "OPEN_OR_UNKNOWN"
        out.append(dict(course=course, key=key, decision=decision, origins=origin))
    return out


class SmokeTests(unittest.TestCase):
    def setUp(self):
        self.rows = fixture()
        self.items = reconcile(self.rows)

    def test_shape(self):
        self.assertEqual(sum(r["kind"] == "formal" and r["origin"] == "classwork" for r in self.rows), 48)
        self.assertEqual(len({r["course"] for r in self.rows}), 8)
        self.assertEqual(sum(r.get("status") == "MISSING" for r in self.rows), 14)

    def test_hidden_and_pdf_are_candidates(self):
        self.assertEqual(sum(x["decision"] == "CANDIDATE_REVIEW" for x in self.items), 2)

    def test_status_conflict_never_marked_done(self):
        x = next(x for x in self.items if x["key"] == "formal-00")
        self.assertEqual(x["decision"], "CONFLICT_REVIEW")

    def test_group_and_external_need_owner_or_receipt(self):
        self.assertEqual(sum(x["decision"] == "OWNERSHIP_OR_EXTERNAL_REVIEW" for x in self.items), 2)

    def test_no_unverified_submission(self):
        self.assertFalse(any(x["decision"] == "SUBMITTED_VERIFIED" for x in self.items))

    def test_receipt_only_for_matching_task(self):
        rows = [dict(course="c", key="a", kind="formal", origin="detail", status="TURNED_IN", verified_receipt=True),
                dict(course="c", key="b", kind="formal", origin="detail", status="TURNED_IN")]
        result = reconcile(rows)
        self.assertEqual([r["decision"] for r in result], ["SUBMITTED_VERIFIED", "OPEN_OR_UNKNOWN"])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SmokeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    counts = defaultdict(int)
    for x in reconcile(fixture()):
        counts[x["decision"]] += 1
    print("SYNTHETIC_AUDIT", json.dumps(dict(counts), sort_keys=True))
    raise SystemExit(not result.wasSuccessful())
