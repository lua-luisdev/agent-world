"""Synthetic reports test the review gate, never the external scanner."""
import io
import json
import unittest
from unittest.mock import patch, mock_open

from check_skill_intake_report import main, review_gate, load_report

VERSION = "test-version"


def fixture():
    return {
        "skill": {"name": "sample", "source": "/candidate"},
        "execution_successful": True,
        "analysis_completeness": {"status": "complete", "is_complete": True},
        "metadata": {"llm_requested": False, "skillspector_version": VERSION},
        "risk_assessment": {
            "recommendation": "SAFE", "severity": "LOW", "score": 0,
            "max_issue_severity": "NONE",
        },
        "components": [{"path": "SKILL.md"}],
        "issues": [],
    }


class SkillIntakeGateTests(unittest.TestCase):
    def test_clean_report_advances_to_review_only(self):
        self.assertIsNone(review_gate(fixture(), 0, VERSION))
        output = io.StringIO()
        with patch("check_skill_intake_report.LOCK") as lock:
            lock.open = mock_open(read_data=json.dumps({"version": VERSION}))
            code = main(["--scan-exit-code", "0"], io.BytesIO(json.dumps(fixture()).encode()), output)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output.getvalue())["decision"], "REVIEW_REQUIRED")
        self.assertIs(json.loads(output.getvalue())["install_authorized"], False)

    def test_nonzero_exit_holds_even_clean_report(self):
        for code in (1, 2, -1, None, False):
            with self.subTest(code=code):
                self.assertIsNotNone(review_gate(fixture(), code, VERSION))

    def test_incomplete_or_failed_scan_holds(self):
        for key, value in (
            ("execution_successful", False),
            ("execution_successful", 1),
            ("analysis_completeness", {"is_complete": False, "status": "partial"}),
            ("analysis_completeness", {"is_complete": True, "status": "partial"}),
        ):
            with self.subTest(key=key, value=value):
                report = fixture()
                report[key] = value
                self.assertIsNotNone(review_gate(report, 0, VERSION))

    def test_semantic_or_wrong_version_holds(self):
        for metadata in (
            {"llm_requested": True, "skillspector_version": VERSION},
            {"llm_requested": False, "skillspector_version": "unknown"},
            {"llm_requested": False, "skillspector_version": VERSION, "inference_usage": [{}]},
            {"llm_requested": False, "skillspector_version": VERSION, "llm_error": "failure"},
            {},
        ):
            with self.subTest(metadata=metadata):
                report = fixture()
                report["metadata"] = metadata
                self.assertIsNotNone(review_gate(report, 0, VERSION))

    def test_risk_and_findings_hold(self):
        for key, value in (
            ("recommendation", "CAUTION"),
            ("recommendation", "DO_NOT_INSTALL"),
            ("severity", "HIGH"),
            ("score", 1),
            ("score", False),
            ("max_issue_severity", "LOW"),
        ):
            with self.subTest(key=key):
                report = fixture()
                report["risk_assessment"][key] = value
                self.assertIsNotNone(review_gate(report, 0, VERSION))
        for key in ("issues", "suppressed"):
            for value in ([{"severity": "LOW"}], None, {}):
                report = fixture()
                report[key] = value
                self.assertIsNotNone(review_gate(report, 0, VERSION))

    def test_missing_fields_or_recursive_shape_hold(self):
        for key in fixture():
            report = fixture()
            report.pop(key)
            self.assertIsNotNone(review_gate(report, 0, VERSION), key)
        report = fixture()
        report["skills"] = [fixture()]
        self.assertIsNotNone(review_gate(report, 0, VERSION))
        self.assertIsNotNone(review_gate([], 0, VERSION))

    def test_malformed_json_and_duplicate_keys_hold(self):
        for raw in (b"", b"{", b'{"a":0,"a":1}', b'{"a":NaN}', b'{"a":Infinity}'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    load_report(io.BytesIO(raw))

    def test_hold_output_does_not_echo_candidate_material(self):
        report = fixture()
        report["issues"] = [{"private_excerpt": "DO-NOT-ECHO"}]
        output = io.StringIO()
        with patch("check_skill_intake_report.LOCK") as lock:
            lock.open = mock_open(read_data=json.dumps({"version": VERSION}))
            code = main(["--scan-exit-code", "0"], io.BytesIO(json.dumps(report).encode()), output)
        self.assertEqual(code, 1)
        self.assertNotIn("DO-NOT-ECHO", output.getvalue())
        self.assertEqual(json.loads(output.getvalue())["decision"], "HOLD")
        self.assertIs(json.loads(output.getvalue())["install_authorized"], False)


if __name__ == "__main__":
    unittest.main()
