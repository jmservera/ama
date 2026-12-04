"""Finite constructed sensor admission. No transport or operational authority."""

import hashlib
import json
import math
import re
import time
from collections.abc import Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol, cast

from .mssqlstore import MssqlStore, is_write_lock_busy
from .sensor_sql import SensorMssqlConnector
from .sensor_view import home_digest
from .sqlstore import SqlStore
from .synthetic.live_readings import LIVE_VERSIONS, SUNLIGHT_UNIT, reading_id_for
from .synthetic.live_readings import SCHEMA_VERSION as LIVE_SCHEMA_VERSION
from .synthetic.sensor_faults import READING_FIELDS, SCHEMA_VERSION
from .synthetic.sensor_identity import home_key

DISPATCH_WAIT_SECONDS = 45.0
MAX_CONTROLS = 500
IDENTITY = re.compile(r"[A-Z0-9][A-Z0-9_-]*\Z")
NUMBER = re.compile(r"-?(?:0|[1-9][0-9]{0,2})(?:\.[0-9]{1,2})?\Z")
STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\Z")
READING_COLUMNS = (
    "sensor_id",
    "reading_id",
    "home_id",
    "observed_at",
    "temperature_c",
    "humidity_pct",
    "source_type",
    "scenario",
    "seed",
    "schema_version",
    "injected_fault",
)
SUNLIGHT_NUMBER = re.compile(r"(?:0|[1-9][0-9]{0,3})(?:\.[0-9]{1,2})?\Z")
SUNLIGHT_MAX = 1400.0
LIVE_FIELDS = (
    "sensor_id",
    "reading_id",
    "home_id",
    "observed_at",
    "temperature_c",
    "humidity_pct",
    "sunlight_wm2",
    "temperature_unit",
    "humidity_unit",
    "sunlight_unit",
    "source_type",
    "scenario",
    "seed",
    "schema_version",
    "injected_fault",
    "label",
)
Primitive = str | int | float | bool | None
Observation = dict[str, Primitive]
REJECTIONS = frozenset(
    {
        "SCHEMA",
        "IDENTITY",
        "PROVENANCE",
        "UTC_TIME",
        "NUMBER",
        "CALIBRATION",
        "UNMAPPED",
        "HOME_MISMATCH",
        "HOME_UNAVAILABLE",
        "MAPPING_INTERVAL",
        "CONSENT",
        "WINDOW",
        "CLOCK_SKEW",
        "UNIT",
        "RANGE",
        "OUT_OF_ORDER",
        "IDENTITY_CONFLICT",
    }
)


class Cursor(Protocol):
    def fetchone(self) -> Sequence[object] | None: ...
    def fetchall(self) -> Sequence[Sequence[object]]: ...


class Connection(Protocol):
    def execute(self, sql: str, args: Sequence[object] = ()) -> Cursor: ...
    def close(self) -> None: ...


def _json_text(value: object) -> str | bytes | bytearray:
    if not isinstance(value, str | bytes | bytearray):
        raise TypeError("expected JSON text")
    return value


def _scalar(cursor: Cursor) -> object:
    row = cursor.fetchone()
    if row is None:
        raise TypeError("query returned no row")
    return row[0]


def _number(cursor: Cursor) -> float | Decimal:
    value = _scalar(cursor)
    if not isinstance(value, int | float | Decimal):
        raise TypeError("query returned a non-numeric value")
    return value


