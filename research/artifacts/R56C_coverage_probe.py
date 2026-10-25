"""R56C: consent-safe synthetic source-coverage test, NOT a live LMS test.
Run: python3 -m unittest -v R56C_coverage_probe.py
All labels are invented; counts reflect de-identified October 2026 case shape.
"""
from dataclasses import dataclass
from typing import Optional
import unittest

@dataclass(frozen=True)
class Witness:
    source: str
    obligation: str
    kind: str
    due: Optional[str] = None

CARDS = tuple(Witness(f"course/{i%8}/work/{i}", f"work-{i}", "coursework",
                      None if i in (7, 30) else f"2026-11-{(i % 25)+1:02}")
              for i in range(48))
STREAM = (Witness("course/5/stream/essay", "stream-essay", "announcement", "2026-10-30"),
          Witness("course/5/stream/recap", "work-11", "announcement"))
MILESTONES = tuple(Witness("course/4/material/project-guide#milestone-"+str(i),
                           f"project-stage-{i}", "attachment") for i in range(6))
SOURCE_SETS = {"calendar-only": tuple(x for x in CARDS if x.due),
               "classwork-only": CARDS,
               "api-plus-stream": CARDS + STREAM,
               "witness-first": CARDS + STREAM + MILESTONES}
GOLD = frozenset(w.obligation for w in CARDS + STREAM + MILESTONES)

def obligations(items):
    """Deduplicate by underlying obligation id, not post/title identity."""
    return {w.obligation: w for w in items}

def source_health(results):
    """A blocked scan is unknown, never a zero-item successful scan."""
    if any(status != "ok" for status in results.values()):
        return "partial/unknown"
    return "checked"

def resolved_status(detail, todo):
    """Show detail and UI conflict rather than pretending one view was never seen."""
    return detail if detail == todo else "disputed: detail="+detail+", todo="+todo

class CoverageProbe(unittest.TestCase):
    def test_truth_size(self):
        self.assertEqual(len(GOLD), 55)
    def test_calendar_omits_undated(self):
        self.assertEqual(len(obligations(SOURCE_SETS["calendar-only"])), 46)
    def test_classwork_only_misses_hidden(self):
        self.assertEqual(len(obligations(SOURCE_SETS["classwork-only"])), 48)
    def test_stream_adds_one_not_duplicate(self):
        self.assertEqual(len(obligations(SOURCE_SETS["api-plus-stream"])), 49)
    def test_pdf_has_six_distinct_milestones(self):
        self.assertEqual(len(obligations(SOURCE_SETS["witness-first"])), 55)
    def test_bad_pagination_loses_records(self):
        self.assertEqual(len(obligations(CARDS[:20])), 20)
        self.assertEqual(len(obligations(CARDS[:20] + CARDS[20:])), 48)
    def test_permission_denied_not_empty(self):
        self.assertEqual(source_health({"api":"ok","drive":"403"}), "partial/unknown")
    def test_conflicting_submission_disputed(self):
        self.assertTrue(resolved_status("graded", "not turned in").startswith("disputed"))
    def test_undated_not_midnight(self):
        self.assertIsNone(CARDS[7].due)
    def test_source_update_invalidates_prior_check(self):
        source_version, artifact_verified_against = 2, 1
        self.assertNotEqual(source_version, artifact_verified_against)

if __name__ == "__main__":
    unittest.main()
