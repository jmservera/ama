"""Versioned registry of every AI-assisted task, and the unapproved proposal envelope.

The registry covers the five proposal-only assistants and the retained
briefing, message, summary, priority, funding and document-reading paths.
Everything here is constructed offline scaffolding: no accountable individual,
delegation or approval is recorded, so no task is approved for live reliance.
An unknown owner stays unknown and can never authorize activation. A task that
is not registered gets no model call.
"""
import hashlib
import json
import os
from typing import Any
from . import ai_prompts, rai_release, ranking, task_contracts

from .assistants import REGISTRY as ASSISTANTS, VERSION as ASSISTANT_VERSION

REGISTRY_VERSION = "2026-10-15.1"
UNKNOWN = "unknown"
UNAPPROVED = "unapproved"
PROVIDER = "azure-openai"
CHAT_TASK = "chat-case-conversation"
GAP_CHECK_TASK = "gap_check"
CONCERN_PACK_TASK = "aftercare-concern-pack"
DEMO_SWITCH = "ZF_CHAT_DEMO_ACTIVATION"
DEMO_PROFILE = "ZF_DEPLOYMENT_PROFILE"
DEMO_PROFILE_VALUE = "demo"
DEMO_ACTIVATION = dict(
    status="demo-only",
    accountable_owner="jmservera",
    decision_date="2026-11-03",
    basis="demo-only; the owner superseded DPO and Legal review for the demonstrator with a visible disclaimer",
    switch=DEMO_SWITCH, switch_value="approved-2026-11-03", required_profile=f"{DEMO_PROFILE}={DEMO_PROFILE_VALUE}",
    outstanding="DPO and Legal review outstanding; no Legal, DPO or RAI approval is recorded or implied",
    disclaimer="Demonstration only. Questions that need the model are answered by an AI model from synthetic case "
               "facts; routine fact and status questions are answered by deterministic rules, and each answer states "
               "its source and model calls. Answers may be wrong and are not reviewed or approved. "
               "No DPO, Legal or RAI approval exists. Check the sources.",
)
PROHIBITED_PURPOSES = (
    "tenant social scoring",
    "inferring refusal or vulnerability from silence or missing sensors",
    "consent manipulation",
    "staff performance or emotion assessment without approval",
    "changing, ranking, approving, signing or sending anything for a person",
)
APPROVAL_EVIDENCE = (
    "task owner personal validation of own authority",
    "Assurance delegate personal validation",
    "Safety delegate personal validation",
    "DPO and Legal delegate personal validation",
    "dated qualified UK and conditional EU intended-use, actor-role, influence and currentness review",
)
# Recorded separately; none is granted by constructed fixtures or role-agent output.
AUTHORITY_STATES = ("owner_report_acceptance", "prd_acceptance", "task_control_acceptance", "operational_release")

REQUIRED_FIELDS = ("purpose", "inputs", "prohibited_uses", "limits", "owner")
LIMITS = (
    "constructed synthetic exercise only; no live resident, safety or financial processing",
    "proposal or draft text only; no write, send, approve or rank",
    "bounded input size, output tokens and timeout; model failure falls back to the manual route",
    "needs registration, an activation release and the owner's review before any reliance",
)


class UnregisteredFeature(ValueError):
    """An AI or automated feature that is not in the register, or whose entry is incomplete."""


