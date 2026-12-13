"""Explicit, content-free OTLP instrumentation; disabled unless configured."""

from __future__ import annotations

import contextvars
import hashlib
import json
import logging
import math
import os
import re
import threading
import time
import traceback
import urllib.error
from collections.abc import Iterable, Iterator, Mapping
from contextlib import AbstractContextManager, contextmanager, nullcontext
from dataclasses import dataclass, field
from importlib.metadata import version
from typing import TYPE_CHECKING, Literal, get_args
from urllib.parse import urlsplit

from .version import __version__

if TYPE_CHECKING:
    from opentelemetry import trace
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.trace import TracerProvider

LOG = logging.getLogger(__name__)
OperationName = Literal[
    "http.server",
    "http.client",
    "messaging.publish",
    "messaging.process",
    "db.transaction",
    "reference.read",
    "invoke_workflow",
    "chat",
]
StageName = Literal[
    "listing.authorize",
    "listing.select",
    "listing.history",
    "listing.prefetch",
    "listing.views",
    "listing.views.authorize",
    "listing.views.snapshot",
    "listing.views.sensors",
    "listing.views.visibility",
    "listing.views.guard",
    "priority.prepare",
    "priority.prepare.visibility",
    "priority.preflight",
    "priority.publish",
    "priority.publish.view",
]
_STAGES = frozenset(get_args(StageName))
CAPABILITIES = frozenset(
    {
        "stock-prioritisation",
        "assessment-preparation",
        "funding-evidence",
        "works-resident-coordination",
        "quality-evidence",
        "employee-assistant",
        "briefing",
        "message",
        "summary",
        "priority",
        "funding-draft",
        "read-document",
        "gap-check",
        "general",
        "resident-assistant",
    }
)
_METHODS = frozenset({"GET", "HEAD", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"})
_TRACEPARENT = re.compile(r"00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})")
_SAFE_CODE = re.compile(r"[a-z0-9_-]{1,48}")
_SAFE_DETAIL = re.compile(r"[A-Za-z0-9_.:-]{1,96}")
_SAFE_CLASS = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,47}")
_SAFE_HEX = re.compile(r"[0-9a-f]{16}|[0-9a-f]{64}")
_SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
_SAFE_REF = re.compile(r"[A-Za-z0-9_.:/-]{1,96}")
_MAX_CONTENT = 4000
_MAX_REFS = 20
_TABLE = re.compile(
    r"\b(?:FROM|JOIN|INTO|UPDATE)\s+\[?(?:dbo\.|\[dbo\]\.)?\[?([A-Za-z_][A-Za-z0-9_]{0,63})", re.I
)
_MAX_TABLES = 16
# The SDK evicts the oldest attribute when a span is full, and the identity keys are the oldest.
MAX_SPAN_ATTRIBUTES = 64
_CURRENT: contextvars.ContextVar[Observation | None] = contextvars.ContextVar(
    "zf_telemetry_observation", default=None
)
_SUPPRESSED: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "zf_telemetry_suppressed", default=False
)
_LOCK = threading.Lock()
_runtime: Runtime | None = None


@dataclass(frozen=True)
class Configuration:
    service: str
    endpoint: str = field(repr=False)
    headers: Mapping[str, str] = field(repr=False)
    environment: str = "local"
    sample_ratio: float = 1.0


class Runtime:
    def __init__(
        self, config: Configuration, traces: TracerProvider, meters: MeterProvider
    ) -> None:
        from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

        self.config, self.traces, self.meters = config, traces, meters
        self.propagator = TraceContextTextMapPropagator()
        self.tracer = traces.get_tracer(__name__, __version__)
        meter = meters.get_meter(__name__, __version__)
        buckets = tuple(0.01 * 2**i for i in range(15))
        self.durations = {
            operation: meter.create_histogram(
                metric,
                unit="s",
                explicit_bucket_boundaries_advisory=buckets,
            )
            for operation, metric in (
                ("http.server", "http.server.request.duration"),
                ("invoke_workflow", "gen_ai.invoke_agent.duration"),
                ("chat", "gen_ai.client.inference.duration"),
            )
        }
        self.tokens = {
            direction: meter.create_counter(
                f"gen_ai.client.inference.usage.{direction}_tokens", unit="{token}"
            )
            for direction in ("input", "output")
        }


