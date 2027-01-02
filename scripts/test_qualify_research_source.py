import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from qualify_research_source import qualify


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "templates/workflows/research-source-fixtures.json"
SCRIPT = ROOT / "scripts/qualify_research_source.py"


class ResearchSourceTests(unittest.TestCase):
    def test_synthetic_cases(self):
        for row in json.loads(FIXTURES.read_text()):
            with self.subTest(fixture=row["fixture"]):
                self.assertEqual(qualify(row["source"]), row["expected"])

    def test_real_or_unspecified_fixtures_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "records.json"
            path.write_text(json.dumps([{"synthetic": False}]))
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Only synthetic", result.stderr)

    def test_cli_synthetic_cases(self):
        result = subprocess.run([sys.executable, str(SCRIPT), str(FIXTURES)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertIn(b"primary_review_candidate", result.stdout)

    def test_unknown_values_fail_closed(self):
        for source in (None, [], {}, {"access": "restricted"}, {"scope": "read_only", "access_reviewed": True, "access": []}):
            self.assertIn(qualify(source), ("hold", "stop_access"))


if __name__ == "__main__":
    unittest.main()