class ConsumerError(RuntimeError):
    def __init__(self, code: str, reference: str | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.reference = reference


def utc(value: str) -> datetime:
    if not isinstance(value, str) or not STAMP.fullmatch(value):
        raise ValueError("UTC_SECONDS_REQUIRED")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _text(value: object, limit: int) -> bool:
    return (
        isinstance(value, str)
        and 0 < len(value) <= limit
        and value.isascii()
        and value.isprintable()
    )


def _identity(value: object, limit: int) -> bool:
    return _text(value, limit) and isinstance(value, str) and bool(IDENTITY.fullmatch(value))


@dataclass(frozen=True)
class ExercisePolicy:
    window_start: str
    window_end: str
    max_past_seconds: int
    max_future_seconds: int
    temperature_min: float
    temperature_max: float
    humidity_min: float
    humidity_max: float
    accountable_role: str
    manual_route: str
    reviewer: str | None

    def validate(self) -> None:
        if utc(self.window_start) >= utc(self.window_end):
            raise ValueError("INVALID_EXERCISE_WINDOW")
        for n in (self.max_past_seconds, self.max_future_seconds):
            if type(n) is not int or not 0 <= n <= 86400 * 31:
                raise ValueError("INVALID_EXERCISE_CLOCK")
        for low, high in (
            (self.temperature_min, self.temperature_max),
            (self.humidity_min, self.humidity_max),
        ):
            if any(type(v) not in (float, int) or not math.isfinite(v) for v in (low, high)):
                raise ValueError("INVALID_EXERCISE_RANGE")
            if not -999.99 <= low <= high <= 999.99:
                raise ValueError("INVALID_EXERCISE_RANGE")
        if not 0 <= self.humidity_min <= self.humidity_max <= 100:
            raise ValueError("INVALID_EXERCISE_RANGE")
        if not all(_text(v, 80) and v.strip() for v in (self.accountable_role, self.manual_route)):
            raise ValueError("MANUAL_ROUTE_REQUIRED")
        if self.reviewer is not None and not (_text(self.reviewer, 80) and self.reviewer.strip()):
            raise ValueError("INVALID_REVIEWER")


@dataclass(frozen=True)
class SensorControl:
    sensor_id: str
    home_id: str
    mapping_start: str
    mapping_end: str
    consent: str
    calibration_start: str
    calibration_end: str
    calibration_confirmed: bool
    temperature_unit: str
    humidity_unit: str

    def validate(self) -> None:
        if not _identity(self.sensor_id, 20) or not home_key(self.home_id):
            raise ValueError("INVALID_CONTROL_IDENTITY")
        if self.consent not in ("granted", "unknown", "declined"):
            raise ValueError("INVALID_CONTROL_CONSENT")
        if type(self.calibration_confirmed) is not bool:
            raise ValueError("INVALID_CONTROL_CALIBRATION")
        for start, end in (
            (self.mapping_start, self.mapping_end),
            (self.calibration_start, self.calibration_end),
        ):
            if utc(start) >= utc(end):
                raise ValueError("INVALID_CONTROL_INTERVAL")
        if (self.temperature_unit, self.humidity_unit) != ("degC", "percent"):
            raise ValueError("UNSUPPORTED_CONTROL_UNITS")


@dataclass(frozen=True)
class Receipt:
    reference: str
    status: str
    reason: str
    replay: bool = False


def preflight(batch: object) -> list[Observation]:
    """Bound the envelope first; closed-schema faults are durable per-row DQ."""
    if not isinstance(batch, (list, tuple)) or not 1 <= len(batch) <= 100:
        raise ConsumerError("INVALID_BATCH")
    result: list[Observation] = []
    for row in batch:
        if not isinstance(row, dict) or len(row) > 20:
            raise ConsumerError("INVALID_BATCH")
        copied: Observation = {}
        for key, value in row.items():
            if (
                not isinstance(key, str)
                or len(key) > 80
                or type(value) not in (str, int, float, bool, type(None))
            ):
                raise ConsumerError("INVALID_BATCH")
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                if isinstance(value, int) and abs(value) > 2**63 - 1:
                    raise ConsumerError("INVALID_BATCH")
            copied[key] = value
        if len(json.dumps(copied, ensure_ascii=True).encode()) > 4096:
            raise ConsumerError("INVALID_BATCH")
        result.append(copied)
    return result


def _control_home_ddl(mssql: bool) -> str:
    key = "VARCHAR(64) COLLATE Latin1_General_100_BIN2" if mssql else "TEXT"
    home = "NVARCHAR(128) COLLATE Latin1_General_100_BIN2" if mssql else "TEXT"
    return f"(home_id {home} NOT NULL, sensor_id {key} NOT NULL, PRIMARY KEY (home_id, sensor_id))"


def _state_ddl(mssql: bool) -> str:
    return f"(id INT NOT NULL PRIMARY KEY, body {'NVARCHAR(MAX)' if mssql else 'TEXT'} NOT NULL)"


def _witness_sensor(mssql: bool) -> tuple[str, str]:
    extract, valid = ("JSON_VALUE", "ISJSON") if mssql else ("json_extract", "json_valid")
    safe_body = f"CASE WHEN {valid}(observation_body)=1 THEN observation_body ELSE NULL END"
    sensor = f"{extract}({safe_body}, '$.sensor_id')"
    key = f"CONVERT(NVARCHAR(20), {sensor})" if mssql else sensor
    return sensor, key


def _write_marker(db: Connection, controls: Iterable[tuple[str, str]]) -> None:
    homes: dict[str, list[str]] = {}
    count = 0
    for home_id, sensor_id in controls:
        homes.setdefault(home_id, []).append(sensor_id)
        count += 1
    body = {"v": 2, "count": count, "homes": {h: home_digest(s) for h, s in homes.items()}}
    db.execute("DELETE FROM sensor_consumer_index_state")
    db.execute(
        "INSERT INTO sensor_consumer_index_state (id, body) VALUES (1, ?)",
        (json.dumps(body, sort_keys=True),),
    )


GATE_DDL_SQLITE = (
    "CREATE TABLE IF NOT EXISTS assistant_dispatch_gate (home_id TEXT NOT NULL,"
    " task_id TEXT NOT NULL, fence INTEGER NOT NULL, expires_at REAL NOT NULL,"
    " PRIMARY KEY (home_id, task_id, fence))"
)
GATE_DDL_MSSQL = (
    "IF OBJECT_ID(N'assistant_dispatch_gate', N'U') IS NULL CREATE TABLE assistant_dispatch_gate"
    " (home_id NVARCHAR(128) NOT NULL, task_id VARCHAR(64) NOT NULL, fence BIGINT NOT NULL,"
    " expires_at FLOAT NOT NULL, PRIMARY KEY (home_id, task_id, fence))"
)
_SQLITE_LIVE = (
    "EXISTS (SELECT 1 FROM assistant_dispatch_gate g"
    " WHERE g.expires_at > (julianday('now')-2440587.5)*86400.0"
    " AND (g.home_id IN ({homes}) OR {invalid}))"
)
_HOME_NEW = "CASE WHEN json_valid(NEW.body) THEN json_extract(NEW.body,'$.home_id') END"
_HOME_OLD = "CASE WHEN json_valid(OLD.body) THEN json_extract(OLD.body,'$.home_id') END"
_MSSQL_BODY = (
    "AS BEGIN SET NOCOUNT ON; IF EXISTS (SELECT 1 FROM assistant_dispatch_gate g"
    " WHERE g.expires_at >"
    " DATEDIFF_BIG(MILLISECOND, CONVERT(datetime2,'1970-01-01'), SYSUTCDATETIME()) / 1000.0"
    " AND (g.home_id IN (SELECT JSON_VALUE(body,'$.home_id') COLLATE Latin1_General_100_BIN2"
    " FROM inserted UNION"
    " SELECT JSON_VALUE(body,'$.home_id') COLLATE Latin1_General_100_BIN2 FROM deleted)"
    " OR EXISTS (SELECT 1 FROM inserted WHERE ISJSON(body) <> 1)"
    " OR EXISTS (SELECT 1 FROM deleted WHERE ISJSON(body) <> 1)))"
    " BEGIN IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;"
    " THROW 50002, 'dispatch-in-flight', 1; END DELETE FROM sensor_consumer_index_state; END"
)


def ensure_control_guard(db: Connection, mssql: bool) -> None:
    """Any control write outside a reconciled write deletes the index marker, and a write that
    touches a home with a live assistant dispatch gate is rejected.

    The gate check uses the database clock, so a direct SQL withdrawal cannot commit while a send of
    that home's readings is authorised; the writer retries after the gate ends. Readers fail consent
    closed until the index is rebuilt. It never writes policy, controls or consent.
    """
    if mssql:
        db.execute(GATE_DDL_MSSQL)
        body = (
            "CREATE OR ALTER TRIGGER sensor_consumer_control_guard ON sensor_consumer_control"
            " AFTER INSERT, UPDATE, DELETE " + _MSSQL_BODY
        )
        db.execute(
            "IF OBJECT_ID(N'sensor_consumer_control_guard', N'TR') IS NULL OR"
            " CHARINDEX(N'assistant_dispatch_gate', OBJECT_DEFINITION(OBJECT_ID("
            "N'sensor_consumer_control_guard'))) = 0 OR"
            " CHARINDEX(N'COLLATE Latin1_General_100_BIN2', OBJECT_DEFINITION(OBJECT_ID("
            "N'sensor_consumer_control_guard'))) = 0 EXEC(N'" + body.replace("'", "''") + "')"
        )
        return
    db.execute(GATE_DDL_SQLITE)
    # A body that is not JSON names no home, so it is rejected while any gate is live.
    for event, suffix, homes, invalid in (
        ("INSERT", "ins", _HOME_NEW, "NOT json_valid(NEW.body)"),
        (
            "UPDATE",
            "upd",
            _HOME_NEW + ", " + _HOME_OLD,
            "NOT json_valid(NEW.body) OR NOT json_valid(OLD.body)",
        ),
        ("DELETE", "del", _HOME_OLD, "NOT json_valid(OLD.body)"),
    ):
        name = f"sensor_consumer_control_guard_{suffix}"
        stored = db.execute(
            "SELECT sql FROM sqlite_master WHERE type='trigger' AND name=?", (name,)
        ).fetchone()
        if stored is not None and "assistant_dispatch_gate" in str(stored[0]):
            continue
        db.execute(f"DROP TRIGGER IF EXISTS {name}")
        live = _SQLITE_LIVE.format(homes=homes, invalid=invalid)
        db.execute(
            f"CREATE TRIGGER {name} AFTER {event} ON sensor_consumer_control BEGIN"
            f" SELECT RAISE(ABORT, 'dispatch-in-flight') WHERE {live};"
            " DELETE FROM sensor_consumer_index_state; END"
        )


def ensure_control_home(db: Connection, mssql: bool) -> None:
    """Create the per-home index when absent and reconcile it, only if controls were ever stored."""
    if mssql:
        present = _scalar(db.execute("SELECT OBJECT_ID(N'sensor_consumer_control', N'U')"))
        if present:
            db.execute(
                "IF OBJECT_ID(N'sensor_consumer_control_home', N'U') IS NULL "
                f"CREATE TABLE sensor_consumer_control_home {_control_home_ddl(True)}"
            )
            db.execute(
                "IF OBJECT_ID(N'sensor_consumer_index_state', N'U') IS NULL "
                f"CREATE TABLE sensor_consumer_index_state {_state_ddl(True)}"
            )
    else:
        present = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='sensor_consumer_control'"
        ).fetchone()
        if present:
            ddl = _control_home_ddl(False)
            db.execute(f"CREATE TABLE IF NOT EXISTS sensor_consumer_control_home {ddl}")
            db.execute(
                f"CREATE TABLE IF NOT EXISTS sensor_consumer_index_state {_state_ddl(False)}"
            )
    if present:
        try:
            ensure_control_guard(db, mssql)
            reconcile_control_home(db)
        except Exception:
            # Without a marker the readers withhold consent until an operator repairs the controls.
            db.execute("DELETE FROM sensor_consumer_index_state")
            raise