def _configuration(service: str, env: Mapping[str, str]) -> Configuration:
    if service not in {
        "zava-forward-api",
        "zava-forward-agents",
        "zava-forward-resident-demo",
    }:
        raise ValueError("Invalid telemetry service.")
    endpoint = env.get("ZF_OTEL_ENDPOINT", "")
    try:
        parsed = urlsplit(endpoint)
        valid = (
            bool(parsed.hostname)
            and bool(parsed.port is None or parsed.port > 0)
            and (
                parsed.scheme == "https"
                or (
                    parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
                )
            )
            and not parsed.username
            and not parsed.password
            and not parsed.query
            and not parsed.fragment
        )
        ratio = float(env.get("ZF_OTEL_SAMPLE_RATIO", "1"))
        headers = json.loads(env.get("ZF_OTEL_HEADERS", "{}"))
    except (ValueError, TypeError):
        raise ValueError("Invalid telemetry configuration.") from None
    environment = env.get("ZF_OTEL_ENVIRONMENT", "local")
    if (
        not valid
        or len(endpoint) > 4096
        or any(ord(c) < 33 or ord(c) > 126 for c in endpoint)
        or not math.isfinite(ratio)
        or not 0 <= ratio <= 1
        or environment not in {"local", "test", "development", "staging", "production"}
        or not isinstance(headers, dict)
        or len(headers) > 16
        or any(
            not isinstance(k, str)
            or not re.fullmatch(r"[A-Za-z0-9-]{1,64}", k)
            or not isinstance(v, str)
            or len(v) > 4096
            or not v
            or v[:1].isspace()
            or any(ord(c) < 32 or ord(c) > 126 for c in v)
            for k, v in headers.items()
        )
    ):
        raise ValueError("Invalid telemetry configuration.")
    return Configuration(service, endpoint.rstrip("/"), headers, environment, ratio)


def initialize(service: str) -> None:
    """Create one owned pipeline; no global SDK auto-instrumentation or detectors."""
    global _runtime
    exporter = os.environ.get("ZF_OTEL_EXPORTER", "none")
    if exporter not in {"none", "otlp"}:
        raise ValueError("Invalid ZF_OTEL_EXPORTER.")
    with _LOCK:
        if exporter == "none":
            if _runtime is not None:
                raise ValueError("Conflicting telemetry initialization.")
            return
        config = _configuration(service, os.environ)
        if _runtime is not None:
            if _runtime.config != config:
                raise ValueError("Conflicting telemetry initialization.")
            return
        from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import SpanLimits, TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.sdk.trace.sampling import ParentBased, TraceIdRatioBased

        from .diagnostic_logging import install_diagnostic_redaction

        install_diagnostic_redaction()
        resource = Resource(
            {
                "service.name": config.service,
                "service.version": __version__,
                "deployment.environment": config.environment,
                "deployment.environment.name": config.environment,
                "telemetry.sdk.name": "opentelemetry",
                "telemetry.sdk.language": "python",
                "telemetry.sdk.version": version("opentelemetry-sdk"),
            }
        )
        meters = MeterProvider(
            resource=resource,
            shutdown_on_exit=False,
            metric_readers=[
                PeriodicExportingMetricReader(
                    OTLPMetricExporter(
                        endpoint=config.endpoint + "/v1/metrics",
                        headers=config.headers,
                        timeout=5,
                    ),
                    export_interval_millis=60000,
                    export_timeout_millis=5000,
                )
            ],
        )
        traces = TracerProvider(
            resource=resource,
            shutdown_on_exit=False,
            sampler=ParentBased(TraceIdRatioBased(config.sample_ratio)),
            span_limits=SpanLimits(max_attributes=MAX_SPAN_ATTRIBUTES, max_events=0, max_links=0),
        )
        traces.add_span_processor(
            BatchSpanProcessor(
                OTLPSpanExporter(
                    endpoint=config.endpoint + "/v1/traces",
                    headers=config.headers,
                    timeout=5,
                ),
                max_queue_size=512,
                max_export_batch_size=128,
                schedule_delay_millis=5000,
                export_timeout_millis=5000,
            )
        )
        _runtime = Runtime(config, traces, meters)
        install_diagnostic_redaction(structured=True)


