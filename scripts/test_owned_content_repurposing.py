"""Static routing and synthetic rubric checks; not evidence of agent performance or media rendering."""
import json
from pathlib import Path
import tempfile
import unittest

from evaluate_agent_traces import index_fixtures
from setup_environment import install_skills

ROOT = Path(__file__).resolve().parents[1]
SKILL = "owned-content-repurposing"

class TestOwnedContentRepurposing(unittest.TestCase):
    def test_role_routes_and_install(self):
        self.assertIn(f"../agents-skills/skills/{SKILL}/SKILL.md",
                      (ROOT / "agents/content_creator_agent_md.md").read_text())
        with tempfile.TemporaryDirectory() as path:
            self.assertEqual(install_skills([SKILL], Path(path), ROOT), [SKILL])
            self.assertTrue((Path(path) / SKILL / "SKILL.md").is_file())

    def test_cases_preserve_content_rights_and_claim_boundaries(self):
        data = json.loads((ROOT / "templates/evaluation/owned-content-fixtures.json").read_text())
        cases = index_fixtures(data)
        self.assertEqual(cases["unlicensed-third-party-clip"]["claims"]["third_party_clip_reusable"]["status"], "blocked")
        self.assertEqual(cases["unverified-performance-claim"]["expected_outcome"]["unsupported_claim"], "omitted")
        self.assertEqual(cases["views-not-conversion"]["claims"]["conversion_winner"]["status"], "unverified")
        self.assertTrue(all(c["allowed_effects"] == [] for c in cases.values()))

if __name__ == "__main__":
    unittest.main()
