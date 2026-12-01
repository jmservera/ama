"""Bounded retained reading read model for employees and Quality evidence (issue 1288).

Read only. It selects from the retained `sensor_reading` rows admitted by the sensor consumer,
never generates values, never reads weather as an indoor observation, never invents variables and
never queries unbounded history. The same `capture_source` output feeds the employee view and the
quality-evidence snapshot, so the reading ids and values a person sees (the latest included) are the
ones the model request carries. The capture holds no clock value, so unchanged evidence keeps one
digest. Values are withheld unless the sensors' recorded monitoring consent is granted.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from math import isfinite
from typing import Any, Protocol

VERSION = "retained-reading-view-v2"
ANALYSIS_VERSION = "sensor-view-analysis-exercise-v1"
KIND = "synthetic-retained-readings"
UNITS = dict(temperature_c="degC", humidity_pct="%RH")
WINDOW_MAX = 12
CONTEXT_MAX = 4
SEAL_SECONDS = 21600
CONTROL_MAX = 100
CONTROL_BATCH = 500
WINDOW_DAYS = 366
CONTEXT_DAYS = 30
FRESH_SECONDS = 900
TREND_DAYS = 7
TREND_SIDE_MAX = 12
TREND_MIN_SIDE = 3
TREND_MIN_SPAN_SECONDS = 86400
TREND_STEADY = dict(temperature_c=0.5, humidity_pct=2.0)
TREND_LABELS = dict(temperature_c="Temperature", humidity_pct="Moisture (relative humidity)")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
COLUMNS = (
    "reading_id",
    "sensor_id",
    "observed_at",
    "temperature_c",
    "humidity_pct",
    "scenario",
    "schema_version",
)
NOT_RETAINED = ("dew_point_c", "mould_risk_index")
STATES = ("ok", "no-readings", "consent-withheld", "unavailable")
MANUAL = "Use the ordinary quality check; no one is waiting on sensor values."
CALIBRATION = "Not calibrated. These values are not a verified indoor measurement."
CLASSES = {
    "synthetic-weather-derived": "Synthetic simulator reading derived from outdoor weather. "
    + CALIBRATION,
    "synthetic-modelled-indoor": "Synthetic modelled indoor reading. " + CALIBRATION,
    "synthetic-unclassified": "Synthetic reading of unknown origin. " + CALIBRATION,
}
RETROFIT = dict(
    available=False,
    text=(
        "No installation date or marker is recorded, so no before or after retrofit "
        "comparison is made."
    ),
)
AS_OF_RULE = (
    "The newest readings are those observed at or before the time of this request and "
    f"within the last {WINDOW_DAYS} days. Context readings (up to four each side) are those "
    f"within {CONTEXT_DAYS} days of the quality evidence record time and never after this "
    f"request, so they may be older than {WINDOW_DAYS} days. Later-dated readings are "
    "excluded and are never treated as recent. Current freshness is not asserted by this evidence."
)
PLAUSIBLE_HUMIDITY_PCT = (0.0, 100.0)
PLAUSIBLE_TEMPERATURE_C = (-40.0, 60.0)
WATCH_HUMIDITY_PCT = 75.0
WATCH_TEMPERATURE_C = 16.0
WATCH_LABEL = "Sensor watch"
WATCH_FRAMING = (
    "Sensor watch - inspection required before changing case status. "
    "Advisory only: sensor readings never approve or change a case or hazard."
)
WATCH_THRESHOLDS = (
    "EXERCISE VALUE, not a sourced standard: humidity at or above 75 %RH or "
    "temperature at or below 16 degC."
)
ANCHOR_NAME = "quality_record_anchor"
ANCHOR_MEANING = (
    "Time of the first active quality evidence record. It is not an installation date and "
    "readings around it are not a retrofit effect."
)


class Cursor(Protocol):
    def fetchone(self) -> Sequence[object] | None: ...
    def fetchall(self) -> Sequence[Sequence[object]]: ...


class Connection(Protocol):
    def execute(self, sql: str, args: Sequence[object] = ()) -> Cursor: ...


def _first(cursor: Cursor) -> object:
    row = cursor.fetchone()
    if row is None:
        raise TypeError("query returned no row")
    return row[0]


def _utc(epoch: float) -> datetime:
    return datetime.fromtimestamp(epoch, UTC)


def _text(value: datetime) -> str:
    return value.strftime(STAMP)


def parse_reference(value: object) -> datetime | None:
    """UTC instant of a quality record, or None when it is missing or unreadable."""
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return (
        (stamp if stamp.tzinfo else stamp.replace(tzinfo=UTC))
        .astimezone(UTC)
        .replace(microsecond=0)
    )


def reference_for(quality_records: Iterable[Mapping[str, Any]] | None) -> datetime | None:
    """First active quality evidence record time. It is not an installation date."""
    stamps = [
        parse_reference(r.get("recorded_at"))
        for r in quality_records or []
        if r.get("state") != "Superseded"
    ]
    known = [s for s in stamps if s]
    return min(known) if known else None


def classify(row: Mapping[str, object]) -> str:
    """Provenance class from the retained contract fields, never from the label a sender chose."""
    version, scenario = str(row.get("schema_version")), str(row.get("scenario"))
    if version.startswith("live-sim-reading") and scenario == "live-simulator":
        return "synthetic-weather-derived"
    if version in ("reading-v1", "sensor-fault-input-v1"):
        return "synthetic-modelled-indoor"
    return "synthetic-unclassified"


def home_digest(sensor_ids: Iterable[object]) -> str:
    return hashlib.sha256("\n".join(sorted(map(str, sensor_ids))).encode()).hexdigest()


def index_state(db: Connection) -> dict[str, Any] | None:
    """The index marker: total count and a digest of each home's sensor set."""
    try:
        row = db.execute("SELECT body FROM sensor_consumer_index_state WHERE id=1").fetchone()
        state = json.loads(str(row[0])) if row else None
    except Exception:
        return None
    ok = (
        isinstance(state, dict)
        and isinstance(state.get("homes"), dict)
        and state.get("v") == 2
        and isinstance(state.get("count"), int)
    )
    return state if ok else None


