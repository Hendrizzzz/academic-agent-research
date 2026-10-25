#!/usr/bin/env python3
"""R22C: dependency-free, synthetic evidence/receipt gate.
Usage: python3 R22C_receipt_probe.py
No LMS access, network, student identifiers, or external dependencies.
"""
import hashlib
import unittest
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

UTC = timezone.utc
NOW = datetime(2026, 10, 25, 0, 0, tzinfo=UTC)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class Source:
    channel: str
    disposition: str    # scanned | denied | stale | not_scanned
    observed_at: datetime
    has_next_page: bool = False


@dataclass(frozen=True)
class Task:
    key: str
    requirement_version: str
    source_quote: str


@dataclass(frozen=True)
class Artifact:
    data: bytes
    digest_at_review: str
    requirement_version_at_review: str
    rubric_checks: dict   # e.g. {"format": True, "content": True}


@dataclass(frozen=True)
class Submission:
    destination: str
    task_key: str
    artifact_digest: str
    action_acknowledged: bool
    # A second observation, after the action, from the target LMS itself.
    readback_task_key: str = ""
    readback_state: str = ""
    readback_at: datetime | None = None
    action_at: datetime | None = None


def coverage(sources: list[Source], expected: set[str], now=NOW, max_age_hours=24):
    found = {s.channel: s for s in sources}
    deficits = {}
    for channel in expected:
        s = found.get(channel)
        if s is None or s.disposition != "scanned":
            deficits[channel] = "not_scanned" if s is None else s.disposition
        elif s.has_next_page:
            deficits[channel] = "pagination_incomplete"
        elif now - s.observed_at > timedelta(hours=max_age_hours):
            deficits[channel] = "stale"
        elif s.observed_at > now:
            deficits[channel] = "clock_skew"
    return {"complete": not deficits, "deficits": deficits}


def proof(task: Task, artifact: Artifact | None, receipt: Submission | None,
          required_checks=("format", "content")):
    if not task.source_quote.strip():
        return "requirement_not_grounded"
    if artifact is None:
        return "requirements_identified"
    if artifact.requirement_version_at_review != task.requirement_version:
        return "stale_requirement_review"
    if artifact.digest_at_review != digest(artifact.data):
        return "artifact_changed_since_review"
    if any(artifact.rubric_checks.get(k) is not True for k in required_checks):
        return "failed_or_unchecked_rubric"
    if receipt is None:
        return "reviewed_not_delivered"
    if (receipt.destination != "LMS" or receipt.task_key != task.key
            or receipt.artifact_digest != digest(artifact.data)):
        return "receipt_mismatch_or_external"
    if not receipt.action_acknowledged:
        return "attached_not_turned_in"
    if (receipt.readback_task_key != task.key
            or receipt.readback_state not in {"TURNED_IN", "SUBMITTED"}
            or receipt.readback_at is None
            or receipt.action_at is None
            or receipt.readback_at < receipt.action_at):
        return "acknowledged_unverified"
    return "verified_lms_submission"