def shutdown() -> None:
    """Drain outside controlled work with a finite caller wait, then detach."""
    global _runtime
    with _LOCK:
        runtime, _runtime = _runtime, None
    if runtime is None:
        return

    def drain() -> None:
        try:
            runtime.traces.force_flush(timeout_millis=2000)
            runtime.traces.shutdown()
            runtime.meters.shutdown(timeout_millis=5000)
        except Exception:
            LOG.error("Telemetry shutdown failed; pending diagnostics may be lost.")

    thread = threading.Thread(target=drain, daemon=True, name="telemetry-shutdown")
    thread.start()
    thread.join(timeout=5)
    if thread.is_alive():
        LOG.warning("Telemetry shutdown deadline exceeded; pending diagnostics may be lost.")


def valid_traceparent(value: object) -> str | None:
    """Accept bounded W3C version-00 traceparent only, never baggage/tracestate."""
    if value is None:
        return None
    if isinstance(value, str):
        match = _TRACEPARENT.fullmatch(value)
        if match and int(match[1], 16) and int(match[2], 16):
            return value
    LOG.warning("Invalid trace context ignored.")
    return None


@contextmanager
def suppress() -> Iterator[None]:
    """Suppress span and metric export inside in-process synthetic evaluation harnesses."""
    token = _SUPPRESSED.set(True)
    try:
        yield
    finally:
        _SUPPRESSED.reset(token)


def carrier() -> str | None:
    runtime = _runtime
    if runtime is None or _SUPPRESSED.get():
        return None
    values: dict[str, str] = {}
    runtime.propagator.inject(values)
    return valid_traceparent(values.get("traceparent"))


def correlation() -> dict[str, str]:
    if _runtime is None or _SUPPRESSED.get():
        return {}
    from opentelemetry import trace

    current = trace.get_current_span().get_span_context()
    if not current.is_valid:
        return {}
    return {"trace_id": f"{current.trace_id:032x}", "span_id": f"{current.span_id:016x}"}


def resource_attributes() -> dict[str, str]:
    runtime = _runtime
    if runtime is None:
        return {}
    keys = (
        "service.name",
        "service.version",
        "deployment.environment",
        "deployment.environment.name",
        "telemetry.sdk.name",
        "telemetry.sdk.language",
        "telemetry.sdk.version",
    )
    return {
        key: value
        for key in keys
        if isinstance(value := runtime.traces.resource.attributes.get(key), str)
    }


def safe_code(value: object, default: str = "failed") -> str:
    return value if isinstance(value, str) and _SAFE_CODE.fullmatch(value) else default


def failure_detail(outcome: object, reason: object = None) -> str:
    """Span detail for a failed proposal; a finance hold also names its closed hold code."""
    code = safe_code(outcome, "failed")
    if code == "financial-held":
        return f"ProposalFailed:{code}:{safe_code(reason, 'unknown')}"
    return f"ProposalFailed:{code}"


def safe_class_name(exc: BaseException) -> str:
    cls = type(exc).__name__
    return cls if _SAFE_CLASS.fullmatch(cls) else "Exception"


_DRIVER_PREFIX = re.compile(r"(?:Driver|DDBC) Error: |\[[^\]]*\]")
_QUOTED = re.compile(r"'([^']*)'")
_NATIVE = re.compile(r"\((\d{1,6})\)")
_SQLSTATE = re.compile(r"\b([0-9A-Z]{5})\b(?=\])|SQLSTATE[ =:]+([0-9A-Z]{5})")


def _is_db_error(exc: BaseException) -> bool:
    return type(exc).__module__.split(".")[0] in {"mssql_python", "pyodbc"}


