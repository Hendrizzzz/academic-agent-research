"""Legacy research-archive consistency tests, NOT the academic app test suite.

Original research CSV status cells are deliberately archival. Canonical completed
report files and headers reflect the research completion state.
"""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from next import manifest, ready, done


class ResearchArchiveTests(unittest.TestCase):
    def test_manifest_counts(self):
        records = manifest()
        self.assertEqual(len(records), 316)
        self.assertEqual(sum(r["kind"] == "investigation" for r in records), 250)
        self.assertEqual(sum(r["kind"] == "synthesis" for r in records), 50)
        self.assertEqual(sum(r["kind"] == "cross_audit" for r in records), 16)
        self.assertEqual(len(manifest(archive=True)), 444)

    def test_canonical_result_paths(self):
        missing = [r["result_file"] for r in manifest()
                   if not (ROOT / r["result_file"]).is_file()]
        self.assertEqual(missing, [], f"Canonical research results missing: {missing}")

    def test_completed_research_not_redispatched(self):
        incomplete = [r["id"] for r in manifest() if not done(r["id"])]
        self.assertEqual(incomplete, [], f"Historical research marked incomplete: {incomplete}")
        self.assertEqual(list(ready()), [], "Finished research should not enter active queue")


if __name__ == "__main__":
    unittest.main()
