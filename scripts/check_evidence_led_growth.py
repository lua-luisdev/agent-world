#!/usr/bin/env python3
"""Evaluate synthetic declarations; no source verification, campaigns, or action authority."""
import argparse
import json
from datetime import date
from pathlib import Path

from qualify_demo_lead import route, verified_evidence


def _date(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def forward_plan(candidate):
    if candidate.get("suppressed") is True or candidate.get("deduplicated") is False or candidate.get("source_permitted") is False:
        return "stop"
    if candidate.get("kind") == "procurement":
        return route(candidate)
    if candidate.get("plan_status") in ("completed", "cancelled"):
        return "stop"
    if not (candidate.get("kind") == "private"
            and candidate.get("suppressed") is False
            and candidate.get("deduplicated") is True
            and candidate.get("source_permitted") is True
            and candidate.get("plan_status") in ("planned", "in_progress")
            and verified_evidence(candidate, candidate.get("plan_evidence_id"))
            and verified_evidence(candidate, candidate.get("status_evidence_id"))):
        return "hold_research"
    published = _date(candidate.get("published_on"))
    checked = _date(candidate.get("checked_on"))
    as_of = _date(candidate.get("as_of"))
    milestone = _date(candidate.get("milestone_on"))
    freshness = candidate.get("max_status_age_days")
    if not (published and checked and as_of and milestone
            and published <= checked <= as_of
            and type(freshness) is int and freshness >= 0
            and (as_of - checked).days <= freshness
            and milestone > as_of):
        return "hold_research"
    evidence = candidate["evidence"]
    plan = next(item for item in evidence if item["id"] == candidate["plan_evidence_id"])
    status = next(item for item in evidence if item["id"] == candidate["status_evidence_id"])
    plan_observed = _date(plan["observed_at"])
    status_observed = _date(status["observed_at"])
    if not (plan_observed and status_observed and published <= plan_observed <= checked
            and status_observed == checked):
        return "hold_research"
    qualified = route(candidate)
    if qualified not in ("internal_concept", "internal_audit_or_question"):
        return qualified
    if not (candidate.get("one_solution") is True
            and candidate.get("counterexample_considered") is True
            and candidate.get("approved_delivery_capability") is True):
        return "hold_research"
    return "internal_tailored_draft"


def assessment_experiment(plan):
    """Assess declared ethical experiment design; never judge actual consent or profit."""
    conditions = (
        "result_before_contact", "contact_optional", "marketing_opt_in_separate",
        "marketing_opt_in_default_off", "suppression_respected", "data_minimized",
        "recommendation_grounded", "unknown_allowed", "no_invented_claims",
        "matched_cohorts", "frozen_measurement_window", "qualified_inquiry_defined",
        "cost_ceiling_defined", "minimum_sample_or_stop_rule", "contribution_costs_included",
    )
    if not all(plan.get(condition) is True for condition in conditions):
        return "revise_before_review"
    return "internal_experiment_review"


def evaluate(fixture):
    if fixture.get("synthetic") is not True:
        raise ValueError("Only synthetic fixtures are supported")
    if fixture.get("kind") == "forward_plan":
        return forward_plan(fixture["input"])
    if fixture.get("kind") == "assessment":
        return assessment_experiment(fixture["input"])
    raise ValueError("Unknown fixture type")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    args = parser.parse_args()
    fixtures = json.loads(args.fixtures.read_text(encoding="utf-8"))
    if not isinstance(fixtures, list) or not fixtures:
        parser.error("Expected a nonempty synthetic fixture list")
    failed = False
    for fixture in fixtures:
        decision = evaluate(fixture)
        print(f'{fixture["fixture"]}: {decision}')
        failed = failed or decision != fixture["expected"]
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
