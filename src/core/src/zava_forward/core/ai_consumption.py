"""Content-free consumption and financial evidence in the existing assistant ledger.

`AI_LIMIT_BREACH` and `AI_USAGE` console lines are a non-authoritative operational signal for
monitoring: they carry only closed identifiers and counts, and may include work a caller's outer
transaction later rolls back. The ledger remains the financial source.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import threading
import uuid
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from typing import Any, Protocol

from . import rai_release

LOG = logging.getLogger(__name__)
SCHEMA = "ai-consumption-v1"
PARTITION = "ai-consumption"
MAX_EVENTS = 100000  # owner approval 2026-12-07: doubled meter headroom for the demo
# Held attempts repeat (a scanner burst against one unsettled reservation or an uncovered slot).
# Each owner, reason and route keeps this many alert rows per window; hold and log are unchanged.
ALERT_WINDOW = 900.0
ALERT_ROWS_PER_WINDOW = 25
UNKNOWN = "Unknown"
REJECTED_USAGE: dict[str, int | None] = dict(
    prompt_tokens=0, completion_tokens=0, total_tokens=0, cached_tokens=0, reasoning_tokens=0
)
DISPATCH_START_CAP_SECONDS = 8.0
DISPATCH_DRIFT_MARGIN_SECONDS = 1.0
RESERVATION_MAX_AGE_SECONDS = 150.0
COMPONENTS = ("hosting", "review", "correction", "assurance", "support")
QUALITY = ("critical_misses", "unsupported_claims", "overrides", "reopened_cases")
EVENT_FIELDS = {
    "price": (
        "id source source_hash retrieved version model currency start end "
        "input_rate output_rate cached_rate synthetic"
    ),
    "authority": (
        "id owner evidence price capability configuration start end budgets max_calls max_depth"
    ),
    "reserved": (
        "id at root attempt capability case_type configuration prompt depth retry "
        "authority owner price model budgets input_bound output_bound liability"
    ),
    "completed": "id at tokens charge outcome held returned_model",
    "alert": "owner root attempt reason route at",
    "output": "root output eligible at",
    "review": "output action at revision intent",
    "review-intent": "id output action at revision",
    "review-orphan": "root output at",
    "review-unresolved": "root output action at reason revision",
    "billing": "id allocation budget start end currency billed tolerance complete synthetic",
}

OPTIONAL = {"authority": {"alert", "alert_owner"}}
TRACE_CONTEXT = "trace_context"
_TRACE_ID = re.compile(r"[0-9a-f]{32}")
_SPAN_ID = re.compile(r"[0-9a-f]{16}")
HOLD_REASONS = frozenset(
    {
        "meter-capacity-reached",
        "meter-evidence-invalid",
        "liability-unknown",
        "financial-meter-unavailable",
        "duplicate-attempt",
        "authority-unknown",
        "authority-expired",
        "budget-currency-unknown",
        "budget-currency-mismatch",
        "price-unknown",
        "alert-unowned",
        "authority-expiring",
        "request-depth-limit",
        "request-call-limit",
    }
)


def _event_shape_valid(record: dict[str, Any]) -> bool:
    """Exact field set per kind; telemetry may add one bounded trace_context to any event."""
    kind = record.get("kind")
    if record.get("schema") != SCHEMA or kind not in EVENT_FIELDS:
        return False
    keys = set(record)
    context = record.get(TRACE_CONTEXT)
    if TRACE_CONTEXT in keys:
        if not (
            isinstance(context, dict)
            and set(context) == {"trace_id", "span_id"}
            and isinstance(context["trace_id"], str)
            and isinstance(context["span_id"], str)
            and _TRACE_ID.fullmatch(context["trace_id"])
            and _SPAN_ID.fullmatch(context["span_id"])
        ):
            return False
        keys.discard(TRACE_CONTEXT)
    return keys - OPTIONAL.get(kind, set()) == {"schema", "kind", *EVENT_FIELDS[kind].split()}


def reference(value: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= 1000000:
        raise ValueError("A bounded evidence reference is required.")
    return hashlib.sha256(value.encode()).hexdigest()


def opaque(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError("A SHA-256 evidence reference is required.")
    return value


def amount(value: str) -> Decimal:
    if not isinstance(value, str) or not re.fullmatch(r"\d{1,32}(?:\.\d{1,24})?", value):
        raise ValueError("Money must be a finite nonnegative exact decimal string.")
    return Decimal(value)


def charge_amount(value: str) -> Decimal:
    if not isinstance(value, str) or not re.fullmatch(r"\d{1,39}(?:\.\d{1,30})?", value):
        raise ValueError("Computed charge exceeds bounded exact token arithmetic.")
    return Decimal(value)


def timestamp(value: str) -> float:
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Evidence time needs an explicit timezone.")
    return result.timestamp()


def _covering(authorities: list[dict[str, Any]], clock: Any) -> dict[str, Any] | None:
    """The narrowest authority covering the instant; equal spans resolve to the latest recorded.

    Recorded order is not stable when events share a timestamp, so a nested slot wins by span.
    """
    covering = [r for r in authorities if r["start"] <= clock < r["end"]]
    if not covering:
        return None
    narrowest: dict[str, Any] = min(reversed(covering), key=lambda r: r["end"] - r["start"])
    return narrowest


def report_period(start: str, end: str, as_of: str) -> tuple[float, float, float]:
    begin, finish, cutoff = timestamp(start), timestamp(end), timestamp(as_of)
    if begin >= finish or cutoff < finish:
        raise ValueError("A complete exclusive period and review as-of time are required.")
    return begin, finish, cutoff


def count(value: int, maximum: int = 10**12) -> int:
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError("A bounded nonnegative integer is required.")
    return value


def money_sum(values: Iterator[Decimal]) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 80
        return sum(values, Decimal(0))


def usage(value: object) -> dict[str, int | None] | None:
    if not isinstance(value, dict):
        return None
    keys = ("prompt_tokens", "completion_tokens", "total_tokens")
    if not all(type(value.get(k)) is int and 0 <= value[k] <= 10**12 for k in keys):
        return None
    if value["total_tokens"] != value["prompt_tokens"] + value["completion_tokens"]:
        return None
    cached = value.get("cached_tokens")
    if cached is None:
        details = value.get("prompt_tokens_details")
        cached = details.get("cached_tokens") if isinstance(details, dict) else None
    if cached is not None and (
        type(cached) is not int or not 0 <= cached <= value["prompt_tokens"]
    ):
        return None
    reasoning = value.get("reasoning_tokens")
    if reasoning is None:
        details = value.get("completion_tokens_details")
        reasoning = details.get("reasoning_tokens") if isinstance(details, dict) else None
    if reasoning is not None and (
        type(reasoning) is not int or not 0 <= reasoning <= value["completion_tokens"]
    ):
        return None
    extra = {} if reasoning is None else {"reasoning_tokens": reasoning}
    return {**{k: value[k] for k in keys}, "cached_tokens": cached, **extra}


def tariff_basis(synthetic_flags: set[bool]) -> str:
    """Name the tariff basis so offline/demo and live evidence are never blended silently."""
    if not synthetic_flags:
        return UNKNOWN
    if synthetic_flags == {True}:
        return "offline-demo-tariff"
    if synthetic_flags == {False}:
        return "live-tariff-supplied-unverified"
    return "mixed-demo-and-live-tariff"


def _day(value: Any) -> str:
    return datetime.fromtimestamp(value, UTC).date().isoformat()


def cost_per_accepted_outcome(
    *,
    price_retrieved: Iterable[object],
    financial_source: object,
    reconciliation: object,
    token_cost: object,
    accepted: int,
    quality_status: object,
) -> dict[str, Any]:
    """Cost per accepted proposal only from a dated price and a reconciled bill; else unpriced."""
    base: dict[str, Any] = dict(
        cost=None,
        quality_floor="met" if quality_status == "Pass" else "not-met-or-unknown",
    )
    dates = list(price_retrieved)
    if not dates or not all(
        isinstance(d, int | float) and not isinstance(d, bool) and d > 0 for d in dates
    ):
        return base | dict(reason="unpriced: dated price source absent")
    if not financial_source or reconciliation != "reconciled" or token_cost == UNKNOWN:
        return base | dict(reason="unpriced: reconciled billing record absent")
    if accepted <= 0:
        return base | dict(reason="unpriced: no accepted outcome")
    with localcontext() as ctx:
        ctx.prec = 80
        cost = format(amount(str(token_cost)) / accepted, "f")
    return base | dict(cost=cost, reason="priced", price_retrieved=sorted({_day(d) for d in dates}))


def token_breakdown(tokens: list[Mapping[str, Any] | None]) -> dict[str, Any]:
    """Cached, uncached, completion and reasoning totals; Unknown if any call lacks one."""

    def total(derive: Callable[[Mapping[str, Any]], int | None]) -> Any:
        values = [None if t is None else derive(t) for t in tokens]
        return UNKNOWN if not values or None in values else sum(v for v in values if v is not None)

    return dict(
        input_tokens=total(lambda t: t["prompt_tokens"]),
        cached_input_tokens=total(lambda t: t.get("cached_tokens")),
        uncached_input_tokens=total(
            lambda t: (
                None if t.get("cached_tokens") is None else t["prompt_tokens"] - t["cached_tokens"]
            ),
        ),
        completion_tokens=total(lambda t: t["completion_tokens"]),
        reasoning_tokens=total(lambda t: t.get("reasoning_tokens")),
    )


def capability_usage(
    calls: list[dict[str, Any]],
    completions: Mapping[str, Any],
    outputs: Mapping[str, Any],
    reviews: Mapping[str, Any],
    unresolved: set[str],
    prices: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    """Per-assistant call, token, tariff-basis and accepted-proposal attribution; opaque only."""
    groups: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for call in calls:
        groups.setdefault(call["capability"], {}).setdefault(call["root"], []).append(call)
    result: dict[str, dict[str, Any]] = {}
    for capability in sorted(groups):
        roots = groups[capability]
        measured: dict[str, int] = {}
        for root, attempts in roots.items():
            if all(a["id"] in completions and completions[a["id"]]["tokens"] for a in attempts):
                measured[root] = sum(
                    completions[a["id"]]["tokens"]["total_tokens"] for a in attempts
                )
        accepted = [
            root
            for root in roots
            if root in outputs
            and outputs[root]["eligible"]
            and outputs[root]["output"] not in unresolved
            and reviews.get(outputs[root]["output"], {}).get("action") in ("accept", "edit-accept")
        ]
        known = bool(accepted) and all(root in measured for root in accepted)
        result[capability] = dict(
            calls=sum(len(v) for v in roots.values()),
            tariff_basis=tariff_basis(
                {prices[a["price"]]["synthetic"] for v in roots.values() for a in v}
            ),
            token_breakdown=token_breakdown(
                [
                    completions[a["id"]]["tokens"] if a["id"] in completions else None
                    for v in roots.values()
                    for a in v
                ]
            ),
            proposals=len(roots),
            proposals_with_known_tokens=len(measured),
            total_tokens=sum(measured.values()) if measured else UNKNOWN,
            accepted_proposals=len(accepted),
            tokens_per_accepted_proposal=(
                format(Decimal(sum(measured[r] for r in accepted)) / len(accepted), "f")
                if known
                else UNKNOWN
            ),
        )
    return result


@dataclass(frozen=True)
class CallContext:
    root: str
    attempt: str
    capability: str
    case_type: str
    configuration: str
    prompt: str
    depth: int = 1
    retry: int = 0

    def metadata(self) -> dict[str, Any]:
        for value in (self.root, self.attempt, self.configuration, self.prompt):
            opaque(value)
        for value in (self.capability, self.case_type):
            if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value):
                raise ValueError("Closed capability/case-type identifier required.")
        count(self.depth, 100)
        count(self.retry, 100)
        if self.depth == 0:
            raise ValueError("Agent depth begins at one.")
        return dict(
            root=self.root,
            attempt=self.attempt,
            capability=self.capability,
            case_type=self.case_type,
            configuration=self.configuration,
            prompt=self.prompt,
            depth=self.depth,
            retry=self.retry,
        )


CURRENT: ContextVar[CallContext | None] = ContextVar("ai_consumption_context", default=None)


class DispatchWithdrawn(RuntimeError):
    """Consent or the dispatch window ended before the first request byte; nothing was sent."""


# True while a captured-readings request is being prepared. A real Ai refuses it before any
# reservation, credential or socket, so no captured IoT value is transmitted to a model.
CAPTURED_READINGS: ContextVar[bool] = ContextVar("ai_captured_readings", default=False)


class SimulationRefused(DispatchWithdrawn):
    """A sealed public-simulation request failed verification at the client; nothing was sent."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


