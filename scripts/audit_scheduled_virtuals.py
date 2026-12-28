#!/usr/bin/env python3
"""Read-only retrospective model and paper-wager audit for Scheduled Virtuals."""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
from decimal import Decimal
import json
from pathlib import Path
import sqlite3
import sys

from replay_scheduled_virtuals import paired_round_interval, scores

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agents-skills/skills/forecast-journal-and-calibration/scripts"))
from score_journal import read_journal, timestamp


def price_proxy(row):
    """Proportional no-vig proxy; embedded prices alone do not prove quote synchronization."""
    try:
        a, b = (Decimal(str(row[key])) for key in ("decimal_odds", "opposite_odds"))
    except (KeyError, ArithmeticError, TypeError, ValueError):
        return None
    if not all(p.is_finite() and p > 1 for p in (a, b)):
        return None
    return b / (a + b)


def compare(rows):
    result = {"n": len(rows), "observed_win_rate": sum(r[2] for r in rows) / len(rows)}
    for name, index in (("forecast", 0), ("baseline", 1), ("embedded_price_proxy", 3)):
        subset = [r for r in rows if r[index] is not None]
        result[name] = scores((r[index], r[2]) for r in subset)
        # Always compare the model on exactly the same observations.
        result[name]["matched_forecast"] = scores((r[0], r[2]) for r in subset)
        bins = defaultdict(list)
        for r in subset:
            bins[min(int(r[index] * 10), 9)].append((r[index], r[2]))
        result[name]["calibration"] = [
            {"band": [i / 10, (i + 1) / 10], "n": len(pairs),
             "mean_probability": float(sum(p for p, _ in pairs) / len(pairs)),
             "observed_rate": sum(y for _, y in pairs) / len(pairs)}
            for i, pairs in sorted(bins.items())]
        if name != "forecast":
            # Inputs with no season/round identity cannot support a round-cluster interval.
            blocks = defaultdict(list)
            for r in subset:
                if r[4] is not None:
                    blocks[r[4]].append(float((r[0] - r[2])**2 - (r[index] - r[2])**2))
            result[name]["paired_brier_delta_by_round"] = (
                paired_round_interval(({key}, sum(vals) / len(vals)) for key, vals in blocks.items())
                if subset and all(r[4] is not None for r in subset) else None
            )
    return result


def is_england_target(target):
    return target.startswith(("sportybet:scheduled:england:", "sportybet-england:"))


def forecast_audit(records, as_of):
    forecasts, outcomes = read_journal(
        (json.dumps(r) for r in records if r["type"] in ("forecast", "outcome")), as_of)
    groups, excluded = defaultdict(list), Counter()
    for target, revisions in forecasts.items():
        if not is_england_target(target):
            excluded["outside_england_scope"] += len(revisions)
            continue
        outcome = outcomes.get(target)
        selected = False
        for f in revisions:
            selection = (f.get("selection") or "").strip().lower().replace(" goals", "").replace(" ", "-")
            if f["mode"] != "prospective" or not selection:
                excluded["non_prospective_or_ticket_forecast"] += 1
            elif selection not in {
                "over-1.5", "over-2.5", "under-3.5", "under-4.5"
            }:
                excluded["outside_goal_market_scope"] += 1
            elif selected:
                excluded["later_revision"] += 1
            elif outcome is None or outcome["status"] != "resolved":
                excluded["unresolved"] += 1
            elif f["cutoff"] >= outcome["observed"]:
                excluded["outcome_already_observable"] += 1
            elif set(f["model"]) != {"win", "loss"} or outcome["outcome"] not in f["model"]:
                excluded["nonbinary"] += 1
            elif f.get("projected_close_at") and f["cutoff"] >= timestamp(f["projected_close_at"]):
                excluded["after_projected_close"] += 1
            else:
                selected = True
                group = (f["model_version"], f["baseline_id"], f["rules_version"], f["target_kind"])
                round_key = (
                    (f["season_id"], str(f["round_id"]))
                    if f.get("season_id") and f.get("round_id") else None
                )
                row = (f["model"]["win"], f["base"]["win"], int(outcome["outcome"] == "win"),
                       price_proxy(f), round_key)
                groups[(*group, "all")].append(row)
                groups[(*group, selection.replace(" ", "-"))].append(row)
    return {"excluded": dict(excluded), "groups": [
        dict(compare(rows), model_version=model, baseline_id=base, rules_version=rules, target_kind=kind, selection=selection)
        for (model, base, rules, kind, selection), rows in sorted(groups.items())
    ]}


def is_virtual(ticket):
    return (ticket.get("product") == "Scheduled Virtuals"
            or (not ticket.get("product") and ticket.get("source") == "https://www.sportybet.com/ng/virtual/"))


def paper_audit(records, as_of):
    eligible = [r for r in records if r["type"] in ("ticket", "wager", "settlement")
                and timestamp(r["recorded_at"]) <= as_of]
    tickets = {r["id"]: r for r in eligible if r["type"] == "ticket" and is_virtual(r)}
    settlements = {r["wager_id"]: r for r in eligible if r["type"] == "settlement"}
    groups = defaultdict(list)
    for wager in eligible:
        if wager["type"] != "wager" or wager["mode"] != "paper" or wager["ticket_id"] not in tickets:
            continue
        ticket = tickets[wager["ticket_id"]]
        settlement = settlements.get(wager["id"], {})
        row = (wager["stake_minor"], settlement)
        unit = wager["unit"]
        groups[(unit, "aggregate", "all", "all")].append(row)
        groups[(unit, "length", str(len(ticket["legs"])), "all")].append(row)
        groups[(unit, "policy", "all", ticket.get("policy", "unspecified"))].append(row)
    output = []
    for (unit, dimension, legs, policy), rows in sorted(groups.items()):
        statuses = Counter(s.get("status", "pending") for _, s in rows)
        settled = [(stake, s["gross_return_minor"]) for stake, s in rows if "gross_return_minor" in s]
        stake, gross = sum(x for x, _ in settled), sum(y for _, y in settled)
        decisive = statuses["win"] + statuses["loss"]
        output.append({"unit": unit, "dimension": dimension, "legs": legs, "policy": policy, "wagers": len(rows),
                       "statuses": dict(statuses), "decisive_win_rate": statuses["win"] / decisive if decisive else None,
                       "settled_stake_minor": stake, "gross_return_minor": gross, "net_minor": gross - stake,
                       "paper_roi": float(Decimal(gross - stake) / stake) if stake else None})
    return {"decisions": dict(Counter(t["decision"] for t in tickets.values())), "groups": output,
            "overlap_warning": "Descriptive only; overlapping wagers are not independent trials."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / ".local/sportybet-journal.sqlite3")
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args()
    try:
        as_of = timestamp(args.as_of)
        with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            records = [json.loads(p) for p, in db.execute("SELECT payload FROM records ORDER BY sequence")]
        report = {"as_of": as_of.isoformat(), "evaluation": "retrospective diagnostic; no model promotion",
                  "price_proxy": "embedded two-way quotes; synchronization and completeness not independently verified",
                  "calibration_scope": "England scheduled goal markets; paired intervals use equal-weight identified rounds",
                  "forecasts": forecast_audit(records, as_of), "paper": paper_audit(records, as_of)}
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
