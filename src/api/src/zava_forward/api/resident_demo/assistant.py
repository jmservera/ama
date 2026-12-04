"""Optional Azure topic-selector adapter. No runtime auto-enablement or credential discovery."""

import json
import os
import re
import time
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime

from zava_forward.core import telemetry
from zava_forward.core.ai_consumption import usage as valid_usage
from zava_forward.core.resident_assistant import AssistantUnavailable, Topic

EXPIRES = datetime(2026, 11, 1, tzinfo=UTC).timestamp()
EXPIRY_ENV = "ZF_DEMO_EXPIRES_AT"
MAX_REPLY = 4096
MAX_PROMPT_BYTES = 512
MAX_OUTPUT_TOKENS = 16
TIMEOUT_SECONDS = 5


def expires_at(env: Mapping[str, str] | None = None) -> float:
    """Expiry from ZF_DEMO_EXPIRES_AT (explicit UTC); unset or invalid keeps the closed default."""
    return _configured_expiry(env) or EXPIRES


def expiry_configured(env: Mapping[str, str] | None = None) -> bool:
    """True when ZF_DEMO_EXPIRES_AT holds a valid explicit UTC timestamp."""
    return _configured_expiry(env) is not None


def _configured_expiry(env: Mapping[str, str] | None) -> float | None:
    raw = (os.environ if env is None else env).get(EXPIRY_ENV, "").strip()
    try:
        moment = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    offset = moment.utcoffset()
    if offset is None or offset.total_seconds() != 0:
        return None
    return moment.timestamp()


@dataclass(frozen=True)
class RequestEnvelope:
    """Host reserves the tariff's conservative cost for this exact bounded request."""

    prompt: str
    max_output_tokens: int = MAX_OUTPUT_TOKENS


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: object,
        code: int,
        msg: str,
        headers: object,
        newurl: str,
    ) -> None:
        return None


def _post(url: str, payload: bytes, token: str) -> bytes:
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.build_opener(_NoRedirect()).open(
        request, timeout=TIMEOUT_SECONDS
    ) as response:
        body: bytes = response.read(MAX_REPLY + 1)
        return body


class AzureTopicProvider:
    """Disabled by default, requiring explicit host-supplied identity and durable budget control.

    The reservation callback must atomically reserve a reviewed upper-bound cost for
    RequestEnvelope across all workers/restarts under the USD 4 inference allocation.
    Never refund failed/ambiguous attempts automatically. No production ledger is supplied here.
    """

    ai = True

    def __init__(
        self,
        endpoint: str,
        deployment: str,
        *,
        enabled: bool = False,
        token: Callable[[], str] | None = None,
        reserve: Callable[[RequestEnvelope], bool] | None = None,
        record_usage: Callable[[dict[str, int | None] | None], None] | None = None,
        record_call: Callable[[str, dict[str, int | None] | None, object], None] | None = None,
        transport: Callable[[str, bytes, str], bytes] = _post,
        clock: Callable[[], float] = time.time,
    ) -> None:
        if not re.fullmatch(r"https://[a-z0-9][a-z0-9-]{0,62}\.openai\.azure\.com", endpoint):
            raise ValueError("Use a reviewed HTTPS Azure OpenAI endpoint.")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", deployment):
            raise ValueError("Use a valid deployment name.")
        self.url = (
            f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version=2024-10-21"
        )
        self.deployment = deployment
        self.enabled, self.token, self.reserve = enabled, token, reserve
        self.record_usage, self.record_call = record_usage, record_call
        self.transport, self.clock = transport, clock

    def select(self, topic: Topic) -> Topic:
        with telemetry.operation("invoke_workflow", capability="resident-assistant"):
            return self._select(topic)

    def _select(self, topic: Topic) -> Topic:
        if not isinstance(topic, Topic):
            raise AssistantUnavailable("invalid_topic")
        if (
            not self.enabled
            or self.clock() >= expires_at()
            or self.token is None
            or self.reserve is None
        ):
            raise AssistantUnavailable("not_activated")
        envelope = RequestEnvelope(
            f"Return only this exact topic word, without punctuation: {topic.value}"
        )
        if len(envelope.prompt.encode("ascii")) > MAX_PROMPT_BYTES:
            raise AssistantUnavailable("prompt_limit")
        try:
            if not self.reserve(envelope):
                raise AssistantUnavailable("budget_unavailable")
            try:
                token = self.token()
            except Exception:
                self._close("provider-unavailable")
                raise
            if not token or "\r" in token or "\n" in token:
                self._close("provider-unavailable")
                raise AssistantUnavailable("credential_unavailable")
            if self.clock() >= expires_at():
                self._close("provider-unavailable")
                raise AssistantUnavailable("expired")
            payload = json.dumps(
                {
                    "messages": [{"role": "user", "content": envelope.prompt}],
                    "max_tokens": envelope.max_output_tokens,
                    "n": 1,
                    "stream": False,
                }
            ).encode("ascii")
            with telemetry.operation("chat") as observation:
                try:
                    raw = self.transport(self.url, payload, token)
                except Exception as error:
                    self._close(
                        "timeout" if isinstance(error, TimeoutError) else "provider-unavailable"
                    )
                    raise
                if len(raw) > MAX_REPLY:
                    self._close("returned")
                    raise AssistantUnavailable("reply_limit")
                try:
                    body = json.loads(raw)
                except ValueError:
                    self._close("returned")
                    raise
                self._record(body)
                self._close("returned", body)
                observation.model_call(
                    "generative",
                    provider="azure-openai",
                    deployment=self.deployment,
                    model=body.get("model") if isinstance(body, dict) else None,
                )
                parsed_usage = valid_usage(body.get("usage")) if isinstance(body, dict) else None
                if parsed_usage is not None:
                    in_tok = parsed_usage.get("prompt_tokens")
                    out_tok = parsed_usage.get("completion_tokens")
                    if (
                        type(in_tok) is int
                        and type(out_tok) is int
                        and 0 <= in_tok <= 10**12
                        and 0 <= out_tok <= 10**12
                    ):
                        observation.usage(in_tok, out_tok)
            choices = body["choices"]
            if (
                len(choices) != 1
                or choices[0]["finish_reason"] != "stop"
                or choices[0]["message"].get("tool_calls")
                or choices[0]["message"]["content"] != topic.value
            ):
                raise AssistantUnavailable("invalid_reply")
        except (
            OSError,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            AttributeError,
        ):
            raise AssistantUnavailable("provider_failed") from None
        return topic

    def _close(self, outcome: str, body: object = None) -> None:
        # Counts and the returned model name only; a hook failure never changes the outcome.
        if self.record_call is None:
            return
        reply = body if isinstance(body, dict) else {}
        try:
            self.record_call(outcome, valid_usage(reply.get("usage")), reply.get("model"))
        except Exception:
            return

    def _record(self, body: object) -> None:
        # Counts only; absent or invalid usage is recorded as unknown (None), and a
        # sink failure never changes the resident outcome or discards the topic.
        if self.record_usage is None:
            return
        counts = valid_usage(body.get("usage")) if isinstance(body, dict) else None
        try:
            self.record_usage(counts)
        except Exception:
            return
