"""Routing and synthetic state exploration, not production proof or agent evaluation."""
from pathlib import Path
import unittest

from demo_product_invariants import (
    State, SENT, TIMED_OUT, explore, invariant, successors,
)

ROOT = Path(__file__).resolve().parents[1]
REF = "references/shared/product-invariant-verification.md"


class TestProductInvariantHandoff(unittest.TestCase):
    def test_roles_and_indexes_route_to_contract(self):
        for role in ("product_project_manager", "backend_engineer", "qa_test_engineer",
                     "executive_council"):
            with self.subTest(role=role):
                text = (ROOT / "agents" / f"{role}_agent_md.md").read_text()
                self.assertIn(f"../{REF}", text)
        for index in ("AGENTS.md", "PROJECT_INDEX.md"):
            self.assertIn(REF, (ROOT / index).read_text())

    def test_clean_model_exhausts_scope_and_restores(self):
        first = explore()
        self.assertEqual(first["status"], "bounded_model_pass")
        self.assertGreater(first["visited"], 1)
        self.assertEqual(first, explore())

    def test_known_mutation_fails_same_property(self):
        result = explore(attempt_scoped_keys=True)
        self.assertEqual(result["status"], "property_violation")
        self.assertGreaterEqual(max(result["captures"]), 2)
        self.assertEqual(result["trace"][0].split("attempt=")[1].split(",")[0], "0")
        self.assertIn("attempt=1", result["trace"][-1])

    def test_timeout_then_retry_stable_key(self):
        first = next(s for _, s in successors(State()) if s.attempts[0] == SENT)
        timed = next(s for _, s in successors(first) if s.attempts[0] == TIMED_OUT)
        retry = next(s for _, s in successors(timed) if s.attempts[1] == SENT)
        self.assertTrue(invariant(retry))
        self.assertEqual(first.captured_keys, retry.captured_keys)

    def test_timeout_then_retry_mutated_key(self):
        def step(state, index, status):
            return next(s for _, s in successors(state, True) if s.attempts[index] == status)
        first = step(State(), 0, SENT)
        timed = step(first, 0, TIMED_OUT)
        retry = step(timed, 1, SENT)
        self.assertFalse(invariant(retry))

    def test_separate_purchases_can_capture(self):
        first = next(s for _, s in successors(State()) if s.attempts[0] == SENT)
        second_purchase = next(s for _, s in successors(first) if s.attempts[2] == SENT)
        self.assertTrue(invariant(second_purchase))
        self.assertEqual(len(second_purchase.captured_keys), 2)


if __name__ == "__main__":
    unittest.main()
