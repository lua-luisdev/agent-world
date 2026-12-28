#!/usr/bin/env python3
"""Compare preregistered goal-total patterns on complete, chronological league rounds."""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta
import json
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from replay_scheduled_virtuals import paired_round_interval, scores


MARKETS = {
    "over-1.5": lambda total: total >= 2,
    "over-2.5": lambda total: total >= 3,
    "under-3.5": lambda total: total <= 3,
    "under-4.5": lambda total: total <= 4,
}
EXPLORATORY_MARKETS = {"over-2.5", "under-3.5"}
WARMUP_ROUNDS = 5
MIN_EVALUATION_ROUNDS = 20
PRIOR_WEIGHT = 20
RECENT_ROUNDS = 5


def decode_rounds(sample):
    """Decode the visible results and confirm complete, consecutive league rounds."""
    teams = sample["teams"]
    if len(teams) != 20 or len(set(teams)) != 20:
        raise ValueError("the England capture must have 20 distinct teams")
    timezone = ZoneInfo(sample["timezone"])
    observed = datetime.fromisoformat(sample["observed_at"].replace("Z", "+00:00"))
    if observed.utcoffset() is None:
        raise ValueError("capture observation must have a timezone")
    rounds = []
    seen = set()
    for week, displayed_at, fixture_start, encoded in sample["rounds"]:
        if type(week) is not int or not 1 <= week <= 38:
            raise ValueError("round week must be in 1–38")
        kickoff = datetime.strptime(displayed_at, "%d/%m/%Y %H:%M").replace(tzinfo=timezone)
        if kickoff >= observed or len(encoded) != 40:
            raise ValueError("round must be complete and precede capture")
        matches = []
        participants = set()
        for i in range(0, len(encoded), 4):
            home, away, home_goals, away_goals = (int(value, 36) for value in encoded[i:i + 4])
            if max(home, away) >= len(teams) or home == away or participants & {home, away}:
                raise ValueError("round contains repeated or invalid team IDs")
            event = fixture_start + i // 4
            if event in seen:
                raise ValueError("duplicate event ID")
            seen.add(event)
            participants.update((home, away))
            matches.append((event, teams[home], teams[away], home_goals, away_goals))
        rounds.append((kickoff, week, matches))
    rounds.sort()
    for previous, current in zip(rounds, rounds[1:]):
        if (current[0] - previous[0] != timedelta(minutes=3)
                or current[1] != previous[1] % 38 + 1):
            raise ValueError("missing or duplicated league rounds in capture")
    return rounds


def blend(observations, baseline):
    return (sum(observations) + PRIOR_WEIGHT * baseline) / (len(observations) + PRIOR_WEIGHT)


def review_market(rounds, outcome):
    historical_wins = 0
    historical_fixtures = 0
    outcomes = []
    season_rounds = []
    team_history = defaultdict(list)
    by_season = defaultdict(list)
    scored = defaultdict(list)
    improvements = defaultdict(list)
    season = "unverified earlier season"
    season_start = 0

    for index, (_, week, fixtures) in enumerate(rounds):
        if week == 1:
            season = f"week-1-fixture-{fixtures[0][0]}"
            season_start = index
            season_rounds.clear()
            team_history.clear()
        # Historical results lack publication times. Leave one complete round between training and scoring.
        available = index - 2
        if available >= 0:
            older_matches = rounds[available][2]
            older_outcomes = outcomes[available]
            historical_wins += sum(older_outcomes)
            historical_fixtures += len(older_outcomes)
            if available >= season_start:
                season_rounds.append(older_outcomes)
                for (_, home, away, _, _), won in zip(older_matches, older_outcomes):
                    team_history[home].append(won)
                    team_history[away].append(won)
        baseline = (historical_wins + 1) / (historical_fixtures + 2)
        recent = [value for settled_round in season_rounds[-RECENT_ROUNDS:] for value in settled_round]
        recent_probability = blend(recent, baseline)
        same_season = blend([value for settled_round in season_rounds for value in settled_round], baseline)
        settled = []
        round_pairs = defaultdict(list)
        for _, home, away, home_goals, away_goals in fixtures:
            won = outcome(home_goals + away_goals)
            team_observations = team_history[home][-RECENT_ROUNDS:] + team_history[away][-RECENT_ROUNDS:]
            estimates = {"league": baseline, "recent_rounds": recent_probability, "season_to_date": same_season,
                         "team_recent": blend(team_observations, baseline)}
            if index >= WARMUP_ROUNDS:
                for name, p in estimates.items():
                    scored[name].append((p, won))
                    round_pairs[name].append((p - won)**2 - (baseline - won)**2)
            settled.append(won)
        for name, pairs in round_pairs.items():
            improvements[name].append(({fixtures[0][0]}, mean(pairs)))
        outcomes.append(settled)
        by_season[season].extend(settled)

    metrics = {name: scores(pairs) for name, pairs in scored.items()}
    for name, result in metrics.items():
        comparisons = improvements[name]
        result["brier_change_from_league"] = mean(change for _, change in comparisons)
        result["brier_change_by_round"] = paired_round_interval(comparisons)
        interval = result["brier_change_by_round"]["interval_95"]
        result["eligible_for_forward_validation"] = bool(
            name != "league" and len(comparisons) >= MIN_EVALUATION_ROUNDS and interval
            and interval[1] < 0 and result["log_loss"] < metrics["league"]["log_loss"])
    completed = [value for settled_round in outcomes for value in settled_round]
    return {"wins": sum(completed), "fixtures": len(completed),
            "forecast_at_capture": (sum(completed) + 1) / (len(completed) + 2),
            "season_counts": {key: [sum(values), len(values)] for key, values in by_season.items()},
            "models": metrics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", type=Path)
    args = parser.parse_args()
    try:
        sample = json.loads(args.sample.read_text(encoding="utf-8"))
        rounds = decode_rounds(sample)
        if len(rounds) <= WARMUP_ROUNDS:
            raise ValueError("capture must include rounds beyond warmup")
        report = {"source": sample["source"], "observed_at": sample["observed_at"],
                  "rounds": len(rounds), "warmup": WARMUP_ROUNDS, "embargo_rounds": 1,
                  "evaluation_rounds": len(rounds) - WARMUP_ROUNDS,
                  "markets": {name: review_market(rounds, outcome) for name, outcome in MARKETS.items()},
                  "exploratory_markets": sorted(EXPLORATORY_MARKETS)}
        # These lines were added after historical captures existed. They cannot be
        # promoted using this historical review, even if the marginal test passes.
        for name in EXPLORATORY_MARKETS:
            for model in report["markets"][name]["models"].values():
                model["eligible_for_forward_validation"] = False
    except (IndexError, KeyError, OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
