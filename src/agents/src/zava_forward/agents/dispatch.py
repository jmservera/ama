"""Dispatch half of the proposal-only assistants: the agents worker.

The worker turns a queued task message into a bounded provider call and a result
message. It has no database, blob or Key Vault access (ADR 0001) and cannot
change a case, approve or send anything. Leases, fences, allowance, release
admission, quarantine and human review stay with the API, which validates and
stores the result. Transport adapters (the `agent-tasks` queue and the API
post-back) belong to issue #144; this module defines the ports they implement.
"""

from __future__ import annotations

import contextvars
import json
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

from zava_forward.core import ai_registry, assistants, telemetry
from zava_forward.core.ai_consumption import CallContext, call_context, captured_readings, reference

MAX_MESSAGE_CHARS = 64000
TASK_KEYS = (
    "id",
    "capability",
    "case_id",
    "version",
    "source_signature",
    "fence",
    "owner",
    "snapshot",
)
FAILED_ENVELOPE = {"usage": None, "source": "unverified", "text": None}


Provider = Callable[[str, str, int, int], dict[str, Any]]
"""(system, prompt, max_tokens, timeout) -> raw provider envelope."""


def foundry_provider(ai: Any) -> Provider:
    """Adapt a core `Ai` client; its `evidence` method already returns a durable-safe envelope."""
    return lambda system, prompt, max_tokens, timeout: ai.evidence(
        system, prompt, max_tokens, timeout
    )


@dataclass(frozen=True)
class TaskMessage:
    """A claimed task as the API queues it; only the permitted inert snapshot."""

    task: dict[str, Any]
    max_tokens: int
    timeout: int
    traceparent: str | None = None

    @classmethod
    def from_task(cls, task: dict[str, Any], limits: Any) -> TaskMessage:
        return cls(
            task={k: task[k] for k in TASK_KEYS},
            max_tokens=limits.output_tokens,
            timeout=limits.timeout,
            traceparent=telemetry.valid_traceparent(task.get("traceparent")) or telemetry.carrier(),
        )

    def to_json(self) -> str:
        body = dict(task=self.task, max_tokens=self.max_tokens, timeout=self.timeout)
        if parent := telemetry.valid_traceparent(self.traceparent):
            body["traceparent"] = parent
        return str(assistants.canonical(body))

    @classmethod
    def from_json(cls, text: str) -> TaskMessage:
        if not isinstance(text, str) or len(text) > MAX_MESSAGE_CHARS:
            raise ValueError("Task message exceeds bounds.")
        raw = json.loads(text)
        task = raw["task"]
        if (
            not isinstance(task, dict)
            or set(task) != set(TASK_KEYS)
            or task["capability"] not in assistants.REGISTRY
            or not ai_registry.is_registered(task["capability"])
        ):
            raise ValueError("Malformed task message.")
        max_tokens, timeout = raw["max_tokens"], raw["timeout"]
        if (
            type(max_tokens) is not int
            or type(timeout) is not int
            or not 1 <= timeout <= 120
            or not 1 <= max_tokens <= 65536
        ):
            raise ValueError("Task message bounds are invalid.")
        return cls(
            task=task,
            max_tokens=max_tokens,
            timeout=timeout,
            traceparent=telemetry.valid_traceparent(raw.get("traceparent")),
        )


@dataclass(frozen=True)
class ResultMessage:
    """The worker's result; the API re-validates, re-checks fence and release, and stores it."""

    task_id: str
    fence: int
    owner: str
    envelope: dict[str, Any]
    output: dict[str, Any] | None
    failure: str | None
    traceparent: str | None = None

    def to_json(self) -> str:
        body = dict(
            task_id=self.task_id,
            fence=self.fence,
            owner=self.owner,
            envelope=self.envelope,
            output=self.output,
            failure=self.failure,
        )
        if parent := telemetry.valid_traceparent(self.traceparent):
            body["traceparent"] = parent
        return str(assistants.canonical(body))

    @classmethod
    def from_json(cls, text: str) -> ResultMessage:
        raw = json.loads(text)
        return cls(
            raw["task_id"],
            raw["fence"],
            raw["owner"],
            raw["envelope"],
            raw["output"],
            raw["failure"],
            telemetry.valid_traceparent(raw.get("traceparent")),
        )


class TaskQueue(Protocol):
    def receive(self) -> tuple[str, TaskMessage] | None: ...

    def ack(self, receipt: str) -> None: ...

    def release(self, receipt: str) -> None: ...


class ResultSink(Protocol):
    def post(self, result: ResultMessage) -> None: ...


class InMemoryQueue:
    """Local and test transport. Unacknowledged messages are redelivered."""

    def __init__(self, messages: list[TaskMessage] | None = None) -> None:
        self.pending: list[tuple[str, TaskMessage]] = [
            (str(i), m) for i, m in enumerate(messages or [])
        ]
        self.leased: dict[str, TaskMessage] = {}
        self.acked: list[str] = []

    def receive(self) -> tuple[str, TaskMessage] | None:
        if not self.pending:
            return None
        receipt, message = self.pending.pop(0)
        self.leased[receipt] = message
        return receipt, message

    def ack(self, receipt: str) -> None:
        self.leased.pop(receipt, None)
        self.acked.append(receipt)

    def release(self, receipt: str) -> None:
        message = self.leased.pop(receipt, None)
        if message is not None:
            self.pending.append((receipt, message))


