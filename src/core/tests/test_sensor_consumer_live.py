"""live-sim-reading-v1 admission: sunlight kept, idempotent per home and slot (issue 188)."""

import os
import tempfile
import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta

from sensor_consumer_fixture import CONTROL, POLICY, RECEIVED, observations, store_at
from zava_forward.core.sensor_consumer import (
    LIVE_FIELDS,
    ConsumerError,
    Observation,
    SensorConsumer,
)
from zava_forward.core.synthetic.live_readings import Reading

SLOT = datetime(2024, 10, 1, 1, 0, tzinfo=UTC)


def live(slot: datetime = SLOT, **changes: str) -> Observation:
    reading = Reading("ZF-1", "SENS-SYN-1", "SYN-SENS-SYN-1", slot, 12.34, 66.5, 301.25, 184)
    return {**reading.row(), **changes}


def minute(slot: datetime = SLOT, **changes: str) -> Observation:
    reading = Reading(
        "ZF-1",
        "SENS-SYN-1",
        "SYN-SENS-SYN-1",
        slot,
        12.34,
        66.5,
        301.25,
        184,
        schema_version="live-sim-reading-v2",
    )
    return {**reading.row(), **changes}


class LiveReadingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = store_at(self.tmp.name, reset=True)
        self.addCleanup(self.store.db.close)
        self.consumer = SensorConsumer(self.store)
        self.assertEqual(self.consumer.mssql, os.environ.get("ZF_SENSOR_MSSQL") == "1")
        self.consumer.configure(POLICY, [CONTROL])

    def count(self) -> int:
        return int(self.store.db.execute("SELECT COUNT(*) FROM sensor_reading").fetchone()[0])

    def test_accepts_and_replays_without_duplicate(self) -> None:
        first = self.consumer.process(live(), RECEIVED)
        self.assertEqual((first.status, first.reason), ("accepted", "ACCEPTED"))
        again = self.consumer.process(live(), RECEIVED)
        self.assertTrue(again.replay)
        self.assertEqual(again.reference, first.reference)
        self.assertEqual(self.count(), 1)

    def test_same_slot_with_other_values_is_a_conflict_not_a_second_row(self) -> None:
        self.consumer.process(live(), RECEIVED)
        changed = self.consumer.process(live(temperature_c="13.00"), RECEIVED)
        self.assertEqual((changed.status, changed.reason), ("rejected", "IDENTITY_CONFLICT"))
        self.assertEqual(self.count(), 1)

    def test_sunlight_retained_and_joins_backfill_series(self) -> None:
        back = observations()[0]
        self.assertEqual(self.consumer.process(back, RECEIVED).status, "accepted")
        self.assertEqual(self.consumer.process(live(), RECEIVED).status, "accepted")
        rows = self.consumer.retained_envelopes(["ZF-1"])
        self.assertEqual([r["schema_version"] for r in rows][-1], "live-sim-reading-v1")
        self.assertEqual(len(rows), 2)
        stamps = [r["observed_at"] for r in rows]
        self.assertEqual(stamps, sorted(stamps))
        self.assertEqual(rows[-1]["sunlight_wm2"], "301.25")
        self.assertEqual(rows[-1]["sunlight_unit"], "W/m2")
        self.assertEqual(rows[-1]["temperature_unit"], rows[0]["temperature_unit"])
        self.assertEqual(rows[-1]["home_id"], rows[0]["home_id"])

    def test_rejections_are_durable_data_quality_exceptions(self) -> None:
        cases = {
            "SCHEMA": live(injected_fault="drift"),
            "IDENTITY": live(reading_id="LIVE-SENS-SYN-1-20241001T0105Z"),
            "UTC_TIME": live(observed_at="2024-10-01T01:02:00Z"),
            "NUMBER": live(sunlight_wm2="-1.00"),
            "UNIT": live(sunlight_unit="lux"),
            "RANGE": live(sunlight_wm2="1400.01"),
            "UNMAPPED": live(sensor_id="OTHER-1", reading_id="LIVE-OTHER-1-20241001T0100Z"),
        }
        for reason, row in cases.items():
            with self.subTest(reason):
                receipt = self.consumer.process(row, RECEIVED)
                self.assertEqual((receipt.status, receipt.reason), ("rejected", reason))
                dq = self.consumer.inspect_exception(receipt.reference)
                assert dq is not None
                self.assertEqual(dq["manual_route"], "manual-sensor-review")
        self.assertEqual(self.count(), 0)

    def test_declined_consent_and_late_slot_are_rejected(self) -> None:
        self.consumer.process(live(SLOT + timedelta(minutes=5)), RECEIVED)
        late = self.consumer.process(live(SLOT), RECEIVED)
        self.assertEqual((late.status, late.reason), ("rejected", "OUT_OF_ORDER"))

    def test_envelope_round_trip_is_lossless_and_replays(self) -> None:
        original = live()
        self.consumer.process(original, RECEIVED)
        (envelope,) = self.consumer.retained_envelopes(["ZF-1"])
        self.assertEqual(envelope, original)
        self.assertEqual(set(envelope), set(LIVE_FIELDS))
        self.assertNotIn("calibrated", envelope)
        again = self.consumer.process(Observation(envelope), RECEIVED)
        self.assertEqual((again.status, again.reason, again.replay), ("accepted", "ACCEPTED", True))
        self.assertEqual(self.count(), 1)

    def test_v2_minute_slots_are_admitted_replayed_and_round_trip(self) -> None:
        stamps = [SLOT + timedelta(minutes=m) for m in (1, 2, 3)]
        for stamp in stamps:
            receipt = self.consumer.process(minute(stamp), RECEIVED)
            self.assertEqual((receipt.status, receipt.reason), ("accepted", "ACCEPTED"), stamp)
        again = self.consumer.process(minute(stamps[1]), RECEIVED)
        self.assertTrue(again.replay)
        self.assertEqual(self.count(), 3)
        rows = self.consumer.retained_envelopes(["ZF-1"])
        self.assertEqual({r["schema_version"] for r in rows}, {"live-sim-reading-v2"})
        self.assertEqual(rows[1], minute(stamps[1]))

    def test_v1_stays_five_minute_and_v2_still_needs_whole_minutes(self) -> None:
        old = self.consumer.process(live(SLOT + timedelta(minutes=1)), RECEIVED)
        self.assertEqual((old.status, old.reason), ("rejected", "UTC_TIME"))
        for observed in ("2024-10-01T01:02:30Z", "2024-10-01T01:02:00+01:00"):
            receipt = self.consumer.process(minute(SLOT, observed_at=observed), RECEIVED)
            self.assertEqual((receipt.status, receipt.reason), ("rejected", "UTC_TIME"), observed)
        mismatch = minute(SLOT + timedelta(minutes=1), reading_id="LIVE-SENS-SYN-1-20241001T0102Z")
        self.assertEqual(self.consumer.process(mismatch, RECEIVED).reason, "IDENTITY")
        self.assertEqual(self.count(), 0)

    def test_an_old_sample_id_is_not_reinterpreted_by_the_new_version(self) -> None:
        self.consumer.process(live(), RECEIVED)
        clash = self.consumer.process(minute(SLOT), RECEIVED)
        self.assertEqual((clash.status, clash.reason), ("rejected", "IDENTITY_CONFLICT"))
        self.assertEqual(self.count(), 1)

    def test_reset_clears_retained_state_but_reopen_preserves_it(self) -> None:
        self.consumer.process(live(), RECEIVED)
        reopened = store_at(self.tmp.name)
        self.addCleanup(reopened.db.close)
        kept = SensorConsumer(reopened)
        self.assertEqual(len(kept.retained_envelopes(["ZF-1"])), 1)
        fresh = store_at(self.tmp.name, reset=True)
        self.addCleanup(fresh.db.close)
        empty = SensorConsumer(fresh)
        for table in ("sensor_reading", "sensor_delivery", "sensor_data_quality_exception"):
            self.assertEqual(
                int(fresh.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]), 0, table
            )
        self.assertEqual(empty.retained_envelopes(["ZF-1"]), [])

    def test_mixed_schemas_keep_exact_envelopes_and_projection_excludes_live(self) -> None:
        back = observations()[0]
        self.consumer.process(back, RECEIVED)
        self.consumer.process(live(), RECEIVED)
        envelopes = self.consumer.retained_envelopes(["ZF-1"])
        self.assertEqual([e["schema_version"] for e in envelopes][-1], "live-sim-reading-v1")
        self.assertEqual(envelopes[0], {k: back[k] for k in back if k != "injected_fault"})
        projection = self.consumer.observed_series(["ZF-1"])
        self.assertEqual(projection, envelopes[:1])
        self.assertTrue(all("sunlight_wm2" not in row for row in projection))
        for envelope in envelopes:
            self.assertEqual(
                self.consumer.process(Observation(envelope), RECEIVED).reason, "ACCEPTED"
            )

    def test_replay_keeps_consent_mapping_and_calibration_controls(self) -> None:
        self.consumer.process(live(), RECEIVED)
        (envelope,) = self.consumer.retained_envelopes(["ZF-1"])
        window = {"ZF-1": ("2024-10-01T01:00:00Z", "2024-10-01T01:00:00Z")}
        self.assertEqual(self.consumer.retained_envelopes(["ZF-1"], window), [envelope])
        # Admission controls are evaluated on first sight; a changed envelope is not a replay.
        cases = (
            ("CONSENT", replace(CONTROL, consent="declined")),
            ("CALIBRATION", replace(CONTROL, calibration_confirmed=False)),
            ("CALIBRATION", replace(CONTROL, calibration_end="2024-10-01T01:05:00Z")),
            ("MAPPING_INTERVAL", replace(CONTROL, mapping_end="2024-10-01T01:05:00Z")),
        )
        for index, (reason, control) in enumerate(cases):
            with self.subTest(reason=reason, control=control):
                self.consumer.configure(POLICY, [control])
                receipt = self.consumer.process(
                    live(SLOT + timedelta(minutes=5 * (1 + index))), RECEIVED
                )
                self.assertEqual((receipt.status, receipt.reason), ("rejected", reason))
        self.consumer.configure(POLICY, [CONTROL])
        self.assertEqual(self.count(), 1)

    def test_unwitnessed_live_row_is_an_explicit_diagnostic_not_a_fabrication(self) -> None:
        self.consumer.process(live(), RECEIVED)
        self.store.db.execute("UPDATE sensor_delivery SET observation_body=NULL")
        with self.assertRaises(ConsumerError) as raised:
            self.consumer.retained_envelopes(["ZF-1"])
        self.assertEqual(raised.exception.code, "SENSOR_OUTCOME_MALFORMED")