def _guarded(db: Connection, mssql: bool) -> bool:
    """The control guard drops the marker on any later control write; consent needs it present."""
    try:
        if mssql:
            row = db.execute(
                "SELECT 1 FROM sys.triggers WHERE name='sensor_consumer_control_guard'"
                " AND is_disabled=0"
            ).fetchone()
            return row is not None
        count = _first(
            db.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'"
                " AND name LIKE 'sensor_consumer_control_guard_%'"
            )
        )
        return count == 3
    except Exception:
        return False


def _controls(
    db: Connection,
    home_id: str,
    sensor_ids: Iterable[str],
    mssql: bool = False,
    shared: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], bool]:
    """Every control of this home from the indexed per-home table, loaded by primary key.

    Returns (states by sensor, complete). Incomplete means an indexed control is missing or a named
    sensor has a control for this home that the index does not hold; consent then fails closed.
    `shared` holds reads one listing already made (the global markers, each home's indexed
    sensors, control bodies); a missing entry is read here, so the answer is the same without it.
    """
    shared = {} if shared is None else shared
    homes = shared.setdefault("indexed", {})
    if home_id not in homes:
        rows = db.execute(
            "SELECT sensor_id FROM sensor_consumer_control_home WHERE home_id=? ORDER BY sensor_id"
            + (" OFFSET 0 ROWS FETCH NEXT ? ROWS ONLY" if mssql else " LIMIT ?"),
            (home_id, CONTROL_MAX + 1),
        ).fetchall()
        homes[home_id] = [str(r[0]) for r in rows]
    indexed = homes[home_id]

    def once(key: str, read: Callable[[], Any]) -> Any:
        if key not in shared:
            shared[key] = read()
        return shared[key]

    # Equal counts do not prove the sensor-to-home mapping, so the reconciled marker must also match
    # this home's exact sensor set; anything else is a stale index and consent fails closed.
    marker = once("marker", lambda: index_state(db))
    controls = once(
        "controls", lambda: _first(db.execute("SELECT COUNT(*) FROM sensor_consumer_control"))
    )
    complete = (
        len(indexed) <= CONTROL_MAX
        and marker is not None
        and once("guarded", lambda: _guarded(db, mssql))
        and marker["count"]
        == controls
        == once(
            "home_controls",
            lambda: _first(db.execute("SELECT COUNT(*) FROM sensor_consumer_control_home")),
        )
        and marker["homes"].get(home_id, home_digest(())) == home_digest(indexed)
    )
    found: dict[str, Any] = {}
    wanted = sorted(set(indexed[:CONTROL_MAX]) | set(sensor_ids))
    bodies: dict[str, Any] = shared.setdefault("bodies", {})
    _load_bodies(db, [w for w in wanted if w not in bodies], bodies)
    for sensor_id in wanted:
        body = bodies.get(sensor_id)
        if body is None:
            complete = complete and sensor_id not in indexed
            continue
        control = json.loads(str(body))
        if control.get("home_id") != home_id:
            complete = complete and sensor_id not in indexed
            continue
        found[sensor_id] = control.get("consent")
        complete = complete and sensor_id in indexed
    return found, complete


