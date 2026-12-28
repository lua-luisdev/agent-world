import copy
import json
from pathlib import Path
import unittest

from qualify_demo_lead import route


class LeadQualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "templates/sales/lead-acquisition-fixtures.json"
        cls.fixtures = json.loads(path.read_text(encoding="utf-8"))

    def strong(self):
        return copy.deepcopy(self.fixtures[0]["lead"])

    def tender(self):
        return copy.deepcopy(self.fixtures[2]["lead"])

    def test_synthetic_cases(self):
        for fixture in self.fixtures:
            with self.subTest(fixture=fixture["fixture"]):
                self.assertIs(fixture["synthetic"], True)
                self.assertEqual(route(fixture["lead"]), fixture["expected"])

    def test_provenance_references_fail_closed(self):
        for change in ("inferred", "missing_date", "duplicate_id", "bad_ref", "invalid_date"):
            with self.subTest(change=change):
                lead = self.strong()
                if change == "inferred":
                    lead["evidence"][0]["status"] = "inferred"
                elif change == "missing_date":
                    lead["evidence"][0].pop("observed_at")
                elif change == "duplicate_id":
                    lead["evidence"].append(copy.deepcopy(lead["evidence"][0]))
                elif change == "bad_ref":
                    lead["specific_friction_evidence_id"] = "missing"
                else:
                    lead["evidence"][0]["observed_at"] = "yesterday"
                self.assertEqual(route(lead), "hold_research")

    def test_stop_or_hold_without_permissions(self):
        for key, value, expected in (
            ("source_permitted", False, "stop"),
            ("deduplicated", False, "stop"),
            ("suppressed", True, "stop"),
            ("suppressed", None, "hold_research"),
            ("source_permitted", 1, "hold_research"),
            ("deduplicated", None, "hold_research"),
            ("buyer_route", False, "hold_research"),
        ):
            with self.subTest(key=key, value=value):
                lead = self.strong()
                lead[key] = value
                self.assertEqual(route(lead), expected)

    def test_budget_and_incremental_value_gate(self):
        for key in ("demo_adds_value", "within_concept_budget"):
            for value in (False, None):
                lead = self.strong()
                lead[key] = value
                self.assertEqual(route(lead), "internal_audit_or_question")

    def test_tender_uses_formal_route_even_with_demo_flags(self):
        lead = self.tender()
        lead.update(demo_adds_value=True, within_concept_budget=True)
        self.assertEqual(route(lead), "formal_process_review")

    def test_tender_holds_unknown_and_stops_ineligible_or_expired(self):
        for key, value, expected in (
            ("deadline_at", "2026-02-01T17:00:00", "hold_procurement_review"),
            ("deadline_at", "2026-01-12T11:00:00+01:00", "stop"),
            ("deadline_at", "2026-01-12T11:00:00Z", "stop"),
            ("open_status", None, "hold_procurement_review"),
            ("open_status", False, "stop"),
            ("mandatory_requirements_met", None, "hold_procurement_review"),
            ("mandatory_requirements_met", False, "stop"),
            ("official_notice_evidence_id", "missing", "hold_procurement_review"),
        ):
            with self.subTest(key=key, value=value):
                lead = self.tender()
                lead[key] = value
                self.assertEqual(route(lead), expected)


if __name__ == "__main__":
    unittest.main()