def _db_error(exc: BaseException) -> dict[str, object]:
    """Driver error number, state and a sanitized message: identifiers kept, literals dropped."""
    raw = " ".join(str(a) for a in exc.args)[:2000]
    native = _NATIVE.findall(raw)
    state = _SQLSTATE.search(raw)
    text = _DRIVER_PREFIX.sub("", raw)
    text = _QUOTED.sub(
        lambda m: m.group(0) if re.fullmatch(r"[A-Za-z_][\w.]{0,60}", m.group(1)) else "'?'", text
    )
    text = re.sub(r"\((?!\d+\))[^()]*\)", "(?)", text)
    text = re.sub(r"\s+", " ", text).strip()[:300]
    return {
        "db_native_error": int(native[0]) if native else None,
        "db_sqlstate": (state.group(1) or state.group(2)) if state else None,
        "db_error_message": text or None,
    }


def _exception_error(exc: BaseException) -> tuple[str, str]:
    """Derive (metric_reason, bounded_span_detail) without reading arbitrary exception text."""
    safe_cls = safe_class_name(exc)
    if isinstance(exc, TimeoutError):
        return "timeout", "TimeoutError:request_timed_out"
    if isinstance(exc, urllib.error.HTTPError) and 100 <= exc.code <= 599:
        return "error", f"HTTPError:http_{exc.code}"
    if isinstance(exc, PermissionError) or safe_cls == "ChatForbidden":
        return "rejected", f"{safe_cls}:access_denied"
    if isinstance(exc, LookupError) or safe_cls == "ChatNotFound":
        return "rejected", f"{safe_cls}:not_found"
    if safe_cls in {"InputRefused", "DispatchHeld", "SimulationRefused", "DispatchWithdrawn"}:
        code = str(exc) if _SAFE_CODE.fullmatch(str(exc)) else "refused"
        return "rejected", f"{safe_cls}:{code}"
    if safe_cls == "DecisionUnavailable":
        reason = getattr(exc, "reason", "")
        code = reason if isinstance(reason, str) and _SAFE_CODE.fullmatch(reason) else "unavailable"
        return "error", f"DecisionUnavailable:{code}"
    if safe_cls == "ModelUnavailable":
        arg = exc.args[0] if exc.args and isinstance(exc.args[0], str) else ""
        code = arg if _SAFE_CODE.fullmatch(arg) else "unavailable"
        sub = getattr(exc, "reason", None)
        suffix = f":{sub}" if isinstance(sub, str) and _SAFE_CODE.fullmatch(sub) else ""
        return ("timeout" if code == "timeout" else "error"), f"ModelUnavailable:{code}{suffix}"
    if _is_db_error(exc):
        info = _db_error(exc)
        native = info["db_native_error"]
        if native:
            return "error", f"{safe_cls}:sql_{native}"
        # The store raises error 50002 with this text; the driver message carries no number.
        if "could not take the write lock" in str(info["db_error_message"]):
            return "error", f"{safe_cls}:sql_write_lock_timeout"
        return "error", f"{safe_cls}:sql_error"
    if isinstance(exc, ValueError) or safe_cls == "ModelMismatch":
        return "rejected", f"{safe_cls}:validation_failed"
    return "error", f"{safe_cls}:unhandled_exception"