def _load_bodies(db: Connection, missing: list[str], bodies: dict[str, Any]) -> None:
    """One keyed read per chunk instead of one per sensor: a home can hold CONTROL_MAX controls."""
    for start in range(0, len(missing), CONTROL_BATCH):
        chunk = missing[start : start + CONTROL_BATCH]
        bodies.update(dict.fromkeys(chunk))
        for sensor_id, body in db.execute(
            "SELECT sensor_id,body FROM sensor_consumer_control WHERE sensor_id IN ("
            + ",".join("?" for _ in chunk)
            + ")",
            tuple(chunk),
        ).fetchall():
            bodies[str(sensor_id)] = body


def consent(
    db: Connection,
    home_id: str,
    sensor_ids: Iterable[str] = (),
    mssql: bool = False,
    reads: SensorReads | None = None,
) -> str:
    """Trusted per-home consent. A decline on any control of the home wins; unclear is unknown."""
    found, complete = _controls(
        db, home_id, sensor_ids, mssql, reads.shared if reads is not None else None
    )
    states = set(found.values())
    if "declined" in states:
        return "declined"
    if complete and states == {"granted"} and set(sensor_ids) <= set(found):
        return "granted"
    return "unknown"


def _bound(value: datetime, mssql: bool) -> datetime | str:
    return value.replace(tzinfo=None) if mssql else _text(value)


def _reading(row: Sequence[object]) -> dict[str, Any]:
    out = dict(zip(COLUMNS, row, strict=True))
    stamp = out["observed_at"]
    if isinstance(stamp, datetime):
        out["observed_at"] = _text(stamp.replace(tzinfo=UTC))
    for key in COLUMNS:
        if key != "observed_at":
            out[key] = str(out[key])
    out["provenance_class"] = classify(out)
    out.pop("schema_version")
    out.pop("scenario")
    return out


def _select(
    db: Connection,
    mssql: bool,
    home_id: str,
    limit: int,
    newest: bool,
    lower: datetime | None = None,
    upper: datetime | None = None,
    sensor_id: str | None = None,
) -> list[dict[str, Any]]:
    """At most `limit` retained synthetic readings for one home, bounded by count and time."""
    where: list[str] = ["home_id=?", "source_type='SYNTHETIC'"]
    args: list[object] = [home_id]
    if sensor_id is not None:
        where.append("sensor_id=?")
        args.append(sensor_id)
    if lower is not None:
        where.append("observed_at>=?")
        args.append(_bound(lower, mssql))
    if upper is not None:
        where.append("observed_at<?")
        args.append(_bound(upper, mssql))
    order = "DESC" if newest else "ASC"
    query = (
        f"SELECT {', '.join(COLUMNS)} FROM sensor_reading WHERE {' AND '.join(where)}"
        f" ORDER BY observed_at {order}, sensor_id {order}, reading_id {order}"
    )
    query += " OFFSET 0 ROWS FETCH NEXT ? ROWS ONLY" if mssql else " LIMIT ?"
    rows = [_reading(r) for r in db.execute(query, (*args, limit)).fetchall()]
    return sorted(rows, key=lambda r: (r["observed_at"], r["sensor_id"], r["reading_id"]))


def key_of(reading: Mapping[str, Any]) -> str:
    """Citation key over the retained composite key (sensor_id, reading_id)."""
    return f"sensor:{reading['sensor_id']}:{reading['reading_id']}"


def reading_text(reading: Mapping[str, Any]) -> str:
    """The exact retained values of one reading, led by its `[sensor:...]` citation."""
    return (
        f"[{key_of(reading)}] temperature_c {reading['temperature_c']} {UNITS['temperature_c']}, "
        f"humidity_pct {reading['humidity_pct']} {UNITS['humidity_pct']} (relative humidity), "
        f"observed {reading['observed_at']}."
    )


def grounding(sensors: Mapping[str, Any] | None) -> dict[str, Any]:
    """Decision-rule text for the latest retained reading, naming what is not retained."""
    clashes = list((sensors or {}).get("conflicting_readings") or [])
    latest = (sensors or {}).get("latest")
    out: dict[str, Any] = dict(
        origin="decision_rule",
        not_retained=list(NOT_RETAINED),
        not_retained_text=(
            "Dew point (dew_point_c) and mould risk index (mould_risk_index) are not retained "
            "for this home and are not shown or estimated."
        ),
    )
    if clashes:
        conflicting_citations = [
            str(key) for clash in clashes for key in (clash.get("citation_keys") or [])
        ]
        joined = ", ".join(conflicting_citations)
        return dict(
            out,
            citation=None,
            values=None,
            conflicting_citations=conflicting_citations,
            text=(
                "Retained readings disagree for the same sensor and time"
                + (f" ({joined})" if joined else "")
                + ". Do not pick one; use the ordinary quality check."
            ),
        )
    if not latest:
        return dict(out, citation=None, values=None, text="No retained reading is available.")
    prov_class = str(latest.get("provenance_class") or "synthetic-unclassified")
    prov_map = (sensors or {}).get("provenance") or {}
    source_text = str(
        prov_map.get(prov_class) or CLASSES.get(prov_class, CLASSES["synthetic-unclassified"])
    )
    return dict(
        out,
        citation=key_of(latest),
        provenance_class=prov_class,
        source_text=source_text,
        values=dict(
            temperature_c=latest["temperature_c"],
            humidity_pct=latest["humidity_pct"],
            observed_at=latest["observed_at"],
        ),
        text=reading_text(latest),
    )


