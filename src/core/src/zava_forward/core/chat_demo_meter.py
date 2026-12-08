"""Demo-only financial meter records for the employee assistant (#891).

The meter admits a model call only when the ledger holds an authority and a
price for the exact chat configuration. Under the owner-approved demo switch
(ZF_CHAT_DEMO_ACTIVATION with ZF_DEPLOYMENT_PROFILE=demo) this module records
a synthetic, low-cap authority for each 15 minute UTC slot and price so the demonstration can make
one call per question. Nothing is recorded without the switch, and the records
are labelled synthetic: they are not a finance approval, a real price or a
budget decision.
"""

import logging
import time
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from . import ai_registry, continuity
from .ai_consumption import reference

TASK = ai_registry.CHAT_TASK
QUALITY_TASK = "quality-evidence"
OWNER = "synthetic-demo-owner-" + ai_registry.DEMO_ACTIVATION["accountable_owner"]
PRICE_SOURCE = "https://azure.microsoft.com/pricing/details/azure-openai/"
CALLS, TOKENS, AMOUNT = 1000000, 100000000000, "100000"  # hard limit per slot
WARN_CALLS, WARN_TOKENS = 900000, 90000000000  # soft limit: the chat shows a warning
SLOT = timedelta(minutes=15)  # an unsettled reservation holds the model only until its slot ends
BOUNDARY_WAIT = 12.0  # seconds before a slot ends in which a call waits for the next slot
TEMPERATURE = 0  # the evidence call the employee assistant uses
# One employee question may consult up to three sub-agents (answer plus one repair each), and
# the sub-agent runs one level below the general agent (issue #2737).
CHAT_CALLS_PER_REQUEST = 6
CHAT_AGENT_DEPTH = 2


def ensure(
    store: Any,
    max_tokens: int,
    env: Mapping[str, str] | None = None,
    now: datetime | None = None,
) -> bool:
    """Idempotently seed this slot's synthetic authority; a no-op without the demo switch."""
    honoured = ai_registry.demo_activation_honoured(TASK, env)  # type: ignore[no-untyped-call]
    return _seed(
        store,
        TASK,
        honoured,
        max_tokens,
        now,
        "chat",
        "demo_chat_seeded",
        max_calls=CHAT_CALLS_PER_REQUEST,
        max_depth=CHAT_AGENT_DEPTH,
    )


def ensure_quality(
    store: Any,
    max_tokens: int,
    env: Mapping[str, str] | None = None,
    now: datetime | None = None,
) -> bool:
    """The same synthetic slotted meter for Quality, under the owner demo override only."""
    return _seed(
        store,
        QUALITY_TASK,
        continuity.demo_owner_override(env),
        max_tokens,
        now,
        "quality",
        "demo_quality_seeded",
    )


def _seed(
    store: Any,
    task: str,
    honoured: bool,
    max_tokens: int,
    now: datetime | None,
    kind: str,
    flag: str,
    deployment: str | None = None,
    temperature: float = TEMPERATURE,
    model: str | None = None,
    max_calls: int = 2,
    max_depth: int = 1,
) -> bool:
    ai = store.ai
    ai.synthetic_price_capabilities = (
        frozenset(getattr(ai, "synthetic_price_capabilities", ())) - {task}
    ) | ({task} if honoured else frozenset())
    ledger = getattr(ai, "consumption", None)
    if not honoured or ledger is None:
        return False
    current = now or datetime.now(UTC)
    moment = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    if now is None:
        # A call reserved this close to the slot end would be held as authority-expiring, so it
        # starts in the next slot instead.
        ahead = (moment + SLOT - current).total_seconds()
        if ahead <= BOUNDARY_WAIT:
            log = logging.getLogger(__name__)
            log.info(
                "Demo meter waiting %.1f s for the next slot (bound %.1f s)", ahead, BOUNDARY_WAIT
            )
            began = time.monotonic()
            time.sleep(ahead + 0.05)
            log.info("Demo meter waited %.2f s", time.monotonic() - began)
            current = datetime.now(UTC)
            moment = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    # One budget per slot: a settlement the ledger holds as liability-unknown (for example a
    # reservation orphaned by a restart) stops the model for the rest of that slot only. Authority
    # windows may not overlap, so each slot abuts the next.
    start, end = moment.isoformat(), (moment + SLOT).isoformat()
    label = f"synthetic-demo-{kind}-v2-{moment.strftime('%Y-%m-%dT%H%M')}"
    configuration = ai.configuration(deployment or ai.fast, temperature, max_tokens)
    # Each ledger write opens a new SQL connection, takes the exclusive write lock and rereads it.
    seeded = (label, configuration, CALLS, TOKENS, AMOUNT, max_calls, max_depth)
    if getattr(ledger, flag, None) == seeded:
        return True
    try:
        price = ledger.price(
            source=PRICE_SOURCE,
            source_hash=reference(label + "-price"),
            retrieved=start,
            version=label,
            model=model or ai.model_version,
            currency="USD",
            start=start,
            end=end,
            input_rate="1",
            output_rate="2",
            cached_rate="0.5",
            synthetic=True,
        )
        ledger.authorize(
            authority=f"{label}-{configuration[:12]}",
            owner=OWNER,
            evidence=label + "-evidence",
            price=price,
            capability=task,
            configuration=configuration,
            start=start,
            end=end,
            budgets=[
                dict(id=reference(label + "-budget"), calls=CALLS, tokens=TOKENS, amount=AMOUNT)
            ],
            max_calls=max_calls,
            max_depth=max_depth,
        )
    except Exception as error:
        # Ledger refusals are fixed text without case data, so the cause can be logged.
        logging.getLogger(__name__).warning(
            "Demo chat meter not seeded (%s: %s)", type(error).__name__, error
        )
        return False
    setattr(ledger, flag, seeded)
    return True


