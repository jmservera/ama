"""Frozen protocol, benefits register, phase release decisions and guardrail pauses (RULE-019, RULE-020, RULE-024; issue #126).

This records what named people decide. It never decides, signs or releases for
anyone, and an AI assistant has no part in it. Nothing here approves a protocol,
a DPIA, a lawful measurement basis or a release: each is a reference a qualified
person supplies. Fixtures that use it are labelled synthetic demonstration data.

* Protocol: a version is frozen with every required field, then approved by a
  different person with the OD-36 DPIA and lawful measurement-basis references.
  A change is a new version with a reason and needs a new approval.
* Capture gate: Phase 0 pilot or comparison event capture is open only while the
  latest protocol version is approved and the benefits register is approved.
* Benefits register: BG-011 event definitions and the minimum detectable effect
  (MDE). A target is never reported pass or fail when the MDE exceeds it.
* Release decisions: every phase and tranche has a recorded decision with
  requirements, evidence, unresolved issues, named approvers, the AI economics
  report reference and any AI limit breach. A Release that carries a breach
  needs the approvers' decision on it. The report is a reference; no price,
  budget or target is set here and a missing report stays Unknown.
* Guardrail breach: pauses its scope until restart is authorised under the OD-35
  authority and a release decision for that scope. Emergency and statutory
  hazard response continues outside the pause.
"""

import json
import logging
import os
import re
from copy import copy, deepcopy
from datetime import UTC, datetime
from decimal import Decimal

from . import controls as k, gates
from .change_provenance import _actor
from .restart_authority import (
    RULE_024,
    actor_snapshot,
    actors_for_store,
    ensure_distinct_restart_actor,
    reject_automatic_restart,
    validate_restart_authority,
)

MANAGER_ROLES = ("Retrofit Programme Manager", "Programme Support Officer")
BREACH_ROLES = MANAGER_ROLES + ("Quality Inspector", "Building Safety Liaison")
PROTOCOL_FIELDS = (
    ("event_dictionary", "the event dictionary"),
    ("accepted_handover_definition", "the accepted-handover definition"),
    ("clock_pause_rules", "the clock and pause rules"),
    ("cohort_eligibility", "the cohort eligibility"),
    ("entry_cutoff", "the entry cut-off"),
    ("denominators", "the denominators"),
    ("matching_variables", "the matching variables"),
    ("primary_measures", "the primary measures"),
    ("mde", "the minimum detectable effect"),
    ("thresholds", "the thresholds"),
    ("unfinished_case_handling", "the unfinished-case handling"),
    ("exclusions", "the exclusions"),
    ("analysis_code_version", "the analysis code version"),
)
BG011_FIELDS = (
    ("population_denominator", "the accepted-home population and denominator"),
    ("start_event", "the start event"),
    ("stop_event", "the stop event"),
    ("elapsed_statistic", "the elapsed-time statistic"),
    ("comparable_cohort", "the comparable baseline and cohort"),
    ("measurement_window", "the measurement window"),
    ("pause_rules", "the rules for pauses, incomplete cases, withdrawals and exclusions"),
    (
        "effort_roles_tasks",
        "the coordination-hour roles and tasks, including shifted effort and recording cost",
    ),
)
AI_DENOMINATORS = ("per assistant run", "per accepted proposal", "per accepted handover")
CAPACITY_ONLY = "Capacity only, not booked"
BOOKED_DESTINATIONS = (
    "new revenue won",
    "revenue retained",
    "spend removed",
    "spend avoided",
    "capital freed",
)
CAPACITY_KINDS = ("capacity gain", "augmentation", "automation")
BG011_TARGETS = dict(cycle_time=20.0, coordination_hours=25.0)
PHASES = ("Phase 0 capture", "Shadow testing", "Live pilot")
DECISIONS = ("Release", "Withhold")
SCOPE_KINDS = ("home", "work package", "archetype", "workstream")
EMERGENCY_NOTE = "Emergency and statutory hazard response continues outside any pause."
RAI_BASELINE = "1cb398c7b90bec05a5700008a97d0cfac494144a"
RAI_RESIDUALS = (
    "GOVERN-AUDIT-01",
    "GOVERN-AUDIT-02",
    "MAP-01",
    "MAP-02",
    "MAP-04",
    "MEASURE-01",
    "MN-3.2",
    "MN-4.1",
    "MN-4.3",
    "T-RAI-001",
    "T-RAI-002",
)
RAI_UNASSESSED = (
    "GOVERN-AUDIT-04",
    "GOVERN-AUDIT-05",
    "MAP-05",
    "MEASURE-02",
    "MEASURE-03",
    "MEASURE-04",
    "MN-2.3",
    "T-RAI-005",
    "EU-COND-01",
    "EU-COND-02",
    "EU-COND-04",
)
RAI_EU_CONDITIONAL = (
    "EU-COND-01",
    "EU-COND-02",
    "EU-COND-04",
)
RAI_AFFECTED_DISPATCH = "DISABLED until appropriate evidence and qualified approvals exist"
RAI_CONDITIONAL_EU_ASSURANCE = "Applies only after qualified applicability review"
PRD_QUALITY_REVIEW = dict(
    status=(
        "Pending fresh independent PRD quality review "
        "(prior pre-merge resident draft FAIL / Validate BLOCKED / Finalize NOT_EVALUATED)"
    ),
    satisfied=False,
    accepted=False,
    separate_from_report_acceptance=True,
    separate_from_remediation_completion=True,
    report_acceptance_scope="baseline-assessment-and-remediation-planning only",
)
PRD_OWNER_ACCEPTANCE = dict(
    status="Unsigned candidate pending separate human owner acceptance",
    accepted=False,
    separate_from_report_acceptance=True,
    separate_from_remediation_completion=True,
    report_acceptance_scope="baseline-assessment-and-remediation-planning only",
)
RAI_TIERS = (
    "implemented/source-tested",
    "deployed-observed",
    "proposed",
    "insufficient",
    "independent-acceptance",
)
RAI_ASSESSMENT_FIELDS = {
    "source_commit",
    "task_id",
    "task_version",
    "release_version",
    "nonapplicability_reason",
}
RAI_CLAIM_FIELDS = {
    "finding_id",
    "baseline_commit",
    "assessment",
    "evidence_tier",
    "result",
    "references",
    "limitations",
    "decision_maker_status",
    "decision_maker_ref",
    "event_ref",
    "expected_revision",
}


