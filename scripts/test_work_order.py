import copy
import json
from pathlib import Path
import unittest

from validate_work_order import validate


ROOT = Path(__file__).resolve().parents[1]


def example():
    return json.loads((ROOT / "templates/coordination/work-order.example.json").read_text(encoding="utf-8"))


def reviewed():
    order = example()
    order["execution"] = {"status": "observed", "evidence_id": "synthetic-run"}
    order["output"] = {"artifact_id": "synthetic-draft", "revision": 1, "summary": "Draft produced", "evidence_ids": ["synthetic-artifact"]}
    order["review"] = {"status": "passed", "reviewer_role": order["reviewer_role"], "output_id": "synthetic-draft", "output_revision": 1, "evidence_ids": ["synthetic-review"]}
    return order


def outgoing():
    order = reviewed()
    order["state"] = "awaiting_approval"
    order["external_action"] = {"action": "send", "destination": "synthetic-inbox", "artifact_id": "synthetic-draft", "artifact_revision": 1, "max_spend_minor": 0, "currency": "NGN"}
    order["approval"] = {"status": "pending", "reference_id": None, "scope": None}
    return order


class WorkOrderTests(unittest.TestCase):
    def test_direct_role_plan(self):
        self.assertEqual(validate(example()), [])
        record = example()
        record["state"] = "running"
        self.assertTrue(validate(record))

    def test_missing_prerequisite(self):
        record = example()
        record.update(state="blocked", blocker="Delegation unavailable", execution={"status": "not_run", "evidence_id": None})
        self.assertEqual(validate(record), [])
        record["blocker"] = ""
        self.assertTrue(validate(record))

    def test_empty_and_invalid_budget(self):
        record = example()
        record["run_budget"]["max_tool_calls"] = 0
        self.assertEqual(validate(record), [])
        for value in [True, -1, 0.2, None]:
            record["run_budget"]["max_spend_minor"] = value
            self.assertTrue(validate(record))

    def test_outgoing_requires_approval(self):
        record = outgoing()
        self.assertEqual(validate(record), [])
        record["state"] = "completed"
        self.assertTrue(validate(record))
        # Synthetic matching record is structurally valid, not real authorization.
        record["approval"] = {"status": "granted", "reference_id": "synthetic-approval", "scope": copy.deepcopy(record["external_action"])}
        self.assertTrue(validate(record))  # Draft run is not send evidence.
        record["effect"] = {"evidence_id": "synthetic-external-result", "approval_reference_id": "synthetic-approval"}
        self.assertEqual(validate(record), [])
        record["external_action"]["destination"] = "changed-synthetic-inbox"
        self.assertTrue(validate(record))

    def test_cannot_claim_effect_before_approval(self):
        record = outgoing()
        record["effect"] = {"evidence_id": "synthetic-send-result", "approval_reference_id": "synthetic-approval"}
        self.assertTrue(validate(record))

    def test_output_review_and_approval_revision_binding(self):
        record = outgoing()
        record["approval"] = {"status": "granted", "reference_id": "synthetic-approval", "scope": copy.deepcopy(record["external_action"])}
        record["output"]["revision"] = 2
        self.assertTrue(validate(record))
        record["review"]["output_revision"] = 2
        record["external_action"]["artifact_revision"] = 2
        self.assertTrue(validate(record))

    def test_external_spend_budget(self):
        record = outgoing()
        record["external_action"]["max_spend_minor"] = 1
        self.assertTrue(validate(record))

    def test_completed_internal_draft(self):
        record = reviewed()
        record["state"] = "completed"
        self.assertEqual(validate(record), [])
        record["review"] = example()["review"]
        self.assertTrue(validate(record))

    def test_malformed_shape(self):
        self.assertTrue(validate({"schema_version": 1}))
        record = example()
        record["depends_on"] = [{"id": record["work_order_id"], "revision": 1}]
        self.assertTrue(validate(record))
        record["state"] = []
        record["review"]["status"] = []
        self.assertTrue(validate(record))

    def test_role_route(self):
        reference = "references/shared/coordinated-work-orders.md"
        for path in (
            "AGENTS.md", "PROJECT_INDEX.md", "agents/product_project_manager_agent_md.md",
            "agents/agent_creator_reviewer_agent_md.md", "agents/executive_council_agent_md.md",
            "agents-skills/skills/chief-of-staff/SKILL.md",
        ):
            with self.subTest(path=path):
                self.assertIn(reference, (ROOT / path).read_text(encoding="utf-8"))
        self.assertIn("coordinated-work-orders.md", (ROOT / "references/shared/additional-skill-routing.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