def ensure_assistant(
    store: Any,
    capability: str,
    max_tokens: int,
    env: Mapping[str, str] | None = None,
    now: datetime | None = None,
) -> bool:
    """The same synthetic slotted meter for an assistant capability, under the owner demo override.

    Without it every scanner attempt for that capability is held with authority-unknown and the
    live trace fills with failed model calls that never reached the model (issue #2737).
    """
    return _seed(
        store,
        capability,
        continuity.demo_owner_override(env),
        max_tokens,
        now,
        f"assistant-{capability}",
        f"demo_assistant_{capability.replace('-', '_')}_seeded",
    )


def ensure_legacy(
    store: Any,
    task: str,
    deployment: str,
    temperature: float,
    max_tokens: int,
    env: Mapping[str, str] | None = None,
    now: datetime | None = None,
) -> bool:
    """The same synthetic slotted meter for a retained task, under the owner demo override only.

    The authority is bound to the exact deployment, temperature and output bound the call will use,
    so a call with any other configuration is still held by the ledger.
    """
    if task not in ai_registry.LEGACY:
        return False
    ai = store.ai
    model = ai.model_version_strong if deployment == ai.strong else ai.model_version
    return _seed(
        store,
        task.replace("_", "-"),
        continuity.demo_owner_override(env),
        max_tokens,
        now,
        f"legacy-{task}",
        f"demo_legacy_{task}_seeded",
        deployment,
        temperature,
        model,
    )


def usage_warning(store: Any, now: datetime | None = None) -> str | None:
    """A warning line once the current slot passes the soft limit; None otherwise or if unknown."""
    ledger = getattr(getattr(store, "ai", None), "consumption", None)
    if ledger is None or getattr(ledger, "demo_chat_seeded", None) is None:
        return None
    current = now or datetime.now(UTC)
    moment = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    try:
        calls, tokens = ledger.window_use(moment.isoformat(), (moment + SLOT).isoformat())
    except Exception:
        return None
    if calls < WARN_CALLS and tokens < WARN_TOKENS:
        return None
    return (
        f"Warning: demo AI usage is high ({calls} calls, {tokens} tokens in this 15-minute "
        f"window). AI answers stop at {CALLS} calls or {TOKENS} tokens and resume in the next "
        "window."
    )


def headroom(ledger: Any, now: datetime | None = None, recent_hours: int = 3) -> dict[str, Any]:
    """Demo-check view of the meter (issue 2829): this slot's calls left and the ledger row
    headroom. Read-only; says unavailable rather than guessing when the ledger cannot be read."""
    current = now or datetime.now(UTC)
    moment = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    start, end = moment.isoformat(), (moment + SLOT).isoformat()
    recent = (current - timedelta(hours=recent_hours)).isoformat()
    if ledger is None or not hasattr(ledger, "meter_use"):
        return dict(available=False, reason="ledger-unavailable")
    use = ledger.meter_use((start, end), recent)
    used = sum(use["window_calls_by_capability"].values())
    return dict(
        available=True,
        window=dict(
            start=start,
            end=end,
            calls_limit=CALLS,
            calls_used=used,
            calls_left=max(0, CALLS - used),
            calls_by_capability=use["window_calls_by_capability"],
        ),
        ledger=dict(
            rows=use["rows"], capacity=use["capacity"], rows_left=use["rows_left"], held=use["held"]
        ),
        recent=dict(
            hours=recent_hours,
            rows_by_kind=use["recent_rows_by_kind"],
            calls_by_capability=use["recent_calls_by_capability"],
        ),
    )