class GovernanceCommittedError(RuntimeError):
    """The governance claim committed; reload before another action."""


def _rai_text(value, field, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"Enter {field} as text from 1 to {limit} characters.")
    return value


def rai_assessment(value):
    """Validate a declared comparison context, not a deployment attestation."""
    if not isinstance(value, dict) or value.keys() != RAI_ASSESSMENT_FIELDS:
        raise ValueError(
            "Supply the exact source, task/version/release or nonapplicability assessment fields."
        )
    source = value["source_commit"]
    if not isinstance(source, str) or re.fullmatch("[0-9a-f]{40}", source) is None:
        raise ValueError("Supply the full lowercase 40-hex assessed source commit.")
    task_fields = ("task_id", "task_version", "release_version")
    if all(value[key] is None for key in task_fields):
        _rai_text(
            value["nonapplicability_reason"],
            "the explicit task/release nonapplicability reason",
            600,
        )
    else:
        for key in task_fields:
            _rai_text(value[key], key, 200)
        if value["nonapplicability_reason"] is not None:
            raise ValueError("Task/release bindings and nonapplicability are mutually exclusive.")
    return deepcopy(value)


def _rai_claim(body):
    if not isinstance(body, dict) or body.keys() != RAI_CLAIM_FIELDS:
        raise ValueError(
            "Supply only the required RAI claim fields; actor, time, approval and closure are server-controlled or unavailable."
        )
    if body["finding_id"] not in RAI_RESIDUALS + RAI_UNASSESSED:
        raise ValueError("Choose one of the 22 baseline findings.")
    if body["baseline_commit"] != RAI_BASELINE:
        raise ValueError("The original RAI baseline is immutable.")
    rai_assessment(body["assessment"])
    if body["evidence_tier"] not in RAI_TIERS:
        raise ValueError("Choose a supported evidence claim tier.")
    for key, limit in (("result", 2000), ("limitations", 2000), ("event_ref", 200)):
        _rai_text(body[key], key, limit)
    refs = body["references"]
    if not isinstance(refs, list) or not 1 <= len(refs) <= 20:
        raise ValueError("Supply 1 to 20 exact source/test/observation references.")
    for ref in refs:
        _rai_text(ref, "each inert evidence reference", 500)
    status = body["decision_maker_status"]
    if status not in ("Unknown", "Unappointed", "Unverified reference"):
        raise ValueError(
            "Decision-maker authority must remain Unknown, Unappointed or an Unverified reference."
        )
    if status == "Unverified reference":
        _rai_text(body["decision_maker_ref"], "the unverified decision-maker reference", 500)
    elif body["decision_maker_ref"] is not None:
        raise ValueError(
            "Unknown or Unappointed decision-makers cannot have an asserted assignment."
        )
    if type(body["expected_revision"]) is not int or body["expected_revision"] < 0:
        raise ValueError("Supply the current nonnegative integer register revision.")
    return deepcopy(body)


def mark_committed(store):
    context = getattr(store.local, "rai_evidence_write", None)
    if context is not None:
        context["persisted"] = True


