#!/usr/bin/env python3
"""Read one SkillSpector static report from stdin; never execute or install a skill."""
import argparse
import json
from pathlib import Path
import sys

LOCK = Path(__file__).resolve().parents[1] / "references/cybersecurity/skillspector-reviewed-release.json"
MAX_REPORT_BYTES = 16 * 1024 * 1024


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate report key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("invalid JSON constant")


def load_report(stream):
    data = stream.read(MAX_REPORT_BYTES + 1)
    if not data or len(data) > MAX_REPORT_BYTES:
        raise ValueError("empty or oversized report")
    return json.loads(data, object_pairs_hook=unique_object, parse_constant=reject_constant)


def review_gate(report, scan_exit_code, expected_version):
    """Return a generic hold reason or None (manual review eligibility only)."""
    if type(scan_exit_code) is not int or scan_exit_code != 0:
        return "scanner exit status not successful"
    if not isinstance(report, dict) or "skills" in report:
        return "expected one candidate report"
    if report.get("execution_successful") is not True:
        return "scanner execution not successful"

    metadata = report.get("metadata")
    if not isinstance(metadata, dict) or metadata.get("llm_requested") is not False:
        return "expected static-only scan"
    if metadata.get("skillspector_version") != expected_version:
        return "scanner version differs from candidate lock"
    if metadata.get("llm_error") or metadata.get("inference_usage"):
        return "contradictory semantic evidence"

    completeness = report.get("analysis_completeness")
    if (
        not isinstance(completeness, dict)
        or completeness.get("is_complete") is not True
        or completeness.get("status") != "complete"
    ):
        return "analysis incomplete"

    skill = report.get("skill")
    components = report.get("components")
    if (
        not isinstance(skill, dict)
        or not isinstance(skill.get("name"), str)
        or not skill["name"].strip()
        or not isinstance(skill.get("source"), str)
        or not skill["source"].strip()
        or not isinstance(components, list)
        or not components
        or not all(isinstance(c, dict) and isinstance(c.get("path"), str) and c["path"].strip() for c in components)
    ):
        return "candidate provenance or component inventory missing"

    risk = report.get("risk_assessment")
    if (
        not isinstance(risk, dict)
        or risk.get("recommendation") != "SAFE"
        or risk.get("severity") != "LOW"
        or risk.get("max_issue_severity") != "NONE"
        or type(risk.get("score")) not in (int, float)
        or risk["score"] != 0
    ):
        return "risk assessment not clean"

    if report.get("issues") != [] or report.get("suppressed", []) != []:
        return "active, suppressed, or unknown findings"

    return None


def main(argv=None, stdin=None, stdout=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan-exit-code", type=int, required=True)
    args = parser.parse_args(argv)
    if stdin is None:
        stdin = sys.stdin.buffer
    if stdout is None:
        stdout = sys.stdout

    try:
        with LOCK.open(encoding="utf-8") as lock_file:
            lock = json.load(lock_file)
        version = lock["version"]
        if not isinstance(version, str) or not version.strip():
            raise ValueError("invalid scanner lock")
        report = load_report(stdin)
        hold = review_gate(report, args.scan_exit_code, version)
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        hold = "invalid or unreadable scanner evidence"

    output = {
        "decision": "HOLD" if hold else "REVIEW_REQUIRED",
        "reason": hold or "clean static report; independent human review still required",
        "install_authorized": False,
    }
    print(json.dumps(output), file=stdout)
    return 1 if hold else 0


if __name__ == "__main__":
    raise SystemExit(main())