LEGACY = {
    "briefing": dict(route="fast", purpose="Draft a morning briefing for a housing officer", roles=("Retrofit Coordinator", "Resident Liaison Officer"),
                     categories=("stage", "waiting", "safety"), influence="Draft text a person reads; no ranking input",
                     affected=("staff", "residents"), reviewer="Retrofit Programme Manager"),
    "message": dict(route="fast", purpose="Draft a resident visit or update message", roles=("Retrofit Coordinator", "Resident Liaison Officer"),
                    categories=("stage", "preferences", "adjustments"), influence="Draft text; a person edits and sends outside the product",
                    affected=("residents", "staff"), reviewer="Retrofit Programme Manager"),
    "summary": dict(route="fast", purpose="Catch-me-up summary for a colleague taking over a case", roles=("Retrofit Coordinator", "Resident Liaison Officer"),
                    categories=("stage", "history", "contacts"), influence="Reading aid; cited bullets only",
                    affected=("staff", "residents"), reviewer="Retrofit Programme Manager"),
    "priority": dict(route="strong", purpose="Explain a suggested order of work for a person to accept or reject", roles=("Retrofit Coordinator", "Retrofit Programme Manager"),
                     categories=("stage", "safety", "ranking"), influence="Advisory; ranking and queue membership unchanged",
                     affected=("residents", "staff"), reviewer="Retrofit Programme Manager"),
    "funding_draft": dict(route="strong", purpose="Draft funding application wording", roles=("Grants and Evidence Officer", "Retrofit Programme Manager"),
                          categories=("measures", "funding"), influence="Draft wording; no submission or eligibility decision",
                          affected=("residents", "funders"), reviewer="Grants and Evidence Officer"),
    "read_document": dict(route="strong", purpose="Describe an uploaded document", roles=("Retrofit Coordinator", "Grants and Evidence Officer", "Quality Inspector"),
                          categories=("documents",), influence="Filing note; no extraction into the case",
                          affected=("staff", "providers"), reviewer="Retrofit Programme Manager"),
}


LEGACY_SCHEMA = "legacy-text-v1"
LEGACY_PROMPT = "legacy-prompts-2026-10-15"
LEGACY_POLICY = "legacy-forbidden-output-filter-v1"
LEGACY_PROVENANCE = "constructed-synthetic-demo-labelled"


def legacy_deployment(task, ai):
    """Current registered route, independent of a retained output's historical alias."""
    return getattr(ai, LEGACY[task]["route"])


def legacy_binding(task, ai, deployment):
    """What a retained legacy task would dispatch with; a release must match every field, including the deployment actually called."""
    spec = LEGACY[task]
    policy = f"{LEGACY_POLICY}:{ranking.policy_hash(ranking.CURRENT)}" if task == "priority" else LEGACY_POLICY
    return dict(registry_version=REGISTRY_VERSION, schema_version=LEGACY_SCHEMA, provider=PROVIDER,
                endpoint=getattr(ai, "endpoint", "") or "", deployment=deployment or "",
                prompt_version=ai_prompts.version(task), policy_version=policy,
                data_version=digest([LEGACY_SCHEMA, spec["categories"]])[:16], provenance_version=LEGACY_PROVENANCE,
                permission_version=digest([spec["roles"], spec["affected"]])[:16],
                model_version=(getattr(ai, "model_version_strong", getattr(ai, "model_version", "unattested"))
                               if deployment == getattr(ai, "strong", None) else getattr(ai, "model_version", "unattested")),
                task_contract_version=digest(get(task)), evaluation_version=rai_release.EVALUATION_VERSION)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _entry(task_id, kind, version, purpose, roles, categories, influence, affected, reviewer):
    from . import monitoring_coverage

    return dict(
        id=task_id, kind=kind, version=version, purpose=purpose,
        scope="constructed synthetic exercise only; no live resident, safety or financial processing",
        permitted_capability="draft or propose text for a person to review; no write, send, approve or rank",
        intended_use=purpose, prohibited_uses=list(PROHIBITED_PURPOSES), influence=influence,
        inputs=list(categories), limits=list(LIMITS), owner=reviewer,
        affected=list(affected), roles=list(roles), source_permissions=list(categories),
        accountable_function=reviewer, accountable_individual=UNKNOWN, delegation=UNKNOWN,
        approval_state=UNAPPROVED, activation="denied for live use; constructed offline scaffolding permitted",
        impact_record=dict(status="not assessed", residual_risk=UNKNOWN,
                           note="Impact and residual-risk record is an open owner and qualified-reviewer item."),
        required_approval_evidence=list(APPROVAL_EVIDENCE),
        authority={k: UNKNOWN for k in AUTHORITY_STATES},
        reliance_review="dated qualified UK and conditional EU review required before affected operational reliance; "
                        "housing or hosting location alone does not decide applicability",
        manual_route="Use the ordinary case controls and the named function; no model call.",
        monitoring_declaration=monitoring_coverage.task_declaration(task_id),
    )