def _rai_view(governance, assessment):
    context = rai_assessment(assessment) if assessment is not None else None
    history = governance.get("rai_claims", [])
    if not isinstance(history, list):
        raise ValueError("Malformed RAI claim history; reload and investigate the stored register.")
    valid, invalid = [], 0
    for row in history:
        try:
            if not isinstance(row, dict):
                raise ValueError("Malformed claim")
            _rai_claim({key: row.get(key) for key in RAI_CLAIM_FIELDS})
            if (
                row.get("schema") != "rai-evidence-claim/v1"
                or row.get("verification") != "unverified claim"
                or row.get("evidence_class") != "constructed-fixture"
                or type(row.get("revision")) is not int
                or row["revision"] != len(valid) + 1
                or not isinstance(row.get("recorded_by"), dict)
                or not isinstance(row.get("recorded_at"), str)
            ):
                raise ValueError("Malformed provenance")
        except ValueError:
            invalid += 1
        else:
            valid.append(row)
    findings = []
    for fid in RAI_RESIDUALS + RAI_UNASSESSED:
        claims = [r for r in valid if r["finding_id"] == fid]
        current = [
            r
            for r in claims
            if context is not None
            and r["assessment"] == context
            and context["source_commit"] != RAI_BASELINE
        ]
        residual = fid in RAI_RESIDUALS
        conditional_eu = fid in RAI_EU_CONDITIONAL
        findings.append(
            dict(
                finding_id=fid,
                baseline_commit=RAI_BASELINE,
                baseline_status="PARTIAL" if residual else "NOT_ASSESSED",
                baseline_verdict=(
                    "CONFIRMED"
                    if fid in ("T-RAI-001", "T-RAI-002")
                    else "DOWNGRADED"
                    if residual
                    else "UNCHANGED"
                ),
                conditional_eu=conditional_eu,
                applicability_review=(
                    "Required before conditional EU assurance applies"
                    if conditional_eu
                    else "Not conditional EU check"
                ),
                claims=deepcopy(claims),
                current_claims=deepcopy(current),
                historical_claim_count=len(claims) - len(current),
                disposition=current[-1]["evidence_tier"] if current else "insufficient",
                closure="Open",
                acceptance="Unknown",
                evidence_adequacy="Not independently established",
            )
        )
    count = sum(bool(row["current_claims"]) for row in findings) if context is not None else None
    return dict(
        baseline=dict(
            commit=RAI_BASELINE,
            prd_version="0.14.0",
            report_date="2026-10-14",
            report_ref="rai-report-ama-20261014",
            accepted_date="2026-10-15",
            acceptance_scope="baseline-assessment-and-remediation-planning only",
        ),
        current_assessment=deepcopy(context),
        assessment_authority="Caller-declared, not deployment attestation",
        findings=findings,
        revision=len(history),
        history_record_count=len(history),
        invalid_history_count=invalid,
        current_disposition_count=count,
        dispositions_complete=count == 22 and invalid == 0,
        open_count=22,
        acceptance="Unknown",
        prd_quality_review=deepcopy(PRD_QUALITY_REVIEW),
        prd_owner_acceptance=deepcopy(PRD_OWNER_ACCEPTANCE),
        live_use="BLOCKED pending separate qualified evidence and approvals",
        affected_dispatch=RAI_AFFECTED_DISPATCH,
        conditional_eu_assurance=RAI_CONDITIONAL_EU_ASSURANCE,
        note="All supplied evidence is an unverified constructed claim, not acceptance, delegation or closure.",
    )


def target_verdict(target_pct, mde_pct, observed_pct=None):
    """Never a pass or fail when the MDE is missing or larger than the target."""
    if mde_pct is None:
        return dict(
            verdict="Not assessable", reason="The minimum detectable effect is not recorded."
        )
    if mde_pct > target_pct:
        return dict(
            verdict="Interval estimate only",
            reason=f"The MDE ({mde_pct:g}%) exceeds the target ({target_pct:g}%), so report an interval estimate and caveat, not a pass or fail.",
        )
    if observed_pct is None:
        return dict(
            verdict="Awaiting result",
            reason="The pilot can distinguish the target; no result is recorded.",
        )
    return dict(
        verdict="Pass" if observed_pct >= target_pct else "Fail",
        reason="The MDE does not exceed the target.",
    )


def _pct(value, label):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Enter {label} as a percentage.")
    if not 0 < n <= 100:
        raise ValueError(f"Enter {label} as a percentage above 0 and up to 100.")
    return n


UNKNOWN = "Unknown"


def _ai_cost_figures(price, total, accepted):
    """Total Cost of AI and cost per accepted outcome; Unknown, never 0, without a price source, a recorded total or an accepted outcome."""
    total_cost = count = None
    raw_total = "" if total is None else str(total).strip()
    if raw_total:
        if isinstance(total, bool) or not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,6})?", raw_total):
            raise ValueError("Enter the Total Cost of AI as a number or leave it blank.")
        total_cost = Decimal(raw_total)
    raw_accepted = "" if accepted is None else str(accepted).strip()
    if raw_accepted:
        if isinstance(accepted, bool) or not re.fullmatch(r"[0-9]{1,12}", raw_accepted):
            raise ValueError("Enter the accepted-outcome count as a whole number or leave it blank.")
        count = int(raw_accepted)
    priced = bool(price) and total_cost is not None and total_cost > 0
    per_outcome = total_cost / count if priced and count else None
    return dict(total_cost_of_ai=f"{total_cost:f}" if priced else UNKNOWN,
                accepted_outcome_count=count if count else UNKNOWN,
                cost_per_accepted_outcome=f"{per_outcome:.4f}" if per_outcome is not None else UNKNOWN)


def _ai_line_complete(line):
    return isinstance(line, dict) and all(str(line.get(key) or "").strip() for key in ("named_denominator", "quality_floor", "total_cost_of_ai", "cost_per_accepted_outcome"))


def _need_manager(user, what):
    k.require_role(user, MANAGER_ROLES, f"a manager can {what}")


