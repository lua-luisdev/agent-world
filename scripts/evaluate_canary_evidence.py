#!/usr/bin/env python3
"""Offline, narrow canary error-rate gate example; does not authorize a release."""

import argparse
import json
from fractions import Fraction


def integer(value, minimum, maximum=None):
    return type(value) is int and value >= minimum and (maximum is None or value <= maximum)


def evaluate(record):
    """Return a diagnostic, never a production command."""
    if not isinstance(record, dict):
        return "HOLD", "invalid record"
    if record.get("integrity_breach") is True:
        return "STOP", "confirmed integrity breach"
    if record.get("integrity_breach") is not False:
        return "HOLD", "integrity evidence absent"
    for key in ("telemetry_fresh", "cohorts_comparable", "dwell_complete"):
        if record.get(key) is not True:
            return "HOLD", key + " not verified"

    minimum = record.get("minimum_requests_per_cohort")
    maximum = record.get("max_candidate_error_bps")
    excess = record.get("max_excess_error_bps")
    if not integer(minimum, 1) or not integer(maximum, 0, 10000) or not integer(excess, 0, 10000):
        return "HOLD", "invalid pre-agreed thresholds"

    counts = []
    for name in ("candidate", "control"):
        cohort = record.get(name)
        if not isinstance(cohort, dict):
            return "HOLD", "missing " + name
        requests = cohort.get("requests")
        errors = cohort.get("errors")
        if not integer(requests, 0) or not integer(errors, 0, requests):
            return "HOLD", "invalid " + name + " counts"
        if requests < minimum:
            return "HOLD", "insufficient " + name + " sample"
        counts.append(Fraction(errors * 10000, requests))

    candidate, control = counts
    if candidate > maximum or candidate - control > excess:
        return "STOP", "pre-agreed error-rate guardrail exceeded"
    return "SIGNAL_PASS", "error-rate gate only; all other gates and authorization remain"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="JSON evidence file; use synthetic inputs for demonstration")
    args = parser.parse_args()
    try:
        with open(args.record, encoding="utf-8") as source:
            decision, reason = evaluate(json.load(source))
    except (OSError, ValueError):
        decision, reason = "HOLD", "evidence unavailable or malformed"
    print(json.dumps({"decision": decision, "reason": reason}))
    return 0 if decision == "SIGNAL_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