def reconcile_control_home(db: Connection) -> None:
    """Derive the per-home control index from the stored controls.

    Every control is parsed before anything is written, so a malformed control or home raises with
    the index untouched. It then adds missing rows, removes orphans and rewrites the marker that
    readers verify. It never writes policy, controls or consent.
    """
    controls: dict[tuple[str, str], None] = {}
    for sensor_id, body in db.execute(
        "SELECT sensor_id, body FROM sensor_consumer_control"
    ).fetchall():
        home_id = json.loads(str(body)).get("home_id")
        if not isinstance(home_id, str) or not home_key(home_id):
            raise ValueError("CONTROL_HOME_INVALID")
        controls[(home_id, str(sensor_id))] = None
    indexed = {
        (str(h), str(sensor))
        for h, sensor in db.execute(
            "SELECT home_id, sensor_id FROM sensor_consumer_control_home"
        ).fetchall()
    }
    for home_id, sensor_id in sorted(set(controls) - indexed):
        db.execute(
            "INSERT INTO sensor_consumer_control_home (home_id, sensor_id) VALUES (?, ?)",
            (home_id, sensor_id),
        )
    for home_id, sensor_id in sorted(indexed - set(controls)):
        db.execute(
            "DELETE FROM sensor_consumer_control_home WHERE home_id=? AND sensor_id=?",
            (home_id, sensor_id),
        )
    _write_marker(db, controls)