class GateTests(unittest.TestCase):
    def setUp(self):
        self.task = Task("course-X/task-Y", "rubric-v2", "one-page essay, PDF")
        self.payload = b"synthetic PDF fixture bytes"
        self.artifact = Artifact(self.payload, digest(self.payload), "rubric-v2",
                                 {"format": True, "content": True})
        self.channels = {"coursework", "announcements", "materials", "comments"}
        self.sources = [Source(c, "scanned", NOW) for c in self.channels]

    def complete_receipt(self):
        return Submission("LMS", self.task.key, digest(self.payload), True,
                          self.task.key, "TURNED_IN", NOW, NOW - timedelta(minutes=1))

    def test_01_all_channels_scanned(self):
        self.assertTrue(coverage(self.sources, self.channels)["complete"])

    def test_02_stream_only_not_in_coursework(self):
        self.assertFalse(coverage([self.sources[0]], self.channels)["complete"])

    def test_03_denied_source_not_treated_as_empty(self):
        src = [Source("comments", "denied", NOW)] + [s for s in self.sources if s.channel != "comments"]
        self.assertEqual(coverage(src, self.channels)["deficits"]["comments"], "denied")

    def test_04_pagination_not_complete(self):
        src = [Source("coursework", "scanned", NOW, True)] + [s for s in self.sources if s.channel != "coursework"]
        self.assertEqual(coverage(src, self.channels)["deficits"]["coursework"], "pagination_incomplete")

    def test_05_staleness_is_visible(self):
        src = [Source("coursework", "scanned", NOW - timedelta(hours=25))] + [s for s in self.sources if s.channel != "coursework"]
        self.assertEqual(coverage(src, self.channels)["deficits"]["coursework"], "stale")

    def test_06_empty_quote_not_proven(self):
        self.assertEqual(proof(Task("id", "v2", ""), self.artifact, None), "requirement_not_grounded")

    def test_07_missing_artifact(self):
        self.assertEqual(proof(self.task, None, None), "requirements_identified")

    def test_08_new_pdf_instruction_invalidates_review(self):
        new = Task(self.task.key, "rubric-v3", "one-page essay, handwritten")
        self.assertEqual(proof(new, self.artifact, None), "stale_requirement_review")

    def test_09_file_changed_invalidates_review(self):
        altered = Artifact(b"changed file", self.artifact.digest_at_review, "rubric-v2", {"format": True, "content": True})
        self.assertEqual(proof(self.task, altered, None), "artifact_changed_since_review")

    def test_10_unchecked_requirement_blocks_ready(self):
        bad = Artifact(self.payload, digest(self.payload), "rubric-v2", {"format": True})
        self.assertEqual(proof(self.task, bad, None), "failed_or_unchecked_rubric")

    def test_11_reviewed_is_not_submitted(self):
        self.assertEqual(proof(self.task, self.artifact, None), "reviewed_not_delivered")

    def test_12_group_upload_without_turn_in_not_verified(self):
        r = Submission("LMS", self.task.key, digest(self.payload), False)
        self.assertEqual(proof(self.task, self.artifact, r), "attached_not_turned_in")

    def test_13_form_screenshot_not_lms_readback(self):
        r = Submission("external-form", self.task.key, digest(self.payload), True)
        self.assertEqual(proof(self.task, self.artifact, r), "receipt_mismatch_or_external")

    def test_14_ack_without_readback_is_insufficient(self):
        r = Submission("LMS", self.task.key, digest(self.payload), True)
        self.assertEqual(proof(self.task, self.artifact, r), "acknowledged_unverified")

    def test_15_wrong_target_after_ack_is_insufficient(self):
        r = Submission("LMS", self.task.key, digest(self.payload), True,
                       "another-task", "TURNED_IN", NOW, NOW - timedelta(minutes=1))
        self.assertEqual(proof(self.task, self.artifact, r), "acknowledged_unverified")

    def test_16_stale_readback_is_insufficient(self):
        r = Submission("LMS", self.task.key, digest(self.payload), True,
                       self.task.key, "TURNED_IN", NOW - timedelta(minutes=2),
                       NOW - timedelta(minutes=1))
        self.assertEqual(proof(self.task, self.artifact, r), "acknowledged_unverified")

    def test_17_unsubmitted_status_not_verified(self):
        r = Submission("LMS", self.task.key, digest(self.payload), True,
                       self.task.key, "RECLAIMED_BY_STUDENT", NOW, NOW - timedelta(minutes=1))
        self.assertEqual(proof(self.task, self.artifact, r), "acknowledged_unverified")

    def test_18_readback_acceptance_verified(self):
        self.assertEqual(proof(self.task, self.artifact, self.complete_receipt()),
                         "verified_lms_submission")

    def test_19_wrong_artifact_receipt_rejected(self):
        r = Submission("LMS", self.task.key, digest(b"other file"), True)
        self.assertEqual(proof(self.task, self.artifact, r), "receipt_mismatch_or_external")


if __name__ == "__main__":
    unittest.main(verbosity=2)
