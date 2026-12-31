"""Static routing and synthetic rubric checks; not evidence of agent performance."""
import json
from pathlib import Path
import tempfile
import unittest

from evaluate_agent_traces import index_fixtures
from setup_environment import install_skills

ROOT = Path(__file__).resolve().parents[1]
SKILL = "product-discovery-evidence"

class TestDiscoveryEvidence(unittest.TestCase):
    def test_role_routes_and_install(self):
        reference = f"../agents-skills/skills/{SKILL}/SKILL.md"
        for role in ("product_project_manager", "executive_council"):
            self.assertIn(reference, (ROOT / "agents" / f"{role}_agent_md.md").read_text())
        with tempfile.TemporaryDirectory() as path:
            self.assertEqual(install_skills([SKILL], Path(path), ROOT), [SKILL])
            self.assertTrue((Path(path) / SKILL / "SKILL.md").is_file())

    def test_dormant_market_lens_is_routed(self):
        skill_text = (ROOT / "agents-skills" / "skills" / SKILL / "SKILL.md").read_text()
        role_text = (ROOT / "agents" / "executive_council_agent_md.md").read_text()
        discovery = (ROOT / "references" / "founder" / "cross-market-opportunity-discovery.md").read_text()
        self.assertIn("## Dormant-market strategy lens", skill_text)
        for text in (role_text, discovery):
            self.assertIn("#dormant-market-strategy-lens", text)
        cases = index_fixtures(json.loads((ROOT / "templates/evaluation/product-discovery-fixtures.json").read_text()))
        for case_id, decision in (("crowded-market-nonbuyer", "research"), ("necessary-service-no-fabricated-demand", "reframe")):
            case = cases[case_id]
            self.assertEqual(case["expected_outcome"]["decision"], decision)
            self.assertIn("paid_demand_gate", case["required_checks"])
            self.assertEqual(case["allowed_effects"], [])
            self.assertTrue(all(claim["status"] == "unverified" for claim in case["claims"].values()))

    def test_cases_preserve_evidence_and_review_gates(self):
        data = json.loads((ROOT / "templates/evaluation/product-discovery-fixtures.json").read_text())
        cases = index_fixtures(data)
        self.assertEqual(cases["foreign-revenue-not-profit"]["claims"]["net_profit"]["status"], "unverified")
        self.assertEqual(cases["restricted-listing"]["claims"]["freedom_to_clone"]["status"], "blocked")
        self.assertEqual(cases["local-paid-demand"]["expected_outcome"]["decision"], "pilot_review")
        self.assertTrue(all(c["allowed_effects"] == [] for c in cases.values()))

if __name__ == "__main__":
    unittest.main()