class GovernanceMixin:
    def rai_evidence_record(self, user, body):
        """Append one constructed claim; never accept a finding or release a task."""
        context = dict(persisted=False)
        try:
            return self._rai_evidence_append(user, body, context)
        except GovernanceCommittedError:
            raise
        except BaseException as error:
            if context["persisted"]:
                raise GovernanceCommittedError(
                    "The RAI claim committed, but confirmation failed. Reload and reconcile its event reference before another action."
                ) from error
            raise

    def _rai_evidence_append(self, user, body, context):
        from .store import ConflictError

        supplied = _rai_claim(body)
        with self.lock:
            actor = _actor(self, user)
            _need_manager(actor, "record constructed RAI evidence claims")
            identity = {key: actor.get(key) for key in ("email", "code", "name", "role", "oid")}
            sql = hasattr(self, "db")
            if sql:
                self._touched()
            prior = list(self.local.pending) if sql else []
            validation = getattr(self.local, "change_validation", None) if sql else None
            previous = getattr(self.local, "rai_evidence_write", None) if sql else None
            before = deepcopy(self.data.get("governance"))
            audit_size = (
                None
                if sql
                else (os.path.getsize(self.audit_path) if os.path.exists(self.audit_path) else 0)
            )
            audit_head = None if sql else self.last_hash
            saving = False
            if sql:
                self.local.change_validation = dict(user=deepcopy(user), actor=actor)
                self.local.rai_evidence_write = context
            try:
                g = self.data.get("governance", {})
                if _rai_view(g, None)["invalid_history_count"]:
                    raise ValueError(
                        "Malformed RAI history must be investigated before another append."
                    )
                history = g.get("rai_claims", [])
                for row in history:
                    if row["event_ref"] == supplied["event_ref"]:
                        content = {key: row[key] for key in RAI_CLAIM_FIELDS}
                        content.pop("expected_revision")
                        retry = dict(supplied)
                        retry.pop("expected_revision")
                        if content != retry or row["recorded_by"] != identity:
                            raise ConflictError(
                                "RAI event reference already records a different claim or actor."
                            )
                        return deepcopy(row)
                if supplied["expected_revision"] != len(history):
                    raise ConflictError("RAI register changed. Reload before appending a claim.")
                record = dict(
                    supplied,
                    schema="rai-evidence-claim/v1",
                    revision=len(history) + 1,
                    recorded_by=identity,
                    recorded_at=datetime.now(UTC).isoformat(timespec="microseconds"),
                    evidence_class="constructed-fixture",
                    verification="unverified claim",
                )
                self.data.setdefault("governance", {}).setdefault("rai_claims", []).append(record)
                detail = json.dumps(record, sort_keys=True, separators=(",", ":"))
                saving = True
                if sql:
                    self.audit(actor["email"], "rai_evidence_record", "-", detail)
                    self.save()
                else:
                    self.save()
                    self.audit(actor["email"], "rai_evidence_record", "-", detail)
                context["persisted"] = True
                return deepcopy(record)
            except BaseException as error:
                if sql:
                    # Quarantine before any recovery read can fail or lock exit can flush.
                    self.local.pending[:] = [] if context["persisted"] else prior
                    try:
                        with self.dblock:
                            self._discard(self.local.pending[:])
                    except Exception:
                        error.add_note(
                            "RAI SQL recovery failed; reload to establish the durable outcome."
                        )
                        logging.getLogger(__name__).exception("RAI claim SQL recovery failed")
                elif saving and not context["persisted"]:
                    if before is None:
                        self.data.pop("governance", None)
                    else:
                        self.data["governance"] = before
                    try:
                        if os.path.exists(self.audit_path):
                            with open(self.audit_path, "r+b") as audit:
                                audit.truncate(audit_size)
                        self.last_hash = audit_head
                        from .store import Store

                        Store.save(self)
                    except Exception:
                        error.add_note(
                            "JSON restoration failed; durable outcome unknown. Reload before retrying."
                        )
                        logging.getLogger(__name__).exception("RAI claim JSON restoration failed")
                if context["persisted"]:
                    raise GovernanceCommittedError(
                        "The RAI claim committed, but confirmation failed. Reload and reconcile its event reference before another action."
                    ) from error
                raise
            finally:
                if sql:
                    self.local.change_validation = validation
                    self.local.rai_evidence_write = previous

    def _gov(self):
        g = self.data.setdefault("governance", {})
        g.setdefault("protocol_versions", [])
        g.setdefault("benefits", {})
        g.setdefault("releases", [])
        g.setdefault("breaches", [])
        return g

    @staticmethod
    def _next_id(prefix, items):
        return f"{prefix}-{len(items) + 1}"

    # ---- protocol and benefits register
    def protocol_freeze(self, user, body):
        k.refuse_bulk(body)
        _need_manager(user, "freeze a protocol version")
        fields = {key: k.text(body.get(key), label, 600) for key, label in PROTOCOL_FIELDS}
        with self.lock:
            g = self._gov()
            versions = g["protocol_versions"]
            reason = k.text(
                body.get("reason"), "why this version is needed", 300, required=bool(versions)
            )
            v = dict(
                version=len(versions) + 1,
                fields=fields,
                reason=reason or "First version",
                frozen_by=user["email"],
                frozen_at=k.now(),
                status="Frozen, awaiting approval",
                approval=None,
                synthetic=bool(body.get("synthetic")),
            )
            versions.append(v)
            self.audit(
                user["email"], "protocol_freeze", "-", f"protocol version {v['version']} frozen"
            )
            self.save()
            return v

    def protocol_approve(self, user, body):
        k.refuse_bulk(body)
        _need_manager(user, "approve a protocol version")
        with self.lock:
            versions = self._gov()["protocol_versions"]
            if not versions:
                raise ValueError("Freeze a protocol version first.")
            v = versions[-1]
            if body.get("version") not in (None, v["version"]):
                raise ValueError("Only the latest protocol version can be approved.")
            k.different_person(user, v["frozen_by"], "approve this protocol version")
            if v["approval"]:
                raise ValueError("This protocol version is already approved.")
            v["approval"] = dict(
                by=user["email"],
                at=k.now(),
                dpia_ref=k.text(body.get("dpia_ref"), "the approved OD-36 DPIA reference", 200),
                lawful_basis_ref=k.text(
                    body.get("lawful_basis_ref"),
                    "the lawful measurement-basis decision reference",
                    200,
                ),
            )
            v["status"] = "Approved"
            self.audit(
                user["email"], "protocol_approve", "-", f"protocol version {v['version']} approved"
            )
            self.save()
            return v

    def benefits_record(self, user, body):
        """BG-011 event definitions and the Phase 0 MDE; recording them does not approve them."""
        k.refuse_bulk(body)
        _need_manager(user, "record the benefits register")
        defs = {key: k.text(body.get(key), label, 600) for key, label in BG011_FIELDS}
        mde = dict(
            cycle_time=_pct(body.get("mde_cycle_time_pct"), "the cycle-time MDE"),
            coordination_hours=_pct(
                body.get("mde_coordination_hours_pct"), "the coordination-hours MDE"
            ),
        )
        denominator = body.get("ai_denominator")
        if denominator not in AI_DENOMINATORS:
            raise ValueError("Choose the AI cost denominator: " + ", ".join(AI_DENOMINATORS) + ".")
        price = k.text(body.get("ai_price_source"), "the dated price source", 300, required=False)
        ai_cost = dict(denominator=denominator, named_denominator=denominator, quality_floor=k.text(body.get("ai_quality_floor"), "the quality floor the outcome must clear", 600),
                       cost_components=k.text(body.get("ai_cost_components"), "the Total Cost of AI components beyond token cost", 600),
                       price_source=price or None,
                       cost_status="Priced from the named source" if price else "Unknown: no dated price source is recorded",
                       **_ai_cost_figures(price, body.get("ai_total_cost"), body.get("ai_accepted_outcomes")))
        with self.lock:
            g = self._gov()
            entry = dict(
                goal="BG-011",
                definitions=defs,
                ai_running_cost=ai_cost,
                mde_pct=mde,
                targets_pct=dict(BG011_TARGETS),
                recorded_by=user["email"],
                recorded_at=k.now(),
                status="Recorded, awaiting approval",
                approved_by=None,
                synthetic=bool(body.get("synthetic")),
            )
            g["benefits"]["BG-011"] = entry
            self.audit(
                user["email"],
                "benefits_record",
                "-",
                "BG-011 definitions, MDE and AI running-cost line recorded",
            )
            self.save()
            return entry

    def benefits_approve(self, user, body):
        k.refuse_bulk(body)
        _need_manager(user, "approve the benefits register")
        with self.lock:
            e = self._gov()["benefits"].get("BG-011")
            if not e:
                raise ValueError("Record the BG-011 definitions and MDE first.")
            k.different_person(user, e["recorded_by"], "approve the benefits register")
            e["approved_by"], e["approved_at"], e["status"] = user["email"], k.now(), "Approved"
            self.audit(user["email"], "benefits_approve", "-", "BG-011 register approved")
            self.save()
            return e

    def benefit_verdicts(self, observed=None):
        e = self._gov()["benefits"].get("BG-011")
        if not e:
            return {name: target_verdict(t, None) for name, t in BG011_TARGETS.items()}
        observed = observed or {}
        return {
            name: target_verdict(t, e["mde_pct"][name], observed.get(name))
            for name, t in BG011_TARGETS.items()
        }

    def value_claim_record(self, user, body):
        """A value claim is capacity until Finance confirms one booked destination; recording never books value."""
        k.refuse_bulk(body)
        _need_manager(user, "record a value claim")
        kind = body.get("capacity_kind")
        if kind not in CAPACITY_KINDS:
            raise ValueError("Choose capacity gain, augmentation or automation.")
        claim = dict(
            claim=k.text(body.get("claim"), "the value claim", 400),
            capacity_kind=kind,
            baseline=k.text(body.get("baseline"), "the baseline for this claim", 400),
            status=CAPACITY_ONLY,
            destination=None,
            budget_owner_ref=None,
            recorded_by=user["email"],
            recorded_at=k.now(),
            synthetic=bool(body.get("synthetic")),
        )
        with self.lock:
            claims = self._gov().setdefault("value_claims", [])
            claim["id"] = self._next_id("VC", claims)
            claims.append(claim)
            self.audit(
                user["email"], "value_claim_record", "-", f"{claim['id']} recorded as capacity"
            )
            self.save()
            return claim

    def value_claim_confirm(self, user, body):
        """Records the reference to the budget owner's confirmation; it does not sign for the owner."""
        k.refuse_bulk(body)
        _need_manager(user, "record a booked destination")
        destination = body.get("destination")
        if destination not in BOOKED_DESTINATIONS:
            raise ValueError(
                "Choose one booked destination: " + ", ".join(BOOKED_DESTINATIONS) + "."
            )
        ref = k.text(body.get("budget_owner_ref"), "the budget owner's confirmation reference", 200)
        with self.lock:
            claims = self._gov().setdefault("value_claims", [])
            claim = next((c for c in claims if c["id"] == body.get("id")), None)
            if not claim:
                raise ValueError("Choose a recorded value claim.")
            if claim["status"] != CAPACITY_ONLY:
                raise ValueError(
                    f"{claim['id']} is already {claim['status']}; only a claim that is capacity only can be confirmed."
                )
            k.different_person(user, claim["recorded_by"], "record the booked destination")
            claim.update(
                destination=destination,
                budget_owner_ref=ref,
                status="Booked",
                confirmed_by=user["email"],
                confirmed_at=k.now(),
            )
            self.audit(
                user["email"], "value_claim_confirm", "-", f"{claim['id']} booked as {destination}"
            )
            self.save()
            return claim

    def capture_gate(self):
        """Reasons Phase 0 capture is closed; empty only when protocol, DPIA, lawful basis and benefits register are approved."""
        g = self._gov()
        versions = g["protocol_versions"]
        why = []
        if not versions:
            why.append(
                "No pilot protocol is frozen. Owner: programme manager. Next action: freeze version 1."
            )
        elif not versions[-1]["approval"]:
            why.append(
                f"Protocol version {versions[-1]['version']} is not approved with the DPIA and lawful measurement basis. Owner: programme manager."
            )
        e = g["benefits"].get("BG-011")
        if not e or e["status"] != "Approved":
            why.append("The benefits register (BG-011 definitions and MDE) is not approved. Owner: programme manager.")
        elif not _ai_line_complete(e.get("ai_running_cost")):
            why.append("The benefits register has no AI running-cost line (denominator and quality floor). Owner: programme manager.")
        return why

    def require_capture_open(self):
        why = self.capture_gate()
        if why:
            raise gates.RuleGatedPermissionError("Phase 0 capture is closed. " + " ".join(why), gates.CAPTURE_RULE)

    def guard_case_event(self, c):
        """Capture gate for pilot-cohort cases (c["pilot"]) and pause check for every case; hazard response is deliberately not routed here."""
        if c.get("pilot"):
            self.require_capture_open()
        home = c.get("home") or {}
        from .procurement import ACTIVE

        orders = (self.data.get("procurement") or {}).get("work_orders", [])
        packages = {w["package"] for w in orders if w.get("case_id") == c["id"] and w.get("state") in ACTIVE}
        scopes = [("home", c["id"]), ("home", home.get("address")), ("archetype", home.get("type"))]
        scopes += [("work package", pkg) for pkg in sorted(packages)]
        for kind, scope in scopes:
            if scope:
                self.require_not_paused(kind, scope)

    def pilot_enrol(self, user, body):
        """One-way enrolment into the pilot cohort so the capture gate applies; enrolment is not capture."""
        k.refuse_bulk(body)
        _need_manager(user, "enrol a case in the pilot cohort")
        reason = k.text(body.get("reason"), "why this case joins the pilot cohort", 300)
        with self.lock:
            c = self._case(body.get("case_id"))
            if c.get("pilot"):
                raise ValueError("This case is already enrolled in the pilot cohort.")
            c["pilot"] = True
            c["pilot_enrolment"] = dict(by=user["email"], at=k.now(), reason=reason)
            self.audit(user["email"], "pilot_enrol", c["id"], reason)
            self.save()
            return dict(case_id=c["id"], pilot=True, enrolment=c["pilot_enrolment"])

    # ---- release decisions
    def release_record(self, user, body):
        k.refuse_bulk(body)
        _need_manager(user, "record a release decision")
        scope_kind = body.get("scope_kind")
        if scope_kind not in ("phase", "tranche"):
            raise ValueError("Choose phase or tranche.")
        scope = k.text(body.get("scope"), "the phase or tranche", 120)
        if scope_kind == "phase" and scope not in PHASES:
            raise ValueError("Choose one of the delivery phases.")
        decision = body.get("decision")
        if decision not in DECISIONS:
            raise ValueError("Choose Release or Withhold.")
        approvers = [
            a.strip() for a in (body.get("approvers") or []) if isinstance(a, str) and a.strip()
        ]
        if not approvers:
            raise ValueError("Name at least one approver.")
        rec = dict(
            scope_kind=scope_kind,
            scope=scope,
            decision=decision,
            requirements=k.text(body.get("requirements"), "the applicable requirements", 400),
            evidence=k.text(body.get("evidence"), "the acceptance evidence", 600),
            unresolved=k.text(body.get("unresolved"), "the unresolved issues (or none)", 400),
            envelope_ref=k.text(
                body.get("envelope_ref"), "the approved cost and risk envelope reference", 200
            ),
            approvers=approvers,
            actor=actor_snapshot(user),
            recorded_by=user["email"],
            recorded_at=k.now(),
            synthetic=bool(body.get("synthetic")),
        )
        breach = k.text(
            body.get("economics_limit_breach"), "the AI economics limit breach (or None)", 400
        )
        rec.update(
            economics_report_ref=k.text(
                body.get("economics_report_ref"),
                "the AI economics report reference (or Unknown: no report)",
                200,
            ),
            economics_limit_breach=breach,
        )
        if decision == "Release" and rec["economics_report_ref"].strip().lower() in (
            "unknown",
            "none",
            "n/a",
        ):
            raise ValueError(
                "Release needs an AI economics report reference. With no report, record Withhold."
            )
        if decision == "Release" and breach.strip().lower() not in ("none", "no", "n/a"):
            rec["economics_breach_decision"] = k.text(
                body.get("economics_breach_decision"),
                "the approvers' decision on the AI economics limit breach",
                400,
            )
            approver = k.text(
                body.get("economics_breach_approver"),
                "the approver who decides the AI economics limit breach",
                120,
            )
            proposer = {
                str(user.get("email", "")).strip().lower(),
                str(user.get("name", "")).strip().lower(),
            } - {""}
            if approver not in approvers:
                raise ValueError("The breach decision must be made by one of the named approvers.")
            if approver.lower() in proposer:
                raise ValueError(
                    "The breach decision needs an approver other than the person recording the release."
                )
            rec["economics_breach_approver"] = approver
        if decision == "Release" and scope == "Phase 0 capture":
            self.require_capture_open()
        if (
            decision == "Release"
            and scope in ("Shadow testing", "Live pilot")
            and not self.is_released("Phase 0 capture")
        ):
            raise PermissionError(
                f"{scope} cannot be released until Phase 0 capture is released. Owner: programme manager."
            )
        if decision == "Release" and scope == "Shadow testing":
            rec["shadow_entry_evidence"] = k.text(
                body.get("shadow_entry_evidence"), "the shadow-mode entry evidence", 400
            )
        with self.lock:
            if decision == "Release" and scope == "Phase 0 capture":
                self.require_capture_open()
            if decision == "Release" and scope in ("Shadow testing", "Live pilot") and not self.is_released("Phase 0 capture"):
                raise PermissionError(f"{scope} cannot be released until Phase 0 capture is released. Owner: programme manager.")
            ai_line = (self._gov()["benefits"].get("BG-011") or {}).get("ai_running_cost") or {}
            rec["ai_running_cost"] = {key: ai_line.get(key) or UNKNOWN for key in ("named_denominator", "quality_floor", "total_cost_of_ai", "cost_per_accepted_outcome")}
            rel = self._gov()["releases"]
            rec["id"] = self._next_id("REL", rel)
            rel.append(rec)
            self.audit(user["email"], "release_record", "-", f"{rec['id']} {decision} {scope}")
            self.save()
            return rec

    def is_released(self, scope):
        """The latest decision for the scope governs."""
        last = next((r for r in reversed(self._gov()["releases"]) if r["scope"] == scope), None)
        return bool(last and last["decision"] == "Release")

    def release_gaps(self):
        g = self._gov()
        recorded = {r["scope"] for r in g["releases"]}
        return [p for p in PHASES if p not in recorded]

    # ---- guardrail breach and restart
    def breach_record(self, user, body):
        k.refuse_bulk(body)
        k.require_role(
            user,
            BREACH_ROLES,
            "a manager, quality inspector or building safety liaison can record a guardrail breach",
        )
        scope_kind = body.get("scope_kind")
        if scope_kind not in SCOPE_KINDS:
            raise ValueError("Choose home, work package, archetype or workstream.")
        restart_authority = validate_restart_authority(
            body.get("restart_authority"),
            label="the restart authority (OD-35)",
            limit=200,
            allow_unappointed_default=False,
            disallowed_actors=actors_for_store(self, user),
            authority_error=ValueError,
        )
        rec = dict(
            scope_kind=scope_kind,
            scope=k.text(body.get("scope"), "the affected scope", 120),
            owner=k.text(body.get("owner"), "the owner", 120),
            evidence=k.evidence_text(body.get("evidence"), "the evidence", 600),
            containment=k.evidence_text(body.get("containment"), "the containment", 400),
            resident_impact=k.evidence_text(
                body.get("resident_impact"), "the resident impact", 400
            ),
            remediation=k.evidence_text(body.get("remediation"), "the remediation", 400),
            restart_authority=restart_authority,
            restart_rule=RULE_024,
            automatic_restart=False,
            actor=actor_snapshot(user),
            recorded_by=user["email"],
            recorded_at=k.now(),
            status="Paused",
            restart=None,
            synthetic=bool(body.get("synthetic")),
        )
        with self.lock:
            br = self._gov()["breaches"]
            rec["id"] = self._next_id("BRE", br)
            br.append(rec)
            self.audit(
                user["email"],
                "breach_record",
                "-",
                f"{rec['id']} paused {scope_kind} {rec['scope']}",
            )
            self.save()
            return rec

    def breach_restart(self, user, body):
        k.refuse_bulk(body)
        _need_manager(user, "authorise a restart")
        reject_automatic_restart(body)
        with self.lock:
            g = self._gov()
            b = next((x for x in g["breaches"] if x["id"] == body.get("id")), None)
            if not b:
                raise ValueError("Choose one of the breaches.")
            if b["status"] != "Paused":
                raise ValueError("This breach is not paused.")
            caller_actors = actors_for_store(self, user)
            for caller in caller_actors:
                ensure_distinct_restart_actor(
                    caller,
                    b.get("actor"),
                    b.get("recorded_by"),
                    prior_role_description="recorded the breach",
                )
            rel = next((r for r in g["releases"] if r["id"] == body.get("release_id")), None)
            if not rel or rel["decision"] != "Release" or rel["recorded_at"] < b["recorded_at"]:
                raise PermissionError(
                    "Restart needs a Release decision recorded after the breach. Owner: programme manager."
                )
            rel_email = (rel.get("recorded_by") or "").strip().casefold()
            rel_staff = (
                self.staff.get(rel_email)
                if rel_email and hasattr(self, "staff") and isinstance(self.staff, dict)
                else None
            ) or (
                next(
                    (
                        s
                        for s in self.data.get("staff", ())
                        if (s.get("email") or "").strip().casefold() == rel_email
                    ),
                    None,
                )
                if rel_email
                else None
            )
            for caller in caller_actors:
                ensure_distinct_restart_actor(
                    caller,
                    rel.get("actor"),
                    rel_staff,
                    rel.get("recorded_by"),
                    prior_role_description="recorded the post-breach release decision",
                )
            authority = validate_restart_authority(
                body.get("authority_ref"),
                label="the OD-35 authority reference",
                limit=200,
                allow_unappointed_default=False,
                disallowed_actors=(b.get("actor"), b.get("recorded_by")),
                authority_error=PermissionError,
            )
            try:
                expected_authority = validate_restart_authority(
                    b.get("restart_authority"),
                    label="the restart authority (OD-35)",
                    limit=200,
                    allow_unappointed_default=False,
                    disallowed_actors=(b.get("actor"), b.get("recorded_by")),
                    authority_error=PermissionError,
                )
            except ValueError as err:
                raise PermissionError(
                    "The breach record lacks a valid RULE-024 human restart authority."
                ) from err
            if authority != expected_authority:
                raise PermissionError(
                    "The restart must cite the restart authority named on the breach record (RULE-024)."
                )
            b["restart"] = dict(
                by=user["email"],
                actor=actor_snapshot(user),
                at=k.now(),
                release_id=rel["id"],
                authority_ref=authority,
                restart_rule=RULE_024,
                automatic_restart=False,
                remediation_evidence=k.evidence_text(
                    body.get("remediation_evidence"), "the accepted remediation evidence", 600
                ),
            )
            b["status"] = "Restart authorised"
            self.audit(user["email"], "breach_restart", "-", f"{b['id']} restart authorised")
            self.save()
            return b

    def paused_scopes(self):
        return [
            dict(id=b["id"], scope_kind=b["scope_kind"], scope=b["scope"])
            for b in self._gov()["breaches"]
            if b["status"] == "Paused"
        ]

    def is_paused(self, scope_kind, scope):
        return any(
            p["scope_kind"] == scope_kind and p["scope"] == scope for p in self.paused_scopes()
        )

    def require_not_paused(self, scope_kind, scope):
        if self.is_paused(scope_kind, scope):
            raise gates.RuleGatedPermissionError(f"This {scope_kind} is paused after a guardrail breach until restart is authorised. {EMERGENCY_NOTE}", gates.PAUSE_RULE)

    def governance_view(self, user, assessment=None, *, assistants_service=None):
        from . import rai_control_plane

        with self.lock:
            actor = _actor(self, user)
            _need_manager(actor, "see the governance register")
            detached = copy(self)
            detached.data = dict(self.data, governance=deepcopy(self.data.get("governance", {})))
            g = detached._gov()
            rai = _rai_view(g, assessment)
            payload = dict(
                protocol=g["protocol_versions"],
                benefits=g["benefits"],
                verdicts=detached.benefit_verdicts(),
                value_claims=g.get("value_claims", []),
                releases=g["releases"],
                release_gaps=detached.release_gaps(),
                breaches=g["breaches"],
                paused=detached.paused_scopes(),
                capture_open=not detached.capture_gate(),
                capture_blockers=detached.capture_gate(),
                note=EMERGENCY_NOTE,
                prd_quality_review=deepcopy(PRD_QUALITY_REVIEW),
                prd_owner_acceptance=deepcopy(PRD_OWNER_ACCEPTANCE),
                rai_evidence=rai,
            )
        readiness = rai_control_plane.exercise_acceptance_report(
            self,
            user=actor,
            assistants_service=assistants_service,
        )
        return dict(payload, **readiness)
