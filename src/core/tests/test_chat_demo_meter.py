import logging
import unittest
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any
from unittest import mock

from zava_forward.core import ai_registry, chat_demo_meter

DEMO_ENV = {
    ai_registry.DEMO_SWITCH: ai_registry.DEMO_ACTIVATION["switch_value"],
    ai_registry.DEMO_PROFILE: ai_registry.DEMO_PROFILE_VALUE,
}
OVERRIDE_ENV = {
    "ZF_DEMO_AI_SUSPENSION_OVERRIDE": "owner-directed-2026-11-23",
    "ZF_DEPLOYMENT_PROFILE": "demo",
}
NOON = datetime(2031, 5, 4, 12, 34, 56, tzinfo=UTC)


class FakeLedger:
    def __init__(self, fail: bool = False) -> None:
        self.prices: list[dict[str, Any]] = []
        self.authorities: list[dict[str, Any]] = []
        self.fail = fail

    def price(self, **kwargs: Any) -> str:
        self.prices.append(kwargs)
        return "price-" + str(kwargs["version"])

    def authorize(self, **kwargs: Any) -> None:
        if self.fail:
            raise ValueError("refused")
        self.authorities.append(kwargs)


class FakeAi:
    fast = "fast-model"
    strong = "strong-model"
    model_version = "v1"
    model_version_strong = "v2"

    def __init__(self, ledger: FakeLedger | None) -> None:
        self.consumption = ledger
        self.synthetic_price_capabilities = frozenset({"other"})

    def configuration(self, model: str, temperature: int, max_tokens: int) -> str:
        return f"{model}|{temperature}|{max_tokens}|abcdefghijklmnop"


def store(ledger: FakeLedger | None) -> Any:
    return SimpleNamespace(ai=FakeAi(ledger))


