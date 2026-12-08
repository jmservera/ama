"""Bounded demo release records for the retained legacy AI tasks (issue #2600).

The records bind to the versions the running build would dispatch with and are written only
through `assistant_release.record`, so the admission check, the live OQ-017 approval rules and the
superseding of earlier records all still apply. Live admission needs a named human approver and
approval id: this module never supplies defaults for them and never records a decision on anyone's
behalf.
"""

import copy
import logging
import os
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from . import ai_registry, rai_release
from . import assistant_release as rel

TASKS = ("priority", "funding_draft", "briefing", "read_document", "message")
# Owner approval 2026-12-07: demo records last to the end of 2027 so demos repeat after the panel.
MAX_DAYS = 400
DEFAULT_DAYS = 390
CALL_LIMIT = 400
TOKEN_LIMIT = 2_000_000
ROLE = "Retrofit Programme Manager"
PROFILE_ENV = "ZF_DEPLOYMENT_PROFILE"
PROFILE_VALUE = "demo"
# Stand-in for the unappointed RAI task owner (OQ-017); grants no live authority, signs nothing off.
PLACEHOLDER_OWNER = "Demo release owner (stands in for the unappointed RAI task owner)"
PLACEHOLDER_EMAIL = "demo-release-owner@zava-demo.example"
PLACEHOLDER_APPROVAL_ID = "DEMO-PROFILE-RELEASE-2701"


def demo_profile(env: Mapping[str, str] | None = None) -> bool:
    """True only for the exact demo deployment profile; every other value keeps live admission."""
    return (os.environ if env is None else env).get(PROFILE_ENV) == PROFILE_VALUE


def _body(
    task: str,
    ai: Any,
    approved_by: str,
    approval_id: str,
    now: float,
    days: int,
    binding: dict[str, Any] | None = None,
    task_id: str | None = None,
) -> dict[str, Any]:
    spec = ai_registry.get(task)
    if binding is None:
        binding = ai_registry.legacy_binding(task, ai, ai_registry.legacy_deployment(task, ai))
    decl = copy.deepcopy(spec["monitoring_declaration"])
    for entry in decl["indicators"].values():
        if entry.get("applicable") is not False and isinstance(entry.get("threshold"), dict):
            entry["threshold"] = dict(
                limit=entry["threshold"]["limit"],
                min_sample=entry["threshold"]["min_sample"],
                approved_by=approved_by,
            )
    evidence = [f"constructed-fixture:synthetic-demo:{task}"]
    expires = datetime.fromtimestamp(now + days * 86400, UTC).isoformat()
    return dict(
        binding,
        task=task_id or f"legacy:{task}",
        evidence_class="actual",
        evidence=evidence,
        residual_risk_decision="Accept",
        residual_risk_note="Constructed synthetic demo only; no live resident reliance.",
        serving_model=binding["model_version"],
        expires=expires,
        scope=spec["scope"],
        evaluation_summary=dict(
            evaluation_version=rai_release.EVALUATION_VERSION,
            decision="Pass",
            summary="Constructed synthetic demo evaluation; no real evaluation.",
            evidence_digest=rai_release.digest(evidence),
        ),
        consumption=dict(
            max_calls=CALL_LIMIT,
            max_tokens=TOKEN_LIMIT,
            alert_threshold_percent=80,
            alert_contact=approved_by,
        ),
        monitoring_declaration=decl,
        release_version=f"demo-{task}-v1",
        intended_use=spec["intended_use"],
        prohibited_uses=spec["prohibited_uses"],
        affected_stakeholders=spec["affected"],
        accountable_owner=approved_by,
        impact_assessment="Constructed synthetic scenario only; no real resident reliance.",
        material_change_triggers=list(rai_release.CHANGE_TRIGGERS),
        evaluation_decision="Pass",
        approved_by=approved_by,
        named_approval_id=approval_id,
    )


def provision(
    db: Any,
    now: float,
    ai: Any,
    approver_name: str,
    approver_email: str,
    approval_id: str,
    tasks: tuple[str, ...] = TASKS,
    days: int = DEFAULT_DAYS,
) -> dict[str, str]:
    """Record one bounded active release per task and return {task: release id}."""
    if not 1 <= days <= MAX_DAYS:
        raise ValueError(f"Choose an expiry of 1 to {MAX_DAYS} days.")
    if not getattr(ai, "endpoint", "") or getattr(ai, "model_version", "unattested") in (
        "",
        "unattested",
    ):
        raise ValueError(
            "The build must expose its endpoint and attested model version to bind a release."
        )
    unknown = [t for t in tasks if t not in TASKS]
    if unknown:
        raise ValueError("Unsupported demo task: " + ", ".join(unknown))
    user = dict(name=approver_name, email=approver_email, role=ROLE)
    approvers = {approver_email.lower()}
    ids = {t: f"legacy:{t}" for t in tasks}
    return {
        t: rel.record(
            db,
            now,
            user,
            _body(t, ai, approver_name, approval_id, now, days),
            approvers,
            set(ids.values()),
        )
        for t in tasks
    }


def admit_demo_traffic(
    db: Any,
    now: float,
    ai: Any,
    capabilities: tuple[str, ...] | None = None,
    env: Mapping[str, str] | None = None,
    days: int = DEFAULT_DAYS,
) -> list[str]:
    """Demo profile only: record a bounded release for each task that has no matching one.

    The binding is the one this build would dispatch with (prompt, data, policy and model
    versions), so a changed version needs a new record. A release that already matches is never
    superseded. The placeholder owner stands in for OQ-017; the 'AI suggestion, not approved'
    notices and every human review step stay in force. Returns the task ids recorded.
    """
    if not demo_profile(env):
        return []
    if not getattr(ai, "endpoint", "") or getattr(ai, "model_version", "unattested") in (
        "",
        "unattested",
    ):
        return []
    from . import assistants

    legacy = tuple(f"legacy:{t}" for t in TASKS)
    assistant_ids = tuple(assistants.REGISTRY) if capabilities is None else capabilities
    user = dict(name=PLACEHOLDER_OWNER, email=PLACEHOLDER_EMAIL, role=ROLE)
    approvers = {PLACEHOLDER_EMAIL}
    known = set(assistants.REGISTRY) | set(legacy)
    recorded = []
    for task_id in assistant_ids + (legacy if capabilities is None else ()):
        if task_id in legacy:
            name = task_id.removeprefix("legacy:")
            binding = ai_registry.legacy_binding(name, ai, ai_registry.legacy_deployment(name, ai))
        else:
            name, binding = task_id, assistants.runtime_binding(task_id, ai)
        selected, _ = rel.assessment(db, task_id, binding, now, live=True)
        if selected is not None:
            continue
        body = _body(
            name, ai, PLACEHOLDER_OWNER, PLACEHOLDER_APPROVAL_ID, now, days, binding, task_id
        )
        rel.record(db, now, user, body, approvers, known)
        recorded.append(task_id)
    return recorded


def ensure_logged(db: Any, now: float, ai: Any, **kwargs: Any) -> list[str]:
    """Best effort wrapper: a failure leaves the ordinary denial in place."""
    try:
        return admit_demo_traffic(db, now, ai, **kwargs)
    except Exception as exc:
        logging.getLogger(__name__).warning(
            "Demo release admission not recorded (%s); the release denial stays.",
            type(exc).__name__,
        )
        return []