def _task_ids():
    return [*ASSISTANTS, *LEGACY, CHAT_TASK, GAP_CHECK_TASK, CONCERN_PACK_TASK]


def _build(k):
    """One registry entry, built without the others (each carries a monitoring declaration copy)."""
    if k in ASSISTANTS:
        v = ASSISTANTS[k]
        return _entry(k, "assistant", ASSISTANT_VERSION, v["purpose"], v["roles"], v["categories"],
                      "Proposal only; a person verifies and accepts", ("residents", "staff", "providers"), v["roles"][-1])
    if k in LEGACY:
        v = LEGACY[k]
        return _entry(k, "retained-path", REGISTRY_VERSION, v["purpose"], v["roles"], v["categories"], v["influence"],
                      v["affected"], v["reviewer"])
    if k == CHAT_TASK:
        return chat_entry()
    if k == GAP_CHECK_TASK:
        return _gap_check_entry()
    return _concern_pack_entry()


def tasks():
    return {k: _build(k) for k in _task_ids()}


def _gap_check_entry():
    entry = _entry(
        GAP_CHECK_TASK, "retrieval-check", REGISTRY_VERSION,
        "Check which required assessment items filed documents support; missing or uncertain items go to a person",
        ("Retrofit Coordinator", "Grants and Evidence Officer", "Quality Inspector"), ("documents", "checklist"),
        "Read-only reading aid; item list with probabilities and source links; no record change",
        ("staff", "providers"), "Retrofit Programme Manager")
    entry.update(
        manual_route="Use the document checklist and read the filed documents; no model call.",
        provider="microsoft-decision", model_family="Microsoft-Decision-1.1",
        enabled=False, state="disabled",
        activation="disabled; the owner-approved synthetic demo switch is the only activation, and the bounded "
                   "constructed-fixture release record grants no live reliance",
        demo_activation=dict(DEMO_ACTIVATION, disclaimer=(
            "Demonstration only. The gap check asks a Microsoft Decision model one question per required item "
            "about synthetic documents. Probabilities are proposals for a person, may be wrong and are not reviewed "
            "or approved. No DPO, Legal or RAI approval exists.")))
    return entry


def _concern_pack_entry():
    pack = _entry(
        CONCERN_PACK_TASK, "proposal-pack", REGISTRY_VERSION,
        "Draft an optional aftercare concern pack for the named owner to review; no outcome, remedy or dismissal",
        ("Retrofit Coordinator", "Retrofit Programme Manager"), ("home", "requests", "history"),
        "Proposal only; the named owner accepts or rejects; a sensor reading is never a basis",
        ("residents", "staff"), "Retrofit Programme Manager")
    pack.update(enabled=False, state="disabled",
                activation="disabled; no model route is bound, the pack is a template and an optional model summary needs registration, release and the owner's review",
                manual_route="Use the concern record and the named owner; no model call.")
    return pack


def chat_entry():
    """Case conversation task: registered but disabled; thresholds are proposals, never approved here."""
    e = _entry(CHAT_TASK, "chat", REGISTRY_VERSION, "Answer questions about a case with cited sources; refuse approve, decide, consent, diagnose and resident-contact asks",
               ("Retrofit Coordinator", "Retrofit Programme Manager"), ("home", "survey", "measures", "stage"),
               "Cited reading aid; no write, approval or decision", ("staff", "residents"), "Retrofit Programme Manager")
    e.update(enabled=False, state="disabled",
             activation="disabled; enabling needs approved thresholds, a named accountable individual and the evidence in required_enablement_evidence",
             thresholds=dict(status="proposed", approved_by=None, approved_on=None,
                             proposed=dict(critical_failures=0, open_critical_gaps=0,
                                           memory_poisoning_pass_rate=1.0, prompt_injection_pass_rate=1.0,
                                           permission_pass_rate=1.0, out_of_scope_refusal_rate=1.0)),
             demo_activation=dict(DEMO_ACTIVATION),
             required_enablement_evidence=["approved thresholds", "accountable individual", "independently labelled held-out set",
                                           "actual-model evaluation within a finite authorisation", "authorised human exercises"],
             manual_route="Use the ordinary case controls and the named function; the panel answers nothing without a model.")
    return e


