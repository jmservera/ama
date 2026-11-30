"""Actual SQL sensor processing, recovery and independent-connection concurrency."""

import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import Mock

from sensor_consumer_fixture import CONTROL, POLICY, RECEIVED, observations, store_at
from zava_forward.core.sensor_consumer import (
    ConsumerError,
    Observation,
    Receipt,
    SensorConsumer,
    SensorControl,
    preflight,
)
from zava_forward.core.synthetic import (
    sensor_backfill,
    sensor_faults,
    sensor_identity,
    sensor_stock,
)


class SensorConsumerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = store_at(self.tmp.name, reset=True)
        self.addCleanup(self.store.db.close)
        self.consumer = SensorConsumer(self.store)
        if self.consumer.mssql:
            with self.consumer._write() as db:
                for table in (
                    "sensor_data_quality_exception",
                    "sensor_delivery",
                    "sensor_consumer_control",
                    "sensor_consumer_policy",
                    "sensor_reading",
                    "sensor_register",
                ):
                    db.execute(f"IF OBJECT_ID(N'{table}', N'U') IS NOT NULL DROP TABLE {table}")
                db.execute("DELETE FROM cases WHERE id='ZF-2'")
        self.consumer.configure(POLICY, [CONTROL])
        self.before = self.snapshot()

    def snapshot(self) -> tuple[object, ...]:
        return (
            tuple(self.store.db.execute("SELECT id, body FROM cases ORDER BY id").fetchall()),
            tuple(self.store.db.execute("SELECT seq, hash FROM audit ORDER BY seq").fetchall()),
        )

    def consume(
        self,
        rows: list[Observation],
        received_at: str = RECEIVED,
        consumer: SensorConsumer | None = None,
    ) -> tuple[Receipt, ...]:
        selected = consumer or self.consumer
        return tuple(selected.process(row, received_at) for row in preflight(rows))

    def counts(self) -> tuple[int, ...]:
        return tuple(
            int(self.store.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
            for table in ("sensor_reading", "sensor_delivery", "sensor_data_quality_exception")
        )

    def assert_rejected(self, row: Observation, reason: str) -> Receipt:
        receipt = self.consume([row])[0]
        self.assertEqual((receipt.status, receipt.reason), ("rejected", reason))
        dq = self.consumer.inspect_exception(receipt.reference)
        self.assertIsNotNone(dq)
        assert dq is not None
        self.assertEqual((dq["status"], dq["reason"]), ("Open", reason))
        self.assertEqual(dq["manual_route"], "manual-sensor-review")
        self.assertEqual(dq["accountable_role"], "exercise-data-quality-review")
        self.assertEqual(dq["received_at"], RECEIVED)
        return receipt

    def test_append_replay_conflict_reopen_no_other_mutation(self) -> None:
        row = observations()[0]
        first = self.consume([row])[0]
        self.assertEqual(first.status, "accepted")
        self.assertEqual(self.counts(), (1, 1, 0))
        reopened = store_at(self.tmp.name)
        self.addCleanup(reopened.db.close)
        second = SensorConsumer(reopened)
        self.assertEqual(self.consume([row], consumer=second)[0], replace(first, replay=True))
        changed = {**row, "temperature_c": "21.00"}
        self.assert_rejected(changed, "IDENTITY_CONFLICT")
        self.assertEqual(self.counts(), (1, 2, 1))
        self.assertEqual(self.snapshot(), self.before)
        stored = self.store.db.execute(
            "SELECT schema_version, temperature_c FROM sensor_reading"
        ).fetchone()
        self.assertEqual(stored[0], "sensor-fault-input-v1")
        self.assertEqual(float(stored[1]), float(str(row["temperature_c"])))

    def test_accepted_reading_writes_register_row_once(self) -> None:
        row = observations()[0]
        register = "SELECT sensor_id, home_id, source_type FROM sensor_register"
        self.assertEqual(self.store.db.execute(register).fetchall(), [])
        self.assert_rejected({**row, "temperature_c": "999"}, "RANGE")
        self.assertEqual(self.store.db.execute(register).fetchall(), [])
        self.assertEqual(self.consume([row])[0].status, "accepted")
        later = {**row, "reading_id": "R-LATER", "observed_at": "2024-10-01T01:30:00Z"}
        self.consume([later])
        stored = [tuple(r) for r in self.store.db.execute(register).fetchall()]
        self.assertEqual(stored, [(row["sensor_id"], row["home_id"], "SYNTHETIC")])

    def drop_witness_index(self) -> None:
        self.consumer._witness_col_ready = False
        self.consumer._witness_idx_ready = False
        if self.consumer.mssql:
            cols = "reference, status, reason, received_at, observation_body"
            rows = self.store.db.execute(f"SELECT {cols} FROM sensor_delivery").fetchall()
            self.store.db.execute("DROP TABLE sensor_delivery")
            self.store.db.execute(
                "CREATE TABLE sensor_delivery ("
                "reference VARCHAR(64) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY,"
                " status VARCHAR(12) NOT NULL, reason VARCHAR(40) NOT NULL,"
                " received_at VARCHAR(20) NOT NULL, observation_body NVARCHAR(MAX) NULL)"
            )
            if rows:
                self.store.db.executemany(
                    f"INSERT INTO sensor_delivery ({cols}) VALUES (?, ?, ?, ?, ?)", rows
                )
        else:
            self.store.db.execute("DROP INDEX ix_sensor_delivery_sensor")

    def test_witness_index_migration_preserves_populated_store_and_replay(self) -> None:
        first, second = observations()
        receipt = self.consume([first])[0]
        self.drop_witness_index()
        self.store.db.execute(
            "INSERT INTO sensor_delivery"
            " (reference,status,reason,received_at,observation_body) VALUES (?,?,?,?,?)",
            ("MALFORMED", "rejected", "SCHEMA", RECEIVED, "not-json"),
        )
        columns = "reference,status,reason,received_at,observation_body"
        before = (
            self.snapshot(),
            self.counts(),
            self.store.db.execute(
                f"SELECT {columns} FROM sensor_delivery ORDER BY reference"
            ).fetchall(),
            self.store.db.execute("SELECT sensor_id,body FROM sensor_consumer_control").fetchall(),
        )
        self.consumer.migrate_witness_index()
        self.consumer.migrate_witness_index()
        after = (
            self.snapshot(),
            self.counts(),
            self.store.db.execute(
                f"SELECT {columns} FROM sensor_delivery ORDER BY reference"
            ).fetchall(),
            self.store.db.execute("SELECT sensor_id,body FROM sensor_consumer_control").fetchall(),
        )
        self.assertEqual(after, before)
        self.assertEqual(self.consume([first])[0], replace(receipt, replay=True))
        self.assertEqual(self.consume([second])[0].reason, "ACCEPTED")

    def test_witness_lookup_works_before_index_migration(self) -> None:
        first, second = observations()
        self.consume([first])
        self.drop_witness_index()
        witnesses = self.consumer._witnesses(self.store.db, first["sensor_id"])
        self.assertEqual(witnesses, {first["reading_id"]: first})
        self.assertEqual(self.consume([second])[0].reason, "ACCEPTED")

    def test_witness_index_preserves_full_sensor_identity_equality(self) -> None:
        row = {**observations()[0], "sensor_id": "S" * 20}
        longer = {**row, "sensor_id": "S" * 20 + "-UNRELATED"}
        for value in (row, longer):
            self.store.db.execute(
                "INSERT INTO sensor_delivery"
                " (reference,status,reason,received_at,observation_body) VALUES (?,?,?,?,?)",
                (
                    self.consumer._reference(value),
                    "accepted",
                    "ACCEPTED",
                    RECEIVED,
                    json.dumps(value),
                ),
            )
        self.consumer.migrate_witness_index()
        self.assertEqual(
            self.consumer._witnesses(self.store.db, row["sensor_id"]),
            {row["reading_id"]: row},
        )

    def test_witness_lookup_seeks_sensor_index_with_unrelated_histories(self) -> None:
        row = observations()[0]
        self.consume([row])
        self.drop_witness_index()
        deliveries = [
            (
                f"UNRELATED-{index}",
                "accepted",
                "ACCEPTED",
                RECEIVED,
                json.dumps({**row, "sensor_id": f"UNRELATED-{index}"}),
            )
            for index in range(2000)
        ]
        self.store.db.executemany(
            "INSERT INTO sensor_delivery"
            " (reference,status,reason,received_at,observation_body) VALUES (?,?,?,?,?)",
            deliveries,
        )
        self.consumer.migrate_witness_index()
        db = Mock(wraps=self.store.db)
        witnesses = self.consumer._witnesses(db, row["sensor_id"], [str(row["reading_id"])])
        self.assertEqual(witnesses, {row["reading_id"]: row})
        query, params = next(
            call.args
            for call in db.execute.call_args_list
            if call.args[0].startswith("SELECT reference, observation_body")
        )
        if self.consumer.mssql:
            from zava_forward.core.mssqlstore import _Conn

            assert isinstance(self.store.db, _Conn)
            raw = self.store.db.raw
            assert raw is not None
            cursor = raw.cursor()
            plans: list[str] = []
            try:
                cursor.execute("SET STATISTICS XML ON")
                cursor.execute(query, params)
                while True:
                    if cursor.description:
                        rows = cursor.fetchall()
                        if cursor.description[0][0] == "Microsoft SQL Server 2005 XML Showplan":
                            plans.extend(str(item[0]) for item in rows)
                    if not cursor.nextset():
                        break
            finally:
                cursor.execute("SET STATISTICS XML OFF")
                cursor.close()
            plan = "".join(plans)
            self.assertIn('PhysicalOp="Index Seek"', plan)
            self.assertIn('Index="[ix_sensor_delivery_sensor]"', plan)
            self.assertNotIn('PhysicalOp="Clustered Index Scan"', plan)
        else:
            sqlite_plan = self.store.db.execute("EXPLAIN QUERY PLAN " + query, params).fetchall()
            self.assertTrue(
                any(
                    "USING INDEX ix_sensor_delivery_sensor" in str(item[-1]) for item in sqlite_plan
                ),
                sqlite_plan,
            )

    def test_observed_series_returns_retained_accepted_payload(self) -> None:
        row = {**observations()[0], "temperature_c": "20", "seed": "-0"}
        self.assertEqual(self.consume([row])[0].status, "accepted")
        self.consumer.configure(POLICY, [replace(CONTROL, calibration_confirmed=False)])
        series = self.consumer.observed_series([str(row["home_id"])])
        self.assertEqual(series, [{key: str(value) for key, value in row.items()}])

    def canonical_rows(self, home_id: str, fault: str | None = None) -> list[Observation]:
        stock = sensor_stock.select(
            [dict(synthetic_home_id=home_id, is_synthetic="true", monitoring_consent="granted")],
            1,
        )
        sensor = stock.sensors(183)[0]
        source = sensor_backfill.readings(
            {**sensor, "fault_profile": "none"},
            days=1,
            outdoor=[(10.0, 70.0), (11.0, 72.0)],
        )
        packet = next(
            sensor_faults.packets(
                source,
                sensor_faults.configure({fault: 1.0} if fault else {}),
                183,
                str(sensor["sensor_id"]),
            )
        )
        return [dict(row) for row in packet.rows]

    def test_canonical_stock_identity_admission_and_replay(self) -> None:
        for home_id in ("stock-home-0000000000001", "H" * 64, "hôme-α-Case", "hôme-α-case"):
            with self.subTest(home_id=home_id):
                row = self.canonical_rows(home_id)[0]
                dbrow = self.store.db.execute("SELECT body FROM cases WHERE id='ZF-1'").fetchone()
                case = json.loads(dbrow[0])
                case["id"] = home_id
                self.store.db.execute(
                    "UPDATE cases SET id=?, body=? WHERE id='ZF-1'",
                    (home_id, json.dumps(case)),
                )
                control = replace(
                    CONTROL, home_id=home_id, sensor_id=sensor_identity.sensor_key(home_id)
                )
                self.consumer.configure(POLICY, [control])
                before = self.snapshot()
                receipt = self.consume([row])[0]
                self.assertEqual(receipt.reason, "ACCEPTED")
                self.assertEqual(self.consume([row])[0], replace(receipt, replay=True))
                stored = self.store.db.execute(
                    "SELECT home_id FROM sensor_reading WHERE sensor_id=?",
                    (control.sensor_id,),
                ).fetchone()
                self.assertEqual(stored[0], home_id)
                self.assertEqual(len(self.consumer.observed_series([home_id])), 1)
                self.assertEqual(self.snapshot(), before)
                self.store.db.execute(
                    "UPDATE cases SET id='ZF-1', body=? WHERE id=?",
                    (dbrow[0], home_id),
                )

    def test_observed_series_rejects_unbounded_home_identity(self) -> None:
        for home_id in ("H" * 65, " padded", "tab\there"):
            with self.subTest(home_id=home_id), self.assertRaises(ConsumerError):
                self.consumer.observed_series([home_id])

    def test_stock_export_domain_does_not_bypass_case_availability(self) -> None:
        for home_id in ("not-a-case-0000000000001", "H" * 65, "H" * 128):
            with self.subTest(home_id=home_id):
                row = self.canonical_rows(home_id)[0]
                self.assertEqual(row["home_id"], home_id)
                self.consumer.configure(
                    POLICY, [replace(CONTROL, home_id=home_id, sensor_id=str(row["sensor_id"]))]
                )
                self.assert_rejected(row, "HOME_UNAVAILABLE")
        self.assertEqual(self.snapshot(), self.before)

    def test_compact_stock_fault_reaches_unmapped_not_identity(self) -> None:
        home_id = "stock-home-0000000000001"
        row = self.canonical_rows(home_id, "unmapped")[0]
        self.assertEqual(len(str(row["sensor_id"])), 20)
        self.assertIsNone(SensorConsumer._shape(row))
        self.assert_rejected(row, "UNMAPPED")

    def test_canonical_stock_controls_remain_independent(self) -> None:
        home_id = "stock-home-0000000000001"
        self.store.db.execute("UPDATE cases SET id=? WHERE id='ZF-1'", (home_id,))
        row = self.canonical_rows(home_id)[0]
        control = replace(CONTROL, home_id=home_id, sensor_id=str(row["sensor_id"]))
        for index, (changed, reason) in enumerate(
            (
                (replace(control, consent="unknown"), "CONSENT"),
                (replace(control, consent="declined"), "CONSENT"),
                (replace(control, calibration_confirmed=False), "CALIBRATION"),
            )
        ):
            self.consumer.configure(POLICY, [changed])
            self.assert_rejected({**row, "reading_id": f"STOCK-CONTROL-{index}"}, reason)
        self.assertEqual(self.counts(), (0, 3, 3))

    def test_configure_accepts_a_cohort_of_half_of_all_homes_and_refuses_over_the_cap(self) -> None:
        def batch(size: int) -> list[SensorControl]:
            return [
                replace(CONTROL, home_id=f"cohort-home-{i}", sensor_id=f"SENSOR-{i}")
                for i in range(size)
            ]

        self.consumer.configure(POLICY, batch(222))
        self.consumer.configure(POLICY, batch(220))
        with self.assertRaises(ValueError) as refused:
            self.consumer.configure(POLICY, batch(501))
        self.assertEqual(str(refused.exception), "INVALID_CONTROL_BATCH")

    def test_canonical_identity_rejects_malformed_keys(self) -> None:
        row = observations()[0]
        for home_id in ("", " padded", "padded ", "bad\nkey", "H" * 129, "\ud800"):
            with self.subTest(home_id=repr(home_id)):
                self.assert_rejected({**row, "home_id": home_id}, "IDENTITY")

    def test_fault_observations_only_quality(self) -> None:
        for fault, reason in (
            ("unmapped", "UNMAPPED"),
            ("wrong_unit", "UNIT"),
            ("clock_skewed", "MAPPING_INTERVAL"),
            ("uncalibrated", "CALIBRATION"),
        ):
            with self.subTest(fault=fault):
                self.assert_rejected(observations(fault)[0], reason)
        self.assertEqual(self.counts(), (0, 4, 4))

    def test_duplicate_and_out_of_order(self) -> None:
        rows = observations("duplicate")
        receipts = self.consume(rows)
        self.assertEqual([r.replay for r in receipts], [False, True, False, True])
        self.assertEqual(self.counts(), (2, 2, 0))

    def test_observed_time_not_delivery_order(self) -> None:
        rows = observations("out_of_order")
        result = self.consume(rows)
        self.assertEqual([r.reason for r in result], ["ACCEPTED", "OUT_OF_ORDER"])
        self.assertEqual(self.counts(), (1, 2, 1))
        dq = self.consumer.inspect_exception(result[1].reference)
        assert dq is not None
        self.assertEqual(dq["observed_at"], rows[1]["observed_at"])
        self.assertEqual(dq["received_at"], RECEIVED)

    def test_equal_time_new_identity_never_asserts_normal(self) -> None:
        row = observations()[0]
        self.consume([row])
        self.assert_rejected({**row, "reading_id": "EQUAL-TIME"}, "OUT_OF_ORDER")
        self.assertEqual(self.counts(), (1, 2, 1))

    def test_closed_schema_types_nonfinite_precision_ids_and_time(self) -> None:
        baseline = observations()[0]
        variants: list[tuple[Observation, str]] = [
            ({k: v for k, v in baseline.items() if k != "reading_id"}, "SCHEMA"),
            ({**baseline, "fault_label": "valid"}, "SCHEMA"),
            ({**baseline, "temperature_c": True}, "SCHEMA"),
            ({**baseline, "temperature_c": float("nan")}, "SCHEMA"),
            ({**baseline, "temperature_c": "nan"}, "NUMBER"),
            ({**baseline, "humidity_pct": "inf"}, "NUMBER"),
            ({**baseline, "temperature_c": "20.001"}, "NUMBER"),
            ({**baseline, "sensor_id": "sens-syn-1"}, "IDENTITY"),
            ({**baseline, "reading_id": "ID "}, "IDENTITY"),
            ({**baseline, "schema_version": "approval-looking-string"}, "SCHEMA"),
            ({**baseline, "observed_at": "2024-10-01T00:00:00+01:00"}, "UTC_TIME"),
            ({**baseline, "observed_at": "2024-13-01T00:00:00Z"}, "UTC_TIME"),
            ({**baseline, "seed": "9223372036854775808"}, "PROVENANCE"),
            ({**baseline, "calibrated": "approved"}, "CALIBRATION"),
        ]
        for row, reason in variants:
            with self.subTest(reason=reason, changed=set(row) ^ set(baseline)):
                first = self.assert_rejected(row, reason)
                self.assertTrue(self.consume([row])[0].replay)
                self.assertNotIn("SENS", repr(first))
        self.assertEqual(self.counts(), (0, len(variants), len(variants)))

    def test_ranges_inclusive_not_clamped(self) -> None:
        row = observations()[0]
        for index, (temperature, humidity, reason) in enumerate(
            (
                ("-10.00", "0.00", "ACCEPTED"),
                ("45.00", "100.00", "ACCEPTED"),
                ("45.01", "50.00", "RANGE"),
                ("20.00", "100.01", "RANGE"),
            )
        ):
            result = self.consume(
                [
                    {
                        **row,
                        "reading_id": f"BOUND-{index}",
                        "observed_at": f"2024-10-01T0{index // 2}:00:0{index}Z",
                        "temperature_c": temperature,
                        "humidity_pct": humidity,
                    }
                ],
                "2024-10-01T02:00:10Z",
            )[0]
            # First sample is 10 seconds outside the supplied past window.
            self.assertEqual(result.reason, "CLOCK_SKEW" if index < 2 else reason)
        self.consumer.configure(replace(POLICY, max_past_seconds=7210), [CONTROL])
        for index, (temperature, humidity) in enumerate((("-10.00", "0.00"), ("45.00", "100.00"))):
            result = self.consume(
                [
                    {
                        **row,
                        "reading_id": f"EDGE-{index}",
                        "observed_at": f"2024-10-01T00:00:0{index}Z",
                        "temperature_c": temperature,
                        "humidity_pct": humidity,
                    }
                ],
                "2024-10-01T02:00:10Z",
            )[0]
            self.assertEqual(result.reason, "ACCEPTED")

    def test_mapping_consent_calibration_independent(self) -> None:
        row = observations()[0]
        controls = (
            (replace(CONTROL, home_id="ZF-2"), "HOME_MISMATCH"),
            (replace(CONTROL, consent="unknown"), "CONSENT"),
            (replace(CONTROL, consent="declined"), "CONSENT"),
            (replace(CONTROL, calibration_confirmed=False), "CALIBRATION"),
            (replace(CONTROL, calibration_start="2024-10-01T00:00:01Z"), "CALIBRATION"),
            (replace(CONTROL, mapping_start="2024-10-01T00:00:01Z"), "MAPPING_INTERVAL"),
        )
        for index, (control, reason) in enumerate(controls):
            self.consumer.configure(POLICY, [control])
            self.assert_rejected({**row, "reading_id": f"CONTROL-{index}"}, reason)
        self.consumer.configure(POLICY, [])
        self.assert_rejected(row, "UNMAPPED")

    def test_clock_window_interval_boundaries(self) -> None:
        row = observations()[0]
        self.assertEqual(self.consume([row])[0].reason, "ACCEPTED")
        for name, policy, control, observed, received, reason in (
            ("BEFORE", POLICY, CONTROL, "2024-09-30T23:59:59Z", RECEIVED, "MAPPING_INTERVAL"),
            (
                "END",
                POLICY,
                CONTROL,
                "2024-10-02T00:00:00Z",
                "2024-10-02T00:00:00Z",
                "MAPPING_INTERVAL",
            ),
            (
                "CLOCK",
                POLICY,
                CONTROL,
                "2024-10-01T01:00:00Z",
                "2024-10-01T03:00:01Z",
                "CLOCK_SKEW",
            ),
            ("FUTURE", POLICY, CONTROL, "2024-10-01T02:00:01Z", RECEIVED, "CLOCK_SKEW"),
            (
                "WINDOW",
                replace(POLICY, window_start="2024-10-01T01:00:01Z"),
                CONTROL,
                "2024-10-01T01:00:00Z",
                RECEIVED,
                "WINDOW",
            ),
            (
                "CAL-END",
                POLICY,
                replace(CONTROL, calibration_end="2024-10-01T01:00:00Z"),
                "2024-10-01T01:00:00Z",
                RECEIVED,
                "CALIBRATION",
            ),
        ):
            self.consumer.configure(policy, [control])
            result = self.consume([{**row, "reading_id": name, "observed_at": observed}], received)[
                0
            ]
            self.assertEqual(result.reason, reason)

    def test_historical_replay_does_not_readmit_after_control_change(self) -> None:
        row, next_row = observations()
        accepted = self.consume([row])[0]
        self.consumer.configure(POLICY, [replace(CONTROL, consent="declined")])
        self.assertEqual(
            self.consume([row], "2026-01-01T00:00:00Z")[0], replace(accepted, replay=True)
        )
        rejected = self.assert_rejected(next_row, "CONSENT")
        self.consumer.configure(POLICY, [CONTROL])
        self.assertEqual(self.consume([next_row])[0], replace(rejected, replay=True))
        self.assertEqual(self.counts(), (1, 2, 1))

    def test_unknown_reviewer_owned_manual_route_and_no_sensitive_receipt(self) -> None:
        self.consumer.configure(replace(POLICY, reviewer=None), [CONTROL])
        row = observations("wrong_unit")[0]
        receipt = self.assert_rejected(row, "UNIT")
        dq = self.consumer.inspect_exception(receipt.reference)
        assert dq is not None
        self.assertEqual(dq["reviewer"], "Unassigned")
        restricted = self.store.db.execute(
            "SELECT observation_body FROM sensor_delivery WHERE reference=?", (receipt.reference,)
        ).fetchone()
        self.assertEqual(json.loads(restricted[0]), row)
        self.assertNotIn("observation_body", dq)
        for value in (row["sensor_id"], row["reading_id"], row["temperature_c"], row["home_id"]):
            self.assertNotIn(str(value), json.dumps(asdict(receipt)))
        with self.assertRaisesRegex(ValueError, "MANUAL_ROUTE_REQUIRED"):
            self.consumer.configure(replace(POLICY, manual_route=""), [CONTROL])

    def test_sql_empty_vs_malformed_controls(self) -> None:
        self.assertEqual(self.counts(), (0, 0, 0))
        self.consumer.configure(POLICY, [])
        self.assert_rejected(observations()[0], "UNMAPPED")
        self.store.db.execute("UPDATE sensor_consumer_policy SET body='not-json'")
        with self.assertRaisesRegex(ConsumerError, "SENSOR_CONTROLS_MALFORMED"):
            self.consume(observations())
        self.assertEqual(self.counts(), (0, 1, 1))

    def test_unsupported_store_and_envelope(self) -> None:
        with self.assertRaisesRegex(ConsumerError, "UNSUPPORTED_STORE_SQL_REQUIRED"):
            SensorConsumer(object())
        for batch in ([], observations() * 51, [{"secret": {"nested": "value"}}]):
            with self.assertRaisesRegex(ConsumerError, "INVALID_BATCH"):
                preflight(batch)
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_actual_json_store_explicitly_unsupported(self) -> None:
        from zava_forward.core.store import Store

        json_store = Store(str(Path(self.tmp.name) / "constructed.json"))
        with self.assertRaisesRegex(ConsumerError, "UNSUPPORTED_STORE_SQL_REQUIRED"):
            SensorConsumer(json_store)
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_corrupt_persisted_outcomes_are_not_success_shaped(self) -> None:
        row = observations()[0]
        self.consume([row])
        self.store.db.execute("UPDATE sensor_delivery SET status='unexpected'")
        with self.assertRaisesRegex(ConsumerError, "SENSOR_OUTCOME_MALFORMED"):
            self.consume([row])
        self.store.db.execute("UPDATE sensor_delivery SET status='accepted'")
        self.store.db.execute("DELETE FROM sensor_reading")
        with self.assertRaisesRegex(ConsumerError, "SENSOR_OUTCOME_MALFORMED"):
            self.consume([row])
        self.store.db.execute("DELETE FROM sensor_delivery")
        invalid = observations("wrong_unit")[0]
        self.consume([invalid])
        self.store.db.execute("DELETE FROM sensor_data_quality_exception")
        with self.assertRaisesRegex(ConsumerError, "SENSOR_OUTCOME_MALFORMED"):
            self.consume([invalid])

    def retained_state(self) -> tuple[object, ...]:
        return tuple(
            tuple(self.store.db.execute(f"SELECT * FROM {table}").fetchall())
            for table in ("sensor_reading", "sensor_delivery", "sensor_data_quality_exception")
        )

    def damage_reading(self, column: str, value: str) -> None:
        if self.consumer.mssql and value in ("invalid-sql-time", "not-a-number", "NaN"):
            self.store.db.execute(
                "DROP INDEX IF EXISTS ix_sensor_reading_home_time ON sensor_reading"
            )
            self.store.db.execute(
                f"ALTER TABLE sensor_reading ALTER COLUMN {column} NVARCHAR(40) NULL"
            )
        self.store.db.execute(f"UPDATE sensor_reading SET {column}=?", (value,))

    def test_retained_reading_replay_refuses_malformed_and_inconsistent_values(self) -> None:
        row = observations()[0]
        self.consume([row])
        for column, value in (
            ("observed_at", "invalid-sql-time"),
            ("temperature_c", "not-a-number"),
            ("humidity_pct", "NaN"),
            ("home_id", "ZF-OTHER"),
            ("scenario", "DIFFERENT"),
            ("schema_version", "reading-v1"),
            ("temperature_c", "21.00"),
            ("injected_fault", "OUTLIER"),
        ):
            with self.subTest(column=column, value=value):
                self.damage_reading(column, value)
                before = self.retained_state()
                try:
                    with self.assertRaisesRegex(
                        ConsumerError, "SENSOR_OUTCOME_MALFORMED"
                    ) as caught:
                        self.consume([row])
                    self.assertEqual(str(caught.exception), "SENSOR_OUTCOME_MALFORMED")
                    self.assertEqual(self.retained_state(), before)
                finally:
                    self.store.db.execute(
                        f"UPDATE sensor_reading SET {column}=?", (row.get(column),)
                    )

    def test_retained_witness_must_match_reading_and_digest(self) -> None:
        row = observations()[0]
        self.consume([row])
        for body in (
            "not-json",
            json.dumps({**row, "temperature_c": "21.00"}),
            json.dumps({**row, "calibrated": "false"}),
            json.dumps({**row, "reading_id": "OTHER"}),
            json.dumps({"source_type": "SYNTHETIC"}),
        ):
            with self.subTest(body=body):
                self.store.db.execute("UPDATE sensor_delivery SET observation_body=?", (body,))
                before = self.retained_state()
                with self.assertRaisesRegex(ConsumerError, "SENSOR_OUTCOME_MALFORMED"):
                    self.consume([row])
                self.assertEqual(self.retained_state(), before)

    def test_new_admission_refuses_malformed_latest_without_raw_parse_error(self) -> None:
        first, second = observations()
        self.consume([first])
        for column, value in (
            ("observed_at", "invalid-sql-time"),
            ("temperature_c", "not-a-number"),
            ("humidity_pct", "NaN"),
        ):
            with self.subTest(column=column):
                self.damage_reading(column, value)
                before = self.retained_state()
                try:
                    with self.assertRaisesRegex(ConsumerError, "SENSOR_OUTCOME_MALFORMED"):
                        self.consume([second])
                    self.assertEqual(self.retained_state(), before)
                finally:
                    self.store.db.execute(f"UPDATE sensor_reading SET {column}=?", (first[column],))

    def test_truthful_historical_replay_ignores_withdrawn_current_authority(self) -> None:
        row = observations()[0]
        accepted = self.consume([row])[0]
        self.consumer.configure(
            replace(POLICY, window_start="2025-10-01T00:00:00Z", window_end="2025-10-02T00:00:00Z"),
            [
                replace(
                    CONTROL,
                    consent="declined",
                    calibration_confirmed=False,
                    mapping_start="2025-10-01T00:00:00Z",
                    mapping_end="2025-10-02T00:00:00Z",
                )
            ],
        )
        before = self.retained_state()
        self.assertEqual(
            self.consume([row], "2026-01-01T00:00:00Z")[0], replace(accepted, replay=True)
        )
        self.assertEqual(self.retained_state(), before)

    def test_seed_integer_semantics_reopen_replay_and_later_admission(self) -> None:
        baseline = observations()[0]
        for index, seed in enumerate(
            ("-0", "0", "-1", "-9223372036854775807", "9223372036854775807")
        ):
            with self.subTest(seed=seed):
                row = {
                    **baseline,
                    "reading_id": f"SEED-{index}",
                    "observed_at": f"2024-10-01T00:{index * 10:02d}:00Z",
                    "seed": seed,
                }
                first = self.consume([row])[0]
                self.assertEqual(first.status, "accepted")
                reopened = store_at(self.tmp.name)
                self.addCleanup(reopened.db.close)
                before = self.retained_state()
                replay = self.consume([row], consumer=SensorConsumer(reopened))[0]
                self.assertEqual(replay, replace(first, replay=True))
                self.assertEqual(self.retained_state(), before)
                later = {
                    **row,
                    "reading_id": f"SEED-LATER-{index}",
                    "observed_at": f"2024-10-01T00:{index * 10 + 5:02d}:00Z",
                }
                self.assertEqual(self.consume([later])[0].status, "accepted")
        self.assertEqual(self.counts(), (10, 10, 0))

    def corrupt_ordering_timestamp(self, row: Observation, value: str) -> None:
        if self.consumer.mssql:
            kind = self.store.db.execute(
                "SELECT DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS"
                " WHERE TABLE_NAME='sensor_reading' AND COLUMN_NAME='observed_at'"
            ).fetchone()
            assert kind is not None
            if kind[0] == "datetime2":
                self.store.db.execute(
                    "DROP INDEX IF EXISTS ix_sensor_reading_home_time ON sensor_reading"
                )
                self.store.db.execute(
                    "ALTER TABLE sensor_reading ALTER COLUMN observed_at NVARCHAR(40) NULL"
                )
                for accepted in observations():
                    self.store.db.execute(
                        "UPDATE sensor_reading SET observed_at=? WHERE reading_id=?",
                        (accepted["observed_at"], accepted["reading_id"]),
                    )
        self.store.db.execute(
            "UPDATE sensor_reading SET observed_at=? WHERE sensor_id=? AND reading_id=?",
            (value, row["sensor_id"], row["reading_id"]),
        )

    def assert_corrupt_ordering_refused(self, value: str) -> None:
        first, second = observations()
        self.consume([first, second])
        between = {
            **first,
            "reading_id": "BETWEEN",
            "observed_at": "2024-10-01T00:30:00Z",
        }
        self.corrupt_ordering_timestamp(second, value)
        before = self.retained_state()
        with self.assertRaisesRegex(ConsumerError, "SENSOR_OUTCOME_MALFORMED"):
            self.consume([between])
        self.assertEqual(self.retained_state(), before)

    def test_low_sorting_retained_timestamp_refused(self) -> None:
        self.assert_corrupt_ordering_refused("!bad-time")

    def test_invalid_month_retained_timestamp_refused(self) -> None:
        self.assert_corrupt_ordering_refused("2024-00-01T01:00:00Z")

    def test_duplicate_maximum_witness_mismatch_refused(self) -> None:
        self.assert_corrupt_ordering_refused(str(observations()[0]["observed_at"]))

    def test_independent_connection_same_key_concurrency(self) -> None:
        row = observations()[0]
        barrier = threading.Barrier(2)
        other_store = store_at(self.tmp.name)
        self.addCleanup(other_store.db.close)

        def writer(consumer: SensorConsumer) -> Receipt:
            barrier.wait(timeout=10)
            return self.consume([row], consumer=consumer)[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(
                pool.map(writer, (SensorConsumer(self.store), SensorConsumer(other_store)))
            )
        self.assertEqual(sum(r.replay for r in results), 1)
        self.assertEqual(self.counts(), (1, 1, 0))

    def test_independent_connection_distinct_time_race(self) -> None:
        barrier = threading.Barrier(2)

        def writer(row: Observation) -> Receipt:
            barrier.wait(timeout=10)
            return self.consume([row], consumer=SensorConsumer(self.store))[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(writer, observations()))
        self.assertIn(
            [r.reason for r in results], (["ACCEPTED", "ACCEPTED"], ["OUT_OF_ORDER", "ACCEPTED"])
        )
        self.assertEqual(self.counts()[1], 2)

    def test_current_controls_home_rechecked_after_waiting_writer(self) -> None:
        baseline = observations()[0]
        for index, (field, value, reason) in enumerate(
            (
                ("consent", "declined", "CONSENT"),
                ("home_id", "ZF-OTHER", "HOME_MISMATCH"),
                ("calibration_confirmed", False, "CALIBRATION"),
                ("missing_home", True, "HOME_UNAVAILABLE"),
            )
        ):
            self.consumer.configure(POLICY, [CONTROL])
            waiting = threading.Event()
            stale = SensorConsumer(self.store)

            def admission(
                waiting: threading.Event = waiting,
                index: int = index,
                stale: SensorConsumer = stale,
            ) -> Receipt:
                waiting.set()
                return self.consume(
                    [{**baseline, "reading_id": f"CURRENT-{index}"}], consumer=stale
                )[0]

            with ThreadPoolExecutor(max_workers=1) as pool:
                with self.consumer._write() as db:
                    future = pool.submit(admission)
                    self.assertTrue(waiting.wait(timeout=10))
                    if field == "missing_home":
                        db.execute("DELETE FROM cases WHERE id='ZF-1'")
                    else:
                        body = asdict(CONTROL)
                        body[field] = value
                        db.execute(
                            "UPDATE sensor_consumer_control SET body=? WHERE sensor_id=?",
                            (json.dumps(body), CONTROL.sensor_id),
                        )
                result = future.result(timeout=20)
            self.assertEqual(result.reason, reason)
        self.assertEqual(self.counts(), (0, 4, 4))

    def _trigger(self, table: str, remove: bool = False) -> None:
        name = "sensor_test_failure"
        if self.consumer.mssql:
            self.store.db.execute(f"IF OBJECT_ID(N'{name}', N'TR') IS NOT NULL DROP TRIGGER {name}")
            if not remove:
                self.store.db.execute(
                    f"CREATE TRIGGER {name} ON {table} AFTER INSERT AS"
                    " THROW 50020, 'constructed failure', 1"
                )
        else:
            self.store.db.execute(f"DROP TRIGGER IF EXISTS {name}")
            if not remove:
                self.store.db.execute(
                    f"CREATE TRIGGER {name} BEFORE INSERT ON {table}"
                    " BEGIN SELECT RAISE(ABORT, 'constructed failure'); END"
                )

    def test_real_engine_accepted_and_rejected_rollback(self) -> None:
        for fault, table in (
            (None, "sensor_delivery"),
            ("wrong_unit", "sensor_data_quality_exception"),
        ):
            self._trigger(table)
            with self.assertRaisesRegex(ConsumerError, "SENSOR_SQL_UNAVAILABLE"):
                self.consume([observations(fault)[0]])
            self.assertEqual(self.counts(), (0, 0, 0))
            self._trigger(table, remove=True)
        self.assertEqual(self.consume([observations()[0]])[0].status, "accepted")

    def test_committed_ack_loss_reopen_reconciles_both_outcomes(self) -> None:
        class LostAck(SensorConsumer):
            def acknowledge(self, receipt: Receipt) -> None:
                raise RuntimeError("not-for-diagnostics")

        for fault, expected in ((None, "accepted"), ("wrong_unit", "rejected")):
            row = observations(fault)[0]
            with self.assertRaisesRegex(ConsumerError, "SENSOR_COMMIT_UNCERTAIN") as caught:
                self.consume([row], consumer=LostAck(self.store))
            reopened = store_at(self.tmp.name)
            self.addCleanup(reopened.db.close)
            result = self.consume([row], consumer=SensorConsumer(reopened))[0]
            self.assertEqual(result.reference, caught.exception.reference)
            self.assertEqual(result.status, expected)
            self.assertTrue(result.replay)
        self.assertEqual(self.counts(), (1, 2, 1))

    def test_legacy_reading_without_witness_is_not_success(self) -> None:
        row = observations()[0]
        self.consume([row])
        self.store.db.execute("DELETE FROM sensor_delivery")
        self.assert_rejected(row, "IDENTITY_CONFLICT")
        self.assertEqual(self.counts(), (1, 1, 1))

    def test_existing_legacy_and_stock_reading_schemas_retained(self) -> None:
        from zava_forward.core.synthetic import sensor_backfill

        for ddl in (sensor_backfill.SQL_DDL, sensor_backfill.STOCK_SQL_DDL):
            with self.consumer._write() as db:
                db.execute("DROP TABLE sensor_reading")
                if self.consumer.mssql:
                    for statement in ddl.split(";"):
                        if statement.strip().startswith("CREATE TABLE sensor_reading"):
                            db.execute(statement)
                else:
                    sensor_backfill._create_sqlite_schema(db)
            row = observations()[0]
            # Exercise migration with a populated legacy table, not only fresh DDL.
            self.store.db.execute(
                "INSERT INTO sensor_reading (sensor_id, reading_id, home_id, observed_at,"
                " temperature_c, humidity_pct, source_type, scenario, seed, schema_version)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    "LEGACY",
                    "LEGACY-1",
                    "ZF-1",
                    "2024-01-01T00:00:00" if self.consumer.mssql else "2024-01-01T00:00:00Z",
                    "20.00",
                    "50.00",
                    "SYNTHETIC",
                    "BACKFILL_2Y",
                    183,
                    "reading-v1",
                ),
            )
            self.consumer.configure(POLICY, [CONTROL])
            # Clear only the test's previous iteration witness, not production data.
            self.store.db.execute("DELETE FROM sensor_delivery")
            self.assertEqual(self.consume([row])[0].status, "accepted")
            self.assertEqual(
                self.store.db.execute(
                    "SELECT schema_version FROM sensor_reading WHERE sensor_id='LEGACY'"
                ).fetchone()[0],
                "reading-v1",
            )


class WriteLockTimeoutTests(unittest.TestCase):
    def consumer_failing_with(self, name: str, message: str) -> SensorConsumer:
        error = type(name, (Exception,), {"__module__": "mssql_python.exceptions"})

        class Db:
            def execute(self, *_: object) -> None:
                raise error(message)

            def close(self) -> None:
                pass

        class Store:
            dberror = error

            def assistant_connection(self) -> Db:
                return Db()

        consumer = SensorConsumer.__new__(SensorConsumer)
        consumer.__dict__.update(store=Store(), mssql=True)
        return consumer

    def test_a_write_lock_timeout_is_told_apart_from_an_unavailable_database(self) -> None:
        busy = self.consumer_failing_with("ProgrammingError", "could not take the write lock")
        with self.assertRaises(ConsumerError) as raised:
            busy.set_home_consent("ZF-1", "granted", "tester")
        self.assertEqual(raised.exception.code, "SENSOR_WRITE_LOCK_BUSY")
        down = self.consumer_failing_with("OperationalError", "link failure")
        with self.assertRaises(ConsumerError) as raised:
            down.set_home_consent("ZF-1", "granted", "tester")
        self.assertEqual(raised.exception.code, "SENSOR_SQL_UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
