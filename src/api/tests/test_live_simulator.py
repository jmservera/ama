import asyncio
import io
import json
import logging
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

from zava_forward.core.synthetic import live_readings as lr
from zava_forward.core.synthetic.sensor_stream import StreamError

from zava_forward.api import live_simulator as ls
from zava_forward.api.iot_stream import DeviceActivation

HOMES = [f"HOME-{i:03d}" for i in range(12)]
SLOT = datetime(2026, 11, 4, 15, 55, tzinfo=UTC)
FAST = ls.Limits(max_per_second=100.0, batch_size=5, attempts=3)


class Clock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def run_async(coro: Any) -> Any:
    return asyncio.run(coro)


class SendSlotTests(unittest.TestCase):
    def test_cohort_sends_distinct_device_identity_with_schema_and_stable_ids_on_replay(
        self,
    ) -> None:
        def run() -> list[tuple[str, str, bytes]]:
            sink, clock = ls.MemorySink(), Clock()
            run_async(
                ls.send_slot(
                    HOMES,
                    SLOT,
                    lr.Generator(110),
                    sink,
                    FAST,
                    sleep=clock.sleep,
                    clock=clock.monotonic,
                )
            )
            return sorted(sink.messages)

        first, second = run(), run()
        self.assertEqual(first, second)
        self.assertEqual(len({m[0] for m in first}), len(HOMES))
        for device, message_id, body in first:
            row = json.loads(body)
            self.assertEqual(device, "SYN-" + row["sensor_id"])
            self.assertEqual(message_id, row["reading_id"])
            self.assertIn(row["schema_version"], lr.LIVE_VERSIONS)

    def test_duplicate_homes_are_refused_before_any_send(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        with self.assertRaisesRegex(lr.LiveReadingError, "DEVICE_ID_COLLISION"):
            run_async(
                ls.send_slot(
                    ["HOME-001", "HOME-001"],
                    SLOT,
                    lr.Generator(110),
                    sink,
                    FAST,
                    sleep=clock.sleep,
                    clock=clock.monotonic,
                )
            )
        self.assertEqual(sink.messages, [])

    def test_every_home_gets_one_labelled_message_per_slot(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        summary = run_async(
            ls.send_slot(
                HOMES, SLOT, lr.Generator(184), sink, FAST, sleep=clock.sleep, clock=clock.monotonic
            )
        )
        self.assertEqual((summary.sent, summary.failed, summary.homes), (12, 0, 12))
        self.assertEqual(len({m[0] for m in sink.messages}), 12)
        self.assertEqual(len({m[1] for m in sink.messages}), 12)
        for device, message_id, body in sink.messages:
            row = json.loads(body)
            self.assertEqual(row["source_type"], "SYNTHETIC")
            self.assertEqual(row["observed_at"], "2026-11-04T15:55:00Z")
            self.assertEqual(device, "SYN-" + row["sensor_id"])
            self.assertEqual(message_id, row["reading_id"])

    def test_throttle_spaces_sends_by_the_configured_rate(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        limits = ls.Limits(max_per_second=4.0, batch_size=3, attempts=1)
        run_async(
            ls.send_slot(
                HOMES, SLOT, lr.Generator(1), sink, limits, sleep=clock.sleep, clock=clock.monotonic
            )
        )
        self.assertGreaterEqual(clock.now, (len(HOMES) - 1) / 4.0 - 1e-9)

    def test_transient_failure_retries_with_bounded_backoff_then_succeeds(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        device = "SYN-" + lr.Generator(1).reading(HOMES[0], SLOT).sensor_id
        sink._failures = {device: 2}
        limits = ls.Limits(max_per_second=100.0, batch_size=2, attempts=4, backoff_cap_seconds=3.0)
        summary = run_async(
            ls.send_slot(
                HOMES[:2],
                SLOT,
                lr.Generator(1),
                sink,
                limits,
                sleep=clock.sleep,
                clock=clock.monotonic,
                rng=random.Random(0),
            )
        )
        self.assertEqual((summary.sent, summary.failed, summary.retries), (2, 0, 2))
        backoffs = [s for s in clock.sleeps if s >= 0.4]
        self.assertEqual(len(backoffs), 2)
        self.assertTrue(all(s <= 3.0 for s in backoffs))
        self.assertLess(backoffs[0], backoffs[1] + 3.0)

    def test_exhausted_retries_count_as_failed_without_stopping_other_homes(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        device = "SYN-" + lr.Generator(1).reading(HOMES[0], SLOT).sensor_id
        sink._failures = {device: 99}
        summary = run_async(
            ls.send_slot(
                HOMES[:3],
                SLOT,
                lr.Generator(1),
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual((summary.sent, summary.failed), (2, 1))
        self.assertEqual(summary.codes, {"FAKE_TRANSIENT": 3})

    def test_non_retryable_error_is_not_retried(self) -> None:
        class Denied:
            attempts = 0

            async def send(self, device_id: str, message_id: str, body: bytes) -> None:
                Denied.attempts += 1
                raise ls.SinkError("DEVICE_CREDENTIAL_MISSING", retryable=False)

            async def close(self) -> None:
                return None

        clock = Clock()
        summary = run_async(
            ls.send_slot(
                HOMES[:2],
                SLOT,
                lr.Generator(1),
                Denied(),
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual((summary.failed, Denied.attempts), (2, 2))

    def test_invalid_home_id_is_counted_not_fatal(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        summary = run_async(
            ls.send_slot(
                ["HOME-001", " bad "],
                SLOT,
                lr.Generator(1),
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual((summary.sent, summary.failed), (1, 1))
        self.assertEqual(summary.codes, {"INVALID_HOME_ID": 1})


class IntermittentFailureTests(unittest.TestCase):
    def _slot(self, rate: float, homes: list[str]) -> tuple[ls.Summary, ls.MemorySink]:
        sink, clock = ls.MemorySink(), Clock()
        summary = run_async(
            ls.send_slot(
                homes,
                SLOT,
                lr.Generator(2191),
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
                failure_rate=rate,
            )
        )
        return summary, sink

    def test_zero_rate_sends_every_home(self) -> None:
        summary, sink = self._slot(0.0, HOMES)
        self.assertEqual((summary.sent, summary.skipped), (12, 0))
        self.assertEqual(len(sink.messages), 12)

    def test_rate_skips_some_homes_repeatably_and_not_as_failures(self) -> None:
        homes = [f"HOME-{i:03d}" for i in range(200)]
        summary, sink = self._slot(0.25, homes)
        again, _ = self._slot(0.25, homes)
        self.assertEqual(summary.codes, again.codes)
        self.assertEqual(summary.sent + summary.skipped, 200)
        self.assertEqual(len(sink.messages), summary.sent)
        self.assertEqual((summary.failed, summary.codes[ls.SKIPPED]), (0, summary.skipped))
        self.assertTrue(30 <= summary.skipped <= 70)

    def test_rate_is_validated(self) -> None:
        for bad in (-0.1, 0.95, float("nan"), "0.2", None):
            with self.assertRaises(StreamError):
                ls.check_failure_rate(bad)
        self.assertEqual(ls.check_failure_rate(0.9), 0.9)

    def test_cli_rejects_a_bad_env_rate(self) -> None:
        with patch("sys.stderr", io.StringIO()) as err:
            code = ls.main([], {"ZF_SIM_FAILURE_RATE": "lots"})
        self.assertEqual(code, 2)
        self.assertIn("SIM_CONFIG_INVALID", err.getvalue())


class AttemptGateTests(unittest.TestCase):
    def _device(self, home: str) -> str:
        return str(lr.Generator(184).reading(home, SLOT).device_id)

    def test_gate_closed_before_the_first_attempt_sends_nothing(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        summary = run_async(
            ls.send_slot(
                HOMES[:3],
                SLOT,
                lr.Generator(184),
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
                attempt_gate=lambda home: False,
            )
        )
        self.assertEqual((sink.attempts, sink.messages), (0, []))
        self.assertEqual((summary.sent, summary.failed), (0, 3))
        self.assertEqual(summary.codes, {"RUN_CONTROL_FENCED": 3})

    def test_stop_after_a_failed_attempt_prevents_the_retry_after_backoff(self) -> None:
        home, clock, open_gate = HOMES[0], Clock(), {"open": True}
        sink = ls.MemorySink({self._device(home): 1})
        real_send = sink.send

        async def send(device_id: str, message_id: str, body: bytes) -> None:
            try:
                await real_send(device_id, message_id, body)
            finally:
                open_gate["open"] = False

        sink.send = send  # type: ignore[method-assign]
        summary = run_async(
            ls.send_slot(
                [home],
                SLOT,
                lr.Generator(184),
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
                attempt_gate=lambda h: open_gate["open"],
            )
        )
        self.assertEqual((sink.attempts, sink.messages), (1, []))
        self.assertEqual(len(clock.sleeps), 1)
        self.assertEqual((summary.sent, summary.failed, summary.retries), (0, 1, 1))
        self.assertEqual(summary.codes, {"FAKE_TRANSIENT": 1, "RUN_CONTROL_FENCED": 1})

    def test_stop_during_a_pacing_delay_is_seen_after_the_delay(self) -> None:
        sink, clock, state = ls.MemorySink(), Clock(), {"open": True}

        async def sleep(seconds: float) -> None:
            await clock.sleep(seconds)
            state["open"] = False

        summary = run_async(
            ls.send_slot(
                HOMES[:2],
                SLOT,
                lr.Generator(184),
                sink,
                ls.Limits(max_per_second=1.0, batch_size=5, attempts=3),
                sleep=sleep,
                clock=clock.monotonic,
                attempt_gate=lambda h: state["open"],
            )
        )
        self.assertEqual(len(sink.messages), 1)
        self.assertEqual((summary.sent, summary.failed), (1, 1))
        self.assertEqual(summary.codes, {"RUN_CONTROL_FENCED": 1})

    def test_a_gate_that_raises_fails_closed(self) -> None:
        sink, clock = ls.MemorySink(), Clock()

        def gate(home: str) -> bool:
            raise RuntimeError("boom")

        summary = run_async(
            ls.send_slot(
                HOMES[:2],
                SLOT,
                lr.Generator(184),
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
                attempt_gate=gate,
            )
        )
        self.assertEqual((sink.attempts, summary.failed), (0, 2))
        self.assertEqual(summary.codes, {"RUN_CONTROL_FENCED": 2})

    def test_an_open_gate_changes_nothing_including_retry_and_backoff(self) -> None:
        results = []
        for gate in (None, lambda home: True):
            sink, clock = ls.MemorySink({self._device(HOMES[1]): 2}), Clock()
            summary = run_async(
                ls.send_slot(
                    HOMES[:4],
                    SLOT,
                    lr.Generator(184),
                    sink,
                    FAST,
                    sleep=clock.sleep,
                    clock=clock.monotonic,
                    rng=random.Random(5),
                    attempt_gate=gate,
                )
            )
            results.append((sink.messages, sink.attempts, clock.sleeps, summary))
        self.assertEqual(results[0], results[1])
        self.assertEqual((results[0][1], results[0][3].sent, results[0][3].retries), (6, 4, 2))

    def test_run_ends_after_a_fenced_slot_without_waiting_for_the_next_one(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        summaries = run_async(
            ls.run(
                lambda: HOMES[:2],
                lr.Generator(184),
                sink,
                FAST,
                max_slots=5,
                now=lambda: SLOT,
                sleep=clock.sleep,
                clock=clock.monotonic,
                attempt_gate=lambda home: False,
            )
        )
        self.assertEqual((len(summaries), sink.messages), (1, []))
        self.assertLess(max(clock.sleeps, default=0.0), 1.0)
        self.assertTrue(sink.closed)


class CapacityTests(unittest.TestCase):
    def test_unsupported_cadence_is_refused(self) -> None:
        for bad in (0, -60, 30, 60.0, True):
            with self.subTest(bad), self.assertRaisesRegex(lr.LiveReadingError, "INVALID_CADENCE"):
                ls.check_capacity(5, ls.Limits(), bad)  # type: ignore[arg-type]

    def test_within_b1_budget(self) -> None:
        plan = ls.check_capacity(1000, ls.Limits(max_per_second=10.0))
        self.assertEqual(plan["messages_per_day"], 288_000)
        self.assertEqual(plan["quota_fraction"], 0.72)
        self.assertEqual(plan["hub_usd_per_month"], 10.0)

    def test_over_b1_daily_budget_is_refused(self) -> None:
        with self.assertRaises(StreamError) as ctx:
            ls.check_capacity(1251, ls.Limits(max_per_second=20.0))
        self.assertEqual(str(ctx.exception), "B1_QUOTA_HEADROOM")

    def test_rate_too_low_to_finish_inside_the_slot_is_refused(self) -> None:
        with self.assertRaises(StreamError) as ctx:
            ls.check_capacity(1000, ls.Limits(max_per_second=1.0))
        self.assertEqual(str(ctx.exception), "RATE_TOO_LOW_FOR_HOMES")

    def test_bad_inputs_are_refused(self) -> None:
        for homes, limits in (
            (0, FAST),
            (5, ls.Limits(max_per_second=0)),
            (5, ls.Limits(attempts=0)),
        ):
            with self.assertRaises(StreamError):
                ls.check_capacity(homes, limits)


class RunTests(unittest.TestCase):
    def test_once_sends_the_current_slot_and_closes(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        summaries = run_async(
            ls.run(
                lambda: HOMES,
                lr.Generator(184),
                sink,
                FAST,
                once=True,
                now=lambda: datetime(2026, 11, 4, 15, 58, 19, tzinfo=UTC),
                sleep=clock.sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual(len(summaries), 1)
        self.assertEqual(summaries[0].slot, SLOT)
        self.assertTrue(sink.closed)

    def test_loop_waits_for_each_five_minute_boundary(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        times = [datetime(2026, 11, 4, 15, 58, tzinfo=UTC)]

        async def sleep(seconds: float) -> None:
            if seconds >= 1:
                times.append(times[-1] + timedelta(seconds=seconds))
            await clock.sleep(seconds)

        summaries = run_async(
            ls.run(
                lambda: HOMES[:2],
                lr.Generator(184),
                sink,
                FAST,
                max_slots=3,
                now=lambda: times[-1],
                sleep=sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual([s.slot.strftime("%H:%M") for s in summaries], ["15:55", "16:00", "16:05"])
        self.assertEqual(len(sink.messages), 6)

    def test_enumeration_failure_reuses_previous_homes(self) -> None:
        calls = {"n": 0}

        def homes() -> list[str]:
            calls["n"] += 1
            if calls["n"] > 1:
                raise OSError("store unavailable")
            return HOMES[:2]

        sink, clock = ls.MemorySink(), Clock()
        times = [datetime(2026, 11, 4, 15, 58, tzinfo=UTC)]

        async def sleep(seconds: float) -> None:
            if seconds >= 1:
                times.append(times[-1] + timedelta(seconds=seconds))
            await clock.sleep(seconds)

        with self.assertLogs("zava_forward.live_simulator", level="ERROR"):
            summaries = run_async(
                ls.run(
                    homes,
                    lr.Generator(1),
                    sink,
                    FAST,
                    max_slots=2,
                    refresh_slots=1,
                    now=lambda: times[-1],
                    sleep=sleep,
                    clock=clock.monotonic,
                )
            )
        self.assertEqual([s.sent for s in summaries], [2, 2])

    def test_no_homes_sends_nothing(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        with self.assertLogs("zava_forward.live_simulator", level="ERROR"):
            summaries = run_async(
                ls.run(
                    lambda: [],
                    lr.Generator(1),
                    sink,
                    FAST,
                    once=True,
                    sleep=clock.sleep,
                    clock=clock.monotonic,
                )
            )
        self.assertEqual((summaries, sink.messages), ([], []))


class FakeClient:
    instances: list["FakeClient"] = []

    def __init__(self, fail: bool = False) -> None:
        self.sent: list[Any] = []
        self.connected = self.down = False
        self.fail = fail
        FakeClient.instances.append(self)

    async def connect(self) -> None:
        self.connected = True

    async def send_message(self, message: Any) -> None:
        if self.fail:
            raise RuntimeError("PRIVATE-KEY-MATERIAL-99")
        self.sent.append(message)

    async def shutdown(self) -> None:
        self.down = True


ACTIVATION = DeviceActivation("iot-fixture.azure-devices.net", "owner-approval-ref")


class IotHubSinkTests(unittest.TestCase):
    def setUp(self) -> None:
        FakeClient.instances = []
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name)
        for device in ("SYN-A", "SYN-B", "SYN-C"):
            (self.path / f"{device}.pem").write_text("fixture")
            (self.path / f"{device}.key").write_text("fixture")
        self.fail_sends = False

    def sink(self, max_open: int = 100) -> ls.IotHubSink:
        return ls.IotHubSink(
            ACTIVATION,
            self.path,
            max_open,
            lambda host, device, cert, key: FakeClient(self.fail_sends),
        )

    def test_activation_without_approval_is_refused(self) -> None:
        with self.assertRaises(StreamError):
            ls.IotHubSink(DeviceActivation("iot-fixture.azure-devices.net", ""), self.path)

    def test_missing_credential_is_non_retryable_and_never_connects(self) -> None:
        sink = self.sink()
        with self.assertRaises(ls.SinkError) as ctx:
            run_async(sink.send("SYN-NONE", "m1", b"{}"))
        self.assertEqual(
            (ctx.exception.code, ctx.exception.retryable), ("DEVICE_CREDENTIAL_MISSING", False)
        )
        self.assertEqual(FakeClient.instances, [])

    def test_path_like_device_id_is_refused(self) -> None:
        with self.assertRaises(ls.SinkError):
            run_async(self.sink().send("../SYN-A", "m1", b"{}"))

    def test_connection_is_reused_and_capped(self) -> None:
        async def go() -> None:
            sink = self.sink(max_open=2)
            for device in ("SYN-A", "SYN-A", "SYN-B", "SYN-C"):
                await sink.send(device, "m", b"{}")
            await sink.close()

        run_async(go())
        self.assertEqual(len(FakeClient.instances), 3)
        self.assertTrue(all(c.down for c in FakeClient.instances))
        self.assertEqual(sum(len(c.sent) for c in FakeClient.instances), 4)

    def test_sdk_failure_text_never_leaks_credentials(self) -> None:
        self.fail_sends = True
        with self.assertLogs(level="DEBUG") as logs, self.assertRaises(ls.SinkError) as ctx:
            logging.getLogger("probe").debug("start")
            run_async(self.sink().send("SYN-A", "m1", b"{}"))
        self.assertEqual(str(ctx.exception), "IOT_SEND_FAILED")
        self.assertIsNone(ctx.exception.__cause__)
        self.assertNotIn("PRIVATE-KEY-MATERIAL", "".join(logs.output) + repr(ctx.exception))


def self_signed_pem(not_after: datetime) -> str:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SYN-A")])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(1)
        .not_valid_before(not_after - timedelta(days=14))
        .not_valid_after(not_after)
        .sign(key, hashes.SHA256())
    )
    return cert.public_bytes(serialization.Encoding.PEM).decode()


class ExpiredCertificateTests(unittest.TestCase):
    """Issue 2951: 14 day device certificates expired and the hub refused every send."""

    def setUp(self) -> None:
        FakeClient.instances = []
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name)
        self.now = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
        (self.path / "SYN-A.key").write_text("fixture")

    def sink(self) -> ls.IotHubSink:
        return ls.IotHubSink(
            ACTIVATION,
            self.path,
            client_factory=lambda host, device, cert, key: FakeClient(),
            now=lambda: self.now,
        )

    def test_expired_certificate_is_refused_without_connecting(self) -> None:
        (self.path / "SYN-A.pem").write_text(self_signed_pem(self.now - timedelta(hours=1)))
        with self.assertRaises(ls.SinkError) as ctx:
            run_async(self.sink().send("SYN-A", "m1", b"{}"))
        self.assertEqual((ctx.exception.code, ctx.exception.retryable), (ls.CERT_EXPIRED, False))
        self.assertEqual(FakeClient.instances, [])

    def test_valid_certificate_still_sends(self) -> None:
        (self.path / "SYN-A.pem").write_text(self_signed_pem(self.now + timedelta(days=1)))
        run_async(self.sink().send("SYN-A", "m1", b"{}"))
        self.assertEqual(len(FakeClient.instances[0].sent), 1)

    def test_slot_with_only_expired_certificates_fails_once_per_home_and_names_the_code(
        self,
    ) -> None:
        generator = lr.Generator(110)
        device = generator.reading(HOMES[0], SLOT).device_id
        (self.path / f"{device}.key").write_text("fixture")
        (self.path / f"{device}.pem").write_text(self_signed_pem(self.now - timedelta(hours=1)))
        clock = Clock()
        summary = run_async(
            ls.send_slot(
                HOMES[:1],
                SLOT,
                generator,
                self.sink(),
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual((summary.sent, summary.failed, summary.retries), (0, 1, 0))
        self.assertEqual(summary.codes, {ls.CERT_EXPIRED: 1})
        self.assertTrue(ls._delivery_failed([summary]))

    def test_failure_codes_survive_diagnostic_redaction(self) -> None:
        from zava_forward.core.diagnostic_logging import install_diagnostic_redaction

        install_diagnostic_redaction()
        summary = ls.Summary(datetime(2026, 12, 6, 12, 0, tzinfo=UTC), 1)
        summary.codes[ls.CERT_EXPIRED] = 257
        with self.assertLogs("zava_forward.live_simulator", level="INFO") as logs:
            ls._report(summary)
        self.assertIn("codes=DEVICE-CERT-EXPIRED=257", logs.output[0])
        self.assertNotIn("withheld", logs.output[0])


class StoreHomesTests(unittest.TestCase):
    def test_json_like_store_lists_open_cases_only(self) -> None:
        from unittest.mock import patch

        class Json:
            cases = {"B": {}, "A": {}, "C": {"closed": True}}

        with patch("zava_forward.core.factory.open_store", return_value=Json()):
            self.assertEqual(ls.store_home_ids({}), ["A", "B"])

    def test_sql_like_store_is_paged_by_keyset(self) -> None:
        from unittest.mock import patch

        class Sql:
            ids = [f"C{i:04d}" for i in range(1203)]

            def query_case_ids(self, after: str | None = None, limit: int = 50) -> list[str]:
                rest = [i for i in self.ids if after is None or i > after]
                return rest[:limit]

        with patch("zava_forward.core.factory.open_store", return_value=Sql()):
            self.assertEqual(ls.store_home_ids({}), Sql.ids)


class MssqlHomesTests(unittest.TestCase):
    def test_only_one_parameter_free_select_is_issued(self) -> None:
        import sqlite3

        seen: list[str] = []

        def guard(action: int, *_: Any) -> int:
            seen.append(str(action))
            read_only = (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION)
            return sqlite3.SQLITE_OK if action in read_only else sqlite3.SQLITE_DENY

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE cases (id TEXT PRIMARY KEY, closed INT NOT NULL, body TEXT)")
        db.executemany("INSERT INTO cases VALUES (?, ?, 'x')", [("B", 0), ("A", 0), ("C", 1)])
        statements: list[str] = []
        db.set_trace_callback(statements.append)
        db.set_authorizer(guard)
        self.assertEqual(ls.mssql_home_ids({}, connect=lambda: db), ["A", "B"])
        self.assertEqual(statements, [ls.HOME_IDS_SQL])
        self.assertNotIn(str(sqlite3.SQLITE_INSERT), seen)

    def test_fake_connection_records_no_ddl_or_write(self) -> None:
        class Cur:
            def fetchall(self) -> list[tuple[str]]:
                return [("H1",)]

        class Conn:
            sql: list[str] = []
            closed = False

            def execute(self, sql: str, args: tuple[Any, ...] = ()) -> Cur:
                self.sql.append(sql)
                return Cur()

            def close(self) -> None:
                self.closed = True

        conn = Conn()
        self.assertEqual(ls.mssql_home_ids({}, connect=lambda: conn), ["H1"])
        self.assertEqual(conn.sql, [ls.HOME_IDS_SQL])
        self.assertTrue(conn.closed)
        words = ls.HOME_IDS_SQL.upper()
        for banned in ("CREATE", "ALTER", "INSERT", "UPDATE", "DELETE", "DROP", "?"):
            self.assertNotIn(banned, words)

    def test_mssql_never_opens_the_store(self) -> None:
        from unittest.mock import patch

        with (
            patch("zava_forward.core.factory.open_store", side_effect=AssertionError),
            patch.object(ls, "mssql_home_ids", return_value=["Z"]),
        ):
            self.assertEqual(ls.store_home_ids({"ZF_STORE": "mssql"}), ["Z"])

    def test_failure_is_a_fixed_code_without_detail(self) -> None:
        def boom() -> Any:
            raise RuntimeError("Server=secret.database.windows.net;UID=abc")

        with self.assertRaises(ls.HomeListError) as ctx:
            ls.mssql_home_ids({}, connect=boom)
        self.assertEqual(str(ctx.exception), "HOME_LIST_UNAVAILABLE")
        self.assertIsNone(ctx.exception.__cause__)
        self.assertTrue(ctx.exception.__suppress_context__)

    def test_missing_sql_settings_are_a_fixed_code(self) -> None:
        with self.assertRaises(ls.HomeListError):
            ls.store_home_ids({"ZF_STORE": "mssql"})


class CliTests(unittest.TestCase):
    def test_bad_seed_and_store_failure_exit_with_fixed_codes(self) -> None:
        from contextlib import redirect_stderr

        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(ls.main(["--once"], env={"ZF_SIM_SEED": "x"}), 2)
            self.assertEqual(ls.main(["--once"], env={"ZF_STORE": "mssql"}), 3)
        text = err.getvalue()
        self.assertIn("SIM_CONFIG_INVALID", text)
        self.assertIn("HOME_LIST_UNAVAILABLE", text)
        self.assertNotIn("Traceback", text)

    def test_start_logs_the_baked_build_commit_on_stderr_only(self) -> None:
        err = io.StringIO()
        with (
            patch.object(ls, "store_home_ids", lambda env=None: HOMES[:1]),
            redirect_stdout(io.StringIO()) as out,
            patch("sys.stderr", err),
        ):
            code = ls.main(["--once"], env={"ZF_BUILD_COMMIT": "abc1234def"})
        self.assertEqual(code, 0)
        self.assertIn("build: commit=abc1234def", err.getvalue())
        self.assertNotIn("build:", out.getvalue())

    def test_total_delivery_failure_exits_five_but_a_run_control_stop_does_not(self) -> None:
        def summary(sent: int, failed: int, codes: dict[str, int]) -> ls.Summary:
            item = ls.Summary(slot=SLOT, homes=sent + failed)
            item.sent, item.failed = sent, failed
            item.codes.update(codes)
            return item

        self.assertTrue(ls._delivery_failed([summary(0, 3, {"IOT_AUTH": 3})]))
        self.assertFalse(ls._delivery_failed([summary(0, 3, {ls.FENCED: 3})]))
        self.assertFalse(ls._delivery_failed([summary(1, 2, {"IOT_AUTH": 2})]))
        self.assertFalse(ls._delivery_failed([]))

        async def refused(*args: object, **kwargs: object) -> list[ls.Summary]:
            return [summary(0, 2, {"IOT_AUTH": 2})]

        err = io.StringIO()
        with (
            patch.object(ls, "store_home_ids", lambda env=None: HOMES[:2]),
            patch.object(ls, "run", refused),
            redirect_stdout(io.StringIO()),
            patch("sys.stderr", err),
        ):
            code = ls.main(["--once"], env={})
        self.assertEqual(code, 5)
        self.assertIn("SIM_NO_DELIVERY", err.getvalue())

    def test_dry_run_prints_labelled_messages_and_sends_nothing(self) -> None:
        original = ls.store_home_ids
        ls.store_home_ids = lambda env=None: HOMES[:3]
        self.addCleanup(setattr, ls, "store_home_ids", original)
        out = io.StringIO()
        with redirect_stdout(out):
            code = ls.main(["--once"], env={})
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), 3)
        self.assertTrue(
            all(line.startswith("DRY-RUN SYN-") and "SYNTHETIC" in line for line in lines)
        )

    def test_iothub_sink_without_activation_is_refused(self) -> None:
        err = io.StringIO()
        from contextlib import redirect_stderr

        with redirect_stderr(err):
            code = ls.main(["--sink", "iothub", "--once"], env={})
        self.assertEqual(code, 2)
        self.assertIn("IOT_ACTIVATION_REQUIRED", err.getvalue())

    def test_iothub_sink_without_streaming_sdk_reports_the_missing_dependency(self) -> None:
        from contextlib import redirect_stderr

        err = io.StringIO()
        with patch.dict(sys.modules, {"azure.eventhub": None}), redirect_stderr(err):
            sys.modules.pop("zava_forward.api.iot_stream", None)
            code = ls.main(["--sink", "iothub", "--once"], env={})
        self.assertEqual(code, 2)
        self.assertIn("IOT_SDK_MISSING", err.getvalue())

    def test_over_capacity_fleet_is_refused_before_any_send(self) -> None:
        original = ls.store_home_ids
        ls.store_home_ids = lambda env=None: [f"H{i}" for i in range(1300)]
        self.addCleanup(setattr, ls, "store_home_ids", original)
        out = io.StringIO()
        with redirect_stdout(out):
            code = ls.main(["--once", "--max-per-second", "50"], env={})
        self.assertEqual((code, out.getvalue()), (2, ""))


FIVE = ["ZF-2025-0355", "ZF-2025-0382", "ZF-2025-0286", "ZF-2026-0829", "ZF-2026-0892"]


class MinuteCadenceTests(unittest.TestCase):
    def test_capacity_is_cadence_aware_and_five_homes_fit_one_a_minute(self) -> None:
        plan = ls.check_capacity(5, FAST, 60)
        self.assertEqual(plan["messages_per_day"], 5 * 1440)
        self.assertEqual(ls.check_capacity(5, FAST)["messages_per_day"], 5 * 288)
        with self.assertRaisesRegex(StreamError, "B1_QUOTA_HEADROOM"):
            ls.check_capacity(6000, FAST, 60)
        with self.assertRaisesRegex(StreamError, "RATE_TOO_LOW_FOR_HOMES"):
            ls.check_capacity(5, ls.Limits(max_per_second=0.1, batch_size=1, attempts=1), 60)

    def test_loop_sends_a_distinct_reading_each_minute_and_sleeps_to_the_minute(self) -> None:
        sink, clock = ls.MemorySink(), Clock()
        times = [datetime(2026, 11, 4, 15, 55, 20, tzinfo=UTC)]

        async def sleep(seconds: float) -> None:
            if seconds >= 1:
                times.append(times[-1] + timedelta(seconds=seconds))
            await clock.sleep(seconds)

        summaries = run_async(
            ls.run(
                lambda: FIVE,
                lr.Generator(184, cadence_seconds=60),
                sink,
                FAST,
                max_slots=3,
                now=lambda: times[-1],
                sleep=sleep,
                clock=clock.monotonic,
            )
        )
        self.assertEqual([s.slot.strftime("%H:%M") for s in summaries], ["15:55", "15:56", "15:57"])
        self.assertEqual(len({m[1] for m in sink.messages}), 15)
        self.assertEqual([round(x) for x in clock.sleeps if x >= 1], [40, 60])

    def test_retry_is_fenced_after_backoff_at_minute_cadence(self) -> None:
        gen, clock, state = lr.Generator(184, cadence_seconds=60), Clock(), {"open": True}
        sink = ls.MemorySink({gen.reading(FIVE[0], SLOT).device_id: 1})
        real_send = sink.send

        async def send(device_id: str, message_id: str, body: bytes) -> None:
            try:
                await real_send(device_id, message_id, body)
            finally:
                state["open"] = False

        sink.send = send  # type: ignore[method-assign]
        summary = run_async(
            ls.send_slot(
                FIVE[:1],
                SLOT,
                gen,
                sink,
                FAST,
                sleep=clock.sleep,
                clock=clock.monotonic,
                attempt_gate=lambda h: state["open"],
            )
        )
        self.assertEqual(
            (sink.attempts, sink.messages, summary.codes),
            (1, [], {"FAKE_TRANSIENT": 1, "RUN_CONTROL_FENCED": 1}),
        )


class DemoCohortCliTests(unittest.TestCase):
    def _main(self, env: dict[str, str], homes: list[str], *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with (
            patch.object(ls, "store_home_ids", lambda env=None: homes),
            redirect_stdout(out),
            patch("sys.stderr", io.StringIO()),
        ):
            return ls.main(["--once", *args], env), out.getvalue()

    def test_unset_demo_homes_and_default_cadence_keep_legacy_behaviour(self) -> None:
        code, out = self._main({}, HOMES[:3])
        self.assertEqual((code, len(out.strip().splitlines())), (0, 3))

    def test_exact_five_homes_send_one_minute_readings(self) -> None:
        env = {"ZF_ASSIST_QUALITY_DEMO_HOMES": ",".join(FIVE)}
        code, out = self._main(env, FIVE + ["ZF-OTHER"], "--cadence-minutes", "1")
        self.assertEqual((code, len(out.strip().splitlines())), (0, 5))
        self.assertNotIn("ZF-OTHER", out)

    def test_mismatched_or_invalid_demo_homes_send_nothing(self) -> None:
        good = ",".join(FIVE)
        cases = {
            "four": (",".join(FIVE[:4]), FIVE),
            "six": (good + ",ZF-OTHER", FIVE + ["ZF-OTHER"]),
            "duplicate": (",".join(FIVE[:4] + [FIVE[0]]), FIVE),
            "blank": (good + ",", FIVE),
            "absent": (good, FIVE[:4]),
        }
        for name, (value, store) in cases.items():
            with self.subTest(name):
                code, out = self._main({"ZF_ASSIST_QUALITY_DEMO_HOMES": value}, store)
                self.assertEqual((code, out), (2, ""))

    def test_bad_cadence_is_refused(self) -> None:
        code, out = self._main({"ZF_SIM_CADENCE_MINUTES": "2"}, HOMES[:3])
        self.assertEqual((code, out), (2, ""))


if __name__ == "__main__":
    unittest.main()
