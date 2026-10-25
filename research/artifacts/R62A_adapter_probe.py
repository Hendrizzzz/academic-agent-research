"""R62A synthetic read-only normalization/coverage probe. No credentials or network.
Run: python -m unittest -v R62A_adapter_probe.py
These are architecture tests, NOT tests of real LMS account access.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
import unittest

@dataclass(frozen=True)
class Observation:
    platform: str
    channel: str
    course: str
    remote_id: str
    kind: str
    text: str
    due: str | None = None
    state: str | None = None
    actor: str = "student"
    version: str = "v1"

    @property
    def key(self):
        return (self.platform, self.channel, self.course, self.remote_id)

    @property
    def digest(self):
        data = (self.kind, self.text, self.due, self.state, self.actor, self.version)
        return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

@dataclass(frozen=True)
class ChannelScan:
    channel: str
    status: str  # complete / partial / denied / stale / unscanned
    last_page: bool

    @property
    def complete(self):
        return self.status == "complete" and self.last_page

class EvidenceIndex:
    def __init__(self):
        self.events = {}
        self.scans = {}
        self.conflicts = []

    def ingest(self, observations, scans):
        changed = []
        for s in scans:
            self.scans[s.channel] = s
        for o in observations:
            k = o.key
            if k not in self.events or self.events[k].digest != o.digest:
                changed.append(k)
            self.events[k] = o
        return changed

    def coverage(self, required):
        return {ch: self.scans[ch].status if ch in self.scans and
                self.scans[ch].complete else ("partial" if ch in self.scans and
                self.scans[ch].status == "complete" else
                self.scans[ch].status if ch in self.scans else "unscanned")
                for ch in required}

    def all_clear(self, required):
        # Even perfect scanning cannot make arbitrary prose prove 'no work'.
        # Here all_clear means ONLY channel coverage, never semantic completeness.
        return all(status == "complete" for status in self.coverage(required).values())

    def reconcile_state(self, course, task_id):
        seen = {o.state for o in self.events.values()
                if o.course == course and o.remote_id == task_id and o.state}
        if len(seen) > 1:
            self.conflicts.append((course, task_id, sorted(seen)))
            return "CONFLICT"
        return next(iter(seen), "UNKNOWN")

    def candidates(self):
        # A prose task is a candidate until human/source review, not a formal LMS card.
        return [o for o in self.events.values() if o.kind == "candidate"]

class Probe(unittest.TestCase):
    def setUp(self):
        self.e = EvidenceIndex()

    def test_stream_only_candidate_remains_visible(self):
        self.e.ingest([Observation("classroom", "announcements", "c1", "post1",
                                   "candidate", "One-page essay in stream")],
                      [ChannelScan("coursework", "complete", True),
                       ChannelScan("announcements", "complete", True)])
        self.assertEqual(len(self.e.candidates()), 1)
        self.assertEqual(self.e.candidates()[0].kind, "candidate")

    def test_one_page_announcements_not_complete(self):
        self.e.ingest([], [ChannelScan("announcements", "complete", False)])
        self.assertFalse(self.e.all_clear(["announcements"]))
        self.assertEqual(self.e.coverage(["announcements"])["announcements"], "partial")

    def test_missing_material_channel_blocks_coverage(self):
        self.e.ingest([], [ChannelScan("coursework", "complete", True)])
        self.assertEqual(self.e.coverage(["coursework", "materials"])["materials"], "unscanned")
        self.assertFalse(self.e.all_clear(["coursework", "materials"]))

    def test_denied_drive_not_interpreted_empty(self):
        self.e.ingest([], [ChannelScan("drive_attachment", "denied", False)])
        self.assertEqual(self.e.coverage(["drive_attachment"])["drive_attachment"], "denied")

    def test_conflicting_submission_views_not_forced_done(self):
        self.e.ingest([
            Observation("classroom", "todo", "c1", "a1", "status", "To-do", state="MISSING"),
            Observation("classroom", "submission", "c1", "a1", "status", "Detail", state="TURNED_IN")], [])
        self.assertEqual(self.e.reconcile_state("c1", "a1"), "CONFLICT")

    def test_group_upload_not_self_submission(self):
        self.e.ingest([Observation("classroom", "team_comment", "c1", "a2", "evidence", "teammate uploaded", actor="teammate")], [])
        self.assertEqual(self.e.reconcile_state("c1", "a2"), "UNKNOWN")

    def test_idempotent_repeat_and_real_version_change(self):
        x = Observation("canvas", "assignments", "c2", "a1", "formal", "Essay", due="2026-11-02T00:00:00Z")
        self.assertEqual(len(self.e.ingest([x], [])), 1)
        self.assertEqual(self.e.ingest([x], []), [])
        y = Observation("canvas", "assignments", "c2", "a1", "formal", "Essay revised", due=x.due)
        self.assertEqual(len(self.e.ingest([y], [])), 1)

    def test_personalized_due_date_is_preserved(self):
        x = Observation("canvas", "assignments", "c3", "a1", "formal", "Quiz", due="2026-11-02T00:00:00Z")
        self.e.ingest([x], [])
        self.assertEqual(self.e.events[x.key].due, "2026-11-02T00:00:00Z")

    def test_mail_empty_does_not_clear_lms_sources(self):
        self.e.ingest([], [ChannelScan("mail", "complete", True)])
        self.assertFalse(self.e.all_clear(["mail", "coursework", "announcements"]))

if __name__ == "__main__":
    unittest.main()