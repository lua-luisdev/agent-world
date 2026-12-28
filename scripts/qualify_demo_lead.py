#!/usr/bin/env python3
"""Offline example of declared lead-routing gates; never verifies sources or authorizes external action."""
import argparse
import json
from datetime import date, datetime
from pathlib import Path


def verified_evidence(lead, evidence_id):
    if not isinstance(evidence_id, str) or not evidence_id.strip():
        return False
    evidence = lead.get("evidence", [])
    if not isinstance(evidence, list):
        return False
    matches = [entry for entry in evidence if isinstance(entry, dict) and entry.get("id") == evidence_id]
    if len(matches) != 1:
        return False
    item = matches[0]
    if item.get("status") != "verified" or not all(
        isinstance(item.get(key), str) and item[key].strip()
        for key in ("source", "observed_at", "observation")
    ):
        return False
    try:
        date.fromisoformat(item["observed_at"])
    except ValueError:
        return False
    return True


def aware_datetime(value):
    try:
        result = datetime.fromisoformat(value)
        return result if result.utcoffset() is not None else None
    except (TypeError, ValueError):
        return None


def route(lead):
    """Return an internal routing label, never a send/submit/spend decision."""
    if lead.get("suppressed") is True or lead.get("source_permitted") is False or lead.get("deduplicated") is False:
        return "stop"
    if (lead.get("suppressed") is not False or lead.get("source_permitted") is not True
            or lead.get("deduplicated") is not True):
        return "hold_research"
    if lead.get("kind") == "procurement":
        deadline, checked = (aware_datetime(lead.get(key)) for key in ("deadline_at", "checked_at"))
        if (deadline and checked and deadline <= checked) or lead.get("open_status") is False or lead.get("mandatory_requirements_met") is False:
            return "stop"
        if not (deadline and checked and verified_evidence(lead, lead.get("official_notice_evidence_id"))
                and lead.get("open_status") is True and lead.get("mandatory_requirements_met") is True):
            return "hold_procurement_review"
        return "formal_process_review"
    if lead.get("kind") != "private":
        return "hold_research"
    if not (verified_evidence(lead, lead.get("specific_friction_evidence_id"))
            and lead.get("delivery_fit") is True and lead.get("buyer_route") is True):
        return "hold_research"
    if lead.get("demo_adds_value") is True and lead.get("within_concept_budget") is True:
        return "internal_concept"
    return "internal_audit_or_question"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    args = parser.parse_args()
    fixtures = json.loads(args.fixtures.read_text(encoding="utf-8"))
    for fixture in fixtures:
        if fixture.get("synthetic") is not True:
            parser.error("This CLI is restricted to synthetic fixtures")
        result = route(fixture["lead"])
        print(f'{fixture["fixture"]}: {result}')
        if result != fixture["expected"]:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