class SensorConsumer:
    def __init__(self, store: object) -> None:
        if not isinstance(store, SqlStore | SensorMssqlConnector):
            raise ConsumerError("UNSUPPORTED_STORE_SQL_REQUIRED")
        self.store = store
        self.mssql = isinstance(store, MssqlStore | SensorMssqlConnector)
        self._witness_col_ready = False
        self._witness_idx_ready = False

    def _has_witness_column(self, db: Connection) -> bool:
        if not self.mssql:
            return False
        if self._witness_col_ready:
            return True
        row = db.execute("SELECT COL_LENGTH(N'sensor_delivery', N'sensor_lookup')").fetchone()
        self._witness_col_ready = bool(row and row[0] is not None)
        return self._witness_col_ready

    def _has_witness_index(self, db: Connection) -> bool:
        if not self._has_witness_column(db):
            return False
        if self._witness_idx_ready:
            return True
        row = db.execute(
            "SELECT 1 FROM sys.indexes WHERE object_id=OBJECT_ID(N'sensor_delivery')"
            " AND name='ix_sensor_delivery_sensor' AND is_disabled=0"
        ).fetchone()
        self._witness_idx_ready = row is not None
        return self._witness_idx_ready

    def _connect(self) -> Connection:
        try:
            return cast(Connection, self.store.assistant_connection())
        except self.store.dberror:
            raise ConsumerError("SENSOR_SQL_UNAVAILABLE") from None

    @contextmanager
    def _write(self, reference: str | None = None) -> Iterator[Connection]:
        db = self._connect()
        began = False
        committing = False
        try:
            db.execute("BEGIN IMMEDIATE")
            began = True
            yield db
            committing = True
            db.execute("COMMIT")
            began = False
        except self.store.dberror as error:
            if committing:
                code = "SENSOR_COMMIT_UNCERTAIN"
            elif is_write_lock_busy(error):
                code = "SENSOR_WRITE_LOCK_BUSY"
            else:
                code = "SENSOR_SQL_UNAVAILABLE"
            raise ConsumerError(code, reference) from None
        finally:
            try:
                if began:
                    try:
                        db.execute("ROLLBACK")
                    except self.store.dberror:
                        raise ConsumerError(
                            "SENSOR_COMMIT_UNCERTAIN"
                            if committing
                            else "SENSOR_SQL_RECOVERY_FAILED",
                            reference,
                        ) from None
            finally:
                try:
                    db.close()
                except self.store.dberror:
                    raise ConsumerError(
                        "SENSOR_COMMIT_UNCERTAIN" if committing else "SENSOR_SQL_CLOSE_FAILED",
                        reference,
                    ) from None

    def configure(self, policy: ExercisePolicy, controls: Sequence[SensorControl]) -> None:
        """Trusted in-process exercise setup, never called with an observation."""
        policy.validate()
        if len(controls) > MAX_CONTROLS or len({c.sensor_id for c in controls}) != len(controls):
            raise ValueError("INVALID_CONTROL_BATCH")
        for control in controls:
            control.validate()
        deadline = time.monotonic() + DISPATCH_WAIT_SECONDS
        while True:
            with self._write() as db:
                self._schema(db)
                if not self._dispatch_in_flight(db, self._changed_homes(db, policy, controls)):
                    self._replace_controls(db, policy, controls)
                    return
            # A control change waits only for a started provider call on a home whose effective
            # controls change, bounded by its timeout and grace, outside the write transaction
            # so the call can release its gate.
            if time.monotonic() >= deadline:
                raise ConsumerError("SENSOR_DISPATCH_IN_FLIGHT")
            time.sleep(0.05)

    def _changed_homes(
        self, db: Connection, policy: ExercisePolicy, controls: Sequence[SensorControl]
    ) -> set[str] | None:
        """Homes whose effective controls change; None means any home (policy change or unreadable
        prior controls), which keeps the wait conservative."""
        top = f"TOP {MAX_CONTROLS + 1} " if self.mssql else ""
        tail = "" if self.mssql else f" LIMIT {MAX_CONTROLS + 1}"
        rows = db.execute(
            f"SELECT {top}sensor_id, body FROM sensor_consumer_control{tail}"
        ).fetchall()
        old = db.execute("SELECT body FROM sensor_consumer_policy").fetchone()
        if len(rows) > MAX_CONTROLS or (old and old[0] != json.dumps(asdict(policy))):
            return None
        try:
            homes = {str(r[0]): str(json.loads(_json_text(r[1]))["home_id"]) for r in rows}
        except (ValueError, KeyError, TypeError):
            return None
        before = {str(r[0]): str(r[1]) for r in rows}
        after = {c.sensor_id: json.dumps(asdict(c)) for c in controls}
        changed: set[str] = set()
        for sensor in before.keys() | after.keys():
            if before.get(sensor) != after.get(sensor):
                if sensor in homes:
                    changed.add(homes[sensor])
        for control in controls:
            if before.get(control.sensor_id) != after[control.sensor_id]:
                changed.add(control.home_id)
        return changed

    def _dispatch_in_flight(self, db: Connection, homes: set[str] | None = None) -> bool:
        """True while an assistant holds a live dispatch gate for a changing home. The gate uses the
        database clock, commits with the final consent check, and expires on its own."""
        if homes is not None and not homes:
            return False
        exists = (
            "SELECT OBJECT_ID(N'assistant_dispatch_gate')"
            if self.mssql
            else "SELECT 1 FROM sqlite_master WHERE type='table' AND name='assistant_dispatch_gate'"
        )
        if db.execute(exists).fetchone() in (None, (None,)):
            return False
        now = (
            "SELECT DATEDIFF_BIG(MILLISECOND, CONVERT(datetime2,'1970-01-01'),"
            " SYSUTCDATETIME()) / 1000.0"
            if self.mssql
            else "SELECT (julianday('now')-2440587.5)*86400.0"
        )
        stamp = float(_number(db.execute(now)))
        if homes is None:
            return (
                _number(
                    db.execute(
                        "SELECT COUNT(*) FROM assistant_dispatch_gate WHERE expires_at>?",
                        (stamp,),
                    )
                )
                > 0
            )
        marks = ",".join("?" * len(homes))
        return (
            _number(
                db.execute(
                    f"SELECT COUNT(*) FROM assistant_dispatch_gate WHERE expires_at>?"
                    f" AND home_id IN ({marks})",
                    (stamp, *sorted(homes)),
                )
            )
            > 0
        )

    def _replace_controls(
        self, db: Connection, policy: ExercisePolicy, controls: Sequence[SensorControl]
    ) -> None:
        db.execute("DELETE FROM sensor_consumer_policy")
        db.execute(
            "INSERT INTO sensor_consumer_policy (id, body) VALUES (1, ?)",
            (json.dumps(asdict(policy)),),
        )
        # Only the controls that differ are written, so an unrelated home's live dispatch gate never
        # blocks an unchanged control and the guard can reject a direct write for a home being sent.
        stored = {
            str(r[0]): str(r[1])
            for r in db.execute("SELECT sensor_id, body FROM sensor_consumer_control").fetchall()
        }
        wanted = {c.sensor_id: json.dumps(asdict(c)) for c in controls}
        for sensor_id in sorted(stored.keys() - wanted.keys()):
            db.execute("DELETE FROM sensor_consumer_control WHERE sensor_id=?", (sensor_id,))
        for sensor_id, body in wanted.items():
            if sensor_id not in stored:
                db.execute(
                    "INSERT INTO sensor_consumer_control (sensor_id, body) VALUES (?, ?)",
                    (sensor_id, body),
                )
            elif stored[sensor_id] != body:
                db.execute(
                    "UPDATE sensor_consumer_control SET body=? WHERE sensor_id=?", (body, sensor_id)
                )
        db.execute("DELETE FROM sensor_consumer_control_home")
        for control in controls:
            db.execute(
                "INSERT INTO sensor_consumer_control_home (home_id, sensor_id) VALUES (?, ?)",
                (control.home_id, control.sensor_id),
            )
        _write_marker(db, [(c.home_id, c.sensor_id) for c in controls])

    def _schema(self, db: Connection) -> None:
        text = "NVARCHAR(MAX)" if self.mssql else "TEXT"
        key = "VARCHAR(64) COLLATE Latin1_General_100_BIN2" if self.mssql else "TEXT"
        tables = {
            "sensor_consumer_policy": f"(id INT NOT NULL PRIMARY KEY, body {text} NOT NULL)",
            "sensor_consumer_control": (
                f"(sensor_id {key} NOT NULL PRIMARY KEY, body {text} NOT NULL)"
            ),
            "sensor_consumer_control_home": _control_home_ddl(self.mssql),
            "sensor_consumer_index_state": _state_ddl(self.mssql),
            "sensor_consent_audit": (
                "(id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,"
                if self.mssql
                else "(id INTEGER PRIMARY KEY AUTOINCREMENT,"
            )
            + " changed_at VARCHAR(20) NOT NULL, home_id NVARCHAR(128) NOT NULL,"
            " previous VARCHAR(12) NOT NULL, consent VARCHAR(12) NOT NULL,"
            " actor VARCHAR(40) NOT NULL)",
            "sensor_delivery": (
                f"(reference {key} NOT NULL PRIMARY KEY, status VARCHAR(12) NOT NULL,"
                " reason VARCHAR(40) NOT NULL, received_at VARCHAR(20) NOT NULL,"
                f" observation_body {text} NULL"
                + (f", sensor_lookup NVARCHAR(20) {self._collation} NULL)" if self.mssql else ")")
            ),
            "sensor_data_quality_exception": (
                f"(reference {key} NOT NULL PRIMARY KEY, reason VARCHAR(40) NOT NULL,"
                " status VARCHAR(12) NOT NULL, observed_at VARCHAR(20) NULL,"
                " received_at VARCHAR(20) NOT NULL, accountable_role VARCHAR(80) NOT NULL,"
                " manual_route VARCHAR(80) NOT NULL, reviewer VARCHAR(80) NOT NULL)"
            ),
        }
        if self.mssql:
            from .synthetic.sensor_backfill import STOCK_SQL_DDL

            reading = STOCK_SQL_DDL.split("CREATE TABLE sensor_reading", 1)[1]
            reading = reading.replace(
                "VARCHAR(12) NOT NULL,\n  injected_fault", "VARCHAR(32) NOT NULL,\n  injected_fault"
            )
            # Explicit case equality on fresh keys; legacy inputs use uppercase ASCII only.
            reading = reading.replace("VARCHAR(73)", f"VARCHAR(73) {self._collation}")
            reading = reading.replace("VARCHAR(96)", f"VARCHAR(96) {self._collation}")
            reading = reading.replace("NVARCHAR(128)", f"NVARCHAR(128) {self._collation}")
            tables["sensor_reading"] = reading.rstrip(";")
            register = STOCK_SQL_DDL.split("CREATE TABLE sensor_register", 1)[1]
            register = register.split("CREATE TABLE sensor_reading", 1)[0]
            register = register.replace("VARCHAR(73)", f"VARCHAR(73) {self._collation}")
            register = register.replace("NVARCHAR(128)", f"NVARCHAR(128) {self._collation}")
            tables["sensor_register"] = register.strip().rstrip(";")
        else:
            tables["sensor_register"] = (
                "(sensor_id TEXT PRIMARY KEY, home_id TEXT NOT NULL, dwelling_type TEXT,"
                " age_band TEXT, retrofitted TEXT, heating_pattern TEXT, fault_profile TEXT,"
                " source_type TEXT NOT NULL)"
            )
            tables["sensor_reading"] = (
                "("
                + ", ".join(f"{c} TEXT" for c in READING_COLUMNS)
                + ", PRIMARY KEY (sensor_id, reading_id))"
            )
        for name, body in tables.items():
            ddl = f"CREATE TABLE {name} {body}"
            if self.mssql:
                db.execute(f"IF OBJECT_ID(N'{name}', N'U') IS NULL {ddl}")
            else:
                db.execute(ddl.replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS", 1))
        self._ensure_witness_index(db)
        ensure_control_guard(db, self.mssql)
        if self.mssql:
            db.execute(
                "IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='ix_sensor_reading_home_time'"
                " AND object_id=OBJECT_ID(N'sensor_reading')) CREATE INDEX"
                " ix_sensor_reading_home_time ON sensor_reading (home_id, observed_at)"
            )
        else:
            db.execute(
                "CREATE INDEX IF NOT EXISTS ix_sensor_reading_home_time"
                " ON sensor_reading (home_id, observed_at)"
            )
        reconcile_control_home(db)
        self._check_reading_schema(db)

    def _ensure_witness_index(self, db: Connection) -> None:
        _, key = _witness_sensor(self.mssql)
        accepted = "WHERE status='accepted' AND reason='ACCEPTED'"
        if self.mssql:
            # Updatable ledger tables reject computed columns; use a nullable physical column.
            col_ddl = f"sensor_lookup NVARCHAR(20) {self._collation} NULL"
            db.execute(
                "IF COL_LENGTH(N'sensor_delivery', N'sensor_lookup') IS NULL"
                f" ALTER TABLE sensor_delivery ADD {col_ddl}"
            )
            db.execute(
                "IF NOT EXISTS (SELECT 1 FROM sys.indexes"
                " WHERE name='ix_sensor_delivery_sensor'"
                " AND object_id=OBJECT_ID(N'sensor_delivery'))"
                " CREATE INDEX ix_sensor_delivery_sensor ON sensor_delivery (sensor_lookup)"
                f" {accepted}"
            )
            self._witness_col_ready = True
            self._witness_idx_ready = True
        else:
            db.execute(
                "CREATE INDEX IF NOT EXISTS ix_sensor_delivery_sensor"
                f" ON sensor_delivery ({key}) {accepted}"
            )

    def _backfill_witness_batch(self, db: Connection, limit: int = 10000) -> int:
        if not self.mssql:
            return 0
        _, key = _witness_sensor(True)
        cur = db.execute(
            f"UPDATE TOP ({int(limit)}) sensor_delivery SET sensor_lookup = {key}"
            " WHERE status='accepted' AND reason='ACCEPTED'"
            f" AND sensor_lookup IS NULL AND {key} IS NOT NULL"
        )
        return max(int(getattr(cur, "rowcount", 0) or 0), 0)

    def migrate_witness_index(self) -> None:
        """Add and backfill the witness index without changing controls, readings or receipts."""
        with self._write() as db:
            self._ensure_witness_index(db)
        updated = False
        batch_size = 10000
        while self.mssql:
            with self._write() as db:
                count = self._backfill_witness_batch(db, batch_size)
                if count:
                    updated = True
                if count < batch_size:
                    break
        if updated:
            with self._write() as db:
                db.execute("UPDATE STATISTICS sensor_delivery ix_sensor_delivery_sensor")

    def migrate_control_index(self) -> None:
        """Idempotent, non-destructive bootstrap for stores configured before the index existed."""
        with self._write() as db:
            self._schema(db)

    _collation = "COLLATE Latin1_General_100_BIN2"

    def _check_reading_schema(self, db: Connection) -> None:
        if self.mssql:
            rows = db.execute(
                "SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH, NUMERIC_PRECISION,"
                " NUMERIC_SCALE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='sensor_reading'"
            ).fetchall()
            # Updatable ledger tables add hidden ledger_* columns; they are not reading data.
            columns = {str(r[0]): r for r in rows if not str(r[0]).startswith("ledger_")}
            if set(columns) != set(READING_COLUMNS):
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
            for name, minimum in (
                ("sensor_id", 20),
                ("reading_id", 40),
                ("home_id", 12),
                ("source_type", 12),
                ("scenario", 20),
                ("schema_version", 12),
            ):
                row = columns[name]
                if row[1] not in ("varchar", "nvarchar") or int(str(row[2])) < minimum:
                    raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
            if any(
                columns[n][1] != "decimal" or columns[n][3:5] != (5, 2)
                for n in ("temperature_c", "humidity_pct")
            ):
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
            if columns["observed_at"][1] != "datetime2" or columns["seed"][1] != "bigint":
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
            keys = db.execute(
                "SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic"
                " ON i.object_id=ic.object_id AND i.index_id=ic.index_id"
                " JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id"
                " WHERE i.object_id=OBJECT_ID('sensor_reading') AND i.is_primary_key=1"
                " ORDER BY ic.key_ordinal"
            ).fetchall()
            if [r[0] for r in keys] != ["sensor_id", "reading_id"]:
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
            if int(str(columns["schema_version"][2])) < max(
                len(SCHEMA_VERSION), len(LIVE_SCHEMA_VERSION)
            ):
                db.execute(
                    "ALTER TABLE sensor_reading ALTER COLUMN schema_version VARCHAR(32) NOT NULL"
                )
        else:
            rows = db.execute("PRAGMA table_info(sensor_reading)").fetchall()
            if {r[1] for r in rows} != set(READING_COLUMNS) or [
                r[1] for r in sorted(rows, key=lambda r: int(str(r[5]))) if r[5]
            ] != ["sensor_id", "reading_id"]:
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
            if any(str(r[2]).upper() != "TEXT" for r in rows):
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")

    def _policy(self, db: Connection) -> ExercisePolicy:
        row = db.execute("SELECT body FROM sensor_consumer_policy WHERE id=1").fetchone()
        if row is None:
            raise ConsumerError("SENSOR_CONTROLS_UNAVAILABLE")
        try:
            policy = ExercisePolicy(**json.loads(str(row[0])))
            policy.validate()
        except (TypeError, ValueError, OverflowError):
            raise ConsumerError("SENSOR_CONTROLS_MALFORMED") from None
        return policy

    @staticmethod
    def _shape(row: Observation) -> str | None:
        if row.get("schema_version") in LIVE_VERSIONS:
            return SensorConsumer._live_shape(row)
        if set(row) != set(READING_FIELDS) or any(type(v) is not str for v in row.values()):
            return "SCHEMA"
        if row["schema_version"] != SCHEMA_VERSION or row["source_type"] != "SYNTHETIC":
            return "SCHEMA"
        for name, length in (("sensor_id", 20), ("reading_id", 40)):
            if not _identity(row[name], length):
                return "IDENTITY"
        if not home_key(row["home_id"]):
            return "IDENTITY"
        if not _identity(row["scenario"], 20):
            return "PROVENANCE"
        seed = str(row["seed"])
        if not re.fullmatch(r"-?(?:0|[1-9][0-9]{0,18})", seed) or abs(int(seed)) > 2**63 - 1:
            return "PROVENANCE"
        try:
            utc(str(row["observed_at"]))
        except ValueError:
            return "UTC_TIME"
        for name in ("temperature_c", "humidity_pct"):
            if not NUMBER.fullmatch(str(row[name])) or abs(Decimal(str(row[name]))) > 999.99:
                return "NUMBER"
        if row["calibrated"] not in ("true", "false"):
            return "CALIBRATION"
        return None

    @staticmethod
    def _live_shape(row: Observation) -> str | None:
        """live-sim-reading-v1 (5-minute) and -v2 (one-minute) UTC slots, no calibrated flag."""
        if set(row) != set(LIVE_FIELDS) or any(type(v) is not str for v in row.values()):
            return "SCHEMA"
        if row["source_type"] != "SYNTHETIC" or row["injected_fault"] != "none":
            return "SCHEMA"
        if not _text(row["label"], 120):
            return "SCHEMA"
        for name, length in (("sensor_id", 20), ("reading_id", 40)):
            if not _identity(row[name], length):
                return "IDENTITY"
        if not home_key(row["home_id"]):
            return "IDENTITY"
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,19}", str(row["scenario"])):
            return "PROVENANCE"
        seed = str(row["seed"])
        if not re.fullmatch(r"-?(?:0|[1-9][0-9]{0,18})", seed) or abs(int(seed)) > 2**63 - 1:
            return "PROVENANCE"
        try:
            observed = utc(str(row["observed_at"]))
        except ValueError:
            return "UTC_TIME"
        five_minute = row["schema_version"] == LIVE_SCHEMA_VERSION
        if observed.second or (five_minute and observed.minute % 5):
            return "UTC_TIME"
        if row["reading_id"] != reading_id_for(str(row["sensor_id"]), observed):
            return "IDENTITY"
        for name in ("temperature_c", "humidity_pct"):
            if not NUMBER.fullmatch(str(row[name])) or abs(Decimal(str(row[name]))) > 999.99:
                return "NUMBER"
        if not SUNLIGHT_NUMBER.fullmatch(str(row["sunlight_wm2"])):
            return "NUMBER"
        return None

    @staticmethod
    def _reference(row: Observation) -> str:
        return hashlib.sha256(
            json.dumps(row, sort_keys=True, ensure_ascii=True).encode()
        ).hexdigest()

    def _retained_reading(
        self, reading: Sequence[object], expected: Observation | None = None
    ) -> datetime:
        stored = dict(zip(READING_COLUMNS, reading, strict=True))
        value = stored["observed_at"]
        try:
            if isinstance(value, datetime):
                if value.tzinfo is not None or value.microsecond:
                    raise ValueError("INVALID_STORED_TIME")
                observed = value.replace(tzinfo=UTC)
            else:
                observed = utc(str(value))
            for name in ("temperature_c", "humidity_pct"):
                number = str(stored[name])
                if not NUMBER.fullmatch(number) or abs(Decimal(number)) > Decimal("999.99"):
                    raise ValueError("INVALID_STORED_NUMBER")
        except ValueError:
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED") from None

        if expected is None:
            if stored["schema_version"] == "reading-v1":
                # Legacy generator rows predate consumer witnesses.
                return observed
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
        # `expected` always comes from _accepted_witness, which already enforced _shape.
        for name in READING_COLUMNS:
            if name == "observed_at":
                matches = observed == utc(str(expected[name]))
            elif name in ("temperature_c", "humidity_pct"):
                matches = Decimal(str(stored[name])) == Decimal(str(expected[name]))
            elif name == "seed":
                seed = str(stored[name])
                matches = (
                    re.fullmatch(r"-?(?:0|[1-9][0-9]{0,18})", seed) is not None
                    and abs(int(seed)) <= 2**63 - 1
                    and int(seed) == int(str(expected[name]))
                )
            elif name == "injected_fault":
                matches = stored[name] is None
            else:
                matches = stored[name] == expected[name]
            if not matches:
                raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
        return observed

    def _accepted_witness(self, body: object, reference: str) -> Observation:
        if not isinstance(body, str) or len(body.encode()) > 4096:
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
        try:
            parsed = json.loads(body)
        except ValueError:
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED") from None
        if not isinstance(parsed, dict) or self._shape(parsed) is not None:
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
        if self._reference(parsed) != reference:
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
        return cast(Observation, parsed)

    def _witnesses(
        self, db: Connection, sensor_id: Primitive, reading_ids: Sequence[str] | None = None
    ) -> dict[str, Observation]:
        extract = "JSON_VALUE" if self.mssql else "json_extract"
        valid = "ISJSON" if self.mssql else "json_valid"
        safe_body = f"CASE WHEN {valid}(observation_body)=1 THEN observation_body ELSE NULL END"
        sensor, key = _witness_sensor(self.mssql)
        has_index = self._has_witness_index(db)
        lookup_prefix = str(sensor_id)[:20] if sensor_id is not None else None
        # Chunked so a batched lookup stays under the SQL Server parameter limit.
        chunks: list[Sequence[str] | None] = [None]
        if reading_ids is not None:
            chunks = [reading_ids[i : i + 400] for i in range(0, len(reading_ids), 400)]
        witnesses: dict[str, Observation] = {}
        for chunk in chunks:
            narrow = ""
            chunk_params: tuple[object, ...] = ()
            if chunk is not None:
                narrow = (
                    f" AND {extract}({safe_body}, '$.reading_id') IN ({','.join('?' * len(chunk))})"
                )
                chunk_params = tuple(chunk)
            if has_index:
                # Two disjoint seeks on ix_sensor_delivery_sensor: backfilled plus legacy NULL rows.
                # Residual full JSON equality prevents malformed >20-char sensor IDs from aliasing.
                hint = "sensor_delivery WITH (INDEX(ix_sensor_delivery_sensor))"
                sql = (
                    f"SELECT reference, observation_body FROM {hint}"
                    " WHERE status='accepted' AND reason='ACCEPTED'"
                    f" AND sensor_lookup=? AND {sensor}=?{narrow}"
                    " UNION ALL "
                    f"SELECT reference, observation_body FROM {hint}"
                    " WHERE status='accepted' AND reason='ACCEPTED'"
                    f" AND sensor_lookup IS NULL AND {sensor}=?{narrow}"
                )
                params: tuple[object, ...] = (
                    lookup_prefix,
                    sensor_id,
                    *chunk_params,
                    sensor_id,
                    *chunk_params,
                )
            else:
                predicate = f"{sensor}=?" if self.mssql else f"{key}=?"
                sql = (
                    "SELECT reference, observation_body FROM sensor_delivery"
                    f" WHERE status='accepted' AND reason='ACCEPTED' AND {predicate}{narrow}"
                )
                params = (sensor_id, *chunk_params)
            retained = db.execute(sql, params).fetchall()
            for reference, body in retained:
                witness = self._accepted_witness(body, str(reference))
                reading_id = str(witness["reading_id"])
                if witness["sensor_id"] != sensor_id or reading_id in witnesses:
                    raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                witnesses[reading_id] = witness
        return witnesses

    def _latest_observed(self, db: Connection, sensor_id: Primitive) -> datetime | None:
        witnesses = self._witnesses(db, sensor_id)
        readings = db.execute(
            f"SELECT {', '.join(READING_COLUMNS)} FROM sensor_reading WHERE sensor_id=?",
            (sensor_id,),
        ).fetchall()
        latest = None
        for reading in readings:
            observed = self._retained_reading(reading, witnesses.pop(str(reading[1]), None))
            latest = observed if latest is None else max(latest, observed)
        if witnesses:
            raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
        return latest

    def _quality(
        self, db: Connection, row: Observation, policy: ExercisePolicy, received: datetime
    ) -> str | None:
        observed = utc(str(row["observed_at"]))
        control_row = db.execute(
            "SELECT body FROM sensor_consumer_control WHERE sensor_id=?", (row["sensor_id"],)
        ).fetchone()
        if control_row is None:
            return "UNMAPPED"
        try:
            control = SensorControl(**json.loads(str(control_row[0])))
            control.validate()
        except (TypeError, ValueError, OverflowError):
            raise ConsumerError("SENSOR_CONTROLS_MALFORMED") from None
        if control.sensor_id != row["sensor_id"]:
            raise ConsumerError("SENSOR_CONTROLS_MALFORMED")
        if control.home_id != row["home_id"]:
            return "HOME_MISMATCH"
        if len(control.home_id.encode("utf-16-le")) // 2 > 64:
            return "HOME_UNAVAILABLE"
        if db.execute("SELECT id FROM cases WHERE id=?", (control.home_id,)).fetchone() is None:
            return "HOME_UNAVAILABLE"
        if self.mssql:
            column = db.execute(
                "SELECT DATA_TYPE, CHARACTER_MAXIMUM_LENGTH FROM INFORMATION_SCHEMA.COLUMNS"
                " WHERE TABLE_NAME='sensor_reading' AND COLUMN_NAME='home_id'"
            ).fetchone()
            if column is None or (
                int(str(column[1])) < len(control.home_id.encode("utf-16-le")) // 2
                or (not control.home_id.isascii() and column[0] != "nvarchar")
            ):
                raise ConsumerError("SENSOR_SCHEMA_UNSUPPORTED")
        if not utc(control.mapping_start) <= observed < utc(control.mapping_end):
            return "MAPPING_INTERVAL"
        if control.consent != "granted":
            return "CONSENT"
        if not utc(policy.window_start) <= observed < utc(policy.window_end):
            return "WINDOW"
        age = (received - observed).total_seconds()
        if not -policy.max_future_seconds <= age <= policy.max_past_seconds:
            return "CLOCK_SKEW"
        if (row["temperature_unit"], row["humidity_unit"]) != (
            control.temperature_unit,
            control.humidity_unit,
        ):
            return "UNIT"
        live = row["schema_version"] in LIVE_VERSIONS
        if live and row["sunlight_unit"] != SUNLIGHT_UNIT:
            return "UNIT"
        if (
            (not live and row["calibrated"] != "true")
            or not control.calibration_confirmed
            or not utc(control.calibration_start) <= observed < utc(control.calibration_end)
        ):
            return "CALIBRATION"
        if not policy.temperature_min <= float(str(row["temperature_c"])) <= policy.temperature_max:
            return "RANGE"
        if not policy.humidity_min <= float(str(row["humidity_pct"])) <= policy.humidity_max:
            return "RANGE"
        if live and float(str(row["sunlight_wm2"])) > SUNLIGHT_MAX:
            return "RANGE"
        latest = self._latest_observed(db, row["sensor_id"])
        if latest is not None and observed <= latest:
            return "OUT_OF_ORDER"
        return None

    def process(self, row: Observation, received_at: str) -> Receipt:
        row = preflight([row])[0]
        received = utc(received_at)
        reference = self._reference(row)
        with self._write(reference) as db:
            prior = db.execute(
                "SELECT status, reason, observation_body FROM sensor_delivery WHERE reference=?",
                (reference,),
            ).fetchone()
            if prior:
                prior_status, prior_reason = str(prior[0]), str(prior[1])
                if (
                    prior_status == "accepted"
                    and prior_reason == "ACCEPTED"
                    and self._shape(row) is None
                ):
                    witness = self._accepted_witness(prior[2], reference)
                    if witness != row:
                        raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                    reading = db.execute(
                        f"SELECT {', '.join(READING_COLUMNS)} FROM sensor_reading"
                        " WHERE sensor_id=? AND reading_id=?",
                        (row["sensor_id"], row["reading_id"]),
                    ).fetchone()
                    if reading is None:
                        raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                    self._retained_reading(reading, witness)
                elif prior_status == "rejected" and prior_reason in REJECTIONS:
                    quality = db.execute(
                        "SELECT reason, status FROM sensor_data_quality_exception"
                        " WHERE reference=?",
                        (reference,),
                    ).fetchone()
                    if quality is None or tuple(quality) != (prior_reason, "Open"):
                        raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                else:
                    raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                return Receipt(reference, str(prior[0]), str(prior[1]), replay=True)
            policy = self._policy(db)
            reason = self._shape(row)
            observation_body = json.dumps(row, sort_keys=True) if reason is None else None
            if reason is None:
                exists = db.execute(
                    "SELECT reading_id FROM sensor_reading WHERE sensor_id=? AND reading_id=?",
                    (row["sensor_id"], row["reading_id"]),
                ).fetchone()
                reason = "IDENTITY_CONFLICT" if exists else self._quality(db, row, policy, received)
            receipt = Receipt(reference, "rejected" if reason else "accepted", reason or "ACCEPTED")
            if not reason:
                values: list[object] = []
                values.extend(row[c] for c in READING_COLUMNS[:-1])
                values.append(None)
                if self.mssql:
                    values[3] = utc(str(row["observed_at"])).replace(tzinfo=None)
                db.execute(
                    f"INSERT INTO sensor_reading ({', '.join(READING_COLUMNS)})"
                    f" VALUES ({', '.join('?' for _ in READING_COLUMNS)})",
                    values,
                )
                db.execute(
                    "INSERT INTO sensor_register (sensor_id, home_id, source_type)"
                    " SELECT ?, ?, ? WHERE NOT EXISTS"
                    " (SELECT 1 FROM sensor_register WHERE sensor_id=?)",
                    (row["sensor_id"], row["home_id"], row["source_type"], row["sensor_id"]),
                )
            if self._has_witness_column(db):
                sensor_lookup = str(row["sensor_id"])[:20] if not reason else None
                db.execute(
                    "INSERT INTO sensor_delivery"
                    " (reference, status, reason, received_at, observation_body, sensor_lookup)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        reference,
                        receipt.status,
                        receipt.reason,
                        received_at,
                        observation_body,
                        sensor_lookup,
                    ),
                )
            else:
                db.execute(
                    "INSERT INTO sensor_delivery"
                    " (reference, status, reason, received_at, observation_body)"
                    " VALUES (?, ?, ?, ?, ?)",
                    (reference, receipt.status, receipt.reason, received_at, observation_body),
                )
            if reason:
                observed: str | None = None
                try:
                    utc(str(row.get("observed_at")))
                    observed = str(row["observed_at"])
                except ValueError:
                    pass
                db.execute(
                    "INSERT INTO sensor_data_quality_exception"
                    " (reference, reason, status, observed_at, received_at,"
                    " accountable_role, manual_route, reviewer) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        reference,
                        reason,
                        "Open",
                        observed,
                        received_at,
                        policy.accountable_role,
                        policy.manual_route,
                        policy.reviewer or "Unassigned",
                    ),
                )
        try:
            self.acknowledge(receipt)
        except Exception:
            raise ConsumerError("SENSOR_COMMIT_UNCERTAIN", reference) from None
        return receipt

    def observed_series(
        self,
        home_ids: Sequence[str],
        windows: Mapping[str, tuple[str, str]] | None = None,
    ) -> list[dict[str, str]]:
        """Indoor-contract rows (reading-v2) for comparison and indoor analysis.

        Live-sim rows are a different, climate-shaped schema with no calibration flag. They are
        excluded here, never reshaped; use retained_envelopes for their exact retained form.
        """
        return [
            row
            for row in self.retained_envelopes(home_ids, windows)
            if row["schema_version"] not in LIVE_VERSIONS
        ]

    def retained_envelopes(
        self,
        home_ids: Sequence[str],
        windows: Mapping[str, tuple[str, str]] | None = None,
    ) -> list[dict[str, str]]:
        """Read stored readings per home as exact retained wire envelopes with trusted units.

        Live-sim rows are returned as the original accepted witness; nothing is added or dropped.
        windows optionally bounds each home to an inclusive (first, last) UTC slot range.
        """
        if (
            not home_ids
            or any(
                not home_key(home) or len(home.encode("utf-16-le")) // 2 > 64 for home in home_ids
            )
            or (windows is not None and set(windows) != set(home_ids))
        ):
            raise ConsumerError("INVALID_HOME_SELECTION")
        bounds: dict[str, tuple[object, ...]] = {}
        try:
            for home in home_ids if windows is not None else ():
                stamps = [utc(stamp) for stamp in windows[home]]  # type: ignore[index]
                # SQLite stores the canonical text; SQL Server stores datetime2.
                bounds[home] = (
                    tuple(stamp.replace(tzinfo=None) for stamp in stamps)
                    if self.mssql
                    else tuple(windows[home])  # type: ignore[index]
                )
        except (ValueError, TypeError):
            raise ConsumerError("INVALID_HOME_SELECTION") from None
        db = self._connect()
        try:
            units: dict[str, Mapping[str, object]] = {}
            retained: dict[str, dict[str, Observation]] = {}
            rows: list[dict[str, str]] = []
            fetched: list[Sequence[object]] = []
            for home in home_ids:
                window = " AND observed_at BETWEEN ? AND ?" if bounds else ""
                stored = db.execute(
                    f"SELECT {', '.join(READING_COLUMNS)} FROM sensor_reading"
                    f" WHERE home_id=?{window} ORDER BY observed_at, sensor_id, reading_id",
                    (home, *bounds.get(home, ())),
                ).fetchall()
                fetched.extend(stored)
            wanted: dict[str, list[str]] = {}
            for record in fetched:
                if record[READING_COLUMNS.index("schema_version")] != "reading-v1":
                    wanted.setdefault(str(record[0]), []).append(str(record[1]))
            for sensor, ids in wanted.items():
                retained[sensor] = self._witnesses(db, sensor, ids)
            for record in fetched:
                row = {
                    key: str(value)
                    for key, value in zip(READING_COLUMNS, record, strict=True)
                    if key != "injected_fault"
                }
                stamp = record[3]
                if isinstance(stamp, datetime):
                    row["observed_at"] = stamp.replace(tzinfo=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
                sensor = row["sensor_id"]
                managed = record[READING_COLUMNS.index("schema_version")] != "reading-v1"
                if managed:
                    witness = retained[sensor].get(row["reading_id"])
                    if witness is None:
                        raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                    self._retained_reading(record, witness)
                    if witness["schema_version"] in LIVE_VERSIONS:
                        rows.append({k: str(witness[k]) for k in LIVE_FIELDS})
                        continue
                    rows.append({key: str(witness[key]) for key in READING_FIELDS})
                    continue
                if sensor not in units:
                    control = db.execute(
                        "SELECT body FROM sensor_consumer_control WHERE sensor_id=?",
                        (sensor,),
                    ).fetchone()
                    if control is None:
                        raise ConsumerError("SENSOR_OUTCOME_MALFORMED")
                    units[sensor] = json.loads(str(control[0]))
                control_units = units[sensor]
                row.update(
                    temperature_unit=str(control_units["temperature_unit"]),
                    humidity_unit=str(control_units["humidity_unit"]),
                    calibrated=str(control_units["calibration_confirmed"]).lower(),
                )
                rows.append(row)
            return rows
        except (self.store.dberror, ValueError, KeyError):
            raise ConsumerError("SENSOR_SQL_UNAVAILABLE") from None
        finally:
            db.close()

    def home_consent(self, home_id: str) -> str:
        """Read-only trusted consent for a home; fails closed to unknown, never infers grant."""
        if not home_key(home_id):
            raise ConsumerError("INVALID_HOME_SELECTION")
        db = self._connect()
        try:
            bodies = db.execute("SELECT body FROM sensor_consumer_control").fetchall()
            states = set()
            for (body,) in bodies:
                control = json.loads(str(body))
                if control.get("home_id") == home_id:
                    states.add(control.get("consent"))
        except (self.store.dberror, ValueError, TypeError, AttributeError):
            raise ConsumerError("SENSOR_SQL_UNAVAILABLE") from None
        finally:
            db.close()
        if "declined" in states:
            return "declined"
        return "granted" if states == {"granted"} else "unknown"

    def set_home_consent(self, home_id: str, consent: str, actor: str) -> str:
        """Grant or withdraw monitoring consent for every control of one home, with an audit row.

        Other homes keep their state. The change, the index marker and the audit row commit
        together, after any live dispatch for the home has ended. Returns the previous state.
        """
        if not home_key(home_id):
            raise ConsumerError("INVALID_HOME_SELECTION")
        if consent not in ("granted", "declined") or not _text(actor, 40):
            raise ValueError("INVALID_CONTROL_CONSENT")
        deadline = time.monotonic() + DISPATCH_WAIT_SECONDS
        while True:
            with self._write() as db:
                self._schema(db)
                policy = self._policy(db)
                try:
                    controls = [
                        SensorControl(**json.loads(str(r[0])))
                        for r in db.execute("SELECT body FROM sensor_consumer_control").fetchall()
                    ]
                except (TypeError, ValueError):
                    raise ConsumerError("SENSOR_CONTROLS_MALFORMED") from None
                owned = [c for c in controls if c.home_id == home_id]
                if not owned:
                    raise ValueError("UNKNOWN_HOME")
                states = {c.consent for c in owned}
                previous = (
                    "declined"
                    if "declined" in states
                    else ("granted" if states == {"granted"} else "unknown")
                )
                if states == {consent}:
                    return previous
                updated = [
                    replace(c, consent=consent) if c.home_id == home_id else c for c in controls
                ]
                if not self._dispatch_in_flight(db, {home_id}):
                    self._replace_controls(db, policy, updated)
                    db.execute(
                        "INSERT INTO sensor_consent_audit"
                        " (changed_at, home_id, previous, consent, actor) VALUES (?, ?, ?, ?, ?)",
                        (
                            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            home_id,
                            previous,
                            consent,
                            actor,
                        ),
                    )
                    return previous
            if time.monotonic() >= deadline:
                raise ConsumerError("SENSOR_DISPATCH_IN_FLIGHT")
            time.sleep(0.05)

    def consent_audit(self, home_id: str) -> list[dict[str, str]]:
        """Consent changes for one home, oldest first."""
        if not home_key(home_id):
            raise ConsumerError("INVALID_HOME_SELECTION")
        db = self._connect()
        try:
            rows = db.execute(
                "SELECT changed_at, previous, consent, actor FROM sensor_consent_audit"
                " WHERE home_id=? ORDER BY id",
                (home_id,),
            ).fetchall()
        except self.store.dberror:
            raise ConsumerError("SENSOR_SQL_UNAVAILABLE") from None
        finally:
            db.close()
        keys = ("changed_at", "previous", "consent", "actor")
        return [dict(zip(keys, map(str, r), strict=True)) for r in rows]

    def acknowledge(self, receipt: Receipt) -> None:
        """Post-COMMIT seam: a caller must reconcile any lost acknowledgement."""

    def inspect_exception(self, reference: str) -> Mapping[str, object] | None:
        if not re.fullmatch(r"[a-f0-9]{64}", reference):
            raise ConsumerError("INVALID_REFERENCE")
        db = self._connect()
        try:
            columns = (
                "reference",
                "reason",
                "status",
                "observed_at",
                "received_at",
                "accountable_role",
                "manual_route",
                "reviewer",
            )
            row = db.execute(
                f"SELECT {', '.join(columns)} FROM sensor_data_quality_exception WHERE reference=?",
                (reference,),
            ).fetchone()
            return dict(zip(columns, row, strict=True)) if row else None
        except self.store.dberror:
            raise ConsumerError("SENSOR_SQL_UNAVAILABLE") from None
        finally:
            db.close()
