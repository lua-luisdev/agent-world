#!/usr/bin/env python3
"""Compare frozen Scheduled Virtuals leg and ticket policies on the same decisions."""

import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
import math
from pathlib import Path
import random


ONE = Decimal(1)
MODELS = ("baseline_probability", "candidate_probability")


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("timestamps must include a timezone")
    return parsed


def decimal(value, minimum, maximum=Decimal("Infinity")):
    number = Decimal(str(value))
    if not number.is_finite() or not minimum <= number <= maximum:
        raise ValueError(f"decimal outside [{minimum}, {maximum}]: {value}")
    return number


def load_decisions(lines, *, max_quote_age_seconds=None, next_rounds=None):
    last_decision = None
    seen = set()
    event_times = {}
    for line in lines:
        if not line.strip():
            continue
        record = json.loads(line)
        decision = timestamp(record["decision_at"])
        if last_decision is not None and decision <= last_decision:
            raise ValueError("decisions must be strictly chronological")
        last_decision = decision
        rows = []
        offsets = {}
        for candidate in record["candidates"]:
            row = dict(candidate)
            key = tuple(row[name] for name in ("event_id", "market", "selection"))
            round_id = row["round_id"]
            if any(not isinstance(value, str) or not value.strip() for value in (*key, round_id)):
                raise ValueError("event, market, selection and round IDs must be nonempty strings")
            if key in seen:
                raise ValueError(f"duplicate event, market and selection: {key}")
            seen.add(key)
            close = timestamp(row["closes_at"])
            capture = timestamp(row["captured_at"])
            if not capture <= decision < close:
                raise ValueError(f"quote was unavailable or closed at decision: {key}")
            if next_rounds is not None:
                offset = row.get("round_offset")
                if type(offset) is not int or offset < 1:
                    raise ValueError(f"round_offset must be a positive integer: {key}")
                if offsets.setdefault(offset, round_id) != round_id or offsets.setdefault(round_id, offset) != offset:
                    raise ValueError(f"round_offset and round_id disagree: {key}")
            if event_times.setdefault(row["event_id"], round_id) != round_id:
                raise ValueError(f"event assigned to multiple rounds: {key}")
            if row.get("settlement") not in {None, "win", "loss", "void"}:
                raise ValueError(f"invalid settlement: {key}")
            if row.get("settlement") and timestamp(row["outcome_at"]) <= close:
                raise ValueError(f"outcome was available at or before close: {key}")
            row["odds"] = decimal(row["odds"], ONE)
            if row["odds"] == ONE:
                raise ValueError(f"offered odds must exceed 1: {key}")
            for model in MODELS:
                row[model] = decimal(row[model], Decimal(0), ONE)
            if max_quote_age_seconds is not None and (decision - capture).total_seconds() > max_quote_age_seconds:
                continue
            if next_rounds is not None and offset > next_rounds:
                continue
            row["capture_time"] = capture
            rows.append(row)
        yield rows


def select_ticket(rows, model, count, minimum_odds, minimum_probability, distinct_rounds,
                  *, minimum_ticket_probability=Decimal(0), max_quote_skew_seconds=None):
    ordered = [row for row in rows if row[model] >= minimum_probability]
    if len({row["event_id"] for row in ordered}) < count:
        return None
    if distinct_rounds and len({row["round_id"] for row in ordered}) < count:
        return None
    ordered.sort(key=lambda r: (-r[model], -r["odds"], r["event_id"], r["market"], r["selection"]))
    best = None
    best_probability = Decimal(-1)
    max_odds = max(r["odds"] for r in ordered)

    def search(start, legs, events, rounds, price, probability, earliest=None, latest=None):
        nonlocal best, best_probability
        left = count - len(legs)
        if price * max_odds ** left < minimum_odds or probability < minimum_ticket_probability:
            return
        if not left:
            if probability > best_probability:
                best = (legs, price, probability)
                best_probability = probability
            return
        for index in range(start, len(ordered) - left + 1):
            row = ordered[index]
            upper = probability * row[model] ** left
            if upper <= best_probability or upper < minimum_ticket_probability:
                break
            event, round_id = row["event_id"], row["round_id"]
            if event in events or (distinct_rounds and round_id in rounds):
                continue
            first, last = earliest, latest
            if max_quote_skew_seconds is not None:
                capture = row["capture_time"]
                first = min(earliest or capture, capture)
                last = max(latest or capture, capture)
                if (last - first).total_seconds() > max_quote_skew_seconds:
                    continue
            search(index + 1, (*legs, row), events | {event}, rounds | {round_id},
                   price * row["odds"], probability * row[model], first, last)

    search(0, (), set(), set(), ONE, ONE)
    return best


def ticket_status(legs):
    states = {row.get("settlement") for row in legs}
    if "loss" in states:
        return "loss"
    if None in states:
        return "pending"
    if "void" in states:
        return "void_adjusted"
    return "win"


def scores(pairs):
    brier, log_loss = [], []
    for probability, win in pairs:
        probability = float(probability)
        brier.append((probability - win) ** 2)
        likelihood = probability if win else 1 - probability
        log_loss.append(-math.log(max(1e-12, likelihood)))
    return {"n": len(brier), "binary_brier": sum(brier) / len(brier) if brier else None,
            "log_loss": sum(log_loss) / len(log_loss) if log_loss else None}