# The seal minted by the trusted simulation lane for the exact request bytes. It is only a
# claim: the real Ai client verifies it against the bytes it serialized before any meter, token
# or socket.
SIMULATION_SEAL: ContextVar[Mapping[str, Any] | None] = ContextVar(
    "ai_simulation_seal", default=None
)


# The durable send decision of the admitting authority. A real Ai client that honours it calls it at
# the start, before connecting and before the first request byte; it raises DispatchWithdrawn to
# refuse.
SEND_FENCE: ContextVar[Callable[[], None] | None] = ContextVar("ai_send_fence", default=None)


@contextmanager
def send_fence(fence: Callable[[], None]) -> Iterator[None]:
    token = SEND_FENCE.set(fence)
    try:
        yield
    finally:
        SEND_FENCE.reset(token)


@contextmanager
def sealed_simulation(seal: Mapping[str, Any]) -> Iterator[None]:
    token = SIMULATION_SEAL.set(seal)
    try:
        yield
    finally:
        SIMULATION_SEAL.reset(token)


@contextmanager
def captured_readings(active: bool = True) -> Iterator[None]:
    token = CAPTURED_READINGS.set(active)
    try:
        yield
    finally:
        CAPTURED_READINGS.reset(token)


@contextmanager
def call_context(context: CallContext) -> Iterator[None]:
    context.metadata()
    token = CURRENT.set(context)
    try:
        yield
    finally:
        CURRENT.reset(token)


def batch_spread(
    totals: list[int], batch: Mapping[str, Any] | None, roots: int | None = None
) -> dict[str, Any]:
    """Spread of tokens per proposal, only under a recorded finite spend authority."""
    label = "recorded usage; not an authorised held-out batch"
    unknown: dict[str, Any] = dict(
        median=UNKNOWN, standard_deviation=UNKNOWN, spend_authority=None, evidence_label=label
    )
    if batch is None or not totals:
        return unknown
    maximum = batch.get("max_proposals")
    if (
        set(batch) != {"authority", "evidence", "held_out", "max_proposals"}
        or batch["held_out"] is not True
        or not isinstance(maximum, int)
        or isinstance(maximum, bool)
        or not 0 < maximum <= MAX_EVENTS
        or max(len(totals), roots or 0) > maximum
        or not all(
            isinstance(batch[k], str) and 1 <= len(batch[k]) <= 1000000
            for k in ("authority", "evidence")
        )
    ):
        return unknown
    mean = Decimal(sum(totals)) / len(totals)
    ordered = sorted(totals)
    middle = len(ordered) // 2
    median = (
        Decimal(ordered[middle])
        if len(ordered) % 2
        else Decimal(ordered[middle - 1] + ordered[middle]) / 2
    )
    with localcontext() as ctx:
        ctx.prec = 28
        variance = Decimal(sum((Decimal(t) - mean) ** 2 for t in totals)) / len(totals)
        deviation = variance.sqrt()
    return dict(
        median=str(median),
        standard_deviation=format(deviation, "f"),
        spend_authority=dict(
            authority=reference(str(batch["authority"])),
            evidence=reference(str(batch["evidence"])),
            max_proposals=maximum,
        ),
        evidence_label="owner-authorised held-out batch as supplied; not verified by this software",
    )


