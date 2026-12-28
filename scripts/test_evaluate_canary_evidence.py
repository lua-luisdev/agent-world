import copy
import unittest

from evaluate_canary_evidence import evaluate


EXAMPLE = {
    "integrity_breach": False,
    "telemetry_fresh": True,
    "cohorts_comparable": True,
    "dwell_complete": True,
    "minimum_requests_per_cohort": 100,
    "max_candidate_error_bps": 200,
    "max_excess_error_bps": 100,
    "candidate": {"requests": 200, "errors": 4},
    "control": {"requests": 100, "errors": 1},
}


class CanaryEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.record = copy.deepcopy(EXAMPLE)

    def check(self, expected):
        self.assertEqual(evaluate(self.record)[0], expected)

    def test_exact_boundary_only_passes_one_signal(self):
        self.check("SIGNAL_PASS")

    def test_absolute_threshold_fails(self):
        self.record["candidate"]["errors"] = 5
        self.check("STOP")

    def test_relative_threshold_fails_inside_absolute_limit(self):
        self.record["control"]["errors"] = 0
        self.check("STOP")

    def test_no_traffic_is_not_pass(self):
        self.record["candidate"] = {"requests": 0, "errors": 0}
        self.check("HOLD")

    def test_low_control_sample_is_not_pass(self):
        self.record["control"] = {"requests": 99, "errors": 0}
        self.check("HOLD")

    def test_stale_or_incomparable_or_incomplete_is_hold(self):
        for key in ("telemetry_fresh", "cohorts_comparable", "dwell_complete"):
            self.record[key] = False
            self.check("HOLD")
            self.record[key] = True

    def test_integrity_breach_stops_even_without_traffic(self):
        self.record = {"integrity_breach": True}
        self.check("STOP")

    def test_no_integrity_evidence_holds(self):
        del self.record["integrity_breach"]
        self.check("HOLD")

    def test_rejects_impossible_counts_and_invalid_thresholds(self):
        self.record["candidate"]["errors"] = 201
        self.check("HOLD")
        self.record = copy.deepcopy(EXAMPLE)
        self.record["minimum_requests_per_cohort"] = True
        self.check("HOLD")
        self.record["minimum_requests_per_cohort"] = 100
        self.record["max_candidate_error_bps"] = -1
        self.check("HOLD")

    def test_non_mapping_or_missing_fields_holds(self):
        for record in (None, [], {}, 3):
            self.assertEqual(evaluate(record)[0], "HOLD")


if __name__ == "__main__":
    unittest.main()
