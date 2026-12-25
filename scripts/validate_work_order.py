#!/usr/bin/env python3
"""Validate reusable work-order v1 structure; never authorize or dispatch work."""
import argparse
import json
from pathlib import Path
import re


def validate(order):
    errors = []

    def obj(value, keys, path):
        if not isinstance(value, dict) or set(value) != set(keys.split()):
            errors.append(f"{path}: expected exact object fields ({keys})")
            return None
        return value

    def string(value, path):
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{path}: expected nonempty string")

    def integer(value, path, minimum=0):
        if type(value) is not int or value < minimum:
            errors.append(f"{path}: expected integer >= {minimum}")

    def choice(value, choices, path):
        if not isinstance(value, str) or value not in choices.split():
            errors.append(f"{path}: invalid value")

    def currency(value, path):
        if not isinstance(value, str) or not re.fullmatch(r"[A-Z]{3}", value):
            errors.append(f"{path}: expected currency code shape XXX")

    def strings(value, path, minimum=0):
        if not isinstance(value, list) or len(value) < minimum:
            errors.append(f"{path}: expected list of strings of length >= {minimum}")
            return
        for i, item in enumerate(value):
            string(item, f"{path}[{i}]")
        if all(isinstance(item, str) for item in value) and len(set(value)) != len(value):
            errors.append(f"{path}: duplicate values")

    def versions(value, path):
        if not isinstance(value, list):
            errors.append(f"{path}: expected list of versioned pointers")
            return
        seen = set()
        for i, raw in enumerate(value):
            item_path = f"{path}[{i}]"
            item = obj(raw, "id revision", item_path)
            if item is not None:
                string(item["id"], item_path + ".id")
                integer(item["revision"], item_path + ".revision", 1)
                if isinstance(item["id"], str):
                    if item["id"] in seen:
                        errors.append(f"{path}: duplicate id")
                    seen.add(item["id"])

    keys = (
        "schema_version work_order_id revision venture_id objective owner_role reviewer_role "
        "depends_on input_versions evidence_ids permitted_tools run_budget output_contract "
        "state blocker next_action execution external_action approval effect output review"
    )
    o = obj(order, keys, "work_order")
    if o is None:
        return errors

    if type(o["schema_version"]) is not int or o["schema_version"] != 1:
        errors.append("schema_version: expected 1")
    for key in "work_order_id venture_id objective owner_role reviewer_role".split():
        string(o[key], key)
    integer(o["revision"], "revision", 1)
    versions(o["depends_on"], "depends_on")
    if isinstance(o["depends_on"], list) and any(
        isinstance(d, dict) and d.get("id") == o["work_order_id"] for d in o["depends_on"]
    ):
        errors.append("depends_on: work order cannot depend on itself")
    versions(o["input_versions"], "input_versions")
    strings(o["evidence_ids"], "evidence_ids")
    strings(o["permitted_tools"], "permitted_tools")

    budget = obj(o["run_budget"], "max_seconds max_tool_calls max_spend_minor currency", "run_budget")
    if budget is not None:
        for key in "max_seconds max_tool_calls max_spend_minor".split():
            integer(budget[key], "run_budget." + key)
        currency(budget["currency"], "run_budget.currency")
    contract = obj(o["output_contract"], "kind criteria", "output_contract")
    if contract is not None:
        string(contract["kind"], "output_contract.kind")
        strings(contract["criteria"], "output_contract.criteria", 1)

    state = o["state"]
    choice(state, "planned ready running awaiting_review awaiting_approval blocked completed cancelled", "state")
    if state == "blocked":
        string(o["blocker"], "blocker")
    elif o["blocker"] is not None:
        errors.append("blocker: only present in blocked state")
    next_action = obj(o["next_action"], "role description", "next_action")
    if next_action is not None:
        for key in next_action:
            string(next_action[key], "next_action." + key)
    run = obj(o["execution"], "status evidence_id", "execution")
    if run is not None:
        choice(run["status"], "planned not_run observed", "execution.status")
        if run["status"] == "observed":
            string(run["evidence_id"], "execution.evidence_id")
        elif run["evidence_id"] is not None:
            errors.append("execution.evidence_id: only present for observed execution")
        if state in ("running", "awaiting_review", "awaiting_approval", "completed") and run["status"] != "observed":
            errors.append("state: requires observed execution evidence")

    action = o["external_action"]
    action_obj = None
    if action is not None:
        action_obj = obj(action, "action destination artifact_id artifact_revision max_spend_minor currency", "external_action")
        if action_obj is not None:
            for key in "action destination artifact_id".split():
                string(action_obj[key], "external_action." + key)
            integer(action_obj["artifact_revision"], "external_action.artifact_revision", 1)
            integer(action_obj["max_spend_minor"], "external_action.max_spend_minor")
            currency(action_obj["currency"], "external_action.currency")
            if budget is not None:
                if budget["currency"] != action_obj["currency"]:
                    errors.append("external_action.currency: differs from run_budget")
                if type(budget["max_spend_minor"]) is int and type(action_obj["max_spend_minor"]) is int:
                    if action_obj["max_spend_minor"] > budget["max_spend_minor"]:
                        errors.append("external_action: spend exceeds run_budget")
    if state == "awaiting_approval" and action is None:
        errors.append("awaiting_approval: external_action required")

    approval = obj(o["approval"], "status reference_id scope", "approval")
    if approval is not None:
        choice(approval["status"], "not_required pending rejected stale granted", "approval.status")
        if action is None:
            if approval != {"status": "not_required", "reference_id": None, "scope": None}:
                errors.append("approval: internal work must have not_required with no reference/scope")
        elif approval["status"] == "not_required":
            errors.append("approval: external action requires an approval gate")
        elif approval["status"] == "granted":
            string(approval["reference_id"], "approval.reference_id")
            # Compare canonical representations, not Python's bool/int equality.
            if json.dumps(approval["scope"], sort_keys=True) != json.dumps(action, sort_keys=True):
                errors.append("approval.scope: does not match exact current external_action")
        elif approval["status"] == "pending":
            if approval["reference_id"] is not None or approval["scope"] is not None:
                errors.append("approval: pending is not a granted decision")
        if action is not None and state == "completed" and approval["status"] != "granted":
            errors.append("completed external action: requires granted approval record")

    effect = o["effect"]
    if effect is not None:
        effect_obj = obj(effect, "evidence_id approval_reference_id", "effect")
        if effect_obj is not None:
            string(effect_obj["evidence_id"], "effect.evidence_id")
            string(effect_obj["approval_reference_id"], "effect.approval_reference_id")
            if action is None or approval is None or approval["status"] != "granted":
                errors.append("effect: requires external action and granted approval record")
            elif effect_obj["approval_reference_id"] != approval["reference_id"]:
                errors.append("effect: approval reference does not match")
        if state != "completed":
            errors.append("effect: observed outward effect belongs to a completed order")
    if action is not None and state == "completed" and effect is None:
        errors.append("completed external action: requires separate outward-effect evidence")

    output = o["output"]
    output_obj = None
    if output is not None:
        output_obj = obj(output, "artifact_id revision summary evidence_ids", "output")
        if output_obj is not None:
            string(output_obj["artifact_id"], "output.artifact_id")
            integer(output_obj["revision"], "output.revision", 1)
            string(output_obj["summary"], "output.summary")
            strings(output_obj["evidence_ids"], "output.evidence_ids", 1)
    if state in ("awaiting_review", "awaiting_approval", "completed") and output_obj is None:
        errors.append("state: requires output artifact")
    if output_obj is not None and action_obj is not None:
        if (output_obj["artifact_id"], output_obj["revision"]) != (action_obj["artifact_id"], action_obj["artifact_revision"]):
            errors.append("external_action: does not identify current output artifact and revision")

    review = obj(o["review"], "status reviewer_role output_id output_revision evidence_ids", "review")
    if review is not None:
        choice(review["status"], "not_run passed failed blocked", "review.status")
        strings(review["evidence_ids"], "review.evidence_ids", int(review["status"] in ("passed", "failed")))
        if review["status"] == "not_run":
            if any(review[k] is not None for k in ("reviewer_role", "output_id", "output_revision")) or review["evidence_ids"] != []:
                errors.append("review: not_run cannot have review evidence/binding")
        elif review["status"] in ("passed", "failed"):
            string(review["reviewer_role"], "review.reviewer_role")
            string(review["output_id"], "review.output_id")
            integer(review["output_revision"], "review.output_revision", 1)
            if review["reviewer_role"] != o["reviewer_role"]:
                errors.append("review.reviewer_role: differs from assigned reviewer")
            if output_obj is None or (review["output_id"], review["output_revision"]) != (output_obj["artifact_id"], output_obj["revision"]):
                errors.append("review: does not bind current output artifact and revision")
        if state in ("awaiting_approval", "completed") and review["status"] != "passed":
            errors.append("state: requires passed output review")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    path = parser.parse_args().path
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        print("Cannot parse UTF-8 JSON work order.")
        return 1
    errors = validate(record)
    if errors:
        print("\n".join(errors))
        return 1
    print("Work-order v1 record passes local contract checks (not runtime authorization).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