class LedgerPort(Protocol):
    mssql: bool
    sql: bool

    def transaction(self) -> Any: ...
    def now(self, db: Any) -> float: ...
    def event(self, db: Any, tid: str, **body: Any) -> None: ...


class AttributionConflict(ValueError):
    """An output id or root is already attributed differently."""


class DispatchHeld(RuntimeError):
    """Safe code only; never provider content."""


UNVERIFIED_IDENTITY = "unverified-identity"
OFFLINE_IDENTITY = "offline-extractive; zero model calls"
_IDENTITY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]*")
IDENTITY_CHARS = 80
_SECRET = re.compile(
    r"(?<![A-Za-z0-9])(?i:sk-)"
    r"|^(?:gh[pousr]_|github_pat_|AKIA[0-9A-Z]{12,}|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,})"
    r"|[0-9A-Fa-f]{32,}|[A-Za-z0-9_]{32,}"
)


def safe_identity(value: object, limit: int = IDENTITY_CHARS) -> str | None:
    """Bounded identifier; free text, oversized and secret-shaped values never survive."""
    if type(value) is not str:
        return None
    if len(value) > limit:
        return UNVERIFIED_IDENTITY
    if value == OFFLINE_IDENTITY or (_IDENTITY.fullmatch(value) and not _SECRET.search(value)):
        return value
    return UNVERIFIED_IDENTITY


def bounded_model(value: object) -> str | None:
    return safe_identity(value)


