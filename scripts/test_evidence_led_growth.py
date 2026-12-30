import copy
import json
from pathlib import Path
import unittest

from check_evidence_led_growth import assessment_experiment, evaluate, forward_plan


class EvidenceLedGrowthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "templates/sales/evidence-led-growth-fixtures.json"
        cls.fixtures = json.loads(path.read_text(encoding="utf-8"))

    def test_synthetic_fixtures(self):
        for fixture in self.fixtures:
            with self.subTest(fixture=fixture["fixture"]):
                self.assertEqual(evaluate(fixture), fixture["expected"])

    def test_invalid_temporal_and_evidence_inputs_hold(self):
        for change in (
            {"checked_on": "2026-01-14"},
            {"milestone_on": "2026-01-13"},
            {"published_on": "2026-01-13"},
            {"max_status_age_days": True},
            {"plan_evidence_id": "unknown"},
            {"status_evidence_id": "P1", "checked_on": "2026-01-13"},
            {"one_solution": False},
            {"counterexample_considered": None},
        ):
            with self.subTest(change=change):
                self.assertEqual(forward_plan({**self.fixtures[0]["input"], **change}), "hold_research")

    def test_cancelled_and_duplicate_stop(self):
        for change in ({"plan_status": "cancelled"}, {"deduplicated": False}, {"source_permitted": False}):
            with self.subTest(change=change):
                self.assertEqual(forward_plan({**self.fixtures[0]["input"], **change}), "stop")

    def test_tender_cannot_be_private_pitch(self):
        candidate = {**self.fixtures[0]["input"], "kind": "procurement",
                     "official_notice_evidence_id": "P1", "mandatory_requirements_met": True,
                     "deadline_at": "2026-02-01T12:00:00+01:00",
                     "checked_at": "2026-01-13T12:00:00+01:00", "open_status": True}
        self.assertEqual(forward_plan(candidate), "formal_process_review")

    def test_each_assessment_gate_fails_closed(self):
        candidate = next(f["input"] for f in self.fixtures if f["kind"] == "assessment")
        for key in candidate:
            with self.subTest(key=key):
                self.assertEqual(assessment_experiment({**candidate, key: 1}), "revise_before_review")

    def test_real_records_not_supported(self):
        fixture = copy.deepcopy(self.fixtures[0])
        fixture["synthetic"] = False
        with self.assertRaises(ValueError):
            evaluate(fixture)


if __name__ == "__main__":
    unittest.main()
