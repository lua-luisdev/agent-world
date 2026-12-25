"""Deterministic checks for the hand-authored synthetic example; not agent or conversion tests."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = "references/shared/design-conversion-quality.md"
ROLES = (
    "graphics_designer", "ui_ux_designer", "frontend_engineer",
    "copywriting_positioning", "marketing_growth", "content_creator",
    "video_creator", "qa_test_engineer",
)
FRAMEWORK_BEATS = {
    "AIDA": {"attention", "interest", "desire", "action"},
    "PAS": {"problem", "agitate", "solution"},
    "BAB": {"before", "after", "bridge"},
}


def reviewable(record):
    """Fixture quality gates only, not a production permission/claim validator."""
    required = (
        "revision", "audience", "offer", "channel", "cta", "goal",
        "reference_board", "asset_register", "type_and_composition",
        "motion", "responsive", "claims", "variants", "selection", "review",
    )
    if any(not record.get(key) for key in required):
        return False
    if any(not all(ref.get(key) for key in ("id", "source", "date", "principle"))
           for ref in record["reference_board"]):
        return False
    if any(not all(asset.get(key) for key in (
            "id", "source", "creator", "rights_evidence", "allowed_use"))
           or asset.get("approval") != "approved" for asset in record["asset_register"]):
        return False
    claim_ids = {c["id"] for c in record["claims"] if c.get("evidence")}
    if len(record["variants"]) != len(FRAMEWORK_BEATS):
        return False
    if {v["framework"] for v in record["variants"]} != set(FRAMEWORK_BEATS):
        return False
    for variant in record["variants"]:
        if any(variant.get(key) != record[key]
               for key in ("audience", "offer", "channel", "cta")):
            return False
        if set(variant["beats"]) != FRAMEWORK_BEATS[variant["framework"]]:
            return False
        if not variant.get("hypothesis") or not variant.get("claim_ids"):
            return False
        if not set(variant["claim_ids"]) <= claim_ids:
            return False
    return (
        record["selection"].get("variant_id") in {v["id"] for v in record["variants"]}
        and record["selection"].get("status") == "hypothesis"
        and all(item.get("evidence") for item in record["review"])
        and {item["check"] for item in record["review"]}
        == {"desktop_mobile", "accessibility", "claims_cta", "rights_delivery"}
    )


class TestDesignConversionHandoff(unittest.TestCase):
    def setUp(self):
        data = json.loads((ROOT / "templates/workflows/design-conversion-example.json").read_text())
        self.baseline, self.candidate = data["baseline"], data["candidate"]

    def test_role_and_index_routing(self):
        for role in ROLES:
            with self.subTest(role=role):
                text = (ROOT / "agents" / f"{role}_agent_md.md").read_text()
                self.assertIn(f"../{REF}", text)
        for index in ("AGENTS.md", "PROJECT_INDEX.md"):
            self.assertIn(REF, (ROOT / index).read_text())

    def test_baseline_vs_candidate_fixture(self):
        self.assertFalse(reviewable(self.baseline))
        self.assertTrue(reviewable(self.candidate))

    def test_unapproved_asset_is_blocked(self):
        self.candidate["asset_register"][0]["approval"] = "unknown"
        self.assertFalse(reviewable(self.candidate))

    def test_changed_cta_cannot_be_compared(self):
        self.candidate["variants"][1]["cta"] = "Pay now"
        self.assertFalse(reviewable(self.candidate))

    def test_unverified_claim_reference_is_blocked(self):
        self.candidate["variants"][2]["claim_ids"].append("missing")
        self.assertFalse(reviewable(self.candidate))

    def test_no_false_render_or_winner(self):
        self.assertTrue(all(item["status"] == "blocked" for item in self.candidate["review"]))
        exp = self.candidate["experiment"]
        self.assertEqual(exp["status"], "planned")
        self.assertIsNone(exp["numerator"])
        self.assertIsNone(exp["eligible"])
        self.assertEqual(exp["conclusion"], "No measured winner")
        self.assertTrue(all(v["approval"] == "draft" for v in self.candidate["variants"]))


if __name__ == "__main__":
    unittest.main()