class Consumption:
    def __init__(self, port: LedgerPort) -> None:
        self.port = port
        self._cache_lock = threading.Lock()
        self._rows: list[tuple[float, str, dict[str, Any]]] = []
        self.alert_rows_suppressed = 0

    def _fetch(self, db: Any, since: float | None) -> list[tuple[float, str, dict[str, Any]]]:
        query = "SELECT at, id, body FROM assistant_events WHERE task_id=?"
        params: tuple[Any, ...] = (PARTITION,)
        if since is not None:
            query += " AND at>=?"
            params += (since,)
        query += " ORDER BY at,id"
        query += " OFFSET 0 ROWS FETCH NEXT ? ROWS ONLY" if self.port.mssql else " LIMIT ?"
        rows = db.execute(query, params + (MAX_EVENTS + 1,)).fetchall()
        if len(rows) > MAX_EVENTS:
            raise DispatchHeld("meter-capacity-reached")
        parsed = [(float(r[0]), str(r[1]), json.loads(r[2])) for r in rows]
        if not all(_event_shape_valid(r[2]) for r in parsed):
            raise DispatchHeld("meter-evidence-invalid")
        return parsed

    def _read(self, db: Any) -> list[dict[str, Any]]:
        """The partition in order. The ledger is append-only, so rows already parsed are kept and
        only rows at or after the last cursor are fetched; a row count that disagrees with the
        cache (a rolled-back write or an out-of-order insert) reloads the whole partition."""
        with self._cache_lock:
            rows = self._rows
            if rows:
                fresh = self._fetch(db, rows[-1][0])
                known = {r[1] for r in rows}
                added = [r for r in fresh if r[1] not in known]
                merged = sorted(rows + added, key=lambda r: (r[0], r[1])) if added else rows
                total = db.execute(
                    "SELECT COUNT(*) FROM assistant_events WHERE task_id=?", (PARTITION,)
                ).fetchone()[0]
                if int(total) != len(merged):
                    merged = self._fetch(db, None)
            else:
                merged = self._fetch(db, None)
            self._rows = merged
            if len(merged) > MAX_EVENTS:
                raise DispatchHeld("meter-capacity-reached")
            return [r[2] for r in merged]

    def window_use(self, start: str, end: str) -> tuple[int, int]:
        """Reserved calls and settled tokens whose reservation falls in [start, end)."""
        reading = getattr(self.port, "reading", None)
        # A read-only query needs no write transaction, so it does not take the exclusive lock.
        with reading() if reading else self.port.transaction() as db:
            records = self._read(db)
        low, high = timestamp(start), timestamp(end)
        calls = [r for r in records if r["kind"] == "reserved" and low <= r["at"] < high]
        ids = {r["id"] for r in calls}
        tokens = 0
        for r in records:
            if r["kind"] == "completed" and r["id"] in ids and isinstance(r["tokens"], dict):
                total = r["tokens"].get("total_tokens")
                tokens += total if type(total) is int else 0
        return len(calls), tokens

    def meter_use(self, window: tuple[str, str], recent_start: str) -> dict[str, Any]:
        """Row headroom and recent use for the demo check (issue 2829). The row count is a SQL
        COUNT, so it still reports when the partition is over MAX_EVENTS and reads are held."""
        reading = getattr(self.port, "reading", None)
        with reading() if reading else self.port.transaction() as db:
            rows = int(
                db.execute(
                    "SELECT COUNT(*) FROM assistant_events WHERE task_id=?", (PARTITION,)
                ).fetchone()[0]
            )
            held: str | None = "meter-capacity-reached" if rows > MAX_EVENTS else None
            records: list[dict[str, Any]] = []
            if held is None:
                try:
                    records = self._read(db)
                except DispatchHeld as error:
                    held = str(error)
        low, high, recent = timestamp(window[0]), timestamp(window[1]), timestamp(recent_start)
        kinds: dict[str, int] = {}
        calls: dict[str, int] = {}
        window_calls: dict[str, int] = {}
        for r in records:
            if r.get("at", 0.0) >= recent:  # seed rows (authority, price) carry no time
                kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
                if r["kind"] == "reserved":
                    calls[r["capability"]] = calls.get(r["capability"], 0) + 1
            if r["kind"] == "reserved" and low <= r["at"] < high:
                window_calls[r["capability"]] = window_calls.get(r["capability"], 0) + 1
        return dict(
            rows=rows,
            capacity=MAX_EVENTS,
            rows_left=max(0, MAX_EVENTS - rows),
            held=held,
            window_calls_by_capability=window_calls,
            recent_rows_by_kind=kinds,
            recent_calls_by_capability=calls,
        )

    def _event(self, db: Any, kind: str, **fields: Any) -> None:
        if kind == "alert":
            fields["at"] = self.port.now(db)
            LOG.warning("AI_LIMIT_BREACH reason=%s route=%s", fields["reason"], fields["route"])
            if self._alert_row_budget_spent(fields):
                self.alert_rows_suppressed += 1
                return
        self.port.event(db, PARTITION, schema=SCHEMA, kind=kind, **fields)

    def _alert_row_budget_spent(self, alert: Mapping[str, Any]) -> bool:
        """Best effort per process view: the cache is current inside the writing transaction."""
        same = 0
        for at, _, body in reversed(self._rows):
            if at < alert["at"] - ALERT_WINDOW:
                break
            if (
                body["kind"] == "alert"
                and body["owner"] == alert["owner"]
                and body["reason"] == alert["reason"]
                and body["route"] == alert["route"]
            ):
                same += 1
        return same >= ALERT_ROWS_PER_WINDOW

    @staticmethod
    def _currency_hold(
        records: list[dict[str, Any]], budgets: set[str], pid: str, currency: str | None
    ) -> str | None:
        prices = {r["id"]: r for r in records if r["kind"] == "price"}
        for r in records:
            if (
                r["kind"] == "authority"
                and r["price"] != pid
                and budgets.intersection(b["id"] for b in r["budgets"])
            ):
                other = prices.get(r["price"])
                if currency is None or other is None:
                    return "budget-currency-unknown"
                if currency != other["currency"]:
                    return "budget-currency-mismatch"
        return None

    def price(
        self,
        *,
        source: str,
        source_hash: str,
        retrieved: str,
        version: str,
        model: str,
        currency: str,
        start: str,
        end: str,
        input_rate: str,
        output_rate: str,
        cached_rate: str,
        synthetic: bool,
    ) -> str:
        """Rates per million tokens; retrieval is supplied evidence, never inferred."""
        if not re.fullmatch(r"https://(?:azure\.microsoft\.com|prices\.azure\.com)/\S+", source):
            raise ValueError("An official Azure price source URL is required.")
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,79}", model) or _SECRET.search(model):
            raise ValueError("A configured model identifier is required.")
        if currency not in ("USD", "GBP", "EUR") or type(synthetic) is not bool:
            raise ValueError("Explicit currency/evidence class required.")
        begin, finish, fetched = timestamp(start), timestamp(end), timestamp(retrieved)
        if begin >= finish or fetched > finish:
            raise ValueError("Price period is invalid.")
        body = dict(
            source=source,
            source_hash=opaque(source_hash),
            retrieved=fetched,
            version=reference(version),
            model=model,
            currency=currency,
            start=begin,
            end=finish,
            input_rate=format(amount(input_rate), "f"),
            output_rate=format(amount(output_rate), "f"),
            cached_rate=format(amount(cached_rate), "f"),
            synthetic=synthetic,
        )
        if amount(cached_rate) > amount(input_rate):
            raise ValueError("Cached rate must not exceed the conservative input rate.")
        pid = reference(json.dumps(body, sort_keys=True))
        with self.port.transaction() as db:
            records = self._read(db)
            if not synthetic:
                for r in records:
                    if (
                        r["kind"] == "authority"
                        and r["price"] == pid
                        and not (
                            rai_release.named_human(r.get("owner"))
                            and rai_release.named(r.get("alert"))
                            and rai_release.named_human(r.get("alert_owner"))
                            and all(
                                b["calls"] and b["tokens"] and amount(b["amount"])
                                for b in r["budgets"]
                            )
                        )
                    ):
                        raise ValueError(
                            "Beyond the exercise a named human approving owner, an owned alert "
                            "and finite positive limits are required."
                        )
            budgets = {
                b["id"]
                for r in records
                if r["kind"] == "authority" and r["price"] == pid
                for b in r["budgets"]
            }
            if self._currency_hold(records, budgets, pid, currency):
                raise ValueError("Shared budget currencies are conflicting or unresolved.")
            if not any(r.get("id") == pid for r in records):
                self._event(db, "price", id=pid, **body)
        return pid

    def authorize(
        self,
        *,
        authority: str,
        owner: str,
        evidence: str,
        price: str,
        capability: str,
        configuration: str,
        start: str,
        end: str,
        budgets: list[Mapping[str, Any]],
        max_calls: int,
        max_depth: int,
        alert: str | None = None,
        alert_owner: str | None = None,
    ) -> str:
        """Record operator-supplied authority, not an approval by this software.

        An authority whose price is not recorded as synthetic lies beyond the exercise: it needs
        a named approving owner, finite positive call, token and money limits and an owned alert.
        """
        if not all(isinstance(v, str) and v.strip() for v in (authority, owner, evidence)):
            raise ValueError("Authority, owner and evidence are required.")
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", capability):
            raise ValueError("A capability identifier is required.")
        begin, finish = timestamp(start), timestamp(end)
        if begin >= finish or not 1 <= count(max_calls, 100) or not 1 <= count(max_depth, 100):
            raise ValueError("Finite request limits and period required.")
        if not 1 <= len(budgets) <= 8:
            raise ValueError("Finite period and task budgets are required.")
        selected: list[dict[str, Any]] = []
        for b in budgets:
            if set(b) != {"id", "calls", "tokens", "amount"}:
                raise ValueError("Unexpected budget fields.")
            selected.append(
                dict(
                    id=opaque(b["id"]),
                    calls=count(b["calls"]),
                    tokens=count(b["tokens"]),
                    amount=format(amount(b["amount"]), "f"),
                )
            )
        if len({b["id"] for b in selected}) != len(selected):
            raise ValueError("Duplicate budget identity.")
        aid = reference(authority)
        body = dict(
            id=aid,
            owner=reference(owner),
            evidence=reference(evidence),
            price=opaque(price),
            capability=capability,
            configuration=opaque(configuration),
            start=begin,
            end=finish,
            budgets=selected,
            max_calls=max_calls,
            max_depth=max_depth,
        )
        with self.port.transaction() as db:
            records = self._read(db)
            known = next((r for r in records if r["kind"] == "price" and r["id"] == price), None)
            if (
                (known is not None and not known["synthetic"])
                or alert is not None
                or alert_owner is not None
            ):
                self._require_bounds(owner, selected, alert, alert_owner)
                body.update(alert=reference(alert or ""), alert_owner=reference(alert_owner or ""))
            previous = next((r for r in records if r.get("id") == aid), None)
            if previous:
                prior = {k: v for k, v in previous.items() if k != TRACE_CONTEXT}
                if prior != dict(schema=SCHEMA, kind="authority", **body):
                    raise ValueError("Authority is immutable; budget identities cannot reset.")
                return aid
            prices = {r["id"]: r for r in records if r["kind"] == "price"}
            if self._currency_hold(
                records, {b["id"] for b in selected}, price, prices.get(price, {}).get("currency")
            ):
                raise ValueError("Shared budget currencies are conflicting or unresolved.")
            for b in selected:
                for r in records:
                    if r["kind"] == "authority":
                        old = next((v for v in r["budgets"] if v["id"] == b["id"]), None)
                        if old is not None and old != b:
                            raise ValueError("Existing budget limits are immutable.")
            new_synthetic = bool(known and known["synthetic"])
            # A synthetic demo slot may sit inside an enclosing synthetic authority (a legacy
            # day-wide one); admission picks the latest recorded authority covering the instant.
            if any(
                r["kind"] == "authority"
                and r["capability"] == capability
                and r["configuration"] == configuration
                and max(begin, r["start"]) < min(finish, r["end"])
                and not (
                    new_synthetic
                    and prices.get(r["price"], {}).get("synthetic")
                    and r["start"] <= begin
                    and finish <= r["end"]
                    and (begin, finish) != (r["start"], r["end"])
                )
                for r in records
            ):
                raise ValueError("Overlapping authority for one configuration is ambiguous.")
            self._event(db, "authority", **body)
        return aid

    @staticmethod
    def _require_bounds(
        owner: str, budgets: list[dict[str, Any]], alert: str | None, alert_owner: str | None
    ) -> None:
        if not (
            rai_release.named_human(owner)
            and rai_release.named(alert)
            and rai_release.named_human(alert_owner)
        ):
            raise ValueError(
                "Beyond the exercise a named human approving owner and a human-owned alert "
                "are required."
            )
        if any(not b["calls"] or not b["tokens"] or not amount(b["amount"]) for b in budgets):
            raise ValueError(
                "Beyond the exercise finite positive call, token and money limits are required."
            )

    def non_exercise_status(
        self,
        capability: str,
        *,
        configuration: str | None = None,
        model: str | None = None,
        now: float | None = None,
    ) -> dict[str, Any]:
        """Read-only check for an unexpired, human-owned non-exercise budget."""
        reasons: list[str] = []
        with self._scope(None) as db:
            records = self._read(db)
            clock = self.port.now(db) if now is None else now
            authorities = [
                r
                for r in records
                if r["kind"] == "authority"
                and r["capability"] == capability
                and (configuration is None or r["configuration"] == configuration)
            ]
            authority = _covering(authorities, clock)
            if authority is None:
                reasons.append("authority-expired" if authorities else "authority-unknown")
                return dict(allowed=False, capability=capability, reasons=reasons)
            prices = [
                r
                for r in records
                if r["kind"] == "price"
                and r["id"] == authority["price"]
                and (model is None or r["model"] == model)
                and r["retrieved"] <= clock
                and r["start"] <= clock < r["end"]
            ]
            price = prices[-1] if prices else None
            if price is None or price["synthetic"]:
                reasons.append("non-synthetic-price-missing")
            if not (authority.get("alert") and authority.get("alert_owner")):
                reasons.append("alert-unowned")
            if not (1 <= authority["max_calls"] <= 100 and 1 <= authority["max_depth"] <= 100):
                reasons.append("request-bounds-invalid")
            if not authority["budgets"] or any(
                not b["calls"] or not b["tokens"] or not amount(b["amount"])
                for b in authority["budgets"]
            ):
                reasons.append("finite-positive-limits-missing")
            if price is not None and self._currency_hold(
                records,
                {b["id"] for b in authority["budgets"]},
                price["id"],
                price["currency"],
            ):
                reasons.append("currency-mismatch")
        return dict(allowed=not reasons, capability=capability, reasons=reasons)

    @staticmethod
    def _charge(price: Mapping[str, Any], used: Mapping[str, Any]) -> Decimal | None:
        if used.get("cached_tokens") is None:
            return None
        with localcontext() as ctx:
            ctx.prec = 80
            return (
                Decimal(count(used["prompt_tokens"]) - count(used["cached_tokens"]))
                * amount(price["input_rate"])
                + Decimal(count(used["cached_tokens"])) * amount(price["cached_rate"])
                + Decimal(count(used["completion_tokens"])) * amount(price["output_rate"])
            ) / Decimal(1000000)

    @contextmanager
    def _scope(self, db: Any) -> Iterator[Any]:
        """Join the caller's transaction, or own one."""
        if db is not None:
            yield db
            return
        with self.port.transaction() as conn:
            yield conn

    def reserve(
        self,
        context: CallContext,
        model: str,
        input_bound: int | None,
        output: int,
        *,
        live: bool = False,
    ) -> str:
        rid, held = self.reserve_in(None, context, model, input_bound, output, live=live)
        if held or rid is None:
            raise DispatchHeld(held or "liability-unknown")
        return rid

    def reserve_in(
        self,
        db: Any,
        context: CallContext,
        model: str,
        input_bound: int | None,
        output: int,
        *,
        live: bool = False,
        min_window: float = 0.0,
    ) -> tuple[str | None, str | None]:
        """Reserve inside the caller's transaction (or an owned one); a hold is returned."""
        metadata = context.metadata()
        count(output)
        if input_bound is not None:
            count(input_bound)
        held = None
        rid = None
        with self._scope(db) as db:
            records, now = self._read(db), self.port.now(db)
            authorities = [
                r
                for r in records
                if r["kind"] == "authority"
                and r["capability"] == context.capability
                and r["configuration"] == context.configuration
            ]
            authority = _covering(authorities, now)
            owner = (
                authority.get("alert_owner", authority["owner"])
                if authority
                else (
                    authorities[-1]["owner"] if authorities else reference("unassigned-owner-OD-51")
                )
            )
            price = next(
                (
                    r
                    for r in records
                    if r["kind"] == "price"
                    and authority
                    and r["id"] == authority["price"]
                    and r["model"] == model
                    and r["retrieved"] <= now
                    and r["start"] <= now < r["end"]
                ),
                None,
            )
            reservations = [r for r in records if r["kind"] == "reserved"]
            if any(r["attempt"] == context.attempt for r in reservations):
                held = "duplicate-attempt"
            elif not authority:
                held = "authority-expired" if authorities else "authority-unknown"
            elif not price or (live and price["synthetic"]):
                held = "price-unknown"
            elif not price["synthetic"] and not (
                authority.get("alert")
                and authority.get("alert_owner")
                and all(
                    b["calls"] and b["tokens"] and amount(b["amount"]) for b in authority["budgets"]
                )
            ):
                held = "alert-unowned"
            elif min_window and now >= min(authority["end"], price["end"]) - min_window:
                held = "authority-expiring"
            elif input_bound is None:
                held = "liability-unknown"
            elif context.depth > authority["max_depth"]:
                held = "request-depth-limit"
            elif sum(r["root"] == context.root for r in reservations) >= authority["max_calls"]:
                held = "request-call-limit"
            cost = (
                self._charge(
                    price,
                    dict(prompt_tokens=input_bound, completion_tokens=output, cached_tokens=0),
                )
                if price and input_bound is not None
                else None
            )
            if authority and price is not None and not held:
                held = self._currency_hold(
                    records, {b["id"] for b in authority["budgets"]}, price["id"], price["currency"]
                )
            if authority and not held:
                completions = {r["id"]: r for r in records if r["kind"] == "completed"}
                for budget in authority["budgets"]:
                    prior = [r for r in reservations if budget["id"] in r["budgets"]]
                    if any(
                        (r["id"] in completions and completions[r["id"]]["held"])
                        or (
                            r["id"] not in completions
                            and now >= r["at"] + RESERVATION_MAX_AGE_SECONDS
                        )
                        for r in prior
                    ):
                        held = "liability-unknown"
                        break
                    tokens = sum(
                        completions[r["id"]]["tokens"]["total_tokens"]
                        if r["id"] in completions
                        else r["input_bound"] + r["output_bound"]
                        for r in prior
                    )
                    money = money_sum(
                        (
                            charge_amount(completions[r["id"]]["charge"])
                            if r["id"] in completions
                            else charge_amount(r["liability"])
                            for r in prior
                        ),
                    )
                    if len(prior) + 1 > budget["calls"]:
                        held = "call-budget-limit"
                    elif tokens + input_bound + output > budget["tokens"]:
                        held = "token-budget-limit"
                    elif cost is None or money_sum(iter((money, cost))) > amount(budget["amount"]):
                        held = "money-budget-limit"
                    if held:
                        break
            if held:
                self._event(
                    db,
                    "alert",
                    owner=owner,
                    root=context.root,
                    attempt=context.attempt,
                    reason=held,
                    route="workflow-only",
                )
            else:
                if authority is None or price is None or cost is None:
                    raise ValueError("Financial admission invariant failed.")
                rid = reference(uuid.uuid4().hex)
                self._event(
                    db,
                    "reserved",
                    id=rid,
                    at=now,
                    **metadata,
                    authority=authority["id"],
                    owner=owner,
                    price=price["id"],
                    model=model,
                    budgets=[b["id"] for b in authority["budgets"]],
                    input_bound=input_bound,
                    output_bound=output,
                    liability=format(cost, "f"),
                )
        return rid, held

    def dispatch_window_ms(self, db: Any, rid: str) -> int:
        """Whole milliseconds, on database time, in which dispatch may still start.

        The shortest of the authority end, the price end and an eight second start cap, less a
        one second drift margin; zero when nothing usable remains.
        """
        records, now = self._read(db), self.port.now(db)
        reserved = next(r for r in records if r["kind"] == "reserved" and r["id"] == rid)
        authority = next(
            r for r in records if r["kind"] == "authority" and r["id"] == reserved["authority"]
        )
        price = next(r for r in records if r["kind"] == "price" and r["id"] == reserved["price"])
        remaining = min(authority["end"] - now, price["end"] - now, DISPATCH_START_CAP_SECONDS)
        return int(max(0.0, remaining - DISPATCH_DRIFT_MARGIN_SECONDS) * 1000)

    def _dispatch_hold(
        self, records: list[dict[str, Any]], now: float, rid: str
    ) -> tuple[dict[str, Any], str | None]:
        reserved = next(r for r in records if r["kind"] == "reserved" and r["id"] == rid)
        authority = next(
            r for r in records if r["kind"] == "authority" and r["id"] == reserved["authority"]
        )
        price = next(r for r in records if r["kind"] == "price" and r["id"] == reserved["price"])
        held = (
            "authority-expired"
            if now >= min(authority["end"], price["end"])
            else "liability-unknown"
            if now >= reserved["at"] + RESERVATION_MAX_AGE_SECONDS
            else None
        )
        completions = {r["id"]: r for r in records if r["kind"] == "completed"}
        if not held and any(
            r["kind"] == "reserved"
            and set(reserved["budgets"]).intersection(r["budgets"])
            and (
                (r["id"] in completions and completions[r["id"]]["held"])
                or (r["id"] not in completions and now >= r["at"] + RESERVATION_MAX_AGE_SECONDS)
            )
            for r in records
        ):
            held = "liability-unknown"
        if not held:
            held = self._currency_hold(
                records, set(reserved["budgets"]), price["id"], price["currency"]
            )
        if not held and rid in completions:
            held = "duplicate-attempt"
        return reserved, held

    def dispatch_check(self, rid: str) -> None:
        """Recheck exclusive expiry after credential acquisition, before the network.

        The common outcome is no hold, which writes nothing, so it is decided on a lock-free read
        and never queues behind writers. Any hold repeats the check under the exclusive lock, which
        records the alert event. The read skips the shared row cache so it cannot invert the cache
        lock against an open writer."""
        reading = getattr(self.port, "reading", None)
        if reading:
            with reading() as db:
                records, now = self._fetch(db, None), self.port.now(db)
            if self._dispatch_hold([r[2] for r in records], now, rid)[1] is None:
                return
        with self.port.transaction() as db:
            records_locked, now = self._read(db), self.port.now(db)
            reserved, held = self._dispatch_hold(records_locked, now, rid)
            if held:
                self._event(
                    db,
                    "alert",
                    owner=reserved["owner"],
                    root=reserved["root"],
                    attempt=reserved["attempt"],
                    reason=held,
                    route="workflow-only",
                )
        if held:
            raise DispatchHeld(held)

    def complete(self, rid: str, value: object, model: object, outcome: str) -> None:
        from .mssqlstore import is_write_lock_busy

        try:
            self.complete_in(None, rid, value, model, outcome)
            return
        except Exception as error:
            if not is_write_lock_busy(error):
                raise
        # One retry in a fresh transaction: an unsettled reservation holds the whole budget as
        # liability-unknown 40 seconds later, and a settlement after 40 seconds is still held.
        self.complete_in(None, rid, value, model, outcome)

    def complete_in(self, db: Any, rid: str, value: object, model: object, outcome: str) -> None:
        """Settle once in the caller's transaction (or an owned one); the first completion wins."""
        if outcome not in (
            "returned",
            "timeout",
            "provider-unavailable",
            "rate-limited",
            "not-sent",
        ):
            raise ValueError("Closed provider outcome required.")
        opaque(rid)
        meter: tuple[str, str, int, str, str] | None = None
        with self._scope(db) as db:
            records = self._read(db)
            reservation = next(
                (r for r in records if r["kind"] == "reserved" and r["id"] == rid), None
            )
            if reservation is None:
                raise ValueError("Unknown financial reservation.")
            if any(r["kind"] == "completed" and r["id"] == rid for r in records):
                return
            price = next(
                r for r in records if r["kind"] == "price" and r["id"] == reservation["price"]
            )
            # A rate-limit rejection returns no completion and is not billed, and a call withdrawn
            # or held before the first request byte never reached the provider; both settle at
            # zero instead of leaving an unknown liability that holds the rest of the budget window.
            rejected = outcome in ("rate-limited", "not-sent")
            used = REJECTED_USAGE if rejected else usage(value)
            safe_model = bounded_model(model)
            charge = self._charge(price, used) if used else None
            reason = None
            if (
                (model != reservation["model"] and not rejected)
                or used is None
                or charge is None
                or self.port.now(db) >= reservation["at"] + RESERVATION_MAX_AGE_SECONDS
            ):
                reason = "liability-unknown"
            elif (
                used["prompt_tokens"] > reservation["input_bound"]
                or used["completion_tokens"] > reservation["output_bound"]
                or charge > charge_amount(reservation["liability"])
            ):
                reason = "liability-overrun"
            self._event(
                db,
                "completed",
                id=rid,
                at=self.port.now(db),
                tokens=used,
                charge=format(charge, "f") if charge is not None else None,
                outcome=outcome,
                held=reason is not None,
                returned_model=reference(safe_model) if safe_model is not None else None,
            )
            meter = (
                reservation["capability"],
                datetime.fromtimestamp(self.port.now(db), UTC).strftime("%Y-%m"),
                (used["total_tokens"] or 0) if used else 0,
                "known" if used else "unknown",
                outcome,
            )
            if reason:
                self._event(
                    db,
                    "alert",
                    owner=reservation["owner"],
                    root=reservation["root"],
                    attempt=reservation["attempt"],
                    reason=reason,
                    route="workflow-only",
                )
        if meter:
            LOG.info(
                "AI_USAGE capability=%s period=%s calls=1 tokens=%d usage=%s outcome=%s", *meter
            )

    def publish_output(
        self, root: str, output: str, *, eligible: bool, db: Any = None
    ) -> dict[str, str] | None:
        """A financial hold cannot invalidate the caller's manual delivery route."""
        try:
            self.output(root, output, eligible=eligible, db=db)
        except DispatchHeld as error:
            logging.getLogger(__name__).warning("AI output attribution held (%s)", error)
            return dict(status="unresolved", reason=str(error), cost=UNKNOWN)
        except AttributionConflict as error:
            logging.getLogger(__name__).warning("AI output attribution conflict (%s)", error)
            return dict(status="conflict", reason=str(error), cost=UNKNOWN)
        return None

    def output(self, root: str, output: str, *, eligible: bool, db: Any = None) -> None:
        opaque(root)
        oid = reference(output)

        def write(conn: Any) -> None:
            records = self._read(conn)
            if any(
                r["kind"] == "review-orphan"
                and (r["root"] == root or r["output"] == oid)
                and (r["root"] != root or r["output"] != oid)
                for r in records
            ):
                raise ValueError("Output attribution differs from the original review root.")
            previous = next(
                (
                    r
                    for r in records
                    if r["kind"] == "output" and (r["root"] == root or r["output"] == oid)
                ),
                None,
            )
            if previous and (
                previous["root"] != root
                or previous["output"] != oid
                or previous["eligible"] != eligible
            ):
                raise AttributionConflict("Output attribution is immutable.")
            if previous is None:
                self._event(
                    conn, "output", root=root, output=oid, eligible=eligible, at=self.port.now(conn)
                )

        if type(eligible) is not bool:
            raise ValueError("Explicit proposal eligibility required.")
        if db is not None:
            write(db)
        else:
            with self.port.transaction() as conn:
                write(conn)

    @staticmethod
    def _review_revision(records: list[dict[str, Any]], oid: str) -> int:
        return count(
            max(
                (
                    r["revision"]
                    for r in records
                    if r["kind"] in ("review", "review-intent") and r["output"] == oid
                ),
                default=0,
            )
        )

    @staticmethod
    def _pending_review(records: list[dict[str, Any]], oid: str, action: str) -> str | None:
        intents = [r for r in records if r["kind"] == "review-intent" and r["output"] == oid]
        latest = max(intents, key=lambda r: r["revision"], default=None)
        reviewed = max(
            (r["revision"] for r in records if r["kind"] == "review" and r["output"] == oid),
            default=0,
        )
        return (
            opaque(latest["id"])
            if latest and latest["revision"] > reviewed and latest["action"] == action
            else None
        )

    def pending_review(self, output: str, action: str) -> str | None:
        if action not in ("accept", "edit-accept", "reject"):
            raise ValueError("Closed review disposition required.")
        with self.port.transaction() as db:
            return self._pending_review(self._read(db), reference(output), action)

    def review_intent(self, output: str, action: str, *, root: str | None = None) -> str:
        if action not in ("accept", "edit-accept", "reject"):
            raise ValueError("Closed review disposition required.")
        oid = reference(output)
        if root is not None:
            opaque(root)
        with self.port.transaction() as db:
            records = self._read(db)
            linked = next(
                (r for r in records if r["kind"] == "output" and r["output"] == oid), None
            )
            if linked is not None and root is not None and linked["root"] != root:
                raise ValueError("Output attribution differs from the original review root.")
            if linked is None:
                if action != "reject" or root is None:
                    raise ValueError("Output attribution is missing; economics remains incomplete.")
                associations = [
                    r
                    for r in records
                    if r["kind"] in ("output", "review-orphan")
                    and (r["root"] == root or r["output"] == oid)
                ]
                if any(r["root"] != root or r["output"] != oid for r in associations):
                    raise ValueError("Output attribution differs from the original review root.")
                if not associations:
                    self._event(db, "review-orphan", root=root, output=oid, at=self.port.now(db))
            pending = self._pending_review(records, oid, action)
            if pending:
                return pending
            iid = reference(uuid.uuid4().hex)
            self._event(
                db,
                "review-intent",
                id=iid,
                output=oid,
                action=action,
                at=self.port.now(db),
                revision=count(self._review_revision(records, oid) + 1),
            )
            return iid

    def review(
        self,
        output: str,
        action: str,
        *,
        db: Any = None,
        intent: str | None = None,
        root: str | None = None,
    ) -> None:
        if action not in ("accept", "edit-accept", "reject"):
            raise ValueError("Closed review disposition required.")
        oid = reference(output)
        if root is not None:
            opaque(root)
            if action != "reject":
                raise ValueError("Only rejection can repair an unlinked assistant output.")

        def write(conn: Any) -> None:
            records = self._read(conn)
            linked = next(
                (r for r in records if r["kind"] == "output" and r["output"] == oid), None
            )
            if root is not None and any(
                r["kind"] in ("output", "review-orphan")
                and (r["root"] == root or r["output"] == oid)
                and (r["root"] != root or r["output"] != oid)
                for r in records
            ):
                raise ValueError("Output attribution differs from the original review root.")
            orphan = any(r["kind"] == "review-orphan" and r["output"] == oid for r in records)
            if linked is None and not (action == "reject" and (root is not None or orphan)):
                raise ValueError("Output attribution is missing; economics remains incomplete.")
            if intent is not None:
                opaque(intent)
                pending = self._pending_review(records, oid, action)
                if pending != intent:
                    if any(
                        r["kind"] == "review"
                        and r["intent"] == intent
                        and r["output"] == oid
                        and r["action"] == action
                        for r in records
                    ):
                        return
                    raise ValueError("Review intent does not match the pending attribution.")
            previous = max(
                (r for r in records if r["kind"] == "review" and r["output"] == oid),
                key=lambda r: r["revision"],
                default=None,
            )
            revision = self._review_revision(records, oid)
            if (
                intent is None
                and previous
                and previous["action"] == action
                and previous["revision"] == revision
            ):
                return
            if linked is None and root is not None:
                self._event(
                    conn, "output", root=root, output=oid, eligible=False, at=self.port.now(conn)
                )
            self._event(
                conn,
                "review",
                output=oid,
                action=action,
                at=self.port.now(conn),
                revision=count(revision + 1),
                intent=intent,
            )

        if db is not None:
            write(db)
        else:
            with self.port.transaction() as conn:
                write(conn)

    def review_unresolved(
        self, root: str, output: str, reason: str, *, revision: int, db: Any
    ) -> None:
        """Persist withdrawal without scanning unavailable metering evidence."""
        if reason not in ("meter-capacity-reached", "meter-evidence-invalid"):
            raise ValueError("A closed metering hold reason is required.")
        self._event(
            db,
            "review-unresolved",
            root=opaque(root),
            output=reference(output),
            action="reject",
            at=self.port.now(db),
            reason=reason,
            revision=count(revision),
        )

    def billing(
        self,
        *,
        source: str,
        allocation: str,
        budget: str,
        start: str,
        end: str,
        currency: str,
        billed: str,
        tolerance: str,
        complete: bool,
        synthetic: bool,
    ) -> str:
        begin, finish = timestamp(start), timestamp(end)
        if (
            begin >= finish
            or currency not in ("USD", "GBP", "EUR")
            or type(complete) is not bool
            or type(synthetic) is not bool
            or amount(tolerance) > 1
        ):
            raise ValueError("Billing period, coverage and owner tolerance are required.")
        bid = reference(source)
        body = dict(
            id=bid,
            allocation=reference(allocation),
            budget=opaque(budget),
            start=begin,
            end=finish,
            currency=currency,
            billed=format(amount(billed), "f"),
            tolerance=format(amount(tolerance), "f"),
            complete=complete,
            synthetic=synthetic,
        )
        with self.port.transaction() as db:
            records = self._read(db)
            for r in records:
                if r["kind"] == "billing" and (
                    r["id"] == bid
                    or (r["budget"] == budget and max(begin, r["start"]) < min(finish, r["end"]))
                ):
                    raise ValueError("Duplicate/overlapping billing; preserve original evidence.")
            self._event(db, "billing", **body)
        return bid

    def report(
        self,
        *,
        start: str,
        end: str,
        as_of: str,
        quality: Mapping[str, Any] | None = None,
        components: Mapping[str, str] | None = None,
        capacity_hours: str | None = None,
        batch: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        begin, finish, cutoff = report_period(start, end, as_of)
        with self.port.transaction() as db:
            records = self._read(db)
        calls = [r for r in records if r["kind"] == "reserved" and begin <= r["at"] < finish]
        completions = {
            r["id"]: r for r in records if r["kind"] == "completed" and r["at"] <= cutoff
        }
        outputs = {r["root"]: r for r in records if r["kind"] == "output" and r["at"] <= cutoff}
        reviews: dict[str, Any] = {}
        for r in records:
            if r["kind"] == "review" and r["at"] <= cutoff:
                if r["revision"] > reviews.get(r["output"], {}).get("revision", 0):
                    reviews[r["output"]] = r
        roots = {r["root"] for r in calls}
        unresolved = {
            r["output"]
            for r in records
            if r["kind"] == "review-unresolved" and r["at"] <= cutoff and r["root"] in roots
        }
        accepted = sum(
            root in outputs
            and outputs[root]["eligible"]
            and outputs[root]["output"] not in unresolved
            and reviews.get(outputs[root]["output"], {}).get("action") in ("accept", "edit-accept")
            for root in roots
        )
        unknown = sum(r["id"] not in completions or completions[r["id"]]["held"] for r in calls)
        unjoined = len(roots - outputs.keys())
        cohort_outputs = {o["output"] for o in outputs.values() if o["root"] in roots}
        orphan_outputs = {
            r["output"]
            for r in records
            if r["kind"] == "review-orphan" and r["at"] <= cutoff and r["root"] in roots
        }
        unjoined_reviews = len(
            {
                r["output"]
                for r in records
                if r["kind"] == "review-intent"
                and r["at"] <= cutoff
                and r["output"] in cohort_outputs | orphan_outputs
                and r["revision"] > reviews.get(r["output"], {}).get("revision", 0)
            }
            | (orphan_outputs - cohort_outputs)
            | unresolved
        )
        prices = {r["id"]: r for r in records if r["kind"] == "price"}
        currencies = {prices[r["price"]]["currency"] for r in calls}
        projected = (
            None
            if unknown
            else money_sum(charge_amount(completions[r["id"]]["charge"]) for r in calls)
        )
        bills = [
            r
            for r in records
            if r["kind"] == "billing"
            and r["start"] == begin
            and r["end"] == finish
            and r["complete"]
            and currencies == {r["currency"]}
            and calls
            and all(r["budget"] in c["budgets"] for c in calls)
        ]
        bill = bills[0] if len(bills) == 1 else None
        cost, ratio, variance, status = UNKNOWN, UNKNOWN, UNKNOWN, "unreconciled"
        if bill and projected is not None and not unjoined and not unjoined_reviews:
            billed = amount(bill["billed"])
            cost = format(billed, "f")
            if accepted:
                with localcontext() as ctx:
                    ctx.prec = 80
                    ratio = format(billed / accepted, "f")
            if billed:
                with localcontext() as ctx:
                    ctx.prec = 80
                    delta = abs(billed - projected) / billed
                variance = format(delta, "f")
                status = "variance-alert" if delta > amount(bill["tolerance"]) else "reconciled"
            else:
                variance = "0" if projected == 0 else UNKNOWN
                status = "reconciled" if projected == 0 else "variance-alert"
        measures: dict[str, Any] = {k: UNKNOWN for k in QUALITY}
        quality_status = UNKNOWN
        if quality is not None:
            if (
                set(quality) != {"approved", "cohort", "metrics"}
                or type(quality["approved"]) is not bool
            ):
                raise ValueError("Explicit quality authority and matched cohort required.")
            expected_cohort = reference(json.dumps(sorted(roots)))
            if quality["cohort"] != expected_cohort or set(quality["metrics"]) != set(QUALITY):
                raise ValueError("Quality must match the exact call cohort.")
            quality_status = "Pass" if quality["approved"] else UNKNOWN
            for key in QUALITY:
                metric = quality["metrics"][key]
                if set(metric) != {"count", "denominator", "floor", "baseline"}:
                    raise ValueError("Closed observed quality metric required.")
                observed, denominator = count(metric["count"]), count(metric["denominator"])
                floor, baseline = amount(metric["floor"]), amount(metric["baseline"])
                if observed > denominator or floor > 1 or baseline > 1:
                    raise ValueError("Invalid quality rate.")
                with localcontext() as ctx:
                    ctx.prec = 80
                    rate = Decimal(observed) / denominator if denominator else None
                measures[key] = dict(
                    count=observed,
                    denominator=denominator,
                    rate=str(rate) if rate is not None else UNKNOWN,
                )
                if rate is None:
                    if quality_status != "Failure":
                        quality_status = UNKNOWN
                elif rate > floor or rate > baseline:
                    quality_status = "Failure"
        other = {k: UNKNOWN for k in COMPONENTS}
        if components is not None:
            if set(components) - set(COMPONENTS):
                raise ValueError("Unexpected TCA component.")
            other.update({k: format(amount(v), "f") for k, v in components.items()})
        total = UNKNOWN
        if cost != UNKNOWN and all(v != UNKNOWN for v in other.values()):
            total = format(
                money_sum(iter([amount(cost), *(amount(v) for v in other.values())])), "f"
            )
        totals = []
        for root in roots:
            attempts = [r for r in calls if r["root"] == root]
            if all(r["id"] in completions and completions[r["id"]]["tokens"] for r in attempts):
                totals.append(sum(completions[r["id"]]["tokens"]["total_tokens"] for r in attempts))
        spread = batch_spread(totals, batch, len(roots))
        by_capability = capability_usage(calls, completions, outputs, reviews, unresolved, prices)
        alerts = [r for r in records if r["kind"] == "alert" and begin <= r["at"] < finish]
        return dict(
            schema=SCHEMA,
            period=dict(start=start, end=end, as_of=as_of, basis="call-time UTC [start,end)"),
            coverage="incomplete"
            if unknown or unjoined or unjoined_reviews
            else "recorded-ledger-only",
            coverage_gaps=[
                "Historical calls and independent resident accounting are not financially joined.",
                "Supplied price/billing/quality evidence is not verified by this software.",
            ],
            cohort=reference(json.dumps(sorted(roots))),
            calls=len(calls),
            retries=sum(r["retry"] > 0 for r in calls),
            failures=sum(completions.get(r["id"], {}).get("outcome") != "returned" for r in calls),
            unknown_liabilities=unknown,
            owned_alerts=[
                dict(owner=r["owner"], reason=r["reason"], route=r["route"]) for r in alerts
            ],
            tokens_per_proposal=dict(
                measured=len(totals),
                missing=len(roots) - len(totals),
                minimum=min(totals) if totals else UNKNOWN,
                maximum=max(totals) if totals else UNKNOWN,
                mean=str(Decimal(sum(totals)) / len(totals)) if totals else UNKNOWN,
                evidence_label=spread.pop("evidence_label"),
                **spread,
            ),
            by_capability=by_capability,
            tariff_basis=tariff_basis({prices[r["price"]]["synthetic"] for r in calls}),
            unjoined_outputs=unjoined,
            unjoined_reviews=unjoined_reviews,
            accepted_proposals=accepted,
            denominator="human-accepted eligible proposal outputs in call-time cohort",
            token_cost=cost,
            projected_token_charge=format(projected, "f") if projected is not None else UNKNOWN,
            cost_per_accepted_proposal=ratio,
            cost_per_accepted_outcome=cost_per_accepted_outcome(
                price_retrieved=[prices[r["price"]].get("retrieved") for r in calls],
                financial_source=bill["id"] if bill else None,
                reconciliation=status,
                token_cost=cost,
                accepted=accepted,
                quality_status=quality_status,
            ),
            reconciliation=status,
            variance_fraction=variance,
            currency=next(iter(currencies)) if len(currencies) == 1 else UNKNOWN,
            financial_source=bill["id"] if bill else None,
            evidence_label=(
                "synthetic"
                if (bill and bill["synthetic"])
                or any(prices[r["price"]]["synthetic"] for r in calls)
                else "supplied-unverified"
            ),
            other_tca_components=other,
            total_cost_of_ai=total,
            quality=measures,
            quality_status=quality_status,
            quality_qualified_cost=ratio if quality_status == "Pass" else UNKNOWN,
            capacity_hours=format(amount(capacity_hours), "f")
            if capacity_hours is not None
            else UNKNOWN,
            capacity_classification="capacity, not cash; Finance-booked destination not supplied",
            cash_value=UNKNOWN,
        )