def paired_round_interval(pairs):
    """Resample whole, non-overlapping round blocks of matched ticket decisions."""
    blocks = []
    for rounds, delta in pairs:
        touching = [block for block in blocks if block[0] & rounds]
        merged = set(rounds), [delta]
        for block in touching:
            merged[0].update(block[0])
            merged[1].extend(block[1])
            blocks.remove(block)
        blocks.append(merged)
    if len(blocks) < 2:
        return {"round_blocks": len(blocks), "interval_95": None}
    totals = [(sum(changes), len(changes)) for _, changes in blocks]
    rng = random.Random(0)
    values = []
    for _ in range(2000):
        draws = rng.choices(totals, k=len(totals))
        values.append(sum(w for w, _ in draws) / sum(n for _, n in draws))
    values.sort()
    return {"round_blocks": len(blocks), "interval_95": [values[50], values[1949]]}


def indicative_paper_returns(tickets):
    """Unit-stake scenario returns, excluding void adjustments and unresolved tickets."""
    net = Decimal(0)
    scored = 0
    excluded = Counter()
    for legs, price, _ in tickets:
        status = ticket_status(legs)
        if status == "win":
            net += price - ONE
        elif status == "loss":
            net -= ONE
        else:
            excluded[status] += 1
            continue
        scored += 1
    return {"settled_full_win_or_loss": scored, "excluded": dict(excluded),
            "net_units": str(net), "roi": float(net / scored) if scored else None}


def evaluate(decisions, minimum_odds, max_legs, minimum_probability, *,
             minimum_ticket_probability=Decimal(0), max_quote_skew_seconds=None):
    resolved = [row for rows in decisions for row in rows if row.get("settlement") in {"win", "loss"}]
    result = {"decisions": len(decisions), "minimum_odds": str(minimum_odds),
              "minimum_probability": str(minimum_probability),
              "minimum_ticket_probability": str(minimum_ticket_probability),
              "leg_scores": {}, "ticket_policies": []}
    for model in MODELS:
        result["leg_scores"][model] = scores((r[model], r["settlement"] == "win") for r in resolved)

    for distinct in (True, False):
        for count in range(1, max_legs + 1):
            policies = {model: [select_ticket(rows, model, count, minimum_odds, minimum_probability, distinct,
                                              minimum_ticket_probability=minimum_ticket_probability,
                                              max_quote_skew_seconds=max_quote_skew_seconds)
                                for rows in decisions] for model in MODELS}
            matched = [i for i, pair in enumerate(zip(*(policies[m] for m in MODELS))) if all(pair)]
            comparable = []
            for i in matched:
                a, b = (policies[model][i][0] for model in MODELS)
                baseline_status, candidate_status = ticket_status(a), ticket_status(b)
                if {baseline_status, candidate_status} <= {"win", "loss"}:
                    rounds = {row["round_id"] for row in (*a, *b)}
                    comparable.append((i, rounds, int(candidate_status == "win") - int(baseline_status == "win")))
            summary = {"legs": count, "distinct_rounds_required": distinct, "matched_decisions": len(matched)}
            summary["paired_hit_rate_difference"] = paired_round_interval((r, d) for _, r, d in comparable)
            for model, tickets in policies.items():
                selected = [ticket for ticket in tickets if ticket]
                statuses = Counter(ticket_status(legs) for legs, _, _ in selected)
                matched_scores = [(tickets[i][2], ticket_status(tickets[i][0]) == "win")
                                  for i, _, _ in comparable]
                n = len(matched_scores)
                summary[model] = {
                    "selected": len(selected), "coverage": len(selected) / len(decisions) if decisions else None,
                    "settlements": dict(statuses),
                    "mean_odds": float(sum(d for _, d, _ in selected) / len(selected)) if selected else None,
                    "matched_full_win_rate": sum(win for _, win in matched_scores) / n if n else None,
                    "matched_mean_independence_probability": (
                        float(sum(p for p, _ in matched_scores) / n) if n else None),
                    "matched_independence_scores": scores(matched_scores),
                    "indicative_paper_returns": indicative_paper_returns(selected),
                    "matched_indicative_paper_returns": indicative_paper_returns(tickets[i] for i, _, _ in comparable),
                }
            result["ticket_policies"].append(summary)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--minimum-odds", default="3")
    parser.add_argument("--minimum-probability", default="0")
    parser.add_argument("--minimum-ticket-probability", default="0",
                        help="minimum full-ticket independence scenario probability")
    parser.add_argument("--max-legs", type=int, default=4)
    parser.add_argument("--next-rounds", type=int, choices=(1, 2), help="restrict to the next one or two rounds")
    parser.add_argument("--max-quote-age-seconds", type=int, default=120)
    parser.add_argument("--max-quote-skew-seconds", type=int, default=30)
    args = parser.parse_args()
    try:
        if args.max_legs < 1:
            raise ValueError("maximum legs must be positive")
        if min(args.max_quote_age_seconds, args.max_quote_skew_seconds) < 0:
            raise ValueError("quote age and skew limits must be nonnegative")
        with args.journal.open(encoding="utf-8") as source:
            decisions = list(load_decisions(source, max_quote_age_seconds=args.max_quote_age_seconds,
                                            next_rounds=args.next_rounds))
        result = evaluate(decisions, decimal(args.minimum_odds, ONE), args.max_legs,
                          decimal(args.minimum_probability, Decimal(0), ONE),
                          minimum_ticket_probability=decimal(args.minimum_ticket_probability, Decimal(0), ONE),
                          max_quote_skew_seconds=args.max_quote_skew_seconds)
        result["next_rounds"] = args.next_rounds
        result["max_quote_age_seconds"] = args.max_quote_age_seconds
        result["max_quote_skew_seconds"] = args.max_quote_skew_seconds
    except (InvalidOperation, KeyError, OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