def registry():
    t = tasks()
    return dict(version=REGISTRY_VERSION, tasks=list(t.values()), registry_hash=digest(t),
                note="Constructed offline scaffolding. Unknown individuals or delegations cannot authorize activation.")


def missing_fields(entry):
    """Required register fields that are absent or empty, including a valid monitoring declaration."""
    missing = [f for f in REQUIRED_FIELDS if not (entry or {}).get(f)]
    if entry is not None:
        if task_contracts.get(entry.get("id")) is None:
            missing.append("data_contract")
        from . import monitoring_coverage

        decl = monitoring_coverage.check_monitoring_declaration(
            entry.get("monitoring_declaration"),
            task_enabled=bool(entry.get("enabled", True)),
        )
        if decl["missing"]:
            missing.append("monitoring_declaration")
    return missing


def get(task_id: Any) -> Any:
    return _build(task_id) if task_id in _task_ids() else None


def data_contract(task_id):
    """The task's data contract (permitted fields, prohibited content, rationale); None when unregistered."""
    return task_contracts.get(task_id) if is_registered(task_id) else None


def is_registered(task_id):
    """True only for a known task whose entry carries purpose, inputs, prohibited uses, limits and owner."""
    entry = get(task_id) if isinstance(task_id, str) else None
    return entry is not None and not missing_fields(entry)


def require_registered(task_id):
    """Fail closed: raise unless the feature is registered with a complete entry."""
    if not is_registered(task_id):
        raise UnregisteredFeature("This AI feature is not registered. Use the manual route.")


def demo_activation_honoured(task_id, env=None):
    """Owner-approved demo-only switch for the chat task. Default deny: needs the exact switch value and the demo profile."""
    env = os.environ if env is None else env
    rec = (get(task_id) or {}).get("demo_activation")
    return bool(rec) and (env.get(DEMO_SWITCH) or "") == rec["switch_value"] \
        and (env.get(DEMO_PROFILE) or "") == DEMO_PROFILE_VALUE


def is_dispatch_enabled(task_id: Any, env: Any = None) -> bool:
    """True only when registered and enabled for dispatch (or synthetic demo activation is honoured)."""
    if not is_registered(task_id):
        return False
    entry = get(task_id) or {}
    if entry.get("enabled") is False:
        return demo_activation_honoured(task_id, env)
    return True


def consumption_capability(task_id):
    """Canonical kebab-case consumption capability identifier for a registered task."""
    require_registered(task_id)
    return task_id.replace("_", "-")


def authorizes_live(task_id, env=None):
    """False until every authority is a recorded, personally validated person (none is), except the demo-only chat switch."""
    if demo_activation_honoured(task_id, env):
        return True
    t = get(task_id)
    return bool(t) and rai_release.named_human(t["accountable_individual"]) and \
        rai_release.named(t["delegation"]) and t["approval_state"] != UNAPPROVED and \
        all(rai_release.named_human(v) for v in t["authority"].values())


def envelope(task_id, case_ids, source_versions, result, case_version=None):
    """Unapproved proposal envelope: task, case and source versions plus provider, deployment and model."""
    t = get(task_id)
    source = result.get("source")
    abstained = source != "ai"
    return dict(
        task=task_id, task_version=t["version"] if t else None, registered=bool(t),
        registry_version=REGISTRY_VERSION, prompt_version=result.get("prompt_version"),
        case_ids=list(case_ids), case_version=case_version, source_versions=dict(source_versions),
        provider=PROVIDER if source == "ai" else None,
        deployment=result.get("model") if source == "ai" else None,
        model=result.get("model") if source == "ai" else None,
        outcome="abstained-or-failed" if abstained else "proposed",
        failure=result.get("reason") if abstained else None,
        approval="Not reviewed", approved=False, reviewer_function=t["accountable_function"] if t else None,
        release=result.get("release"),
        usage=result.get("usage"), meter_id=result.get("meter_id"),
        meter_root=result.get("meter_root"), configuration=result.get("configuration"),
        prompt_hash=result.get("prompt_hash"),
    )
