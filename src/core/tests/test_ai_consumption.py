"""Constructed ledger evidence only: no credentials, private data or paid calls."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
import uuid
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest.mock import patch

from zava_forward.core.ai_consumption import (
    ALERT_ROWS_PER_WINDOW,
    ALERT_WINDOW,
    COMPONENTS,
    QUALITY,
    UNKNOWN,
    AttributionConflict,
    CallContext,
    Consumption,
    DispatchHeld,
    amount,
    reference,
    timestamp,
    usage,
)

START = "2026-10-31T00:00:00Z"
END = "2026-11-01T00:00:00Z"
NOW = "2026-10-31T12:00:00Z"
CONFIG = reference("constructed-config-v1")
MODEL = "test-model"


class Port:
    sql = True
    mssql = False

    def __init__(self, path: Path) -> None:
        self.path = path
        self.clock = timestamp(NOW)
        with self.transaction() as db:
            db.execute(
                "CREATE TABLE assistant_events "
                "(id TEXT PRIMARY KEY, task_id TEXT, at REAL, body TEXT)"
            )
            for action in ("UPDATE", "DELETE"):
                db.execute(
                    f"CREATE TRIGGER immutable_{action} BEFORE {action} ON assistant_events "
                    "BEGIN SELECT RAISE(ABORT, 'append-only'); END"
                )

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def now(self, db: Any) -> float:
        return self.clock

    def event(self, db: Any, tid: str, **body: Any) -> None:
        db.execute(
            "INSERT INTO assistant_events VALUES (?,?,?,?)",
            (uuid.uuid4().hex, tid, self.clock, json.dumps(body)),
        )


class ConsumptionTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.port = Port(Path(temp.name) / "constructed.sqlite")
        self.ledger = Consumption(self.port)
        self.price_id = self.add_price()

    def add_price(self, **changes: Any) -> str:
        fields: dict[str, Any] = dict(
            source="https://prices.azure.com/api/retail/prices",
            source_hash=reference("constructed-price-response"),
            retrieved=START,
            version="constructed-v1",
            model=MODEL,
            currency="USD",
            start=START,
            end=END,
            input_rate="1",
            output_rate="2",
            cached_rate="0.5",
            synthetic=True,
        )
        fields.update(changes)
        return self.ledger.price(**fields)

    def authorize(self, **changes: Any) -> str:
        fields: dict[str, Any] = dict(
            authority="constructed-authority",
            owner="constructed-finance-owner",
            evidence="constructed-no-paid-spend",
            price=self.price_id,
            capability="assessment",
            configuration=CONFIG,
            start=START,
            end=END,
            max_calls=2,
            max_depth=2,
            budgets=[
                dict(id=reference("period"), calls=100, tokens=100000, amount="100"),
                dict(id=reference("task"), calls=100, tokens=100000, amount="100"),
            ],
        )
        fields.update(changes)
        return self.ledger.authorize(**fields)

    def context(self, attempt: str = "first", **changes: Any) -> CallContext:
        fields: dict[str, Any] = dict(
            root=reference("root"),
            attempt=reference(attempt),
            capability="assessment",
            case_type="retrofit-case",
            configuration=CONFIG,
            prompt=reference("template-v1"),
        )
        fields.update(changes)
        return CallContext(**fields)

    def complete(self, rid: str, **changes: Any) -> None:
        tokens = dict(prompt_tokens=100, completion_tokens=20, total_tokens=120, cached_tokens=10)
        tokens.update(changes)
        self.ledger.complete(rid, tokens, MODEL, "returned")

    def report(self, **fields: Any) -> dict[str, Any]:
        return self.ledger.report(start=START, end=END, as_of=END, **fields)

    def records(self) -> list[dict[str, Any]]:
        with self.port.transaction() as db:
            return self.ledger._read(db)

    def accepted(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket)
        self.ledger.output(reference("root"), "output-one", eligible=True)
        self.ledger.review("output-one", "accept")

    def bill(self, **changes: Any) -> str:
        fields: dict[str, Any] = dict(
            source="constructed-bill",
            allocation="constructed-exact-allocation",
            budget=reference("period"),
            start=START,
            end=END,
            currency="USD",
            billed="0.000135",
            tolerance="0.01",
            complete=True,
            synthetic=True,
        )
        fields.update(changes)
        return self.ledger.billing(**fields)

    def test_usage_absent_cached_zero_and_invalid_are_distinct(self) -> None:
        base = dict(prompt_tokens=10, completion_tokens=2, total_tokens=12)
        absent = usage(base)
        zero = usage(base | {"cached_tokens": 0})
        cached = usage(base | {"prompt_tokens_details": {"cached_tokens": 3}})
        assert absent is not None and zero is not None and cached is not None
        self.assertIsNone(absent["cached_tokens"])
        self.assertEqual(zero["cached_tokens"], 0)
        self.assertEqual(cached["cached_tokens"], 3)
        for fields in (
            {"cached_tokens": 11},
            {"cached_tokens": True},
            {"total_tokens": 13},
            {"prompt_tokens": True},
            {"completion_tokens": -1},
        ):
            with self.subTest(fields=fields):
                self.assertIsNone(usage(base | fields))

    def test_loop_fanout_exact_calls_depth_and_owned_workflow_stop(self) -> None:
        self.authorize()
        calls = 0
        for attempt in ("first", "sibling", "loop"):
            try:
                rid = self.ledger.reserve(self.context(attempt), MODEL, 1000, 100)
            except DispatchHeld as error:
                self.assertEqual(str(error), "request-call-limit")
                break
            calls += 1
            self.complete(rid)
        self.assertEqual(calls, 2)
        with self.assertRaisesRegex(DispatchHeld, "request-depth-limit"):
            self.ledger.reserve(self.context("deep", root=reference("other"), depth=3), MODEL, 1, 1)
        alerts = [r for r in self.records() if r["kind"] == "alert"]
        self.assertEqual(alerts[-1]["route"], "workflow-only")
        self.assertEqual(alerts[-1]["owner"], reference("constructed-finance-owner"))

    def test_independent_budgets_and_concurrent_last_slot(self) -> None:
        self.authorize(
            budgets=[
                dict(id=reference("period"), calls=1, tokens=100000, amount="100"),
                dict(id=reference("task"), calls=10, tokens=100000, amount="100"),
            ]
        )

        def reserve(i: int) -> bool:
            try:
                self.ledger.reserve(self.context(str(i), root=reference(str(i))), MODEL, 1000, 100)
                return True
            except DispatchHeld:
                return False

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(sum(pool.map(reserve, range(4))), 1)
        self.assertEqual(len([r for r in self.records() if r["kind"] == "reserved"]), 1)

    def test_duplicate_attempt_and_completion_never_reauthorise(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        with self.assertRaisesRegex(DispatchHeld, "duplicate-attempt"):
            self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket)
        self.complete(ticket, cached_tokens=0)
        self.assertEqual(len([r for r in self.records() if r["kind"] == "completed"]), 1)

    def test_restart_immutable_authority_and_budget_no_reset(self) -> None:
        aid = self.authorize()
        self.assertEqual(aid, self.authorize())
        for changes in (
            {"max_calls": 3},
            {"end": "2027-01-01T00:00:00Z"},
            {"authority": "replacement"},
            {
                "authority": "replacement",
                "budgets": [dict(id=reference("period"), calls=101, tokens=100000, amount="100")],
            },
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.authorize(**changes)

    def test_joined_reservation_window_and_first_completion_inside_one_transaction(self) -> None:
        self.authorize()
        with self.port.transaction() as db:
            rid, held = self.ledger.reserve_in(
                db, self.context("joined"), MODEL, 1000, 100, min_window=2.0
            )
            self.assertIsNone(held)
            assert rid is not None
            self.assertEqual(self.ledger.dispatch_window_ms(db, rid), 7000)
            self.ledger.complete_in(
                db,
                rid,
                dict(prompt_tokens=1, completion_tokens=1, total_tokens=2, cached_tokens=0),
                MODEL,
                "returned",
            )
            self.ledger.complete_in(db, rid, None, None, "timeout")
        self.assertEqual(
            [r["outcome"] for r in self.records() if r["kind"] == "completed"], ["returned"]
        )
        self.port.clock = timestamp(END) - 1.5
        with self.port.transaction() as db:
            self.assertEqual(
                self.ledger.reserve_in(db, self.context("late"), MODEL, 1000, 100, min_window=2.0),
                (None, "authority-expiring"),
            )
            rid, held = self.ledger.reserve_in(db, self.context("late"), MODEL, 1000, 100)
            self.assertIsNone(held)
            assert rid is not None
            self.assertEqual(self.ledger.dispatch_window_ms(db, rid), 500)

    def test_expiry_unknown_price_and_image_liability_stop(self) -> None:
        self.authorize()
        with self.assertRaisesRegex(DispatchHeld, "price-unknown"):
            self.ledger.reserve(self.context("live-synthetic"), MODEL, 1000, 100, live=True)
        for model, bound, reason in (
            ("other-model", 1000, "price-unknown"),
            (MODEL, None, "liability-unknown"),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(DispatchHeld, reason):
                self.ledger.reserve(self.context(reason), model, bound, 100)
        self.port.clock = timestamp(END)
        with self.assertRaisesRegex(DispatchHeld, "authority-expired"):
            self.ledger.reserve(self.context(), MODEL, 1000, 100)

    def test_report_batch_spread_merges_authority_and_counts_missing_roots(self) -> None:
        self.authorize()
        done = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(done)
        self.ledger.reserve(self.context("other", root=reference("other")), MODEL, 1000, 100)
        batch = dict(
            authority="auth-text", evidence="evidence-text", held_out=True, max_proposals=2
        )
        usage = self.report(batch=batch)["tokens_per_proposal"]
        self.assertEqual((usage["measured"], usage["missing"]), (1, 1))
        self.assertEqual(usage["median"], "120")
        self.assertEqual(usage["standard_deviation"], "0")
        self.assertEqual(
            usage["spend_authority"],
            dict(
                authority=reference("auth-text"),
                evidence=reference("evidence-text"),
                max_proposals=2,
            ),
        )
        self.assertIn("owner-authorised held-out batch", usage["evidence_label"])
        self.assertNotIn("auth-text", json.dumps(usage))
        over = self.report(batch=dict(batch, max_proposals=1))["tokens_per_proposal"]
        self.assertEqual(over["median"], UNKNOWN)
        self.assertIsNone(over["spend_authority"])
        self.assertIn("not an authorised", over["evidence_label"])
        self.assertIn("not an authorised", self.report()["tokens_per_proposal"]["evidence_label"])

    def test_report_attributes_usage_per_assistant_and_accepted_proposal(self) -> None:
        self.authorize()
        self.authorize(
            authority="funding-authority",
            capability="funding-evidence",
            configuration=reference("funding-config"),
        )
        self.accepted()
        other = self.context(
            "funding",
            root=reference("funding-root"),
            capability="funding-evidence",
            configuration=reference("funding-config"),
        )
        self.complete(
            self.ledger.reserve(other, MODEL, 1000, 100),
            prompt_tokens=200,
            completion_tokens=40,
            total_tokens=240,
        )
        self.ledger.output(reference("funding-root"), "output-two", eligible=True)
        self.ledger.review("output-two", "reject")
        usage = self.report()["by_capability"]
        self.assertEqual(list(usage), ["assessment", "funding-evidence"])
        self.assertEqual(
            {k: v for k, v in usage["assessment"].items() if k != "token_breakdown"},
            dict(
                calls=1,
                tariff_basis="offline-demo-tariff",
                proposals=1,
                proposals_with_known_tokens=1,
                total_tokens=120,
                accepted_proposals=1,
                tokens_per_accepted_proposal="120",
            ),
        )
        self.assertEqual(usage["funding-evidence"]["total_tokens"], 240)
        self.assertEqual(usage["funding-evidence"]["accepted_proposals"], 0)
        self.assertEqual(usage["funding-evidence"]["tokens_per_accepted_proposal"], UNKNOWN)
        self.assertNotIn("output-one", json.dumps(usage))

    def test_report_attribution_unknown_without_measured_tokens(self) -> None:
        self.authorize()
        self.ledger.reserve(self.context(), MODEL, 1000, 100)
        row = self.report()["by_capability"]["assessment"]
        self.assertEqual((row["calls"], row["total_tokens"]), (1, UNKNOWN))
        self.assertEqual(row["tokens_per_accepted_proposal"], UNKNOWN)

    def test_token_and_money_limits_exact_boundary(self) -> None:
        self.authorize(
            budgets=[dict(id=reference("period"), calls=10, tokens=1100, amount="0.0012")]
        )
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket)
        with self.assertRaisesRegex(DispatchHeld, "token-budget-limit"):
            self.ledger.reserve(self.context("next", root=reference("next")), MODEL, 1000, 100)
        self.assertEqual(len([r for r in self.records() if r["kind"] == "authority"]), 1)

    def test_pre_network_expiry_future_price_and_visible_denial_alert(self) -> None:
        self.authorize(price=self.add_price(retrieved="2026-10-31T13:00:00Z"))
        with self.assertRaisesRegex(DispatchHeld, "price-unknown"):
            self.ledger.reserve(self.context(), MODEL, 1, 1)
        result = self.report()
        self.assertEqual(result["calls"], 0)
        self.assertEqual(result["owned_alerts"][0]["reason"], "price-unknown")
        self.port.clock = timestamp("2026-10-31T14:00:00Z")
        ticket = self.ledger.reserve(self.context(), MODEL, 1, 1)
        self.port.clock = timestamp(END)
        with self.assertRaisesRegex(DispatchHeld, "authority-expired"):
            self.ledger.dispatch_check(ticket)

    def test_shared_budget_rejects_cross_currency_authority(self) -> None:
        self.authorize()
        with self.assertRaisesRegex(ValueError, "currencies"):
            self.authorize(
                authority="other-currency",
                configuration=reference("other-config"),
                price=self.add_price(currency="GBP"),
            )
        with patch.object(self.ledger, "_event"):
            deferred = self.add_price(input_rate="3")
        budgets = [dict(id=reference("deferred-budget"), calls=10, tokens=1000, amount="1")]
        self.authorize(
            authority="deferred",
            configuration=reference("deferred-config"),
            price=deferred,
            budgets=budgets,
        )
        with self.assertRaisesRegex(ValueError, "unresolved"):
            self.authorize(
                authority="deferred-gbp",
                configuration=reference("deferred-gbp-config"),
                price=self.add_price(currency="GBP"),
                budgets=budgets,
            )
        self.assertEqual(self.add_price(input_rate="3"), deferred)
        with self.assertRaisesRegex(ValueError, "currencies"):
            self.authorize(
                authority="deferred-gbp",
                configuration=reference("deferred-gbp-config"),
                price=self.add_price(currency="GBP"),
                budgets=budgets,
            )

    def test_exact_budget_comparison_and_thirty_decimal_charge(self) -> None:
        budget = "10000000000000000000000000000000"
        budgets = [dict(id=reference("period"), calls=100, tokens=10**12, amount=budget)]
        self.authorize(
            price=self.add_price(input_rate=budget, output_rate="0", cached_rate="0"),
            budgets=budgets,
        )
        ticket = self.ledger.reserve(self.context(), MODEL, 1000000, 0)
        self.ledger.complete(
            ticket,
            dict(prompt_tokens=1000000, completion_tokens=0, total_tokens=1000000, cached_tokens=0),
            MODEL,
            "returned",
        )
        tiny_price = self.add_price(
            input_rate="0.000000000000000000000001", output_rate="0", cached_rate="0"
        )
        tiny_config = reference("tiny-config")
        self.authorize(
            authority="tiny-authority", price=tiny_price, configuration=tiny_config, budgets=budgets
        )
        with self.assertRaisesRegex(DispatchHeld, "money-budget-limit"):
            self.ledger.reserve(
                self.context("tiny", root=reference("tiny"), configuration=tiny_config), MODEL, 1, 0
            )
        self.authorize(
            authority="independent-tiny",
            price=tiny_price,
            configuration=reference("fresh-config"),
            budgets=[dict(id=reference("fresh-budget"), calls=1, tokens=2, amount="1")],
        )
        ticket = self.ledger.reserve(
            self.context("fresh", root=reference("fresh"), configuration=reference("fresh-config")),
            MODEL,
            1,
            0,
        )
        self.ledger.complete(
            ticket,
            dict(prompt_tokens=1, completion_tokens=0, total_tokens=1, cached_tokens=0),
            MODEL,
            "returned",
        )
        completed = next(
            r for r in self.records() if r["kind"] == "completed" and r["id"] == ticket
        )
        self.assertEqual(completed["charge"], "0.000000000000000000000000000001")
        self.assertTrue(self.report()["projected_token_charge"].endswith("000000000001"))

    def test_unknown_and_overrun_liabilities_are_sticky_across_restart(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket, cached_tokens=None)
        restarted = Consumption(self.port)
        with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
            restarted.reserve(self.context("retry", retry=1), MODEL, 1000, 100)
        self.assertEqual(self.report()["unknown_liabilities"], 1)

    def test_timeout_late_completion_preserves_hold_and_no_refund(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.ledger.complete(ticket, None, None, "timeout")
        self.complete(ticket)
        self.assertTrue(next(r for r in self.records() if r["kind"] == "completed")["held"])
        with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
            self.ledger.reserve(self.context("after-timeout"), MODEL, 1000, 100)

    def test_rate_limit_rejection_settles_at_zero_and_does_not_hold_the_window(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.ledger.complete(ticket, None, None, "rate-limited")
        done = next(r for r in self.records() if r["kind"] == "completed")
        self.assertFalse(done["held"])
        self.assertEqual(done["outcome"], "rate-limited")
        self.assertEqual(done["tokens"]["total_tokens"], 0)
        self.assertEqual(amount(done["charge"]), 0)
        admitted = self.ledger.reserve(self.context("after-429"), MODEL, 1000, 100)
        self.complete(admitted)
        report = self.report()
        self.assertEqual(report["unknown_liabilities"], 0)
        self.assertEqual(report["failures"], 1)
        self.assertEqual(self.ledger.window_use(START, END), (2, 120))

    def test_call_not_sent_settles_at_zero_and_does_not_hold_the_window(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.ledger.complete(ticket, None, None, "not-sent")
        done = next(r for r in self.records() if r["kind"] == "completed")
        self.assertFalse(done["held"])
        self.assertEqual(done["outcome"], "not-sent")
        self.assertEqual(amount(done["charge"]), 0)
        self.complete(self.ledger.reserve(self.context("after-withdrawal"), MODEL, 1000, 100))
        self.assertEqual(self.report()["unknown_liabilities"], 0)

    def test_rate_limit_settlement_keeps_the_reservation_age_guard(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.port.clock += 150
        self.ledger.complete(ticket, None, None, "rate-limited")
        self.assertTrue(next(r for r in self.records() if r["kind"] == "completed")["held"])
        with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
            self.ledger.reserve(self.context("late"), MODEL, 1000, 100)

    def settle_after_failures(self, errors: list[Exception]) -> Any:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        real, pending = self.port.transaction, list(errors)

        def flaky() -> Any:
            if pending:
                raise pending.pop(0)
            return real()

        with patch.object(self.port, "transaction", flaky):
            try:
                self.ledger.complete(ticket, None, None, "rate-limited")
            except Exception as error:
                return error
        return None

    def test_settlement_retries_once_after_a_write_lock_timeout(self) -> None:
        busy = type("ProgrammingError", (Exception,), {"__module__": "pyodbc"})
        message = "could not take the write lock"
        self.assertIsNone(self.settle_after_failures([busy(message)]))
        self.assertEqual(sum(r["kind"] == "completed" for r in self.records()), 1)
        self.complete(self.ledger.reserve(self.context("after-lock"), MODEL, 1000, 100))

    def test_settlement_retry_is_limited_to_one_lock_timeout(self) -> None:
        busy = type("ProgrammingError", (Exception,), {"__module__": "pyodbc"})
        message = "could not take the write lock"
        self.assertIsInstance(self.settle_after_failures([busy(message), busy(message)]), busy)
        self.assertEqual(sum(r["kind"] == "completed" for r in self.records()), 0)

    def test_settlement_does_not_retry_other_errors(self) -> None:
        error = self.settle_after_failures([ValueError("could not take the write lock")])
        self.assertIsInstance(error, ValueError)

    def test_other_provider_failures_still_hold_the_window(self) -> None:
        for outcome in ("provider-unavailable", "timeout"):
            with self.subTest(outcome=outcome):
                tag = reference(outcome)
                self.authorize(
                    authority=f"authority-{outcome}",
                    start=START,
                    end=END,
                    budgets=[
                        dict(
                            id=reference(outcome + "-budget"),
                            calls=100,
                            tokens=100000,
                            amount="100",
                        )
                    ],
                    capability=outcome,
                )
                ctx = self.context(outcome, capability=outcome, root=tag)
                ticket = self.ledger.reserve(ctx, MODEL, 1000, 100)
                self.ledger.complete(ticket, None, None, outcome)
                with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
                    self.ledger.reserve(
                        self.context(outcome + "-next", capability=outcome, root=tag),
                        MODEL,
                        1000,
                        100,
                    )

    def test_stale_reservation_cannot_dispatch_or_clear_its_hold(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.port.clock += 150
        with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
            self.ledger.dispatch_check(ticket)
        self.complete(ticket)
        self.assertTrue(next(r for r in self.records() if r["kind"] == "completed")["held"])
        with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
            self.ledger.reserve(self.context("late-retry"), MODEL, 1000, 100)

    def test_ninety_second_reasoning_call_settles_cleanly_without_hold(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.port.clock += 90
        self.complete(ticket)
        self.assertFalse(next(r for r in self.records() if r["kind"] == "completed")["held"])
        self.assertEqual(self.report()["unknown_liabilities"], 0)

    def test_pre_network_check_observes_intersecting_budget_hold(self) -> None:
        self.authorize()
        waiting = self.ledger.reserve(self.context("waiting"), MODEL, 1000, 100)
        other = self.ledger.reserve(self.context("other"), MODEL, 1000, 100)
        self.complete(other, cached_tokens=None)
        with self.assertRaisesRegex(DispatchHeld, "liability-unknown"):
            self.ledger.dispatch_check(waiting)
        self.assertEqual(self.report()["owned_alerts"][-1]["reason"], "liability-unknown")

    def test_pending_legacy_review_blocks_ratio_until_recoverable_ack(self) -> None:
        self.accepted()
        ticket = self.ledger.reserve(
            self.context("legacy", root=reference("legacy")), MODEL, 1000, 100
        )
        self.complete(ticket)
        self.ledger.output(reference("legacy"), "legacy-output", eligible=True)
        self.bill(billed="0.000270")
        intent = self.ledger.review_intent("legacy-output", "accept")
        self.assertEqual(self.ledger.review_intent("legacy-output", "accept"), intent)
        self.assertEqual(self.ledger.pending_review("legacy-output", "accept"), intent)
        self.assertEqual(self.report()["unjoined_reviews"], 1)
        self.assertEqual(self.report()["coverage"], "incomplete")
        self.assertEqual(self.report()["cost_per_accepted_proposal"], "Unknown")
        self.ledger.review("legacy-output", "accept", intent=intent)
        self.ledger.review("legacy-output", "accept", intent=intent)
        self.assertIsNone(self.ledger.pending_review("legacy-output", "accept"))
        self.assertEqual(self.report()["unjoined_reviews"], 0)
        self.assertEqual(self.report()["accepted_proposals"], 2)
        self.assertEqual(self.report()["cost_per_accepted_proposal"], "0.000135")

    def test_known_overrun_records_actual_charge_and_alert(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 100, 20)
        self.complete(ticket, prompt_tokens=200, total_tokens=220)
        completed = next(r for r in self.records() if r["kind"] == "completed")
        self.assertEqual(completed["charge"], "0.000235")
        self.assertTrue(
            any(r["kind"] == "alert" and r["reason"] == "liability-overrun" for r in self.records())
        )

    def test_usage_and_breach_console_markers_are_content_free(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 100, 20)
        with self.assertLogs("zava_forward.core.ai_consumption", "INFO") as logs:
            self.complete(ticket, prompt_tokens=200, total_tokens=220)
            self.complete(ticket)
        usage = [line for line in logs.output if "AI_USAGE" in line]
        self.assertEqual(len(usage), 1)
        self.assertIn(
            "AI_USAGE capability=assessment period=2026-10 calls=1 tokens=220 usage=known"
            " outcome=returned",
            usage[0],
        )
        self.assertTrue(any("AI_LIMIT_BREACH reason=liability-overrun" in x for x in logs.output))
        for line in logs.output:
            for private in ("constructed-finance-owner", reference("root"), CONFIG):
                self.assertNotIn(private, line)

    def test_unknown_usage_is_marked_unknown_not_zero_spend(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 100, 20)
        with self.assertLogs("zava_forward.core.ai_consumption", "INFO") as logs:
            self.ledger.complete(ticket, None, MODEL, "timeout")
        self.assertTrue(any("usage=unknown outcome=timeout" in x for x in logs.output))

    def test_denial_alert_emits_breach_marker_without_owner(self) -> None:
        self.authorize(price=self.add_price(retrieved="2026-10-31T13:00:00Z"))
        with (
            self.assertLogs("zava_forward.core.ai_consumption", "WARNING") as logs,
            self.assertRaises(DispatchHeld),
        ):
            self.ledger.reserve(self.context(), MODEL, 1, 1)
        self.assertEqual(
            logs.output,
            [
                "WARNING:zava_forward.core.ai_consumption:AI_LIMIT_BREACH "
                "reason=price-unknown route=workflow-only"
            ],
        )

    def alert_rows(self) -> list[dict[str, Any]]:
        return [r for r in self.records() if r["kind"] == "alert"]

    def test_repeated_held_attempts_spend_a_bounded_number_of_alert_rows(self) -> None:
        burst = ALERT_ROWS_PER_WINDOW * 3
        with self.assertLogs("zava_forward.core.ai_consumption", "WARNING") as logs:
            for n in range(burst):
                with self.assertRaisesRegex(DispatchHeld, "authority-unknown"):
                    self.ledger.reserve(
                        self.context(f"scan-{n}", root=reference(f"r{n}")), MODEL, 1, 1
                    )
        self.assertEqual(len(logs.output), burst)
        self.assertEqual(len(self.alert_rows()), ALERT_ROWS_PER_WINDOW)
        self.assertEqual(self.ledger.alert_rows_suppressed, burst - ALERT_ROWS_PER_WINDOW)

    def test_alert_row_budget_is_per_reason_and_resets_each_window(self) -> None:
        def burst(reason: str, count: int) -> None:
            for n in range(count):
                with self.assertRaisesRegex(DispatchHeld, reason):
                    attempt = f"{reason}-{self.port.clock}-{n}"
                    self.ledger.reserve(self.context(attempt, root=reference(attempt)), MODEL, 1, 1)

        burst("authority-unknown", ALERT_ROWS_PER_WINDOW + 2)
        self.authorize(start=START, end="2026-10-31T06:00:00Z")
        burst("authority-expired", ALERT_ROWS_PER_WINDOW + 2)
        reasons = [r["reason"] for r in self.alert_rows()]
        self.assertEqual(reasons.count("authority-unknown"), ALERT_ROWS_PER_WINDOW)
        self.assertEqual(reasons.count("authority-expired"), ALERT_ROWS_PER_WINDOW)
        self.port.clock += ALERT_WINDOW + 1
        burst("authority-expired", 1)
        self.assertEqual(len(self.alert_rows()), 2 * ALERT_ROWS_PER_WINDOW + 1)

    def test_metadata_canaries_and_historical_output_not_exported(self) -> None:
        self.accepted()
        with self.port.transaction() as db:
            self.port.event(db, "old-task", kind="completed", output="PRIVATE-CASE-CANARY")
        body = json.dumps(self.report())
        self.assertNotIn("PRIVATE-CASE-CANARY", body)
        for context in (
            self.context(capability="PRIVATE CASE CONTENT"),
            self.context(configuration="not-a-hash"),
            self.context(depth=True),
        ):
            with self.assertRaises(ValueError):
                self.ledger.reserve(context, MODEL, 1000, 100)
        with self.port.transaction() as db, self.assertRaises(sqlite3.IntegrityError):
            db.execute("DELETE FROM assistant_events")

    def test_scan_overflow_never_truncates_budgets(self) -> None:
        with patch("zava_forward.core.ai_consumption.MAX_EVENTS", 0):
            with self.assertRaisesRegex(DispatchHeld, "meter-capacity-reached"):
                self.ledger.reserve(self.context(), MODEL, 1000, 100)

    def test_trace_context_is_accepted_only_in_its_bounded_shape(self) -> None:
        good = {"trace_id": "a" * 32, "span_id": "b" * 16}
        with self.port.transaction() as db:
            self.ledger._event(
                db,
                "alert",
                owner="o",
                root="r",
                attempt="a",
                reason="authority-unknown",
                route="workflow-only",
                trace_context=good,
            )
        with self.assertRaisesRegex(DispatchHeld, "authority-unknown"):
            self.ledger.reserve(self.context(), MODEL, 1000, 100)
        for bad in ({"trace_id": "a" * 32}, {"trace_id": "x", "span_id": "y"}, "free text"):
            with self.subTest(bad=bad):
                with self.port.transaction() as db:
                    self.ledger._event(
                        db,
                        "alert",
                        owner="o",
                        root="r",
                        attempt="a",
                        reason="x",
                        route="workflow-only",
                        trace_context=bad,
                    )
                with self.assertRaisesRegex(DispatchHeld, "meter-evidence-invalid"):
                    self.ledger.reserve(self.context(), MODEL, 1000, 100)
                break

    def test_decimal_validation_and_unreconciled_zero_denominator(self) -> None:
        invalid: list[Any] = ["NaN", "-1", "Infinity", "1e3", 0.1, "0." + "1" * 25]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                amount(value)
        self.authorize()
        rid = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(rid)
        self.ledger.output(reference("root"), "fallback", eligible=False)
        self.ledger.review("fallback", "accept")
        self.bill()
        result = self.report()
        self.assertEqual(result["accepted_proposals"], 0)
        self.assertEqual(result["cost_per_accepted_proposal"], "Unknown")
        self.assertEqual(result["quality_status"], "Unknown")

    def test_billing_is_financial_source_not_projection(self) -> None:
        self.accepted()
        self.assertEqual(self.report()["token_cost"], "Unknown")
        self.bill(billed="0.000200", synthetic=False)
        result = self.report()
        self.assertEqual(result["token_cost"], "0.000200")
        self.assertEqual(result["projected_token_charge"], "0.000135")
        self.assertEqual(result["cost_per_accepted_proposal"], "0.000200")
        self.assertEqual(result["reconciliation"], "variance-alert")
        self.assertEqual(result["evidence_label"], "synthetic")

    def test_a_nested_synthetic_slot_takes_over_from_an_exhausted_enclosing_authority(self) -> None:
        self.authorize(budgets=[dict(id=reference("day"), calls=1, tokens=100000, amount="100")])
        self.complete(self.ledger.reserve(self.context("first"), MODEL, 1000, 100))
        with self.assertRaisesRegex(DispatchHeld, "call-budget-limit"):
            self.ledger.reserve(self.context("second", root=reference("r2")), MODEL, 1000, 100)
        hour_start, hour_end = "2026-10-31T12:00:00Z", "2026-10-31T13:00:00Z"
        slot_price = self.add_price(start=hour_start, end=hour_end, version="slot")
        slot = dict(
            authority="slot-authority",
            price=slot_price,
            start=hour_start,
            end=hour_end,
            budgets=[dict(id=reference("slot"), calls=5, tokens=100000, amount="100")],
        )
        self.authorize(**slot)
        reserved = self.ledger.reserve(
            self.context("third", root=reference("r3")), MODEL, 1000, 100
        )
        self.assertTrue(reserved)
        with self.assertRaisesRegex(ValueError, "Overlapping authority"):
            self.authorize(
                authority="partial-authority",
                price=slot_price,
                start="2026-10-31T12:30:00Z",
                end="2026-10-31T14:00:00Z",
                budgets=[dict(id=reference("partial"), calls=5, tokens=100000, amount="100")],
            )

    def test_variance_equal_to_owner_tolerance_reconciles(self) -> None:
        self.accepted()
        self.bill(billed="0.000150", tolerance="0.1")
        result = self.report()
        self.assertEqual(result["reconciliation"], "reconciled")
        self.assertEqual(result["token_cost"], "0.000150")

    def test_variance_above_owner_tolerance_alerts(self) -> None:
        self.accepted()
        self.bill(billed="0.000150", tolerance="0.09")
        self.assertEqual(self.report()["reconciliation"], "variance-alert")

    def test_billing_tolerance_above_one_is_rejected(self) -> None:
        self.accepted()
        with self.assertRaisesRegex(ValueError, "owner tolerance"):
            self.bill(tolerance="1.01")
        self.assertEqual(self.report()["token_cost"], "Unknown")

    def test_duplicate_overlap_partial_currency_billing_fail_closed(self) -> None:
        self.accepted()
        self.bill(complete=False, currency="GBP")
        self.assertEqual(self.report()["token_cost"], "Unknown")
        with self.assertRaisesRegex(ValueError, "Duplicate/overlapping"):
            self.bill(source="second")

    def test_retries_count_all_attempts_and_accept_once(self) -> None:
        self.authorize()
        for i in range(2):
            ticket = self.ledger.reserve(self.context(str(i), retry=i), MODEL, 1000, 100)
            self.complete(ticket)
        self.ledger.output(reference("root"), "one", eligible=True)
        self.ledger.output(reference("root"), "one", eligible=True)
        self.ledger.review("one", "edit-accept")
        self.ledger.review("one", "edit-accept")
        result = self.report()
        self.assertEqual(result["calls"], 2)
        self.assertEqual(result["retries"], 1)
        self.assertEqual(result["accepted_proposals"], 1)
        self.assertEqual(result["projected_token_charge"], "0.000270")
        historical_end = "2026-10-31T12:00:01Z"
        self.port.clock += 2
        self.ledger.review("one", "reject")
        self.assertEqual(self.report()["accepted_proposals"], 0)
        historical = self.ledger.report(start=START, end=historical_end, as_of=historical_end)
        self.assertEqual(historical["accepted_proposals"], 1)
        self.assertEqual(len([r for r in self.records() if r["kind"] == "review"]), 2)

    def test_retried_failed_call_is_joined_to_every_field_and_its_output(self) -> None:
        self.authorize()
        retried = self.ledger.reserve(self.context("0", retry=0), MODEL, 1000, 100)
        self.complete(retried)
        failed = self.ledger.reserve(self.context("1", retry=1), MODEL, 1000, 100)
        self.ledger.complete(failed, None, MODEL, "provider-unavailable")
        self.ledger.output(reference("root"), "joined-output", eligible=True)
        records = self.records()
        for rid, retry, outcome, held, tokens in (
            (failed, 1, "provider-unavailable", True, None),
            (
                retried,
                0,
                "returned",
                False,
                dict(prompt_tokens=100, completion_tokens=20, total_tokens=120, cached_tokens=10),
            ),
        ):
            (reserved,) = [r for r in records if r["kind"] == "reserved" and r["id"] == rid]
            (completed,) = [r for r in records if r["kind"] == "completed" and r["id"] == rid]
            self.assertEqual(
                [reserved[k] for k in ("capability", "case_type", "model", "retry", "prompt")],
                ["assessment", "retrofit-case", MODEL, retry, reference("template-v1")],
            )
            self.assertEqual(reserved["configuration"], CONFIG)
            self.assertEqual(
                [completed["tokens"], completed["outcome"], completed["held"]],
                [tokens, outcome, held],
            )
        (joined,) = [r for r in records if r["kind"] == "output"]
        self.assertEqual(joined["root"], reference("root"))
        self.assertEqual(joined["output"], reference("joined-output"))
        result = self.report()
        self.assertEqual((result["calls"], result["retries"], result["failures"]), (2, 1, 1))
        self.assertEqual(result["unjoined_outputs"], 0)

    def test_unjoined_and_failed_review_are_not_accepted(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket)
        with self.assertRaises(ValueError):
            self.ledger.review("lost-output", "accept")
        self.bill()
        result = self.report()
        self.assertEqual(result["unjoined_outputs"], 1)
        self.assertEqual(result["token_cost"], "Unknown")
        self.assertEqual(result["accepted_proposals"], 0)

    def test_orphan_rejection_preserves_cohort_gap_until_original_link_repair(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket)
        self.bill()
        for action in ("accept", "edit-accept"):
            with self.assertRaisesRegex(ValueError, "Output attribution is missing"):
                self.ledger.review_intent("lost-output", action, root=reference("root"))
        intent = self.ledger.review_intent("lost-output", "reject", root=reference("root"))
        self.assertEqual(self.ledger.pending_review("lost-output", "reject"), intent)
        self.ledger.review_intent("unrelated-output", "reject", root=reference("unrelated"))
        result = self.report()
        self.assertEqual(result["unjoined_outputs"], 1)
        self.assertEqual(result["unjoined_reviews"], 1)
        self.ledger.review("lost-output", "reject", intent=intent)
        result = self.report()
        self.assertEqual(result["unjoined_reviews"], 1)
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["token_cost"], "Unknown")
        self.assertIsNone(self.ledger.pending_review("lost-output", "reject"))
        with self.assertRaisesRegex(ValueError, "original review root"):
            self.ledger.output(reference("wrong-root"), "lost-output", eligible=True)
        self.ledger.output(reference("root"), "lost-output", eligible=True)
        result = self.report()
        self.assertEqual(result["unjoined_outputs"], 0)
        self.assertEqual(result["unjoined_reviews"], 0)
        self.assertEqual(result["accepted_proposals"], 0)
        self.assertEqual(result["coverage"], "recorded-ledger-only")
        self.ledger.review("lost-output", "reject", intent=intent)
        self.assertEqual(len([r for r in self.records() if r["kind"] == "review"]), 1)

    def test_assistant_rejection_repairs_only_missing_immutable_output(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.complete(ticket)
        for action in ("accept", "edit-accept"):
            with self.assertRaisesRegex(ValueError, "Only rejection"):
                self.ledger.review("failed-task", action, root=reference("root"))
        before = self.records()
        event = self.port.event

        def fail_review(db: Any, tid: str, **body: Any) -> None:
            if body["kind"] == "review":
                raise sqlite3.OperationalError("constructed-insert-failure")
            event(db, tid, **body)

        with patch.object(self.port, "event", side_effect=fail_review):
            with self.assertRaises(sqlite3.OperationalError):
                self.ledger.review("failed-task", "reject", root=reference("root"))
        self.assertEqual(self.records(), before)
        self.ledger.review("failed-task", "reject", root=reference("root"))
        output = next(r for r in self.records() if r["kind"] == "output")
        self.assertFalse(output["eligible"])
        self.assertEqual(output["root"], reference("root"))
        with self.assertRaisesRegex(ValueError, "immutable"):
            self.ledger.output(reference("root"), "failed-task", eligible=True)
        with self.assertRaisesRegex(ValueError, "original review root"):
            self.ledger.review("failed-task", "reject", root=reference("wrong"))
        self.ledger.output(reference("ready-root"), "ready-task", eligible=True)
        self.ledger.review("ready-task", "reject", root=reference("ready-root"))
        self.assertTrue(
            next(
                r
                for r in self.records()
                if r["kind"] == "output" and r["output"] == reference("ready-task")
            )["eligible"]
        )

    def test_publish_output_reports_conflict_instead_of_raising(self) -> None:
        self.ledger.output(reference("root"), "chat-1", eligible=False)
        again = self.ledger.publish_output(reference("root"), "chat-1", eligible=False)
        self.assertIsNone(again)
        conflict = self.ledger.publish_output(reference("other-root"), "chat-1", eligible=False)
        assert conflict is not None
        self.assertEqual(conflict["status"], "conflict")
        with self.assertRaises(AttributionConflict):
            self.ledger.output(reference("other-root"), "chat-1", eligible=False)
        self.ledger.output(reference("other-root"), "chat-2", eligible=False)

    def test_unresolved_withdrawal_is_as_of_scoped_and_sticky_after_restart(self) -> None:
        self.accepted()
        self.bill()
        self.assertEqual(self.report()["reconciliation"], "reconciled")
        self.port.clock = timestamp(END) + 2
        with patch("zava_forward.core.ai_consumption.MAX_EVENTS", 0):
            with self.port.transaction() as db:
                self.ledger.review_unresolved(
                    reference("root"),
                    "output-one",
                    "meter-capacity-reached",
                    revision=3,
                    db=db,
                )
        ledger = Consumption(self.port)
        self.assertEqual(ledger.report(start=START, end=END, as_of=END)["accepted_proposals"], 1)
        later = "2026-11-01T00:00:03Z"
        result = ledger.report(start=START, end=END, as_of=later)
        self.assertEqual(result["accepted_proposals"], 0)
        self.assertEqual(result["unjoined_reviews"], 1)
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["reconciliation"], "unreconciled")
        for field in ("token_cost", "cost_per_accepted_proposal", "quality_qualified_cost"):
            self.assertEqual(result[field], "Unknown")
        ledger.review("output-one", "reject")
        ledger.review("output-one", "accept")
        self.assertEqual(ledger.report(start=START, end=END, as_of=later)["accepted_proposals"], 0)

    def test_unresolved_withdrawals_are_cohort_isolated_and_deduplicated(self) -> None:
        self.accepted()
        self.bill()
        with self.port.transaction() as db:
            self.ledger.review_unresolved(
                reference("unrelated"), "unrelated", "meter-evidence-invalid", revision=1, db=db
            )
        self.assertEqual(self.report()["accepted_proposals"], 1)
        self.assertEqual(self.report()["unjoined_reviews"], 0)
        for revision in (2, 3):
            with self.port.transaction() as db:
                self.ledger.review_unresolved(
                    reference("root"),
                    "output-one",
                    "meter-capacity-reached",
                    revision=revision,
                    db=db,
                )
        # Equal-time markers dominate acceptance without relying on random event IDs.
        self.assertEqual(self.report()["accepted_proposals"], 0)
        self.assertEqual(self.report()["unjoined_reviews"], 1)
        with self.port.transaction() as db:
            for reason in ("private-driver-message", "provider-unavailable"):
                with self.assertRaisesRegex(ValueError, "closed metering hold"):
                    self.ledger.review_unresolved(
                        reference("root"), "output-one", reason, revision=4, db=db
                    )

    def test_quality_regression_fails_even_when_cheaper_and_capacity_not_cash(self) -> None:
        self.accepted()
        self.bill()
        metrics = {k: dict(count=0, denominator=10, floor="0.1", baseline="0") for k in QUALITY}
        metrics["critical_misses"]["count"] = 1
        result = self.report(
            quality=dict(approved=True, cohort=self.report()["cohort"], metrics=metrics),
            components={k: "1" for k in COMPONENTS},
            capacity_hours="4",
        )
        self.assertEqual(result["quality_status"], "Failure")
        self.assertEqual(result["quality_qualified_cost"], "Unknown")
        self.assertEqual(result["total_cost_of_ai"], "5.000135")
        self.assertEqual(result["capacity_hours"], "4")
        self.assertEqual(result["cash_value"], "Unknown")

    def test_unapproved_or_mismatched_quality_never_qualifies_cost(self) -> None:
        self.accepted()
        self.bill()
        metrics = {k: dict(count=0, denominator=10, floor="0", baseline="0") for k in QUALITY}
        self.assertEqual(
            self.report(
                quality=dict(approved=False, cohort=self.report()["cohort"], metrics=metrics)
            )["quality_status"],
            "Unknown",
        )
        with self.assertRaises(ValueError):
            self.report(quality=dict(approved=True, cohort=reference("other"), metrics=metrics))

    def test_exclusive_call_period_and_late_review(self) -> None:
        self.accepted()
        self.port.clock = timestamp(END)
        self.ledger.output(reference("other"), "late-output", eligible=True)
        self.assertEqual(self.report()["calls"], 1)
        self.assertEqual(self.report()["accepted_proposals"], 1)
        with self.assertRaises(ValueError):
            self.ledger.report(start=START, end=END, as_of=NOW)

    def reread(self, ledger: Consumption) -> list[dict[str, Any]]:
        with self.port.transaction() as db:
            return ledger._read(db)

    def test_reads_fetch_only_new_rows_and_match_a_cold_read(self) -> None:
        self.authorize()
        self.ledger.reserve(self.context("first"), MODEL, 1000, 100)
        with self.port.transaction() as db:
            self.assertEqual(len(self.ledger._read(db)), 3)
        self.port.clock += 1
        other = self.context("second", root=reference("other-root"))
        rid = self.ledger.reserve(other, MODEL, 1000, 100)
        self.assertEqual(self.reread(self.ledger), self.reread(Consumption(self.port)))
        tokens = dict(prompt_tokens=10, completion_tokens=2, total_tokens=12)
        with patch.object(self.ledger, "_fetch", wraps=self.ledger._fetch) as fetch:
            self.ledger.complete(rid, tokens, MODEL, "returned")
            self.assertEqual(self.reread(self.ledger), self.reread(Consumption(self.port)))
        self.assertTrue(all(call.args[1] is not None for call in fetch.call_args_list))

    def test_a_rolled_back_write_does_not_leave_a_phantom_row(self) -> None:
        self.authorize()
        before = self.reread(self.ledger)
        try:
            with self.port.transaction() as db:
                self.port.event(
                    db,
                    "ai-consumption",
                    schema="ai-consumption-v1",
                    kind="alert",
                    owner="o",
                    root="r",
                    attempt="a",
                    reason="x",
                    route="workflow-only",
                    at=1.0,
                )
                self.ledger._read(db)
                raise RuntimeError("rollback")
        except RuntimeError:
            pass
        self.assertEqual(self.reread(self.ledger), before)

    def test_window_use_prefers_the_port_read_connection(self) -> None:
        self.authorize()
        self.ledger.reserve(self.context("first"), MODEL, 1000, 100)
        opened: list[str] = []
        port = self.port

        @contextmanager
        def reading() -> Iterator[sqlite3.Connection]:
            opened.append("read")
            db = sqlite3.connect(port.path, isolation_level=None)
            try:
                yield db
            finally:
                db.close()

        port.reading = reading  # type: ignore[attr-defined]
        self.assertEqual(self.ledger.window_use(START, END), (1, 0))
        self.assertEqual(self.ledger.window_use(END, "2026-11-02T00:00:00Z"), (0, 0))
        self.assertEqual(opened, ["read", "read"])

    def _with_read_connection(self) -> list[str]:
        opened: list[str] = []
        port = self.port
        real = port.transaction

        @contextmanager
        def reading() -> Iterator[sqlite3.Connection]:
            opened.append("read")
            db = sqlite3.connect(port.path, isolation_level=None)
            try:
                yield db
            finally:
                db.close()

        @contextmanager
        def counted() -> Iterator[sqlite3.Connection]:
            opened.append("write")
            with real() as db:
                yield db

        port.reading = reading  # type: ignore[attr-defined]
        port.transaction = counted  # type: ignore[method-assign]
        return opened

    def test_dispatch_check_without_a_hold_never_takes_the_write_lock(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        before = len(self.records())
        opened = self._with_read_connection()
        self.ledger.dispatch_check(ticket)
        self.assertEqual(opened, ["read"])
        self.assertEqual(len(self.records()), before)

    def test_dispatch_check_with_a_hold_repeats_under_the_lock_and_alerts(self) -> None:
        self.authorize()
        ticket = self.ledger.reserve(self.context(), MODEL, 1000, 100)
        self.port.clock = timestamp(END)
        opened = self._with_read_connection()
        with self.assertRaisesRegex(DispatchHeld, "authority-expired"):
            self.ledger.dispatch_check(ticket)
        self.assertEqual(opened, ["read", "write"])
        alerts = [r for r in self.records() if r["kind"] == "alert"]
        self.assertEqual(alerts[-1]["reason"], "authority-expired")

    def test_oversize_partition_is_still_held(self) -> None:
        with patch("zava_forward.core.ai_consumption.MAX_EVENTS", 1):
            self.authorize()
            with self.assertRaises(DispatchHeld):
                self.reread(Consumption(self.port))

    def test_meter_use_reports_headroom_and_still_counts_when_over_capacity(self) -> None:
        self.authorize()
        self.ledger.reserve(self.context(), MODEL, 1000, 100)
        use = self.ledger.meter_use((START, END), START)
        self.assertEqual((use["rows"], use["held"]), (3, None))
        self.assertEqual(use["rows_left"], use["capacity"] - 3)
        self.assertEqual(sum(use["window_calls_by_capability"].values()), 1)
        self.assertEqual(use["recent_rows_by_kind"]["reserved"], 1)
        with patch("zava_forward.core.ai_consumption.MAX_EVENTS", 2):
            full = Consumption(self.port).meter_use((START, END), START)
        self.assertEqual((full["rows"], full["rows_left"]), (3, 0))
        self.assertEqual(full["held"], "meter-capacity-reached")

    def test_authorize_replay_is_idempotent_when_recorded_with_trace_context(self) -> None:
        original = self.port.event

        def traced_event(db: sqlite3.Connection, tid: str, **body: Any) -> None:
            body["trace_context"] = {"trace_id": "a" * 32, "span_id": "b" * 16}
            original(db, tid, **body)

        with patch.object(self.port, "event", side_effect=traced_event):
            aid = self.authorize()
        self.ledger = Consumption(self.port)
        self.assertEqual(self.authorize(), aid)


if __name__ == "__main__":
    unittest.main()
