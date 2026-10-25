"""R44B: deterministic, synthetic test of inaccessible-source/parent/offline decisions.

Run: python3 R44B_coverage_probe.py
No network, private data, packages or LMS credentials. NOT a usability test.
"""
from dataclasses import dataclass
from typing import Optional
import unittest


@dataclass(frozen=True)
class Source:
    channel: str
    scan: str  # checked | blocked | stale | not_checked


@dataclass(frozen=True)
class Task:
    label: str
    due: Optional[str]
    discovered_in: str
    completion: str  # pending | uploaded_by_peer | submitted_verified | uncertain
    evidence: Optional[str] = None
    private_student_note: Optional[str] = None


def status(sources: list[Source], tasks: list[Task], online: bool) -> dict:
    gaps = [s.channel for s in sources if s.scan != "checked"]
    ready = [t for t in tasks if t.completion == "submitted_verified"]
    uncertain = [t for t in tasks if t.completion != "submitted_verified"]
    # A blank worklist, offline session or missing source scan must NEVER imply all clear.
    all_clear = online and bool(sources) and not gaps and not uncertain
    return {
        "all_clear": all_clear,
        "source_gaps": gaps,
        "attention": [t.label for t in uncertain],
        "verified_submissions": [t.label for t in ready],
        "sync_label": "offline / cached" if not online else "online / checked status",
    }


def guardian_digest(tasks: list[Task], approved: bool) -> list[dict]:
    if not approved:
        return []
    # Guardian sees a deliberately small share, NEVER private work, grades or names.
    return [
        {"task": t.label, "deadline": t.due or "unspecified", "state": (
            "confirmed submitted" if t.completion == "submitted_verified" else "check with student")}
        for t in tasks
    ]


class TestR44B(unittest.TestCase):
    def setUp(self):
        self.sources = [Source("classwork", "checked"), Source("stream", "checked"), Source("pdf", "checked")]
        self.tasks = [Task("Example essay", "2026-10-30", "stream", "pending", "teacher post", "family situation")]

    def test_pending_prevents_all_clear(self):
        self.assertFalse(status(self.sources, self.tasks, True)["all_clear"])

    def test_stream_only_task_visible(self):
        self.assertEqual(status(self.sources, self.tasks, True)["attention"], ["Example essay"])

    def test_blocked_pdf_disallows_all_clear_with_no_tasks(self):
        s = [Source("classwork", "checked"), Source("pdf", "blocked")]
        self.assertFalse(status(s, [], True)["all_clear"])
        self.assertEqual(status(s, [], True)["source_gaps"], ["pdf"])

    def test_stale_source_disallows_all_clear(self):
        self.assertFalse(status([Source("stream", "stale")], [], True)["all_clear"])

    def test_unchecked_source_disallows_all_clear(self):
        self.assertFalse(status([Source("comments", "not_checked")], [], True)["all_clear"])

    def test_no_wifi_never_all_clear_even_if_cached_done(self):
        done = [Task("Sample", None, "classwork", "submitted_verified")]
        out = status(self.sources, done, False)
        self.assertFalse(out["all_clear"])
        self.assertEqual(out["sync_label"], "offline / cached")

    def test_peer_upload_is_not_self_verified(self):
        peer = [Task("Team deck", "2026-10-28", "classwork", "uploaded_by_peer")]
        self.assertEqual(status(self.sources, peer, True)["attention"], ["Team deck"])
        self.assertEqual(status(self.sources, peer, True)["verified_submissions"], [])

    def test_verified_submission_is_distinct(self):
        done = [Task("Sample", None, "classwork", "submitted_verified")]
        self.assertEqual(status(self.sources, done, True)["verified_submissions"], ["Sample"])
        self.assertTrue(status(self.sources, done, True)["all_clear"])

    def test_guardian_opt_in_off(self):
        self.assertEqual(guardian_digest(self.tasks, False), [])

    def test_guardian_no_private_note(self):
        text = str(guardian_digest(self.tasks, True))
        self.assertNotIn("family situation", text)
        self.assertNotIn("teacher post", text)

    def test_guardian_unknown_not_false_missing(self):
        uncertain = [Task("Undated quiz", None, "classwork", "uncertain")]
        self.assertEqual(guardian_digest(uncertain, True)[0]["state"], "check with student")
        self.assertEqual(guardian_digest(uncertain, True)[0]["deadline"], "unspecified")

    def test_no_source_data_never_all_clear(self):
        self.assertFalse(status([], [], False)["all_clear"])
        self.assertFalse(status([], [], True)["all_clear"])


if __name__ == "__main__":
    unittest.main(verbosity=2)