class AgentWorker:
    def __init__(self, provider: Provider, active_calls: int = 2) -> None:
        self.provider = provider
        self.slots = threading.BoundedSemaphore(active_calls)
        self.stop_event = threading.Event()

    def provider_call(
        self, system: str, prompt: str, max_tokens: int, timeout: int
    ) -> dict[str, Any]:
        """One provider call; never raises and always returns an envelope with an outcome."""
        try:
            result = self.provider(system, prompt, max_tokens, timeout)
        except Exception:
            return dict(FAILED_ENVELOPE, outcome="provider-unavailable")
        if not isinstance(result, dict):
            return dict(FAILED_ENVELOPE, outcome="malformed-provider-envelope")
        return result

    def _bounded(
        self,
        system: str,
        prompt: str,
        max_tokens: int,
        timeout: int,
        task: dict[str, Any],
    ) -> dict[str, Any]:
        returned, values = threading.Event(), []

        def call() -> None:
            try:
                context = CallContext(
                    reference(task["id"]),
                    reference(f"{task['id']}:{task['fence']}"),
                    task["capability"],
                    "retrofit-case",
                    reference(task["version"]),
                    reference(
                        assistants.canonical(
                            [
                                system,
                                assistants.REGISTRY[task["capability"]]["purpose"],
                                task["version"],
                            ]
                        )
                    ),
                    retry=max(0, task["fence"] - 1),
                )
                with (
                    call_context(context),
                    captured_readings(assistants.Assistants._captured_sensors(task)),
                ):
                    values.append(self.provider_call(system, prompt, max_tokens, timeout))
            finally:
                # A timed-out physical call keeps its slot until it returns.
                self.slots.release()
                returned.set()

        started = time.perf_counter()
        thread_context = contextvars.copy_context()
        threading.Thread(
            target=thread_context.run, args=(call,), daemon=True, name="agents-provider"
        ).start()
        while not returned.wait(0.1):
            if self.stop_event.is_set() or time.perf_counter() - started >= timeout:
                break
        if returned.is_set() and time.perf_counter() - started <= timeout:
            return values[0]
        return dict(FAILED_ENVELOPE, outcome="timeout")

    def handle(self, message: TaskMessage, limits: Any) -> ResultMessage | None:
        """Run one task; None when no slot is free or the worker is stopping (redeliver)."""
        parent = None if telemetry.correlation() else message.traceparent
        with telemetry.operation(
            "invoke_workflow", parent=parent, capability=message.task["capability"]
        ) as observation:
            result = self._handle(message, limits)
            if result is not None:
                telemetry.annotate_envelope(observation, result.envelope)
            if result is None:
                observation.fail("cancelled", detail="Cancelled:task_claim_lost")
            elif result.failure:
                safe_outcome = telemetry.safe_code(result.envelope.get("outcome"), "failed")
                observation.fail(
                    "timeout" if safe_outcome == "timeout" else "error",
                    detail=f"ProposalFailed:{safe_outcome}",
                )
            return result

    def _handle(self, message: TaskMessage, limits: Any) -> ResultMessage | None:
        task = message.task
        if self.stop_event.is_set() or not self.slots.acquire(blocking=False):
            return None
        refusal = assistants.contract_refusal(task)
        if refusal:
            self.slots.release()
            envelope, output, _ = assistants.shape_result(
                task, dict(FAILED_ENVELOPE, outcome="data-contract-refused"), limits
            )
            return ResultMessage(
                task["id"],
                task["fence"],
                task["owner"],
                envelope,
                output,
                f"{refusal} Manual review required.",
                telemetry.carrier(),
            )
        system, prompt = assistants.build_request(task)
        if len(system) + len(prompt) > limits.input_chars:
            self.slots.release()
            envelope, output, _ = assistants.shape_result(
                task, dict(FAILED_ENVELOPE, outcome="input-too-large"), limits
            )
            failure: str | None = "Input exceeds limit; manual review required."
        else:
            raw = self._bounded(system, prompt, message.max_tokens, message.timeout, task)
            if self.stop_event.is_set() and raw.get("outcome") == "timeout":
                # The drain window ended mid-call: redeliver instead of recording a failure.
                return None
            envelope, output, failure = assistants.shape_result(task, raw, limits)
        return ResultMessage(
            task["id"], task["fence"], task["owner"], envelope, output, failure, telemetry.carrier()
        )


def run_once(queue: TaskQueue, worker: AgentWorker, sink: ResultSink, limits: Any) -> bool:
    """Receive, handle and post one task; acknowledge only after the post succeeds."""
    received = queue.receive()
    if received is None:
        return False
    receipt, message = received
    with telemetry.operation("messaging.process", parent=message.traceparent) as observation:
        handled = _run_received(queue, worker, sink, limits, receipt, message)
        if not handled:
            observation.fail()
        return handled


def _run_received(
    queue: TaskQueue,
    worker: AgentWorker,
    sink: ResultSink,
    limits: Any,
    receipt: str,
    message: TaskMessage,
) -> bool:
    try:
        result = worker.handle(message, limits)
        if result is None:
            queue.release(receipt)
            return False
        sink.post(result)
    except Exception:
        queue.release(receipt)
        return False
    queue.ack(receipt)
    return True


__all__ = [
    "AgentWorker",
    "InMemoryQueue",
    "Provider",
    "ResultMessage",
    "ResultSink",
    "TaskMessage",
    "TaskQueue",
    "foundry_provider",
    "run_once",
]
