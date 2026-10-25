import json
import tempfile
import unittest
import zipfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import migrate


class MigrationTests(unittest.TestCase):
    def test_canvas_keeps_student_state_and_calendar(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "bundle"
            migrate.migrate(ROOT / "fixtures" / "canvas_api_fixture.json", out, "canvas-json")
            objs = [json.loads(x) for x in (out / "objects.ndjson").read_text().splitlines()]
            self.assertEqual([o["type"] for o in objs].count("submission"), 1)
            self.assertIn("STATUS:COMPLETED", (out / "calendar.ics").read_text())
            self.assertIn("STATUS:NEEDS-ACTION", (out / "calendar.ics").read_text())
            self.assertEqual(migrate.validate_bundle(out), [])

    def test_imscc_records_loss_instead_of_silently_claiming_full_migration(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            package = td / "course.imscc"
            with zipfile.ZipFile(package, "w") as zf:
                zf.write(ROOT / "fixtures" / "minimal_imsmanifest.xml", "imsmanifest.xml")
            out = td / "bundle"
            migrate.migrate(package, out, "imscc")
            receipt = json.loads((out / "migration-receipt.json").read_text())
            self.assertTrue(receipt["losses"])
            self.assertEqual(receipt["imported"]["resources"], 2)
            self.assertEqual(migrate.validate_bundle(out), [])

    def test_stable_ids_are_repeatable(self):
        self.assertEqual(
            migrate.stable_id("canvas", "assignment", "7"),
            migrate.stable_id("canvas", "assignment", "7"),
        )
        self.assertNotEqual(
            migrate.stable_id("canvas", "assignment", "7"),
            migrate.stable_id("moodle", "assignment", "7"),
        )


if __name__ == "__main__":
    unittest.main()