if __name__ == "__main__":
    unittest.main()


class LedgerSchemaTests(unittest.TestCase):
    def test_hidden_ledger_columns_do_not_fail_the_mssql_schema_check(self) -> None:
        from zava_forward.core.sensor_consumer import READING_COLUMNS, SensorConsumer

        kinds = {
            "temperature_c": ("decimal", None, 5, 2),
            "humidity_pct": ("decimal", None, 5, 2),
            "observed_at": ("datetime2", None, None, None),
            "seed": ("bigint", None, None, None),
        }
        rows = [(c, *kinds.get(c, ("varchar", 64, None, None))) for c in READING_COLUMNS]
        rows += [(f"ledger_{n}", "bigint", None, None, None) for n in ("start", "end")]

        class Cursor:
            def __init__(self, result: list[tuple[object, ...]]) -> None:
                self.result = result

            def fetchall(self) -> list[tuple[object, ...]]:
                return self.result

        class Db:
            def execute(self, sql: str, *args: object) -> Cursor:
                if "INFORMATION_SCHEMA" in sql:
                    return Cursor(rows)
                return Cursor([("sensor_id",), ("reading_id",)])

        consumer = object.__new__(SensorConsumer)
        consumer.mssql = True
        consumer._check_reading_schema(Db())  # type: ignore[arg-type]


class ControlGuardCollationTests(unittest.TestCase):
    def test_guard_trigger_compares_home_ids_with_an_explicit_collation(self) -> None:
        from zava_forward.core.sensor_consumer import ensure_control_guard

        statements: list[str] = []

        class Db:
            def execute(self, sql: str, *args: object) -> None:
                statements.append(sql)

        ensure_control_guard(Db(), True)  # type: ignore[arg-type]
        guard = next(s for s in statements if "sensor_consumer_control_guard" in s)
        collated = "JSON_VALUE(body,''$.home_id'') COLLATE Latin1_General_100_BIN2"
        self.assertEqual(guard.count(collated), 2)
        # A trigger deployed before the fix is replaced, not kept.
        self.assertIn("CHARINDEX(N'COLLATE Latin1_General_100_BIN2'", guard)