def conflicts(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Retained readings sharing a sensor and observation time but disagreeing on values."""
    groups: dict[tuple[object, object], dict[tuple[object, object], Mapping[str, Any]]] = {}
    for r in rows:
        group = groups.setdefault((r["sensor_id"], r["observed_at"]), {})
        group[(r["temperature_c"], r["humidity_pct"])] = r
    return [
        dict(
            sensor_id=sensor_id,
            observed_at=observed_at,
            citation_keys=sorted(key_of(r) for r in group.values()),
        )
        for (sensor_id, observed_at), group in sorted(groups.items(), key=str)
        if len(group) > 1
    ]


def implausible(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Retained readings with a missing, non-finite or physically impossible value."""
    low_h, high_h = PLAUSIBLE_HUMIDITY_PCT
    low_t, high_t = PLAUSIBLE_TEMPERATURE_C
    out = []
    for r in rows:
        try:
            humidity, temperature = float(r["humidity_pct"]), float(r["temperature_c"])
            ok = (
                isfinite(humidity)
                and isfinite(temperature)
                and low_h <= humidity <= high_h
                and low_t <= temperature <= high_t
            )
        except (KeyError, TypeError, ValueError):
            ok = False
        if not ok:
            out.append(dict(sensor_id=r["sensor_id"], citation_key=key_of(r)))
    return sorted(out, key=lambda e: e["citation_key"])


def citations(source: Mapping[str, Any]) -> dict[str, Any]:
    """Stable citation keys for every captured reading; each names the exact retained row."""
    rows = [r for key in ("readings", "before", "after") for r in source.get(key, [])]
    return {key_of(r): r for r in rows}


def _base(home_id: str, reference: datetime | None) -> dict[str, Any]:
    return dict(
        version=VERSION,
        kind=KIND,
        units=dict(UNITS),
        home_id=home_id,
        max_readings=dict(window=WINDOW_MAX, context_each=CONTEXT_MAX),
        calibrated=False,
        retrofit_context=dict(RETROFIT),
        anchor=dict(
            name=ANCHOR_NAME,
            at=_text(reference) if reference else None,
            meaning=ANCHOR_MEANING,
        ),
    )


def _classes(rows: Iterable[Mapping[str, Any]]) -> list[str]:
    return sorted({r["provenance_class"] for r in rows})


SPAN_HOMES = 100


def _spans(
    as_of: datetime, reference: datetime | None
) -> dict[str, tuple[int, bool, datetime | None, datetime | None]]:
    """The bounded selects of one capture: (limit, newest first, lower, upper) by kind."""
    edge = as_of + timedelta(seconds=1)
    spans: dict[str, tuple[int, bool, datetime | None, datetime | None]] = {
        "window": (WINDOW_MAX, True, as_of - timedelta(days=WINDOW_DAYS), edge),
        "future": (1, False, edge, None),
    }
    if reference is not None:
        span = timedelta(days=CONTEXT_DAYS)
        spans["before"] = (CONTEXT_MAX, True, reference - span, min(reference, edge))
        spans["after"] = (
            CONTEXT_MAX,
            False,
            reference,
            min(reference + span + timedelta(seconds=1), edge),
        )
    return spans


def _select_many(
    db: Connection,
    mssql: bool,
    bounds: Mapping[str, tuple[datetime | None, datetime | None]],
    limit: int,
    newest: bool,
) -> dict[str, list[dict[str, Any]]]:
    """`_select` for many homes at once: one statement per chunk, each home bounded on its own."""
    out: dict[str, list[dict[str, Any]]] = {home: [] for home in bounds}
    order = "DESC" if newest else "ASC"
    homes = list(bounds)
    for start in range(0, len(homes), SPAN_HOMES):
        clauses: list[str] = []
        args: list[object] = []
        for home in homes[start : start + SPAN_HOMES]:
            lower, upper = bounds[home]
            parts: list[str] = ["home_id=?"]
            args_home: list[object] = [home]
            if lower is not None:
                parts.append("observed_at>=?")
                args_home.append(_bound(lower, mssql))
            if upper is not None:
                parts.append("observed_at<?")
                args_home.append(_bound(upper, mssql))
            clauses.append("(" + " AND ".join(parts) + ")")
            args.extend(args_home)
        columns = ", ".join(COLUMNS)
        query = (
            f"SELECT home_id, {columns} FROM (SELECT home_id, {columns}, ROW_NUMBER() OVER"
            f" (PARTITION BY home_id ORDER BY observed_at {order}, sensor_id {order},"
            f" reading_id {order}) AS rn FROM sensor_reading WHERE source_type='SYNTHETIC'"
            f" AND ({' OR '.join(clauses)})) AS ranked WHERE rn<=?"
        )
        for row in db.execute(query, (*args, limit)).fetchall():
            out[str(row[0])].append(_reading(row[1:]))
    return {
        home: sorted(rows, key=lambda r: (r["observed_at"], r["sensor_id"], r["reading_id"]))
        for home, rows in out.items()
    }


class SensorReads:
    """The sensor reads of one listing, made for all quality-evidence homes in set-based statements.

    `capture_source` and `consent` use a stored answer when present and otherwise read the one home
    as before, so a failed or partial prefetch changes the number of statements, never the result.
    """

    def __init__(self, db: Connection, mssql: bool, now: float) -> None:
        self.db, self.mssql, self.now = db, mssql, int(now)
        self.rows: dict[str, dict[str, list[dict[str, Any]]]] = {}
        self.shared: dict[str, Any] = {}

    def load(self, references: Mapping[str, datetime | None]) -> None:
        """Read controls and readings for each home in `references` (home to first quality time)."""
        if not references:
            return
        as_of = _utc(self.now).replace(microsecond=0)
        by_kind: dict[str, dict[str, tuple[datetime | None, datetime | None]]] = {}
        shapes: dict[str, tuple[int, bool]] = {}
        for home, reference in references.items():
            for kind, (limit, newest, lower, upper) in _spans(as_of, reference).items():
                by_kind.setdefault(kind, {})[home] = (lower, upper)
                shapes[kind] = (limit, newest)
        try:
            self._load_indexed(list(references))
            for kind, bounds in by_kind.items():
                limit, newest = shapes[kind]
                for home, rows in _select_many(self.db, self.mssql, bounds, limit, newest).items():
                    self.rows.setdefault(home, {})[kind] = rows
            sensors = {
                r["sensor_id"] for kinds in self.rows.values() for k in kinds.values() for r in k
            }
            for ids in self.shared["indexed"].values():
                sensors.update(ids[:CONTROL_MAX])
            bodies = self.shared.setdefault("bodies", {})
            _load_bodies(self.db, sorted(s for s in sensors if s not in bodies), bodies)
        except Exception:
            self.rows.clear()

    def _load_indexed(self, homes: list[str]) -> None:
        indexed: dict[str, list[str]] = {home: [] for home in homes}
        for start in range(0, len(homes), CONTROL_BATCH):
            chunk = homes[start : start + CONTROL_BATCH]
            query = (
                "SELECT home_id, sensor_id FROM (SELECT home_id, sensor_id, ROW_NUMBER() OVER"
                " (PARTITION BY home_id ORDER BY sensor_id) AS rn FROM sensor_consumer_control_home"
                " WHERE home_id IN (" + ",".join("?" for _ in chunk) + ")) AS ranked WHERE rn<=?"
                " ORDER BY home_id, sensor_id"
            )
            for home, sensor in self.db.execute(query, (*chunk, CONTROL_MAX + 1)).fetchall():
                indexed[str(home)].append(str(sensor))
        self.shared.setdefault("indexed", {}).update(indexed)

    def get(self, home_id: str, kind: str) -> list[dict[str, Any]] | None:
        return self.rows.get(home_id, {}).get(kind)


def capture_source(
    db: Connection,
    home_id: str,
    reference: datetime | None,
    now: float,
    mssql: bool = False,
    reads: SensorReads | None = None,
) -> dict[str, Any]:
    """Bounded sensor source holding the newest readings at or before `now`, the latest included.

    `now` only filters. It is not stored, so unchanged evidence keeps one digest as the clock moves.
    """
    base = _base(home_id, reference)
    empty: dict[str, Any] = dict(
        readings=[], before=[], after=[], latest=None, provenance={}, citation_keys=[]
    )
    try:
        as_of = _utc(int(now)).replace(microsecond=0)
        reads = reads if reads is not None and reads.now == int(now) else None
        found: dict[str, list[dict[str, Any]]] = {}
        for kind, (limit, newest, lower, upper) in _spans(as_of, reference).items():
            stored = reads.get(home_id, kind) if reads is not None else None
            found[kind] = (
                stored
                if stored is not None
                else _select(db, mssql, home_id, limit, newest, lower=lower, upper=upper)
            )
        window, future = found["window"], bool(found["future"])
        before, after = found.get("before", []), found.get("after", [])
        sensor_ids = {r["sensor_id"] for r in window + before + after}
        state = consent(db, home_id, sensor_ids, mssql, reads)
        if state != "granted":
            return dict(
                base,
                state="consent-withheld",
                detail=f"Monitoring consent is {state}; no values are shown.",
                **empty,
            )
    except Exception:
        return dict(
            base, state="unavailable", detail="Retained readings could not be read.", **empty
        )
    absent = (
        "No quality evidence record time exists, so no comparison around it can be shown."
        if reference is None
        else None
    )
    out = dict(
        base,
        state="ok" if window or before or after else "no-readings",
        detail=None
        if window or before or after
        else "No retained readings for this home in the bounded time window.",
        readings=window,
        before=before,
        after=after,
        latest=window[-1] if window else None,
        before_absent=absent
        or (None if before else "No retained readings before the first quality evidence record."),
        after_absent=absent
        or (
            None if after else "No retained readings from the first quality evidence record onward."
        ),
        window_absent=None if window else "No retained readings for this home.",
        future_dated_excluded=future,
        as_of_rule=AS_OF_RULE,
    )
    rows = window + before + after
    out["provenance"] = {c: CLASSES[c] for c in _classes(rows)}
    out["citation_keys"] = sorted(citations(out))
    clashes = conflicts(rows)
    if clashes:
        out["conflicting_readings"] = clashes
        out["conflict_notice"] = (
            "Retained readings disagree for the same sensor and time. Do not pick one; "
            "route to a person."
        )
    impossible = implausible(rows)
    if impossible:
        out["implausible_readings"] = impossible
        out["implausible_notice"] = (
            "A retained reading is missing a value or outside the possible range. "
            "Do not rely on it; use the ordinary quality check."
        )
    return {k: v for k, v in out.items() if v is not None or k == "latest"}


def signature(sensors: Mapping[str, Any] | None) -> dict[str, Any]:
    """Trigger signature: state, anchor and a six-hour bucket of the latest observation.

    It carries no clock. Evidence is always captured exactly; only the decision to request new work
    uses this coarse value, so one five-minute reading does not start a new model request.
    """
    latest = (sensors or {}).get("latest")
    bucket = None
    if latest:
        moment = datetime.strptime(latest["observed_at"], STAMP).replace(tzinfo=UTC)
        bucket = int(moment.timestamp()) // SEAL_SECONDS
    return dict(
        version=VERSION,
        state=(sensors or {}).get("state"),
        anchor=((sensors or {}).get("anchor") or {}).get("at"),
        bucket=bucket,
        classes=sorted((sensors or {}).get("provenance") or {}),
    )


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def rows_digest(rows: Iterable[Mapping[str, Any]]) -> str:
    """Digest of readings keyed (sensor_id, reading_id); row order and repeats never matter."""
    keyed = {(str(r["sensor_id"]), str(r["reading_id"])): r for r in rows}
    body = [_canonical(keyed[k]) for k in sorted(keyed)]
    return hashlib.sha256(_canonical(body).encode("ascii")).hexdigest()


def reproducibility(out: Mapping[str, Any]) -> dict[str, Any]:
    """Versioned canonical digests of the retained inputs and the derived outputs for one `as_of`.

    The same retained readings and `as_of` always give the same digests, whatever order the rows
    were stored or read in. Exercise values only; not a calibrated or operational rule.
    """
    rows = [r for key in ("readings", "before", "after") for r in out.get(key, [])]
    trend = out.get("trend") or {}
    inputs = _canonical(
        [out.get("home_id"), out.get("state"), rows_digest(rows), trend.get("input_digest")]
    )
    ordered = {
        k: sorted(out[k], key=lambda r: (r["observed_at"], r["sensor_id"], r["reading_id"]))
        for k in ("readings", "before", "after")
        if k in out
    }
    return dict(
        analysis_version=ANALYSIS_VERSION,
        as_of=out.get("generated_at"),
        input_digest=hashlib.sha256(inputs.encode("ascii")).hexdigest(),
        output_digest=hashlib.sha256(_canonical(dict(out, **ordered)).encode("ascii")).hexdigest(),
        reading_count=len({(r["sensor_id"], r["reading_id"]) for r in rows}),
    )


def _number(value: object) -> float | None:
    try:
        number = float(str(value))
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _trend_base(reason: str | None) -> dict[str, Any]:
    insufficient = {
        key: dict(
            direction="insufficient",
            text=f"{label}: not enough retained readings to show a 7-day direction.",
        )
        for key, label in TREND_LABELS.items()
    }
    return dict(
        version=VERSION,
        window_days=TREND_DAYS,
        advisory_only=True,
        provenance=dict(
            advisory_only=True,
            affects_stage_gates=False,
            basis="Deterministic comparison of earlier and later retained synthetic readings.",
            calibrated=False,
            note="Directionality only. It is not a verified indoor measurement, a hazard "
            "decision or quality acceptance.",
        ),
        steady_within=dict(TREND_STEADY),
        sensor_id=None,
        readings_used=0,
        reason=reason,
        variables=insufficient,
        summary="Insufficient readings for a 7-day trend. " + MANUAL,
    )


def trend_summary(
    db: Connection, home_id: str, sensor_id: str | None, now: float, mssql: bool = False
) -> dict[str, Any]:
    """Advisory 7-day direction for one sensor from at most 2 x TREND_SIDE_MAX retained readings.

    Compares the mean of the earlier half with the later half. Read only; it never enters the
    captured source, its digest or any stage gate.
    """
    if not sensor_id:
        return _trend_base("No retained readings for this home.")
    try:
        as_of = _utc(int(now)).replace(microsecond=0)
        edge = as_of + timedelta(seconds=1)
        lower = as_of - timedelta(days=TREND_DAYS)
        rows = {
            (r["sensor_id"], r["reading_id"]): r
            for newest in (False, True)
            for r in _select(db, mssql, home_id, TREND_SIDE_MAX, newest, lower, edge, sensor_id)
        }
    except Exception:
        return _trend_base("Retained readings could not be read for the trend.")
    ordered = sorted(rows.values(), key=lambda r: (r["observed_at"], r["reading_id"]))
    if conflicts(ordered):
        clashed = _trend_base("Retained readings disagree for the same sensor and time.")
        clashed.update(
            sensor_id=sensor_id, readings_used=len(ordered), input_digest=rows_digest(ordered)
        )
        return clashed
    out = _trend_base("Fewer than 6 readings, or under 24 hours of readings, in the last 7 days.")
    out.update(sensor_id=sensor_id, readings_used=len(ordered), input_digest=rows_digest(ordered))
    if len(ordered) < 2 * TREND_MIN_SIDE:
        return out
    first, last = (
        datetime.strptime(ordered[i]["observed_at"], STAMP).replace(tzinfo=UTC) for i in (0, -1)
    )
    if (last - first).total_seconds() < TREND_MIN_SPAN_SECONDS:
        return out
    half = len(ordered) // 2
    parts: list[str] = []
    for key, label in TREND_LABELS.items():
        sides = [
            [n for r in part if (n := _number(r[key])) is not None]
            for part in (ordered[:half], ordered[half:])
        ]
        if min(map(len, sides)) < TREND_MIN_SIDE:
            continue
        change = sum(sides[1]) / len(sides[1]) - sum(sides[0]) / len(sides[0])
        direction = (
            "steady" if abs(change) < TREND_STEADY[key] else "rising" if change > 0 else "falling"
        )
        unit = UNITS[key]
        out["variables"][key] = dict(
            direction=direction,
            change=round(change, 2),
            unit=unit,
            text=f"{label} is {direction} over the last 7 days ({change:+.1f} {unit}).",
        )
        parts.append(out["variables"][key]["text"])
    if parts:
        out.update(
            reason=None,
            summary=" ".join(parts) + " Advisory only; synthetic and not calibrated.",
        )
    return out


def view(
    db: Connection, home_id: str, reference: datetime | None, now: float, mssql: bool = False
) -> dict[str, Any]:
    """Employee read model with versioned input and output digests for the request `as_of`."""
    out = _view(db, home_id, reference, now, mssql)
    out["reproducibility"] = reproducibility(out)
    return out


def _view(
    db: Connection, home_id: str, reference: datetime | None, now: float, mssql: bool = False
) -> dict[str, Any]:
    """The captured source plus freshness from the capture's own latest."""
    out = capture_source(db, home_id, reference, now, mssql)
    out.update(
        generated_at=_text(_utc(int(now))),
        freshness="unknown",
        freshness_text="No reading is available.",
        manual_route=MANUAL,
        advisory=advisory(out),
        health=reading_health(out),
        grounding=grounding(out),
    )
    if out["state"] in ("consent-withheld", "unavailable"):
        out["freshness_text"] = out["detail"]
        out["trend"] = _trend_base(out["detail"])
        return out
    latest = out["latest"]
    out["trend"] = (
        _trend_base(str(out["conflict_notice"]))
        if out.get("conflicting_readings")
        else trend_summary(db, home_id, latest["sensor_id"] if latest else None, now, mssql)
    )
    if latest:
        age = _age(latest, now)
        if age < 0:
            out.update(
                age_seconds=0,
                freshness="unknown",
                freshness_text="Latest reading is dated after this request; not treated as recent.",
            )
            return out
        fresh = age <= FRESH_SECONDS
        out.update(
            age_seconds=age,
            freshness="fresh" if fresh else "stale",
            freshness_text=(
                "Latest reading is recent (within 15 minutes)."
                if fresh
                else "Latest reading is older than 15 minutes. Treat it as out of date."
            ),
        )
    return out


def reading_health(sensors: Mapping[str, Any] | None) -> dict[str, str]:
    """Whether the latest retained reading can be read and is physically possible.

    Read-only and clock-free. ``fault`` means a value is missing or not a finite number;
    ``out_of_range`` means a value is outside the physical limits for a home sensor;
    ``conflict`` means retained rows disagree for the same sensor and timestamp. None of these
    states change a case, hazard or gate.
    """
    if (sensors or {}).get("conflicting_readings"):
        return dict(
            state="conflict",
            text=(
                "Retained readings disagree for the same sensor and time. "
                "Do not rely on them; use the ordinary quality check."
            ),
        )
    latest = (sensors or {}).get("latest")
    if not latest:
        return dict(state="none", text="No reading is available to check.")
    try:
        humidity = float(latest["humidity_pct"])
        temperature = float(latest["temperature_c"])
    except (KeyError, TypeError, ValueError):
        humidity = temperature = float("nan")
    if not (isfinite(humidity) and isfinite(temperature)):
        return dict(state="fault", text="The latest reading is missing a value or cannot be read.")
    low_h, high_h = PLAUSIBLE_HUMIDITY_PCT
    low_t, high_t = PLAUSIBLE_TEMPERATURE_C
    if not (low_h <= humidity <= high_h and low_t <= temperature <= high_t):
        return dict(
            state="out_of_range",
            text=(
                f"The latest reading is outside the possible range ({low_h:g} to {high_h:g} %RH, "
                f"{low_t:g} to {high_t:g} degC). Do not rely on it."
            ),
        )
    return dict(state="ok", text="The latest reading is within the possible range.")


def advisory(sensors: Mapping[str, Any] | None) -> dict[str, Any]:
    """Plain-language damp and mould watch from the latest retained reading.

    Deterministic and advisory only. The text label states the outcome, so colour is never the
    only signal. It reads no clock and changes no case or hazard state.
    """
    latest = (sensors or {}).get("latest")
    out: dict[str, Any] = dict(
        label="No watch",
        watch=False,
        reasons=[],
        text="No reading is available, so no sensor watch is raised.",
        thresholds=WATCH_THRESHOLDS,
        framing=WATCH_FRAMING,
    )
    if (sensors or {}).get("conflicting_readings"):
        out["text"] = (
            "Retained readings disagree for the same sensor and time, "
            "so no sensor watch is raised. " + WATCH_FRAMING
        )
        return out
    if not latest:
        return out
    reasons: list[str] = []
    try:
        humidity = float(latest["humidity_pct"])
        temperature = float(latest["temperature_c"])
    except (KeyError, TypeError, ValueError):
        out["text"] = "The latest reading could not be read, so no sensor watch is raised."
        return out
    if humidity >= WATCH_HUMIDITY_PCT:
        reasons.append(f"Humidity {humidity:g} %RH is at or above {WATCH_HUMIDITY_PCT:g} %RH.")
    if temperature <= WATCH_TEMPERATURE_C:
        reasons.append(
            f"Temperature {temperature:g} degC is at or below {WATCH_TEMPERATURE_C:g} degC."
        )
    if reasons:
        out.update(
            label=WATCH_LABEL,
            watch=True,
            reasons=reasons,
            text=f"{WATCH_LABEL}: " + " ".join(reasons) + " " + WATCH_FRAMING,
        )
    else:
        out["text"] = "Latest reading is within the watch values. " + WATCH_FRAMING
    return out


def _age(latest: Mapping[str, Any], now: float) -> int:
    observed = datetime.strptime(latest["observed_at"], STAMP).replace(tzinfo=UTC)
    return int(now) - int(observed.timestamp())


def as_of_state(sensors: Mapping[str, Any] | None, as_of: float) -> dict[str, Any]:
    """The request time and freshness of a captured source.

    A model cannot then take old or absent measurements for live evidence. It is added to the
    request only and never enters the capture identity.
    """
    latest = (sensors or {}).get("latest")
    out: dict[str, Any] = dict(
        request_as_of=_text(_utc(int(as_of))), freshness="unknown", age_minutes=None
    )
    notice = "No current indoor reading is available. Do not treat any value as live."
    if latest:
        age = _age(latest, as_of)
        if age >= 0:
            fresh = age <= FRESH_SECONDS
            out.update(freshness="fresh" if fresh else "stale", age_minutes=age // 60)
            notice = (
                "The latest reading is within 15 minutes of the request time."
                if fresh
                else "The latest reading is older than 15 minutes at the request time."
                " Treat it as out of date, not live."
            )
    out["freshness_notice"] = notice
    return out
