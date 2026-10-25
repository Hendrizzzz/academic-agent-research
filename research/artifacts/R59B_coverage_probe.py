#!/usr/bin/env python3
"""R59B synthetic, offline source-coverage probe. No LMS credentials or network."""
from dataclasses import dataclass
from html.parser import HTMLParser
from hashlib import sha256
import json
import re
import unittest

@dataclass(frozen=True)
class Observation:
    channel: str
    source: str
    body: str = ""
    state: str = "fetched"  # fetched, blocked, unrendered, unscanned
    revision: str = "v1"
    mime: str = "text/plain"

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.ignored += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.ignored = max(0, self.ignored - 1)

    def handle_data(self, data):
        if not self.ignored:
            self.parts.append(data)

def plain_text(observation):
    if observation.mime != "text/html":
        return observation.body
    parser = VisibleText()
    parser.feed(observation.body)
    return " ".join(parser.parts)

def candidates(observations):
    """Find possible action clauses for HUMAN adjudication, not verified tasks."""
    found = []
    for item in observations:
        if item.state != "fetched":
            continue
        lines = re.split(r"[\n.!?]+", plain_text(item))
        for line in lines:
            clause = " ".join(line.split())
            if re.search(r"\b(submit|upload|prepare|present|turn in|complete)\b",
                         clause, re.I):
                found.append({
                    "channel": item.channel, "source": item.source,
                    "revision": item.revision, "candidate": clause,
                    "evidence_sha256": sha256(clause.encode()).hexdigest()[:12],
                    "verified_requirement": False
                })
    return found

def receipt(observations, required_channels):
    scanned = {x.channel for x in observations if x.state == "fetched"}
    unresolved = [
        {"channel": x.channel, "state": x.state}
        for x in observations if x.state != "fetched"
    ]
    for missing in sorted(set(required_channels) - {x.channel for x in observations}):
        unresolved.append({"channel": missing, "state": "unscanned"})
    return {
        "observed_channels": sorted(scanned),
        "unresolved": unresolved,
        "candidate_count": len(candidates(observations)),
        "can_say_all_checked": not unresolved,
        "can_say_no_assignments_exist": False
    }

FIXTURES = [
    Observation("coursework", "fixture://formal",
                "<article><h2>Week 1</h2><p>Upload report by Monday</p></article>",
                mime="text/html"),
    Observation("stream", "fixture://stream",
                "<div>Submit a one-page essay by Friday</div>",
                mime="text/html"),
    Observation("guide", "fixture://guide",
                "Milestone: present prototype by November 3"),
    Observation("external", "fixture://external",
                state="blocked"),
]
NEEDED = {"coursework", "stream", "guide", "external"}

class ProbeTests(unittest.TestCase):
    def test_formal_only_has_one(self):
        self.assertEqual(len(candidates(FIXTURES[:1])), 1)
    def test_multi_source_has_three(self):
        self.assertEqual(len(candidates(FIXTURES)), 3)
    def test_provenance(self):
        self.assertEqual({c["channel"] for c in candidates(FIXTURES)},
                         {"coursework", "stream", "guide"})
    def test_no_automatic_requirement_confirmation(self):
        self.assertTrue(all(not x["verified_requirement"]
                            for x in candidates(FIXTURES)))
    def test_blocked_is_unresolved(self):
        self.assertFalse(receipt(FIXTURES, NEEDED)["can_say_all_checked"])
    def test_blocked_not_absent(self):
        self.assertFalse(receipt(FIXTURES, NEEDED)["can_say_no_assignments_exist"])
    def test_unscanned_is_unresolved(self):
        self.assertIn({"channel": "stream", "state": "unscanned"},
                      receipt(FIXTURES[:1], NEEDED)["unresolved"])
    def test_script_only_is_not_visible(self):
        dynamic = Observation("stream", "fixture://shell",
                    "<div id='root'></div><script>Submit hidden task</script>",
                    mime="text/html", state="unrendered")
        self.assertEqual(candidates([dynamic]), [])
        self.assertFalse(receipt([dynamic], {"stream"})["can_say_all_checked"])
    def test_scripts_do_not_become_html_evidence(self):
        dynamic = Observation("stream", "fixture://shell",
                    "<div id='root'></div><script>Submit hidden task</script>",
                    mime="text/html")
        self.assertEqual(candidates([dynamic]), [])
    def test_fetched_channels_not_equal_assignment_exhaustion(self):
        self.assertFalse(receipt(FIXTURES[:3],
                                 {"coursework","stream","guide"})[
                                 "can_say_no_assignments_exist"])
    def test_source_edits_change_hash(self):
        revised = Observation("stream", "fixture://stream",
                "Submit a one-page essay by Thursday", revision="v2")
        self.assertNotEqual(candidates([FIXTURES[1]])[0]["evidence_sha256"],
                            candidates([revised])[0]["evidence_sha256"])
    def test_source_version_retained(self):
        revised = Observation("stream", "fixture://stream",
                "Submit a one-page essay by Thursday", revision="v2")
        self.assertEqual(candidates([revised])[0]["revision"], "v2")
    def test_full_coverage_not_infer_assignment_count(self):
        visible = FIXTURES[:3] + [Observation("external", "fixture://external")]
        self.assertTrue(receipt(visible, NEEDED)["can_say_all_checked"])
        self.assertFalse(receipt(visible, NEEDED)["can_say_no_assignments_exist"])

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ProbeTests)
    results = unittest.TextTestRunner(verbosity=1).run(suite)
    print("PROBE " + json.dumps({
        "fixture_action_candidates": len(candidates(FIXTURES)),
        "formal_only_candidates": len(candidates(FIXTURES[:1])),
        "blocked_receipt": receipt(FIXTURES, NEEDED),
        "tests_run": results.testsRun, "failures": len(results.failures),
        "errors": len(results.errors)
    }))
    raise SystemExit(0 if results.wasSuccessful() else 1)
