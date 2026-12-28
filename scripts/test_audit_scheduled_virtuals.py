"""Tests for the read-only retrospective scheduled virtuals audit."""
import unittest
from datetime import datetime, timezone
from decimal import Decimal

from audit_scheduled_virtuals import compare, forecast_audit, paper_audit, price_proxy
from replay_scheduled_virtuals import indicative_paper_returns


AS_OF = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)
AT = "2026-12-10T10:00:00Z"


class ScheduledVirtualsAuditTest(unittest.TestCase):
    def test_price_proxy_requires_two_valid_decimal_prices(self):
        self.assertEqual(price_proxy({"decimal_odds": "1.5", "opposite_odds": "3"}), Decimal(2) / 3)
        for row in ({}, {"decimal_odds": "1", "opposite_odds": "3"},
                    {"decimal_odds": "NaN", "opposite_odds": "3"}):
            self.assertIsNone(price_proxy(row))

    def test_market_comparison_uses_matched_rows_and_missing_round_blocks(self):
        rows = [(Decimal(".8"), Decimal(".7"), 1, Decimal(".75"), ("season", "1")),
                (Decimal(".9"), Decimal(".7"), 0, None, None)]
        result = compare(rows)
        self.assertEqual(result["embedded_price_proxy"]["n"], 1)
        self.assertAlmostEqual(result["embedded_price_proxy"]["matched_forecast"]["binary_brier"], .04)
        self.assertIsNone(result["baseline"]["paired_brier_delta_by_round"])

    def test_paper_returns_exclude_other_products_pending_and_nonpaper(self):
        def ticket(i, product):
            return dict(type="ticket", id=i, product=product, recorded_at=AT, legs=[{}], decision="candidate")
        def wager(i, mode="paper"):
            return dict(type="wager", id=i+"w", ticket_id=i, mode=mode, unit="NGN", stake_minor=100, recorded_at=AT)
        def settle(i, status, gross, at=AT):
            return dict(type="settlement", wager_id=i+"w", status=status, gross_return_minor=gross, recorded_at=at)
        rows = [ticket("a", "Scheduled Virtuals"), wager("a"), settle("a", "win", 130),
                ticket("b", "Scheduled Virtuals"), wager("b"), settle("b", "loss", 0),
                ticket("c", "Scheduled Virtuals"), wager("c"), settle("c", "win", 999, "2026-12-20T10:00:00Z"),
                ticket("d", "football"), wager("d"), settle("d", "win", 900),
                ticket("e", "Scheduled Virtuals"), wager("e", "live")]
        group = next(g for g in paper_audit(rows, AS_OF)["groups"] if g["legs"] == g["policy"] == "all")
        self.assertEqual(group["statuses"], {"win": 1, "loss": 1, "pending": 1})
        self.assertEqual(group["net_minor"], -70)
        self.assertEqual(group["paper_roi"], -.35)

    def test_policy_named_all_does_not_duplicate_aggregate(self):
        rows = [
            dict(type="ticket", id="t", product="Scheduled Virtuals", recorded_at=AT,
                 legs=[{}], decision="candidate", policy="all"),
            dict(type="wager", id="w", ticket_id="t", mode="paper",
                 unit="PAPER", stake_minor=100, recorded_at=AT),
        ]
        groups = paper_audit(rows, AS_OF)["groups"]
        self.assertEqual({g["dimension"]: g["wagers"] for g in groups},
                         {"aggregate": 1, "length": 1, "policy": 1})

    def test_high_hit_rate_can_lose_money_and_void_is_excluded(self):
        tickets = [([{"settlement": "win"}], Decimal("1.1"), Decimal(".9"))] * 8
        tickets += [([{"settlement": "loss"}], Decimal("1.1"), Decimal(".9"))] * 2
        tickets += [([{"settlement": "void"}], Decimal("2"), Decimal(".5"))]
        result = indicative_paper_returns(tickets)
        self.assertEqual(result["net_units"], "-1.2")
        self.assertEqual(result["roi"], -.12)
        self.assertEqual(result["excluded"], {"void_adjusted": 1})

    def test_forecast_audit_excludes_late_predictions(self):
        target = "sportybet:scheduled:england:match:over-1.5"
        f = dict(type="forecast", id="f", target_id=target, event_id="match",
                 horizon="full-time", mode="prospective", target_kind="event",
                 model_version="model", rules_version="rules", baseline_id="base",
                 selection="over-1.5", issued_at=AT, information_cutoff=AT,
                 forecast={"win": ".8", "loss": ".2"}, baseline={"win": ".7", "loss": ".3"},
                 evidence=[{"source": "official", "available_at": AT}])
        outcome = dict(type="outcome", id="o", target_id=target, source="official",
                       recorded_at=AT, first_observable_at=AT, status="resolved", outcome="win")
        result = forecast_audit([f, outcome], AS_OF)
        self.assertEqual(result["excluded"], {"outcome_already_observable": 1})
        self.assertEqual(result["groups"], [])
