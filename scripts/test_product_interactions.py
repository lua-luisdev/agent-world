"""Synthetic interaction/transition regression; not production-app test execution."""
import unittest
from pathlib import Path

from demo_product_interactions import (
    Client, Workflow, Pending, explore_workflow, explore_client,
    server_command, deliver, client_successors,
)

ROOT = Path(__file__).resolve().parents[1]
REF = "references/shared/product-invariant-verification.md"


class TestWorkflowCoverage(unittest.TestCase):
    def test_complete_declared_command_matrix(self):
        result = explore_workflow()
        self.assertEqual(result["status"], "bounded_pass")
        self.assertEqual(result["states"], 12)
        self.assertEqual(result["checks"], 12 * 4 * 5 * 3)
        self.assertEqual(result["coverage_cells"], 5 * 4 * 5 * 3 * 2)
        self.assertEqual(sum(result["outcomes"].values()), result["checks"])
        self.assertEqual(set(result["outcomes"]), {"read", "committed", "stale", "denied", "invalid"})

    def test_adversarial_workflow_mutations_detect_expected_committed_violation(self):
        faults = {
            "skip_authorization": "authorization",
            "ignore_revocation": "authorization",
            "ignore_stale_revision": "revision_guard",
            "allow_invalid_transition": "transition_guard",
        }
        for fault, expected in faults.items():
            with self.subTest(fault=fault):
                result = explore_workflow(fault)
                self.assertEqual(result["status"], "violation")
                self.assertEqual(result["property"], expected)
                self.assertIn("committed", result["trace"][-1])
        self.assertEqual(explore_workflow(), explore_workflow())

    def test_revoked_reviewer_denied_even_with_correct_revision(self):
        state = Workflow("submitted", 1, False)
        for action in ("read", "approve", "reject"):
            self.assertEqual(server_command(state, "reviewer", action, 1), (state, "denied"))

    def test_stale_or_future_version_does_not_change_state(self):
        state = Workflow("submitted", 1)
        for version in (0, 2):
            self.assertEqual(server_command(state, "reviewer", "approve", version), (state, "stale"))

    def test_valid_and_invalid_lifecycle(self):
        state = Workflow()
        self.assertEqual(server_command(state, "reviewer", "approve", 0), (state, "invalid"))
        submitted, outcome = server_command(state, "owner", "submit", 0)
        self.assertEqual(outcome, "committed")
        approved, outcome = server_command(submitted, "reviewer", "approve", 1)
        self.assertEqual((approved.status, approved.revision, outcome), ("approved", 2, "committed"))
        self.assertEqual(server_command(approved, "owner", "cancel", 2), (approved, "invalid"))


class TestNavigationCoverage(unittest.TestCase):
    def test_complete_declared_navigation_exploration(self):
        result = explore_client()
        self.assertEqual(result["status"], "bounded_pass")
        self.assertEqual(result["states"], 437)
        self.assertEqual(result["checks"], 2249)

    def test_controlled_navigation_faults(self):
        faults = {
            "accept_wrong_scope": "stale_navigation_or_account_response",
            "accept_wrong_principal": "private_data_scope",
            "accept_older_revision": "out_of_order_revision_regression",
            "erase_on_failure": "failure_erases_valid_data",
        }
        for fault, expected in faults.items():
            with self.subTest(fault=fault):
                result = explore_client(fault)
                self.assertEqual(result["status"], "violation")
                self.assertEqual(result["property"], expected)
                self.assertTrue(result["trace"])
        self.assertEqual(explore_client(), explore_client())

    def test_unauthorized_deep_link_blocked_without_data(self):
        state = Client(principal="outsider")
        linked = next(s for name, s, _ in client_successors(state) if name == "open deep link")
        self.assertEqual((linked.route, linked.visible_revision, linked.feedback), ("blocked", -1, "blocked"))
        self.assertFalse(any(name.startswith("request") for name, _, _ in client_successors(linked)))

    def test_older_response_and_failed_response_leave_current_result(self):
        state = Client(epoch=1, route="detail", visible_revision=1, feedback="ready",
                       server_revision=1, pending=(Pending("owner", 1, 0), Pending("owner", 1, 1)))
        older = deliver(state, 0, True)
        failure = deliver(older, 1, False)
        self.assertEqual((older.visible_revision, failure.visible_revision), (1, 1))

    def test_back_refresh_and_switch_clear_private_view(self):
        state = Client(epoch=1, route="detail", visible_revision=1, feedback="ready",
                       server_revision=1, pending=(Pending("owner", 1, 1), None))
        for action in ("back to list", "refresh current route", "switch account"):
            nxt = next(s for name, s, _ in client_successors(state) if name == action)
            self.assertEqual(nxt.visible_revision, -1)
            late = deliver(nxt, 0, True)
            self.assertEqual(late.visible_revision, -1)

    def test_routes_include_product_and_client_agents(self):
        for role in ("product_project_manager", "executive_council", "backend_engineer",
                     "qa_test_engineer", "frontend_engineer", "ui_ux_designer",
                     "nextjs", "flutter", "react_native"):
            with self.subTest(role=role):
                self.assertIn("../" + REF, (ROOT / "agents" / f"{role}_agent_md.md").read_text())


if __name__ == "__main__":
    unittest.main()