_ANNOTATIONS = {
    "conversation_id": ("id", "gen_ai.conversation.id"),
    "user_hash": ("hex", "enduser.pseudo.id"),
    "user_role": ("code", "zf.user.role"),
    "skill": ("code", "zf.chat.skill"),
    "prompt_id": ("code", "zf.prompt.id"),
    "prompt_version": ("detail", "zf.prompt.version"),
    "prompt_sha256": ("hex", "zf.prompt.sha256"),
    "model": ("detail", "gen_ai.request.model"),
    "response_model": ("detail", "gen_ai.response.model"),
    "provider": ("detail", "zf.model.provider"),
    "deployment": ("detail", "zf.model.deployment"),
    "model_kind": ("code", "zf.model.kind"),
    "answer_origin": ("code", "zf.answer.origin"),
    "outcome": ("code", "zf.outcome"),
    "provider_outcome": ("code", "zf.provider.outcome"),
    "source_count": ("count", "zf.sources.count"),
    "question_hash": ("hex", "zf.question.sha256"),
    "question_chars": ("count", "zf.question.chars"),
    "rows_read": ("count", "zf.db.rows_read"),
    "lock_wait_ms": ("count", "zf.db.lock_wait_ms"),
    "failure_reason": ("code", "zf.failure.reason"),
    "input_tokens": ("count", "gen_ai.usage.input_tokens"),
    "output_tokens": ("count", "gen_ai.usage.output_tokens"),
    "error_branch": ("detail", "zf.error.branch"),
    "exception_type": ("detail", "exception.type"),
    "db_native_error": ("count", "db.response.status_code"),
    "db_sqlstate": ("code5", "zf.db.sqlstate"),
    "db_error_message": ("text", "exception.message"),
    "reference_kind": ("code", "zf.reference.kind"),
    "reference_source": ("id", "zf.reference.source_id"),
    "reference_version": ("count", "zf.reference.version"),
    "reference_ordinal": ("count", "zf.reference.ordinal"),
    "reference_results": ("count", "zf.reference.results"),
    "reference_bytes": ("count", "zf.reference.bytes"),
    "reference_query_chars": ("count", "zf.reference.query_chars"),
    "reference_query_hash": ("hex", "zf.reference.query.sha256"),
}
# Set once on a request, these follow every child span so a trace can be filtered by them.
_INHERITED = frozenset({"conversation_id", "user_hash", "user_role"})
REFERENCE_KINDS = frozenset({"sources", "source", "provision", "document", "search", "grounding"})


def _raising_frame(exc: BaseException) -> str:
    """File, line and function of the deepest frame, never the message."""
    frames = traceback.extract_tb(exc.__traceback__)
    if not frames:
        return "unknown"
    own = [
        f
        for f in frames
        if f"{os.sep}zava_forward{os.sep}" in f.filename and not f.filename.endswith("telemetry.py")
    ]
    last = own[-1] if own else frames[-1]
    where = f"{os.path.basename(last.filename)}:{last.lineno}:{last.name}"
    return where if _SAFE_DETAIL.fullmatch(where) else "unknown"


_GENERATIVE = {
    "ai",
    "generative-grounded",
    "generative_model",
    "generative-demo-unverified",
    "generative_model_unverified",
}
_DECISION_MODEL = {"decision-gap-check", "decision_model"}
_DECISION_RULE = {"decision-rules", "decision-rules-fallback", "reference-rules", "decision_rule"}


def model_kind(source: object) -> str:
    """generative (language model), decision (scored model), rule (fixed logic) or none."""
    if source in _GENERATIVE:
        return "generative"
    if source in _DECISION_MODEL:
        return "decision"
    if source in _DECISION_RULE:
        return "rule"
    return "none"


def annotate_envelope(observation: Observation | None, envelope: object) -> None:
    """Which model answered an agent task and whether it was generative, from the safe envelope."""
    if observation is None or not isinstance(envelope, dict):
        return
    kind = model_kind(envelope.get("source"))
    observation.annotate(outcome=safe_code(envelope.get("outcome"), "unknown"))
    if kind != "none":
        observation.model_call(
            kind,
            provider=envelope.get("provider"),
            deployment=envelope.get("deployment"),
            model=envelope.get("model"),
        )
    else:
        observation.model_call("none")


def current() -> Observation | None:
    """The innermost active operation on this thread, or None when telemetry is off."""
    return None if _SUPPRESSED.get() else _CURRENT.get()


def pseudonym(value: str) -> str:
    """Stable 16-hex user label. It is a hash of the sign-in, not the sign-in itself."""
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()[:16]


def sql_tables(sql: str) -> list[str]:
    return _TABLE.findall(sql[:20000])


def record_sql(sql: str) -> None:
    observation = current()
    if observation is not None and observation.span is not None:
        observation.tables(sql_tables(sql))


def record_rows(count: int) -> None:
    observation = current()
    if observation is not None and observation.span is not None:
        observation.rows(count)


