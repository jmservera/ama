"""Bounded demo release records for the retained legacy AI tasks (issue #2600).

The records bind to the versions the running build would dispatch with and are written only
through `assistant_release.record`, so the admission check, the live OQ-017 approval rules and the
superseding of earlier records all still apply. Live admission needs a named human approver and
approval id: this module never supplies defaults for them and never records a decision on anyone's
behalf.
"""

import copy
from datetime import UTC, datetime
from typing import Any

from . import ai_registry, rai_release
from . import assistant_release as rel

TASKS = ("priority", "funding_draft", "briefing", "read_document")
MAX_DAYS = 14
CALL_LIMIT = 200
TOKEN_LIMIT = 1_000_000
ROLE = "Retrofit Programme Manager"


def _body(
    task: str, ai: Any, approved_by: str, approval_id: str, now: float, days: int
) -> dict[str, Any]:
    spec = ai_registry.get(task)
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
        task=f"legacy:{task}",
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
    days: int = 7,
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