class ChatDemoMeterTests(unittest.TestCase):
    def test_a_call_near_the_slot_end_waits_and_is_seeded_in_the_next_slot(self) -> None:
        ledger = FakeLedger()
        near_end = datetime(2031, 5, 4, 12, 44, 55, tzinfo=UTC)
        after = datetime(2031, 5, 4, 12, 45, 0, 100000, tzinfo=UTC)
        with (
            mock.patch.object(chat_demo_meter, "datetime") as clock,
            mock.patch.object(chat_demo_meter.time, "sleep") as sleep,
        ):
            clock.now.side_effect = [near_end, after]
            self.assertTrue(chat_demo_meter.ensure(store(ledger), 600, DEMO_ENV))
        self.assertAlmostEqual(sleep.call_args.args[0], 5.05, places=2)
        self.assertEqual(ledger.authorities[0]["start"], "2031-05-04T12:45:00+00:00")

    def test_a_call_early_in_the_slot_does_not_wait(self) -> None:
        ledger = FakeLedger()
        with (
            mock.patch.object(chat_demo_meter, "datetime") as clock,
            mock.patch.object(chat_demo_meter.time, "sleep") as sleep,
        ):
            clock.now.return_value = datetime(2031, 5, 4, 12, 40, 30, tzinfo=UTC)
            self.assertTrue(chat_demo_meter.ensure(store(ledger), 600, DEMO_ENV))
        sleep.assert_not_called()

    def test_no_switch_records_nothing_and_clears_the_capability(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        target.ai.synthetic_price_capabilities = frozenset({chat_demo_meter.TASK})
        self.assertFalse(chat_demo_meter.ensure(target, 600, {}, NOON))
        self.assertEqual((ledger.prices, ledger.authorities), ([], []))
        self.assertEqual(target.ai.synthetic_price_capabilities, frozenset())

    def test_wrong_profile_or_switch_value_is_denied(self) -> None:
        for env in (
            {**DEMO_ENV, ai_registry.DEMO_PROFILE: "production"},
            {**DEMO_ENV, ai_registry.DEMO_SWITCH: "approved"},
        ):
            ledger = FakeLedger()
            self.assertFalse(chat_demo_meter.ensure(store(ledger), 600, env, NOON))
            self.assertEqual(ledger.authorities, [])

    def test_switch_seeds_one_bounded_synthetic_authority_for_the_slot(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        self.assertTrue(chat_demo_meter.ensure(target, 600, DEMO_ENV, NOON))
        (price,), (authority,) = ledger.prices, ledger.authorities
        self.assertTrue(price["synthetic"])
        self.assertEqual(price["start"], "2031-05-04T12:30:00+00:00")
        self.assertEqual(price["end"], "2031-05-04T12:45:00+00:00")
        self.assertEqual((authority["start"], authority["end"]), (price["start"], price["end"]))
        self.assertEqual(authority["capability"], chat_demo_meter.TASK)
        self.assertEqual(
            (authority["max_calls"], authority["max_depth"]),
            (chat_demo_meter.CHAT_CALLS_PER_REQUEST, chat_demo_meter.CHAT_AGENT_DEPTH),
        )
        (budget,) = authority["budgets"]
        self.assertEqual(
            (budget["calls"], budget["tokens"], budget["amount"]), (1000000, 100000000000, "100000")
        )
        self.assertIn(chat_demo_meter.TASK, target.ai.synthetic_price_capabilities)
        self.assertIn("other", target.ai.synthetic_price_capabilities)

    def test_assistant_capability_is_seeded_so_scanner_calls_are_not_held(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        self.assertFalse(
            chat_demo_meter.ensure_assistant(target, "funding-evidence", 600, {}, NOON)
        )
        self.assertEqual(ledger.authorities, [])
        self.assertTrue(
            chat_demo_meter.ensure_assistant(target, "funding-evidence", 600, OVERRIDE_ENV, NOON)
        )
        (authority,) = ledger.authorities
        self.assertEqual(authority["capability"], "funding-evidence")
        self.assertIn("funding-evidence", target.ai.synthetic_price_capabilities)

    def test_usage_warning_appears_only_past_the_soft_limit(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        chat_demo_meter.ensure(target, 600, DEMO_ENV, NOON)
        below = (chat_demo_meter.WARN_CALLS - 1, chat_demo_meter.WARN_TOKENS - 1)
        ledger.window_use = lambda start, end: below  # type: ignore[attr-defined]
        self.assertIsNone(chat_demo_meter.usage_warning(target, NOON))
        ledger.window_use = lambda start, end: (chat_demo_meter.WARN_CALLS, 10)  # type: ignore[attr-defined]
        self.assertIn("Warning", chat_demo_meter.usage_warning(target, NOON) or "")
        ledger.window_use = lambda start, end: (1, chat_demo_meter.WARN_TOKENS)  # type: ignore[attr-defined]
        self.assertIn("1000000 calls", chat_demo_meter.usage_warning(target, NOON) or "")

    def test_same_slot_is_idempotent_and_the_next_slot_renews_the_authority(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        for moment in (NOON, NOON.replace(minute=44), NOON.replace(minute=45)):
            self.assertTrue(chat_demo_meter.ensure(target, 600, DEMO_ENV, moment))
        self.assertEqual(len(ledger.authorities), 2)
        self.assertEqual(ledger.authorities[0]["end"], ledger.authorities[1]["start"])

    def test_a_different_token_limit_is_a_new_configuration(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        chat_demo_meter.ensure(target, 600, DEMO_ENV, NOON)
        chat_demo_meter.ensure(target, 800, DEMO_ENV, NOON)
        self.assertEqual(len(ledger.authorities), 2)

    def test_ledger_refusal_is_logged_and_not_cached(self) -> None:
        ledger = FakeLedger(fail=True)
        target = store(ledger)
        with self.assertLogs(chat_demo_meter.__name__, logging.WARNING):
            self.assertFalse(chat_demo_meter.ensure(target, 600, DEMO_ENV, NOON))
        ledger.fail = False
        self.assertTrue(chat_demo_meter.ensure(target, 600, DEMO_ENV, NOON))
        self.assertEqual(len(ledger.authorities), 1)

    def test_a_store_without_a_ledger_is_not_seeded(self) -> None:
        self.assertFalse(chat_demo_meter.ensure(store(None), 600, DEMO_ENV, NOON))

    def test_quality_meter_follows_the_owner_override_only(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        self.assertFalse(chat_demo_meter.ensure_quality(target, 600, DEMO_ENV, NOON))
        self.assertEqual(ledger.authorities, [])
        self.assertTrue(chat_demo_meter.ensure_quality(target, 600, OVERRIDE_ENV, NOON))
        (authority,) = ledger.authorities
        self.assertEqual(authority["capability"], chat_demo_meter.QUALITY_TASK)
        self.assertEqual(
            target.ai.synthetic_price_capabilities,
            frozenset({"other", chat_demo_meter.QUALITY_TASK}),
        )

    def test_retained_task_meter_follows_the_owner_override_and_binds_the_call(self) -> None:
        ledger = FakeLedger()
        target = store(ledger)
        self.assertFalse(
            chat_demo_meter.ensure_legacy(
                target, "briefing", "fast-model", 0.3, 700, DEMO_ENV, NOON
            )
        )
        self.assertFalse(
            chat_demo_meter.ensure_legacy(
                target, "not-a-task", "fast-model", 0.3, 700, OVERRIDE_ENV, NOON
            )
        )
        self.assertEqual(ledger.authorities, [])
        self.assertTrue(
            chat_demo_meter.ensure_legacy(
                target, "read_document", "strong-model", 0.3, 500, OVERRIDE_ENV, NOON
            )
        )
        (price,), (authority,) = ledger.prices, ledger.authorities
        self.assertEqual(authority["capability"], "read-document")
        self.assertTrue(authority["configuration"].startswith("strong-model|0.3|500|"))
        self.assertEqual(price["model"], "v2")
        self.assertIn("read-document", target.ai.synthetic_price_capabilities)
        self.assertTrue(
            chat_demo_meter.ensure_legacy(
                target, "funding_draft", "fast-model", 0.3, 700, OVERRIDE_ENV, NOON
            )
        )
        self.assertEqual(
            [a["capability"] for a in ledger.authorities], ["read-document", "funding-draft"]
        )


class HeadroomTests(unittest.TestCase):
    def test_headroom_uses_the_utc_quarter_hour_and_the_row_view(self) -> None:
        seen: list[tuple[tuple[str, str], str]] = []

        class Ledger:
            def meter_use(self, window: tuple[str, str], recent: str) -> dict[str, Any]:
                seen.append((window, recent))
                return dict(
                    rows=10,
                    capacity=50,
                    rows_left=40,
                    held=None,
                    window_calls_by_capability={"chat-case-conversation": 3},
                    recent_rows_by_kind={"alert": 2},
                    recent_calls_by_capability={},
                )

        now = datetime(2026, 12, 4, 11, 52, 30, tzinfo=UTC)
        out = chat_demo_meter.headroom(Ledger(), now)
        self.assertEqual(seen[0][0][0], "2026-12-04T11:45:00+00:00")
        self.assertEqual(seen[0][1], "2026-12-04T08:52:30+00:00")
        self.assertEqual(out["window"]["calls_left"], chat_demo_meter.CALLS - 3)
        self.assertEqual(out["ledger"]["rows_left"], 40)
        self.assertEqual(out["recent"]["rows_by_kind"], {"alert": 2})

    def test_headroom_says_unavailable_without_a_ledger(self) -> None:
        self.assertFalse(chat_demo_meter.headroom(None)["available"])


if __name__ == "__main__":
    unittest.main()