@dataclass
class Observation:
    span: trace.Span | None
    attributes: dict[str, str | int]
    runtime: Runtime | None = field(repr=False)
    _tables: set[str] = field(default_factory=set, repr=False)
    _rows: int = field(default=0, repr=False)
    parent: Observation | None = field(default=None, repr=False)
    context: dict[str, object] = field(default_factory=dict, repr=False)
    _tokens: dict[str, int] = field(default_factory=dict, repr=False)
    _model_kind: str | None = field(default=None, repr=False)

    def _is_agent(self) -> bool:
        return self.attributes.get("gen_ai.operation.name") == "invoke_workflow"

    def fail(self, reason: str = "error", *, detail: str | None = None) -> None:
        error = reason if reason in {"error", "timeout", "cancelled", "rejected"} else "error"
        self.attributes["error.type"] = error
        if self.span is not None:
            from opentelemetry.trace import StatusCode

            safe_detail = detail if detail and _SAFE_DETAIL.fullmatch(detail) else error
            self.span.set_attribute("error.type", error)
            self.span.set_status(StatusCode.ERROR, description=safe_detail)

    def annotate(self, **values: object) -> None:
        """Span-only context for evals and diagnosis: closed keys, bounded values, no free text.

        Metric labels stay untouched.
        """
        if inherit := {k: v for k, v in values.items() if k in _INHERITED}:
            self.context.update(inherit)
        if self.span is None:
            return
        for key, value in values.items():
            name = _ANNOTATIONS.get(key)
            if name is None:
                continue
            kind, attribute = name
            if kind == "code" and isinstance(value, str) and _SAFE_CODE.fullmatch(value):
                self.span.set_attribute(attribute, value)
            elif kind == "detail" and isinstance(value, str) and _SAFE_DETAIL.fullmatch(value):
                self.span.set_attribute(attribute, value)
            elif kind == "id" and isinstance(value, str) and _SAFE_ID.fullmatch(value):
                self.span.set_attribute(attribute, value)
            elif kind == "hex" and isinstance(value, str) and _SAFE_HEX.fullmatch(value):
                self.span.set_attribute(attribute, value)
            elif kind == "code5" and isinstance(value, str) and re.fullmatch(r"[0-9A-Z]{5}", value):
                self.span.set_attribute(attribute, value)
            elif kind == "text" and isinstance(value, str) and 0 < len(value) <= 300:
                self.span.set_attribute(attribute, value)
            elif kind == "count" and type(value) is int and 0 <= value <= 10**9:
                self.span.set_attribute(attribute, value)

    def model_call(
        self,
        kind: str,
        *,
        provider: object = None,
        deployment: object = None,
        model: object = None,
    ) -> None:
        """The one place a span says which model answered and what kind it is.

        Written on this span and on every enclosing agent invocation, so a nested specialist and the
        chat turn that owns it both show it. Request model is the deployment asked for; response
        model is what the provider returned. The agent's provider follows the model call, because
        the invocation span only starts with a default.
        """
        values = dict(
            model_kind=kind,
            provider=provider,
            deployment=deployment,
            model=deployment,
            response_model=model,
        )
        provider_name = self.attributes.get("gen_ai.provider.name")
        node: Observation | None = self
        passed_agent = False
        while node is not None:
            keep = kind in {"none", "rule"} and node._model_kind in {"generative", "decision"}
            # A later rules or no-model reply must not hide a model call the span already recorded.
            if (node is self or node._is_agent() or not passed_agent) and not keep:
                node.annotate(**values)
                node._model_kind = kind
                if node is not self and node._is_agent() and isinstance(provider_name, str):
                    node.attributes["gen_ai.provider.name"] = provider_name
                    if node.span is not None:
                        node.span.set_attribute("gen_ai.provider.name", provider_name)
            passed_agent = passed_agent or node._is_agent()
            node = node.parent

    def sources(self, names: Iterable[str]) -> None:
        """Record which case data was supplied to the model, by name only, never by value."""
        if self.span is None:
            return
        refs = sorted({n for n in names if isinstance(n, str) and _SAFE_REF.fullmatch(n)})
        if refs:
            self.span.set_attribute("zf.sources", refs[:_MAX_REFS])

    def exchange(self, question: str, answer: str) -> None:
        """Attach the redacted question and answer so Foundry can show the conversation turn.

        Off unless ZF_TRACE_CONTENT=1: the caller must pass text that is already masked.
        """
        if self.span is None or os.environ.get("ZF_TRACE_CONTENT") != "1":
            return
        for attribute, role, text in (
            ("gen_ai.input.messages", "user", question),
            ("gen_ai.output.messages", "assistant", answer),
        ):
            message: dict[str, object] = {
                "role": role,
                "parts": [{"type": "text", "content": str(text)[:_MAX_CONTENT]}],
            }
            if role == "assistant":
                message["finish_reason"] = "stop"
            self.span.set_attribute(attribute, json.dumps([message]))

    def tables(self, names: Iterable[str]) -> None:
        """Record the SQL tables touched so far, as a sorted, bounded, identifier-only list."""
        if self.span is None:
            return
        seen = self._tables
        for name in names:
            if isinstance(name, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", name):
                if len(seen) < _MAX_TABLES:
                    seen.add(name.lower())
        if seen:
            ordered = sorted(seen)
            self.span.set_attribute("db.collection.names", ordered)
            # Azure Monitor drops array attributes, so the same list is also a plain string.
            self.span.set_attribute("zf.db.tables", ",".join(ordered))
            if len(ordered) == 1:
                self.span.set_attribute("db.collection.name", ordered[0])

    def reference(
        self,
        kind: str,
        *,
        source_id: object = None,
        version: object = None,
        ordinal: object = None,
        results: object = None,
        size: object = None,
        query: object = None,
    ) -> None:
        """Say which saved reference was read, by identifier and size only, never by content.

        A search query contributes its length and SHA-256, not its words.
        """
        if self.span is None or kind not in REFERENCE_KINDS:
            return
        self.annotate(
            reference_kind=kind,
            reference_source=source_id,
            reference_version=version,
            reference_ordinal=ordinal,
            reference_results=results,
            reference_bytes=size,
        )
        if isinstance(query, str):
            self.annotate(
                reference_query_chars=len(query),
                reference_query_hash=hashlib.sha256(query.encode()).hexdigest(),
            )

    def rows(self, count: int) -> None:
        """Add the rows a statement returned; only the running total reaches the span."""
        if self.span is None or type(count) is not int or count < 0:
            return
        self._rows += count
        self.span.set_attribute("zf.db.rows_read", self._rows)

    def table_names(self) -> list[str]:
        return sorted(self._tables)

    def row_total(self) -> int:
        return self._rows

    def http_status(self, status: int) -> None:
        code = status if 100 <= status <= 599 else 500
        self.attributes["http.response.status_code"] = code
        if self.span is not None:
            self.span.set_attribute("http.response.status_code", code)
        if code >= 500:
            self.fail("error", detail=f"HTTPError:http_{code}")

    def _add_to_agents(self, direction: str, value: int) -> None:
        """Sum the tokens onto every enclosing agent span; the metric counts only the model call."""
        node = self.parent
        while node is not None:
            if node._is_agent() and node.span is not None:
                total = min(node._tokens.get(direction, 0) + value, 10**12)
                node._tokens[direction] = total
                node.span.set_attribute(f"gen_ai.usage.{direction}_tokens", total)
            node = node.parent

    def usage(self, input_tokens: int, output_tokens: int) -> None:
        """Only call after existing consumption validation/settlement succeeds."""
        for direction, value in (("input", input_tokens), ("output", output_tokens)):
            if type(value) is not int or not 0 <= value <= 10**12:
                raise ValueError("Invalid settled telemetry usage.")
            if self.span is not None:
                self.span.set_attribute(f"gen_ai.usage.{direction}_tokens", value)
            self._add_to_agents(direction, value)
            if self.runtime is not None:
                provider = str(self.attributes.get("gen_ai.provider.name", "azure.ai.openai"))
                self.runtime.tokens[direction].add(
                    value,
                    {
                        "gen_ai.operation.name": "chat",
                        "gen_ai.provider.name": provider,
                    },
                )


@contextmanager
def stage(name: StageName) -> Iterator[None]:
    """A span-only timing for one named stage of a request: no metric instrument, no event field."""
    if name not in _STAGES:
        raise ValueError("Invalid telemetry stage.")
    runtime = None if _SUPPRESSED.get() else _runtime
    if runtime is None:
        yield
        return
    from opentelemetry import trace

    with runtime.tracer.start_as_current_span(
        f"stage {name}",
        kind=trace.SpanKind.INTERNAL,
        attributes={"zf.stage": name},
        record_exception=False,
        set_status_on_exception=False,
    ):
        yield


@contextmanager
def operation(
    name: OperationName,
    *,
    parent: str | None = None,
    root: bool = False,
    capability: str | None = None,
    method: str | None = None,
    backend: Literal["servicebus", "other_sql"] = "servicebus",
    provider: Literal["azure.ai.openai", "microsoft.decision"] = "azure.ai.openai",
) -> Iterator[Observation]:
    """Emit only closed operation/attribute vocabularies, with no exception events."""
    kinds = {
        "http.server": "SERVER",
        "http.client": "CLIENT",
        "messaging.publish": "PRODUCER",
        "messaging.process": "CONSUMER",
        "db.transaction": "CLIENT",
        "reference.read": "INTERNAL",
        "invoke_workflow": "INTERNAL",
        "chat": "CLIENT",
    }
    if name not in kinds:
        raise ValueError("Invalid telemetry operation.")
    attributes: dict[str, str | int] = {}
    span_name: str = name
    span_only: dict[str, str] = {}
    if name.startswith("http."):
        verb = method if method in _METHODS else "_OTHER"
        attributes["http.request.method"] = verb
        span_name = str(verb)
    elif name.startswith("messaging."):
        verb = "publish" if name.endswith("publish") else "process"
        attributes.update(
            {
                "messaging.system": backend,
                "messaging.destination.name": "agent-tasks",
                "messaging.operation.type": "send" if verb == "publish" else "process",
            }
        )
        span_name = f"{verb} agent-tasks"
    elif name in {"invoke_workflow", "chat"}:
        attributes["gen_ai.operation.name"] = name
        if provider not in {"azure.ai.openai", "microsoft.decision"}:
            raise ValueError("Invalid telemetry provider.")
        if name == "chat":
            attributes["gen_ai.provider.name"] = provider
        elif capability in CAPABILITIES:
            attributes["gen_ai.agent.name"] = capability
            # Foundry needs native invoke_agent spans; the collector rewrite missed chat spans.
            attributes["gen_ai.provider.name"] = provider
            span_name = f"invoke_agent {capability}"
            span_only = {
                "gen_ai.operation.name": "invoke_agent",
                "gen_ai.agent.id": capability,
            }
    remote = valid_traceparent(parent)
    runtime = None if _SUPPRESSED.get() else _runtime
    span_context: AbstractContextManager[trace.Span | None] = nullcontext(None)
    started = 0.0
    if runtime is not None:
        from opentelemetry import context, trace

        parent_context = context.Context() if root else None
        if remote:
            parent_context = runtime.propagator.extract(
                {"traceparent": remote}, context=context.Context()
            )
        span_context = runtime.tracer.start_as_current_span(
            span_name,
            context=parent_context,
            kind=trace.SpanKind[kinds[name]],
            attributes={**attributes, **span_only},
            record_exception=False,
            set_status_on_exception=False,
        )
        started = time.perf_counter()
    with span_context as span:
        if span is not None and name in {"invoke_workflow", "chat"}:
            ctx = span.get_span_context()
            if ctx.is_valid:
                span.set_attribute("gen_ai.response.id", f"{ctx.span_id:016x}")
        observation = Observation(span, attributes, runtime, parent=_CURRENT.get())
        if observation.parent is not None and observation.parent.context:
            observation.annotate(**observation.parent.context)
        token = _CURRENT.set(observation)
        try:
            yield observation
        except BaseException as exc:
            metric_reason, detail = _exception_error(exc)
            observation.fail(metric_reason, detail=detail)
            observation.annotate(
                exception_type=safe_class_name(exc), error_branch=_raising_frame(exc)
            )
            if _is_db_error(exc):
                observation.annotate(**_db_error(exc))
            raise
        finally:
            _CURRENT.reset(token)
            if span is not None and observation._is_agent() and observation._model_kind is None:
                observation.annotate(model_kind="none")
            if runtime and name in runtime.durations:
                runtime.durations[name].record(time.perf_counter() - started, attributes)
