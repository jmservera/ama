"""HTTP server: sign-in, JSON API and static front end. Binds to loopback."""

import base64
import binascii
import json
import logging
import math
import os
import secrets
import sys
import threading
import time
import traceback
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from zava_forward.core.container_hardening import (
    ContainerHardeningError,
    enforce_from_env,
    prepare_private_scratch,
)
from zava_forward.core.diagnostic_logging import install_diagnostic_redaction
from zava_forward.core import (
    ai_consumption,
    ai_registry,
    chat_demo_meter,
    controls,
    form_export,
    form_review,
    forms,
    heldout_eval,
    profile,
    tokenomics_comparison,
)

from zava_forward.core import identity, list_export, projection, quality, ranking, taskqueues

from zava_forward.core import (
    data_protection,
    exception_register,
    lawstore,
    rulecards,
    rule_engine,
    staff_intake,
)
from zava_forward.api import (
    auth,
    build_info,
    eval_report_cache,
    plain_language,
    sensor_badges,
    simulator_admin,
    welcome,
)
from zava_forward.api.workbench import navigation
from zava_forward.api.listener import NonBlockingAcceptMixin
from zava_forward.agents.chat import AI_SUSPENDED, CHAT_MAX_TOKENS, ChatModel
from zava_forward.agents.dispatch import AgentWorker
from zava_forward.core import sensor_map, sensor_review_draft, simulation_lane, telemetry
from zava_forward.core.ai import Ai, may_carry_captured_readings
from zava_forward.core.assistants import Assistants
from zava_forward.core.forecast_reads import ForecastTimeout
from zava_forward.core.reference_grounding import document_references
from zava_forward.core.chat_isolation import DEMO_DISCLAIMER, ChatForbidden, ChatIsolation
from zava_forward.core.chat_privacy import ChatNotApproved, WARNING as CHAT_WARNING
from zava_forward.core.chat_panel import (
    ChatPanel,
    chat_skills,
    TASK as CHAT_TASK,
    MAX_INPUT_CHARS,
    MAX_HISTORY_CHARS,
    MAX_THREAD_TURNS,
    all_role_limits,
    role_limits,
    AGENT_DEPTH,
    MEMORY_CAPS,
    CALLS_PER_REQUEST,
    CALLS_PER_REQUEST_BASIS,
)
from zava_forward.core.regulatory_chat import RegulatoryChat, TASK as REGULATORY_TASK
from zava_forward.core.regulatory_output_guard import (
    ADVISORY_REVIEW_TEXT,
    GuardTelemetry,
    inspect_regulatory_output,
    merge_guard_statuses,
)
from zava_forward.agents import regulatory_chat
from zava_forward.core.source_monitor import dated_card, watch_summary
from zava_forward.core.chatthreads import ChatNotFound
from zava_forward.core.doc_analysis import DocAnalysis
from zava_forward.core.documents import DocumentStoreError
from zava_forward.core.ranking_publication import ArchiveStorageError
from zava_forward.core.factory import open_store
from zava_forward.core.mssqlstore import driver_sqlstate, is_link_busy, is_write_lock_busy
from zava_forward.api.timecapture import TimeCapture
from zava_forward.api.static_assets import StaticAssets
from zava_forward.core.store import MANAGER_ROLES, ConflictError, GateError, Store
from zava_forward.core.aftercare_intake import AftercareService
from zava_forward.core.aftercare_store import DocumentStateStore
from zava_forward.core.synthetic import sensor_scenarios

WEB = Path(__file__).resolve().parent / "web"
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webp": "image/webp",
}
OSM_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_ATTRIBUTION = (
    '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
)
SECURITY = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Cache-Control": "no-store",
    "Strict-Transport-Security": "max-age=31536000",
}


HELD_EXPORT_FILENAME = "held-form-draft-export.json"


def held_download_enabled(provider_name, env=None):
    """Default-OFF, synthetic-demo-only Held draft download. The switch is an operator attestation, not a data check."""
    env = os.environ if env is None else env
    return (
        (env.get("ZF_FORM_HELD_DOWNLOAD") or "") == "synthetic-demo-only"
        and (env.get("ZF_DEPLOYMENT_PROFILE") or "") == "demo"
        and provider_name != "trusted-proxy"
    )


def saved_export_ids_are_text(saved):
    """A saved copy whose field ids are not text cannot be compared; the core answers it as Invalid."""
    fields = saved.get("fields")
    return not isinstance(fields, list) or all(
        isinstance(row, dict) and isinstance(row.get("field_id"), str) for row in fields
    )


def chat_admission(store):
    """Synthetic privacy references cannot authorize a conversational model call."""
    if not ai_registry.authorizes_live(CHAT_TASK) or store.ai.gate is None:
        return "activation-not-approved"
    if ai_registry.demo_activation_honoured(CHAT_TASK):
        # Demo-only: the SQL release record covers retained legacy tasks and always denies the chat task; suspension still applies.
        chat_demo_meter.ensure(store, CHAT_MAX_TOKENS)
        return AI_SUSPENDED if store.continuity_block(CHAT_TASK) else None
    return store.release_block(CHAT_TASK, store.ai.fast) or (
        AI_SUSPENDED if store.continuity_block(CHAT_TASK) else None
    )


def ai_observability_url(env: Mapping[str, str] | None = None) -> str | None:
    """Optional Azure Application Insights portal link for staff; only a plain https URL is ever shown."""
    env = os.environ if env is None else env
    url = (env.get("ZF_AI_OBSERVABILITY_URL") or "").strip()
    parts = urlparse(url)
    return (
        url
        if parts.scheme == "https" and parts.netloc and not parts.username and not parts.password
        else None
    )


def tile_config(env=None):
    """Map tile provider from ZF_TILE_URL. Production never falls back to the public OSM servers."""
    env = os.environ if env is None else env
    url = (env.get("ZF_TILE_URL") or "").strip()
    if not url:
        if env.get("ZF_ENV") == "production":
            return dict(url=None, attribution="", host=None)
        return dict(url=OSM_URL, attribution=OSM_ATTRIBUTION, host="https://tile.openstreetmap.org")
    parts = urlparse(
        url.replace("{s}", "a").replace("{z}", "0").replace("{x}", "0").replace("{y}", "0")
    )
    if parts.scheme != "https" or not parts.netloc:
        sys.exit(
            "ZF_TILE_URL must be an https URL such as https://tiles.example.org/{z}/{x}/{y}.png"
        )
    return dict(
        url=url, attribution=env.get("ZF_TILE_ATTRIBUTION", ""), host=f"https://{parts.netloc}"
    )


class App:
    def __init__(self, store, password=None, timecap=None, provider=None, law=None):
        self.store = store
        from zava_forward.core.reference_grounding import ReferenceGrounding

        from zava_forward.core.page_embeddings import from_law

        references = ReferenceGrounding(law, pages=from_law(law))
        self.time = timecap or TimeCapture(store)
        self.tiles = tile_config()
        self.resident_site = welcome.resident_site_url()
        self.csp = (
            "default-src 'self'; img-src 'self' data: blob:"
            + (f" {self.tiles['host']}" if self.tiles["host"] else "")
            + "; frame-ancestors 'none'"
        )
        self.provider = provider or auth.make_provider(store, password or secrets.token_urlsafe(9))

        # The provider call is agents code; the API composes it in process until the queue transport (#144) replaces it.
        def fenced(*args):
            ai = store.ai  # Resolved once: the object checked is the object called.
            if ai_consumption.CAPTURED_READINGS.get() and not may_carry_captured_readings(ai):
                raise ai_consumption.DispatchWithdrawn("captured-readings-transmission-unavailable")
            return ai.evidence(*args)

        self.guard_telemetry = GuardTelemetry()
        self.assistants = Assistants(
            store,
            provider=AgentWorker(fenced).provider_call,
            transport=lambda: store.ai,
            guard_telemetry=self.guard_telemetry,
            references=references,
        )
        self.doc_analysis = DocAnalysis(store)
        self.chat = ChatIsolation(store)
        self.chat.sensors = self.assistants.sensors
        self.chat.alerts = self.chat_alert_rows
        self.panel = ChatPanel(
            self.chat,
            ChatModel(
                AgentWorker(lambda *args: store.ai.evidence(*args)),
                admission=lambda: chat_admission(store),
            ),
            guard_telemetry=self.guard_telemetry,
            references=references,
        )
        self.simulation, self.simulation_reason = None, "not-configured"
        try:
            self.simulation = simulation_lane.Lane.open(
                os.environ, working=(getattr(store, "db_path", ""),)
            )
        except simulation_lane.Unavailable as error:
            self.simulation_reason = error.code
        self.law = law
        self.references = references
        # Constructed synthetic allowlist only: never homes=None and never live case binding.
        scenarios = sensor_scenarios.retrofit_exercise_scenarios()
        scenario_homes = sorted({str(x["rows"][0]["home_id"]) for x in scenarios})
        self.aftercare = AftercareService(
            DocumentStateStore(store),
            homes=scenario_homes,
            cohort=scenario_homes,
            scenarios=scenarios,
        )
        self.regulatory = RegulatoryChat(
            self.chat,
            law,
            regulatory_chat.answer,
            regulatory_chat.purpose,
            regulatory_chat.refusal,
            guard_telemetry=self.guard_telemetry,
        )
        self.law_lock = threading.Lock()
        self.engine = None

    def simulation_state(self, user):
        """Public synthetic lane state for a role that owns the quality assistant; default deny otherwise."""
        self.assistants.authorize_user(user, simulation_lane.CAPABILITY)
        if self.simulation is None:
            return simulation_lane.unavailable_state(self.simulation_reason)
        return self.simulation.state()

    def simulation_admission(self, service):
        """The same operator authority, durable allowance and call slots the ordinary assistants use."""
        capability = simulation_lane.CAPABILITY
        return simulation_lane.Admission(
            hold=lambda: service.dispatch_hold(capability),
            bounds=lambda: (min(600, service.limits.output_tokens), service.limits.timeout),
            begin=lambda chars, call_id: service.begin_call(capability, chars, call_id),
        )

    def simulation_act(self, user, action):
        self.assistants.authorize_user(user, simulation_lane.CAPABILITY)
        lane = self.simulation
        if lane is None:
            return simulation_lane.unavailable_state(self.simulation_reason)
        ai = self.store.ai
        if action == "observe":
            return dict(lane.state(), added=lane.observe())
        if isinstance(ai, Ai):
            ai.simulation_verifier = lane.verify  # trusted composition owns the verifier
        return dict(
            lane.request(ai, self.simulation_admission(self.assistants)),
            proposal_state=lane.state(),
        )

    def rule_engine(self):
        if self.law is None:
            raise ValueError("The law store is not loaded; rule checks are unknown.")
        if self.engine is None:
            self.engine = rule_engine.RuleEngine(self.law)
        return self.engine

    def chat_alert_rows(self, user, case_id):
        """Short scalar alert fields the user may already see on the case, for the assistant context."""
        if self.law is None or not projection.allowed(user, "law"):
            return []
        with self.law_lock:
            data = self.rule_engine().alerts(user, case_id)
        return [
            {
                "result": a.get("result"),
                "noticed": a.get("noticed"),
                "safe_action": a.get("safe_action"),
                "decision_owner": a.get("decision_owner"),
                "due_at": a.get("due_at"),
                "label": "synthetic-demo exercise control, not law" if a.get("exercise") else None,
            }
            for home in data.get("homes", [])
            for a in home["alerts"]
        ]

    def check_case(self, case_id, trigger):
        """Post-commit boundary: checks cannot undo or block human safety intake."""
        try:
            with self.law_lock:
                self.rule_engine().run(self.store, case_id, trigger)
            return {"status": "evaluated", "safe_route": rule_engine.SAFE_ROUTE}
        except Exception:
            logging.getLogger(__name__).exception("Rule evaluation unavailable for %s", case_id)
            return {
                "status": "unknown",
                "error": "Rule checks unavailable; work was saved.",
                "safe_route": rule_engine.SAFE_ROUTE,
            }


LIST_EXPORTS = frozenset(
    {
        "/api/packages.csv",
        "/api/workorders.csv",
        "/api/handoffs.csv",
        "/api/visits.csv",
        "/api/funding.csv",
        "/api/finance.csv",
        "/api/asset/stock-queue.csv",
        "/api/checklists.csv",
        "/api/form-schemas.csv",
    }
)
EXPORT_KINDS = {
    "/api/finance.csv": "finance_queue",
    "/api/asset/stock-queue.csv": "stock_queue",
    "/api/form-schemas.csv": "forms",
    "/api/handoffs/unaccepted.csv": "handoffs",
}


def _parse_max_age_hours(raw):
    if raw in (None, ""):
        return None
    if isinstance(raw, bool):
        raise ValueError("max_age_hours must be a positive number of hours.")
    try:
        limit = float(raw)
    except (TypeError, ValueError):
        raise ValueError("max_age_hours must be a positive number of hours.") from None
    if not math.isfinite(limit) or not 0 < limit < 1e6:
        raise ValueError("max_age_hours must be a positive number of hours.")
    return limit


def _max_age_hours(url):
    """Optional ageing limit shared by handoff JSON and CSV routes; the first value wins, blank means none."""
    raw = parse_qs(url.query, keep_blank_values=True).get("max_age_hours", [None])[0]
    return _parse_max_age_hours(raw)


def concern_export_row(item):
    """Tracking fields of an aftercare concern; the resident's own words and the history stay in the application."""
    keep = (
        "id",
        "home_ref",
        "kind",
        "raised_by",
        "route",
        "channel",
        "recorded_by",
        "next_update",
        "unresolved",
        "overdue",
    )
    return {**{k: item.get(k) for k in keep}, "owner": item["owner"]["label"]}


PROPOSAL_EXPORT_FIELDS = (
    "id",
    "case_id",
    "capability",
    "display_state",
    "state",
    "stale",
    "epoch_current",
    "relied_on",
)


def proposal_export_row(item):
    """State, source freshness and reviewer decision of a proposal; the draft, source snapshot, notes and reviewer names stay in the application."""
    verified = item.get("verification") or {}
    review = item.get("review") or {}
    row = {k: item.get(k) for k in PROPOSAL_EXPORT_FIELDS}
    row["source_state"] = (
        "Source changed since drafted" if item.get("stale") else "Source unchanged"
    )
    row["source_verified"] = bool(verified) and verified.get("signature") == item.get(
        "source_signature"
    )
    row["source_verified_at"] = verified.get("at")
    row["review_decision"] = review.get("action")
    row["reviewed_at"] = review.get("at")
    return row


def all_proposals(read_page, max_pages=200):
    """Every proposal in the caller's scope, following the same page cursor as the screen."""
    rows, after = [], ""
    for _ in range(max_pages):
        page = read_page(after)
        rows.extend(page["proposals"])
        after = page.get("next_after")
        if not after:
            return rows
    raise ValueError("Too many proposals for one file; narrow the list to one case.")


def _guard_prose(
    text: str,
    telemetry: GuardTelemetry,
    *,
    source_status: str | None = None,
    effective_date: str | None = None,
    as_of_date: str | None = None,
    human_rule_activated: bool | None = None,
    active_operational_rule: bool = False,
    source_date: str | None = None,
    retrieval_date: str | None = None,
    provision: str | None = None,
) -> tuple[str, dict]:
    dec = inspect_regulatory_output(
        text,
        status=source_status,
        effective=effective_date or source_date,
        retrieved=retrieval_date,
        as_of=as_of_date,
        human_rule_activated=human_rule_activated,
        active_operational_rule=active_operational_rule,
        provision_id=provision,
        on_violation="rewrite",
        telemetry=telemetry,
    )
    if dec.passed:
        return text, dec.to_status_dict()
    return dec.rewritten_text or ADVISORY_REVIEW_TEXT, dec.to_status_dict()


def _guard_law_sources_payload(listing: dict, telemetry: GuardTelemetry, today: str) -> dict:
    sources_out = []
    all_statuses = []
    for raw in listing.get("sources", []):
        item = dict(raw)
        item_statuses = []
        item["title"], st = _guard_prose(
            str(item.get("title", "")),
            telemetry,
            as_of_date=today,
            source_date=item.get("effective"),
            retrieval_date=item.get("retrieved"),
            provision=item.get("id"),
        )
        item_statuses.append(st)
        caveats_out = []
        for cav in item.get("caveats", []):
            safe_cav, cst = _guard_prose(
                str(cav),
                telemetry,
                as_of_date=today,
                source_date=item.get("effective"),
                retrieval_date=item.get("retrieved"),
                provision=item.get("id"),
            )
            caveats_out.append(safe_cav)
            item_statuses.append(cst)
        item["caveats"] = caveats_out
        merged = merge_guard_statuses(item_statuses)
        item["output_guard"] = merged
        all_statuses.append(merged)
        sources_out.append(item)
    gaps_out = []
    for raw_gap in listing.get("gaps", []):
        gap = dict(raw_gap)
        g_statuses = []
        for field in ("answer", "reason"):
            if isinstance(gap.get(field), str):
                gap[field], gst = _guard_prose(gap[field], telemetry, as_of_date=today)
                g_statuses.append(gst)
        g_merged = merge_guard_statuses(g_statuses)
        gap["output_guard"] = g_merged
        all_statuses.append(g_merged)
        gaps_out.append(gap)
    return dict(
        listing,
        sources=sources_out,
        gaps=gaps_out,
        output_guard=merge_guard_statuses(all_statuses, telemetry=telemetry),
    )


def _guard_law_source_detail(src: dict, telemetry: GuardTelemetry, today: str) -> dict:
    out = dict(src)
    statuses = []
    out["title"], st = _guard_prose(
        str(out.get("title", "")),
        telemetry,
        as_of_date=today,
        source_date=out.get("effective"),
        retrieval_date=out.get("retrieved"),
        provision=out.get("id"),
    )
    statuses.append(st)
    caveats_out = []
    for cav in out.get("caveats", []):
        safe_cav, cst = _guard_prose(
            str(cav),
            telemetry,
            as_of_date=today,
            source_date=out.get("effective"),
            retrieval_date=out.get("retrieved"),
            provision=out.get("id"),
        )
        caveats_out.append(safe_cav)
        statuses.append(cst)
    out["caveats"] = caveats_out
    provs_out = []
    for raw_p in out.get("provisions", []):
        p = dict(raw_p)
        if isinstance(p.get("heading"), str):
            p["heading"], pst = _guard_prose(
                p["heading"],
                telemetry,
                as_of_date=today,
                source_date=out.get("effective"),
                retrieval_date=out.get("retrieved"),
                provision=p.get("id"),
            )
            statuses.append(pst)
        provs_out.append(p)
    out["provisions"] = provs_out
    out["output_guard"] = merge_guard_statuses(statuses, telemetry=telemetry)
    return out


def _guard_law_provision(prov: dict, telemetry: GuardTelemetry, today: str) -> dict:
    out = dict(prov)
    statuses = []
    for field in ("title", "heading"):
        if isinstance(out.get(field), str):
            out[field], st = _guard_prose(
                out[field],
                telemetry,
                as_of_date=today,
                source_date=out.get("effective"),
                retrieval_date=out.get("retrieved"),
                provision=out.get("id"),
            )
            statuses.append(st)
    caveats_out = []
    for cav in out.get("caveats", []):
        safe_cav, cst = _guard_prose(
            str(cav),
            telemetry,
            as_of_date=today,
            source_date=out.get("effective"),
            retrieval_date=out.get("retrieved"),
            provision=out.get("id"),
        )
        caveats_out.append(safe_cav)
        statuses.append(cst)
    out["caveats"] = caveats_out
    out["output_guard"] = merge_guard_statuses(statuses, telemetry=telemetry)
    return out


def _guard_law_document(doc: dict, telemetry: GuardTelemetry, today: str) -> dict:
    from urllib.parse import urlsplit

    from zava_forward.core.reference_grounding import LINK_HOSTS, NOTICE

    out = _guard_law_provision(doc, telemetry, today)
    url = out.get("official_url") or ""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in LINK_HOSTS:
        out["official_url"] = None
    out["notice"] = NOTICE
    return out


def _guard_law_search(found: dict, telemetry: GuardTelemetry, today: str) -> dict:
    out = dict(found)
    statuses = []
    provs_out = []
    for raw_p in out.get("provisions", []):
        guarded_p = _guard_law_provision(raw_p, telemetry, today)
        statuses.append(guarded_p["output_guard"])
        provs_out.append(guarded_p)
    out["provisions"] = provs_out
    gaps_out = []
    for raw_gap in out.get("no_source_held", []):
        gap = dict(raw_gap)
        g_statuses = []
        for field in ("answer", "reason"):
            if isinstance(gap.get(field), str):
                gap[field], gst = _guard_prose(gap[field], telemetry, as_of_date=today)
                g_statuses.append(gst)
        g_merged = merge_guard_statuses(g_statuses)
        gap["output_guard"] = g_merged
        statuses.append(g_merged)
        gaps_out.append(gap)
    out["no_source_held"] = gaps_out
    out["output_guard"] = merge_guard_statuses(statuses, telemetry=telemetry)
    return out


def _guard_rulecard_dict(
    law, card: dict, today: str, telemetry: GuardTelemetry
) -> tuple[dict, dict]:
    out = dated_card(law, card, today) if "source_freshness" not in card else dict(card)
    active_ver = law.rules.is_active(out["card_id"], today)
    cits, elig = rule_engine.citation_eligibility(law, out, today)
    declared_active = out.get("state") == "active" or active_ver == out.get("version")
    legally_eligible = elig == "active"
    human_activated = bool(declared_active and legally_eligible)
    ineligible_status = next(
        (
            str(c.get("status"))
            for c in cits
            if c.get("status") in ("consultation", "future_phase", "historical")
        ),
        "future_phase" if declared_active and not legally_eligible else "in_force",
    )
    eff_date = out.get("effective")
    prov_id = (out.get("provisions") or [out.get("card_id")])[0]
    retrieved = cits[0].get("retrieved") if cits else None
    statuses = []
    for field in ("title", "trigger", "applicability", "clock", "safe_default"):
        if isinstance(out.get(field), str):
            out[field], st = _guard_prose(
                out[field],
                telemetry,
                source_status=(
                    ineligible_status if declared_active and not legally_eligible else "in_force"
                ),
                effective_date=eff_date if declared_active else None,
                as_of_date=today,
                human_rule_activated=human_activated if declared_active else False,
                active_operational_rule=declared_active,
                source_date=eff_date,
                retrieval_date=retrieved,
                provision=str(prov_id),
            )
            statuses.append(st)
    return out, merge_guard_statuses(statuses)


def _guard_rule_reviews_payload(reviews: list[dict], telemetry: GuardTelemetry, today: str) -> dict:
    items_out = []
    statuses = []
    for raw in reviews:
        item = dict(raw)
        item_statuses = []
        if isinstance(item.get("note"), str) and item["note"]:
            item["note"], st = _guard_prose(
                item["note"],
                telemetry,
                as_of_date=today,
                human_rule_activated=False,
                active_operational_rule=False,
                source_date=item.get("source_effective"),
                provision=item.get("source_id"),
            )
            item_statuses.append(st)
        else:
            _, st = _guard_prose(
                f"Review item for {item.get('card_id', 'rule card')}: pending human review.",
                telemetry,
                as_of_date=today,
                human_rule_activated=False,
                active_operational_rule=False,
            )
            item_statuses.append(st)
        merged = merge_guard_statuses(item_statuses)
        item["output_guard"] = merged
        statuses.append(merged)
        items_out.append(item)
    return {
        "reviews": items_out,
        "output_guard": merge_guard_statuses(statuses, telemetry=telemetry),
    }


def _guard_check_or_alert_dict(item: dict, telemetry: GuardTelemetry, today: str) -> dict:
    out = dict(item)
    cits = out.get("citations") or []
    active_ctrl = bool(out.get("active_control", False))
    ineligible_cit = next(
        (
            c
            for c in cits
            if c.get("status") in ("consultation", "future_phase", "historical")
            or (isinstance(c.get("effective"), str) and c["effective"] > today)
        ),
        None,
    )
    src_status = str(ineligible_cit["status"]) if (active_ctrl and ineligible_cit) else "in_force"
    eff_date = (
        str(ineligible_cit["effective"])
        if (active_ctrl and ineligible_cit and ineligible_cit.get("effective"))
        else (cits[0].get("effective") if cits else None)
    )
    retrieved = cits[0].get("retrieved") if cits else None
    prov_id = cits[0].get("id") if cits else out.get("card_id")
    human_ok = bool(active_ctrl and ineligible_cit is None)
    statuses = []
    for field in ("safe_action", "noticed", "label"):
        if isinstance(out.get(field), str) and out[field]:
            out[field], st = _guard_prose(
                out[field],
                telemetry,
                source_status=src_status,
                effective_date=eff_date if active_ctrl else None,
                as_of_date=today,
                human_rule_activated=human_ok if active_ctrl else None,
                active_operational_rule=active_ctrl,
                source_date=eff_date,
                retrieval_date=retrieved,
                provision=str(prov_id) if prov_id else None,
            )
            statuses.append(st)
    if isinstance(out.get("events"), list):
        events_out = []
        for ev in out["events"]:
            ev_copy = dict(ev)
            if (
                isinstance(ev_copy.get("note"), str)
                and ev_copy["note"]
                and ev_copy["note"] != projection.NOTE_HELD
            ):
                ev_copy["note"], est = _guard_prose(ev_copy["note"], telemetry, as_of_date=today)
                statuses.append(est)
            events_out.append(ev_copy)
        out["events"] = events_out
    out["output_guard"] = merge_guard_statuses(statuses)
    return out


def _guard_alerts_payload(payload: dict, telemetry: GuardTelemetry, today: str) -> dict:
    out = dict(payload)
    statuses = []
    homes_out = []
    for raw_home in out.get("homes", []):
        home = dict(raw_home)
        alerts_out = []
        for raw_alert in home.get("alerts", []):
            guarded_a = _guard_check_or_alert_dict(raw_alert, telemetry, today)
            statuses.append(guarded_a["output_guard"])
            alerts_out.append(guarded_a)
        home["alerts"] = alerts_out
        homes_out.append(home)
    out["homes"] = homes_out
    out["output_guard"] = merge_guard_statuses(statuses, telemetry=telemetry)
    return out


def _guard_checkpoint_payload(payload: dict, telemetry: GuardTelemetry, today: str) -> dict:
    out = dict(payload)
    statuses = []
    checks_out = []
    for raw_c in out.get("checks", []):
        guarded_c = _guard_check_or_alert_dict(raw_c, telemetry, today)
        statuses.append(guarded_c["output_guard"])
        checks_out.append(guarded_c)
    out["checks"] = checks_out
    out["output_guard"] = merge_guard_statuses(statuses, telemetry=telemetry)
    return out


def law_source_rows(listing):
    """The law viewer list as plain rows: sources held, then topics with no source held."""
    held = [
        dict(
            kind="Source held",
            title=x["title"],
            status=x["status"],
            completeness=x["completeness"],
            effective=x["effective"],
            retrieved=x["retrieved"],
            version=x["version"],
            review_status=x.get("review_status"),
            reviewed=x.get("reviewed"),
            authority_type=x.get("authority_type"),
            official_url=x.get("official_url"),
            supersession="Superseded or historical, not the current authority"
            if x["status"] == "historical"
            else "Not superseded",
            note=" ".join(x["caveats"]),
        )
        for x in listing["sources"]
    ]
    gaps = [
        dict(kind="No source held", title=g["topic"], note=f"{g['answer']} {g['reason']}")
        for g in listing["gaps"]
    ]
    return held + gaps


SCHEMA_EXPORT_FIELDS = (
    "definition",
    "digest",
    "approval",
    "approval_evidence",
    "source_policy_status",
    "recorded_by",
    "recorded_at",
)


def list_rows(s, u, path, q):
    """Rows of a list for CSV: the same store call, and so the same role limits, as its JSON endpoint."""
    if path == "/api/packages.csv":
        return s.list_packages(u)
    if path == "/api/workorders.csv":
        return s.list_work_orders(u, q.get("case", [None])[0])
    if path == "/api/handoffs.csv":
        return s.pending_handoffs(u)
    if path == "/api/visits.csv":
        return s.visits(u, q.get("view", ["mine"])[0])
    if path == "/api/finance.csv":
        return s.finance_queue(u)
    if path == "/api/asset/stock-queue.csv":
        return s.stock_queue(u)
    if path == "/api/checklists.csv":
        return quality.checklist_rows()
    if path == "/api/form-schemas.csv":
        return [{k: row.get(k) for k in SCHEMA_EXPORT_FIELDS} for row in forms.list_schemas(s, u)]
    return s.funding_list(u)


def get_kind(path):
    if path == "/api/aftercare" or path.startswith("/api/aftercare/"):
        return "aftercare"
    if path == "/api/progress":
        return "stats"
    if path in ("/api/closed-cases", "/api/closed-cases.csv"):
        return "cases"
    if path == "/api/coordinator":
        return "coordinator"
    if path == "/api/form-schemas":
        return "forms"
    if path.startswith("/api/buildings/"):
        return "building"
    if path.startswith("/api/chat"):
        return "chat"
    if path.startswith("/api/law"):
        return "law"
    if path.startswith("/api/assistants"):
        return "assistants"
    if path == "/api/account/photo":
        return "me"
    if path == "/api/me":
        return "me"
    if path == "/api/cases":
        return "cases"
    if path == "/api/cases.csv":
        return "cases.csv"
    if path.startswith("/api/cases/"):
        return "case"
    if path.startswith("/api/docs/"):
        return "doc"
    if path.startswith("/api/workorders/") and path.endswith("/job-pack"):
        return "job_pack"
    if path.startswith("/api/workorders/") and path.endswith("/field-intake"):
        return "field_intake"
    if path.startswith("/api/time/"):
        return "time"
    if path == "/api/resident/choice-queue.csv":
        return "resident_choice_queue"
    if path in EXPORT_KINDS:
        return EXPORT_KINDS[path]
    if path in LIST_EXPORTS:
        return path[len("/api/") :]
    return {
        "/api/ranking/policy": "ranking",
        "/api/ranking/snapshot": "ranking",
        "/api/ranking/publication": "ranking",
        "/api/ai/priority": "ai_priority",
        "/api/facets": "facets",
        "/api/stats": "stats",
        "/api/map": "map",
        "/api/visits": "visits",
        "/api/funding": "funding",
        "/api/briefing": "briefing",
        "/api/audit-check": "audit",
        "/api/handoffs": "handoffs",
        "/api/handoffs/unaccepted": "handoffs",
        "/api/handoffs/unowned": "handoffs",
        "/api/handoffs/escalated": "handoffs",
        "/api/packages": "packages",
        "/api/workorders": "workorders",
        "/api/checklists": "checklists",
        "/api/ai/report": "ai_report",
        "/api/ai/meter": "ai_report",
        "/api/ai/cohort-evaluation": "ai_report",
        "/api/ai/heldout-evaluation": "ai_report",
        "/api/ai/candidate-comparison": "ai_report",
        "/api/asset/stock-queue": "stock_queue",
        "/api/resident/choice-queue": "resident_choice_queue",
        "/api/finance": "finance_queue",
        "/api/finance/exposure": "finance_queue",
        "/api/governance": "governance",
        "/api/continuity": "continuity",
        "/api/exceptions": "exceptions",
        "/api/continuity/export": "continuity_export",
        "/api/retention": "retention",
        "/api/data-protection": "data_protection",
    }.get(path, "unknown")


GOVERNANCE_ACTIONS = {
    "protocol-freeze": "protocol_freeze",
    "protocol-approve": "protocol_approve",
    "benefits-record": "benefits_record",
    "benefits-approve": "benefits_approve",
    "release": "release_record",
    "breach": "breach_record",
    "restart": "breach_restart",
    "evidence-record": "rai_evidence_record",
    "value-claim-record": "value_claim_record",
    "value-claim-confirm": "value_claim_confirm",
    "pilot-enrol": "pilot_enrol",
}
CONTINUITY_ACTIONS = {
    "restart-propose": "restart_propose",
    "restart-decide": "restart_decide",
    "change": "change_record",
    "change-reverse": "change_reverse",
}
QUALITY_ACTIONS = {
    "quality-submit": lambda s, u, cid, b: s.submit_quality(
        u,
        cid,
        b.get("measure"),
        b.get("submitted_by"),
        b.get("source"),
        b.get("items"),
        b.get("context_revision"),
    ),
    "quality-accept": lambda s, u, cid, b: s.accept_quality(
        u, cid, b.get("index"), b.get("note", "")
    ),
    "quality-return": lambda s, u, cid, b: s.return_quality(
        u, cid, b.get("index"), b.get("reason"), b.get("defect"), b.get("owner")
    ),
    "quality-fix": lambda s, u, cid, b: s.record_fix(
        u, cid, b.get("index"), b.get("fixed_by"), b.get("note", "")
    ),
    "quality-reinspect": lambda s, u, cid, b: s.reinspect_quality(
        u, cid, b.get("index"), b.get("result"), b.get("note", "")
    ),
    "quality-handover": lambda s, u, cid, b: s.hand_over_quality(
        u, cid, b.get("index"), b.get("note"), b.get("resident_told")
    ),
    "quality-aftercare": lambda s, u, cid, b: s.add_aftercare(
        u, cid, b.get("index"), b.get("note")
    ),
}
WO_ACTIONS = {
    "appointment-control": lambda s, u, wid, b: s.appointment_control(u, wid, b),
    "reissue": lambda s, u, wid, b: s.reissue_work_order(
        u, wid, b.get("scope"), b.get("reason"), b.get("resident_bindings")
    ),
    "appointment": lambda s, u, wid, b: s.record_wo_appointment(
        u, wid, b.get("outcome"), b.get("date", "")
    ),
    "complete": lambda s, u, wid, b: s.complete_work_order(u, wid, b.get("note", "")),
    "correct": lambda s, u, wid, b: s.correct_work_order(
        u, wid, b.get("reason"), b.get("scope", ""), b.get("resident_bindings")
    ),
    "withdraw": lambda s, u, wid, b: s.withdraw_work_order(u, wid, b.get("reason")),
}


def filt(q):
    return {
        k: q[k][0]
        for k in ("stage", "area", "wave", "owner", "contractor", "flag", "queue")
        if q.get(k) and q[k][0]
    }


def num(q, key, default, lo, hi):
    if not q.get(key) or q[key][0] == "":
        return default
    try:
        v = int(q[key][0])
    except ValueError:
        raise ValueError(f"{key} must be a whole number.")
    return max(lo, min(hi, v))


def bbox(q):
    raw = q.get("bbox", [""])[0]
    if not raw:
        return None
    try:
        s, w, n, e = (float(x) for x in raw.split(","))
    except ValueError:
        raise ValueError("bbox must be south,west,north,east.")
    return (min(s, n), min(w, e), max(s, n), max(w, e))


def _printable(value) -> str:
    return "".join(c if c.isprintable() else f"\\x{ord(c):02x}" for c in str(value))


def _log_sensor_unavailable(path: str, exc: BaseException) -> None:
    """Record the cause class and raise site only; the message may carry connection details."""
    frame = traceback.extract_tb(exc.__traceback__)[-1:]
    where = (
        f"{Path(frame[0].filename).name}:{frame[0].lineno}:{frame[0].name}" if frame else "unknown"
    )
    logging.getLogger(__name__).warning(
        "sensor-unavailable GET %s status=503 exc=%s at=%s",
        _printable(path),
        type(exc).__name__,
        where,
    )


def make_handler(app: App) -> type[BaseHTTPRequestHandler]:
    assets = StaticAssets(
        {
            "/" + path.relative_to(WEB).as_posix(): (
                path,
                TYPES.get(path.suffix, "application/octet-stream"),
            )
            for path in WEB.rglob("*")
            if path.is_file() and WEB in path.resolve().parents
        }
    )

    class H(BaseHTTPRequestHandler):
        server_version = "ZavaForward"
        # The Easy Auth sidecar pools upstream connections; HTTP/1.0 close-per-response made it fail with empty-body 500s (issue 810).
        protocol_version = "HTTP/1.1"
        timeout = (
            300  # idle keep-alive connections are reaped well after the sidecar's own idle limit
        )

        def log_message(self, *a):
            pass

        def send_response(self, code, message=None):
            if observation := getattr(self, "_telemetry_observation", None):
                observation.http_status(code)
            try:
                path = urlparse(getattr(self, "path", "")).path
            except ValueError:
                path = ""
            if code >= 500 or (path.startswith("/vendor/") and code not in (200, 304)):
                logging.getLogger(__name__).warning(
                    "http-response %s %s status=%s",
                    _printable(getattr(self, "command", None)),
                    _printable(path),
                    code,
                )
            started = getattr(self, "_request_started", None)
            if (
                started is not None
                and path.startswith("/api/")
                and time.monotonic() - started > 1.0
            ):
                logging.getLogger(__name__).warning(
                    "http-slow %s %s status=%s seconds=%.1f",
                    _printable(getattr(self, "command", None)),
                    _printable(path),
                    code,
                    time.monotonic() - started,
                )
            super().send_response(code, message)

        def end_headers(self):
            self._response_started = (
                True  # set before the flush so a socket-write failure counts as started
            )
            super().end_headers()

        def parse_request(self):
            ok = super().parse_request()
            self._request_started = time.monotonic()
            self._request_parsed = ok
            self._close_if_body_read = self.close_connection
            if ok and self._has_body():
                # Assume the body stays unread (every method) so it can never be parsed as the next pipelined request; _body() lifts this once it has read it.
                self.close_connection = True
            if ok:
                scope = telemetry.operation(
                    "http.server",
                    root=True,
                    parent=self.headers.get("traceparent"),
                    method=self.command,
                )
                self._telemetry_observation = scope.__enter__()
                self._telemetry_scope = scope
            return ok

        def _has_body(self):
            if self.headers.get("Transfer-Encoding") is not None:
                return True
            try:
                return int(self.headers.get("Content-Length") or 0) != 0
            except ValueError:
                return True

        def handle_one_request(self):
            self._telemetry_scope = None
            self._telemetry_observation = None
            self._response_started = False
            self._request_parsed = False
            self._body_read_failed = False
            try:
                super().handle_one_request()
            except Exception as exc:
                if self._telemetry_observation:
                    safe = telemetry.safe_class_name(exc)
                    self._telemetry_observation.fail("error", detail=f"{safe}:unhandled_http_error")
                self._unhandled(exc)
            finally:
                if self._telemetry_scope is not None:
                    if (
                        "http.response.status_code" not in self._telemetry_observation.attributes
                        and "error.type" not in self._telemetry_observation.attributes
                    ):
                        self._telemetry_observation.fail(
                            "error", detail="IncompleteResponse:http_response_incomplete"
                        )
                    self._telemetry_scope.__exit__(None, None, None)
                self._telemetry_observation = None
                self._telemetry_scope = None

        def _unhandled(self, exc):
            """Log class, status, path and the raising frame only (never the message, query, headers or tokens) and answer with a plain 500."""
            self.close_connection = True
            try:
                path = urlparse(getattr(self, "path", "")).path
            except ValueError:
                path = ""
            method, name = _printable(getattr(self, "command", None)), type(exc).__name__
            sent = self._response_started
            if isinstance(exc, ConnectionError) and (
                sent or self._body_read_failed or not self._request_parsed
            ):
                # The client left while the request or response was in flight; nobody is left to answer.
                phase = "request-read" if not sent else "response-write"
                logging.getLogger(__name__).warning(
                    "http-error %s %s client-disconnect exc=%s phase=%s",
                    method,
                    _printable(path),
                    name,
                    phase,
                )
                return
            frame = traceback.extract_tb(exc.__traceback__)[-1:] or [None]
            where = (
                f"{Path(frame[0].filename).name}:{frame[0].lineno}:{frame[0].name}"
                if frame[0]
                else "unknown"
            )
            retry_safe = method in ("GET", "HEAD") or (
                method == "POST" and path == "/api/chat/threads"
            )
            if not sent and retry_safe and is_write_lock_busy(exc):
                # Another writer held the SQL write lock for the 15 s timeout (issues #2237 and #2245). Safe methods, and chat thread creation (one insert and commit, so a lock timeout leaves nothing to repeat). Any other failed POST may follow a committed step, so it keeps the 500 path.
                logging.getLogger(__name__).warning(
                    "http-error %s %s status=503 exc=%s cause=sql-write-lock-busy at=%s",
                    method,
                    _printable(path),
                    name,
                    where,
                )
                self._headers_buffer = []
                try:
                    self._json(
                        503,
                        {
                            "error": "The service is busy saving other work. Owner: application support. Next action: wait a few seconds and try again, and if it continues report the time of the failure to application support."
                        },
                        extra={"Retry-After": "5"},
                    )
                except Exception:
                    logging.getLogger(__name__).warning(
                        "http-error %s %s 503 response not delivered", method, _printable(path)
                    )
                return
            # A token value: the diagnostic redaction withholds any argument with a space or other non-token text.
            cause = (
                "sql-write-lock-busy"
                if is_write_lock_busy(exc)
                else "sql-link-busy"
                if is_link_busy(exc)
                else "other"
            )
            logging.getLogger(__name__).error(
                "http-error %s %s status=500 exc=%s at=%s response_started=%s cause=%s sqlstate=%s",
                method,
                _printable(path),
                name,
                where,
                sent,
                cause,
                driver_sqlstate(exc) or "none",
            )
            if not sent:
                self._headers_buffer = []
                try:
                    self._json(
                        500,
                        {
                            "error": "The service hit an unexpected error. Owner: application support. Next action: try again, and if it continues report the time of the failure to application support."
                        },
                    )
                except Exception:
                    logging.getLogger(__name__).warning(
                        "http-error %s %s 500 response not delivered", method, _printable(path)
                    )

        def _send(self, code, body, ctype="application/json", extra=None):
            raw = body if isinstance(body, bytes) else body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            if code != 304:
                self.send_header("Content-Length", str(len(raw)))
            if self.close_connection:
                self.send_header("Connection", "close")
            for k, v in {**SECURITY, "Content-Security-Policy": app.csp, **(extra or {})}.items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD" and code != 304:
                self.wfile.write(raw)

        def _json(self, code, obj, extra=None):
            self._send(code, json.dumps(obj), extra=extra)

        def _csv(self, filename, rows):
            return self._send(
                200,
                list_export.to_csv(rows),
                "text/csv; charset=utf-8",
                {"Content-Disposition": f'attachment; filename="{filename}"'},
            )

        def _cookie(self):
            m = SimpleCookie(self.headers.get("Cookie", "")).get("zf_session")
            return m.value if m else None

        def _user(self):
            user = app.provider.authenticate(self.headers)
            if user and identity.is_entra(user):
                # Business-identity continuity and contractor company binding, separate from authentication.
                user = identity.bind(app.store, user)
                if user:
                    identity.link(app.store, user)
            return user

        def _aftercare(self, method, user, path, body, query):
            # The actor is the signed-in staff member; nothing in the request body can name one.
            actor = {"name": user.get("name"), "role": user.get("role")}
            status, payload = app.aftercare.handle(method, path, actor, body, query)
            return self._json(status, payload)

        def _body(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n < 0 or n > 8_000_000 or self.headers.get("Transfer-Encoding"):
                    raise ValueError("Too large")
            except ValueError:
                self.close_connection = (
                    True  # the body stays unread, so the connection cannot be reused
                )
                raise
            try:
                raw = self.rfile.read(n)
            except ConnectionError:
                self._body_read_failed = True
                raise
            self.close_connection = self._close_if_body_read
            return json.loads(raw or b"{}")

        def do_HEAD(self):
            self.do_GET()

        def _unsupported_method(self):
            if urlparse(self.path).path.startswith("/api/") and not self._user():
                return self._json(401, {"error": "Please sign in."})
            return self.send_error(501, f"Unsupported method ({self.command!r})")

        do_PUT = do_PATCH = do_DELETE = _unsupported_method

        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/livez":
                return self._send(200, "ok", "text/plain")
            if url.path == "/healthz":
                if not app.store.ready():
                    return self._send(503, "database unavailable", "text/plain")
                return self._send(200, "ok", "text/plain")
            if not url.path.startswith("/api/"):
                if url.path == "/sign-in":
                    target = (
                        "/.auth/login/aad?post_login_redirect_uri=%2Fapp"
                        if app.provider.name == "trusted-proxy"
                        else "/app"
                    )
                    if app.provider.name == "trusted-proxy":
                        switch = parse_qs(url.query, keep_blank_values=True).get("switch") == ["1"]
                        if switch:
                            target += "&prompt=select_account"
                            print("auth flow: account-picker-started", flush=True)
                        else:
                            print("auth flow: sign-in-started", flush=True)
                    return self._send(302, "", extra={"Location": target})
                name = (
                    "welcome.html"
                    if url.path in ("/", "")
                    else "index.html"
                    if url.path == "/app"
                    else url.path.lstrip("/")
                )
                f = (WEB / name).resolve()
                if WEB in f.parents and f.is_file():
                    if (
                        app.provider.name == "trusted-proxy"
                        and url.path not in ("/", "/welcome.html", "/style.css", "/zava-logo.png")
                        and not (
                            self._user()
                            if name.endswith(".html")
                            else app.provider.authenticate(self.headers)
                        )
                    ):
                        if self.headers.get("X-MS-CLIENT-PRINCIPAL"):
                            return self._send(
                                403,
                                '<h1>Account not authorised</h1><p>Your account needs a provisioned workbench role.</p><a href="/.auth/logout?post_logout_redirect_uri=%2F">Sign out</a>',
                                "text/html; charset=utf-8",
                            )
                        return self._send(302, "", extra={"Location": "/sign-in"})
                    asset = assets.get("/" + name)
                    if asset is None:
                        return self._send(404, "Not found", "text/plain")
                    raw = asset.body
                    if name == "index.html":
                        if app.provider.name == "trusted-proxy":
                            print("auth flow: workbench-entered", flush=True)
                        raw = raw.replace(b"__AUTH_PROVIDER__", app.provider.name.encode())
                    elif name == "welcome.html":
                        raw = welcome.render(raw, app.resident_site)
                    if asset.not_modified(self.headers.get("If-None-Match")):
                        return self._send(304, b"", asset.content_type, asset.headers(url.query))
                    return self._send(200, raw, asset.content_type, asset.headers(url.query))
                return self._send(404, "Not found", "text/plain")
            u = self._user()
            if not u:
                return self._json(401, {"error": "Please sign in."})
            q = parse_qs(url.query)
            s = app.store
            if simulator_admin.handles(url.path):
                return self._json(*simulator_admin.handle(s, u, "GET", url.path))
            if url.path == "/api/governance":
                try:
                    result = (
                        s.governance_view(u, assistants_service=app.assistants)
                        if isinstance(s, Store)
                        else s.governance_view(u)
                    )
                    values = parse_qs(url.query, keep_blank_values=True)
                    if values.keys() - {"assessment"} or any(len(v) != 1 for v in values.values()):
                        raise ValueError("Supply only one optional declared assessment parameter.")
                    if "assessment" in values:
                        assessment = json.loads(values["assessment"][0])
                        if assessment is None:
                            raise ValueError("An explicit assessment must be an object, not null.")
                        result = (
                            s.governance_view(u, assessment, assistants_service=app.assistants)
                            if isinstance(s, Store)
                            else s.governance_view(u, assessment)
                        )
                    return self._json(200, result)
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
            if not projection.allowed(u, get_kind(url.path)):
                return self._json(403, {"error": "Your role does not include this."})
            if url.path in LIST_EXPORTS:
                try:
                    rows = list_rows(s, u, url.path, q)
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                return self._send(
                    200,
                    list_export.to_csv(rows),
                    "text/csv; charset=utf-8",
                    {
                        "Content-Disposition": f'attachment; filename="{url.path.rsplit("/", 1)[-1]}"'
                    },
                )
            if url.path in ("/api/progress", "/api/closed-cases", "/api/closed-cases.csv"):
                from zava_forward.api import progress

                try:
                    read = (
                        progress.dashboard if url.path == "/api/progress" else progress.closed_cases
                    )
                    values = parse_qs(url.query, keep_blank_values=True)
                    result = read(s, u, values)
                    if url.path == "/api/closed-cases.csv":
                        return self._send(
                            200,
                            progress.closed_csv(result),
                            "text/csv; charset=utf-8",
                            {"Content-Disposition": 'attachment; filename="closed-cases-page.csv"'},
                        )
                    return self._json(200, result)
                except progress.DateRangeError as error:
                    return self._json(
                        400, {"error": str(error), "reasons": {"fields": ["start", "end"]}}
                    )
                except ValueError as error:
                    return self._json(400, {"error": str(error)})
                except PermissionError as error:
                    return self._json(403, {"error": str(error)})
            if url.path == "/api/coordinator":
                from zava_forward.core import coordinator

                try:
                    values = parse_qs(url.query, keep_blank_values=True)
                    if any(len(items) != 1 for items in values.values()):
                        raise ValueError("Repeated coordinator parameters are not supported.")
                    return self._json(
                        200, coordinator.read(s, u, {k: v[0] for k, v in values.items()})
                    )
                except ValueError as error:
                    return self._json(400, {"error": str(error)})
                except PermissionError as error:
                    return self._json(403, {"error": str(error)})
            progress_q = (
                parse_qs(url.query, keep_blank_values=True)
                if url.path in ("/api/stats", "/api/cases.csv")
                else {}
            )
            if "report" in progress_q:
                from zava_forward.core import progress

                try:
                    q = progress_q
                    if q["report"] != ["progress"]:
                        raise ValueError("Choose the progress report.")
                    accepted = {
                        "report",
                        "as_of",
                        "start",
                        "view",
                        "ready",
                        "capacity",
                        "duration",
                        "weeks",
                        "stage",
                        "area",
                        "wave",
                        "owner",
                        "contractor",
                        "flag",
                        "queue",
                    }
                    if set(q) - accepted or any(
                        len(values) != 1 or not values[0].strip() for values in q.values()
                    ):
                        raise ValueError("Unknown, empty or repeated progress report parameter.")
                    scenario = {}
                    for key in ("ready", "capacity", "duration", "weeks"):
                        if key in q:
                            try:
                                scenario[key] = int(q[key][0])
                            except ValueError:
                                raise ValueError(f"{key} must be a whole number.") from None
                    result = s.progress_report(
                        u,
                        as_of=q.get("as_of", [None])[0],
                        start=q.get("start", [None])[0],
                        view=q.get("view", ["mine"])[0],
                        filters=filt(q),
                        scenario=scenario or None,
                    )
                    if url.path.endswith(".csv"):
                        return self._send(
                            200,
                            progress.export_csv(result),
                            "text/csv; charset=utf-8",
                            {"Content-Disposition": 'attachment; filename="progress.csv"'},
                        )
                    return self._json(200, result)
                except ValueError as error:
                    return self._json(400, {"error": str(error)})
                except PermissionError as error:
                    return self._json(403, {"error": str(error)})
            if url.path == "/api/aftercare/concerns.csv":
                actor = {"name": u.get("name"), "role": u.get("role")}
                status, payload = app.aftercare.handle(
                    "GET",
                    "/api/aftercare/concerns",
                    actor,
                    None,
                    {k: v[0] for k, v in q.items() if v},
                )
                if status != 200:
                    return self._json(status, payload)
                return self._csv(
                    "aftercare-concerns.csv", [concern_export_row(c) for c in payload["items"]]
                )
            if url.path == "/api/aftercare" or url.path.startswith("/api/aftercare/"):
                return self._aftercare(
                    "GET", u, url.path, None, {k: v[0] for k, v in q.items() if v}
                )
            if url.path.startswith("/api/chat"):
                return self._chat(u, url.path, None)
            form_parts = url.path.strip("/").split("/")
            if (
                url.path == "/api/form-schemas"
                or (
                    len(form_parts) == 4
                    and form_parts[:2] == ["api", "cases"]
                    and form_parts[3] in ("form-candidates", "form-review")
                )
                or (
                    len(form_parts) == 6
                    and form_parts[:2] == ["api", "cases"]
                    and form_parts[3] == "form-review"
                    and form_parts[5] == "held-export"
                )
                or (
                    len(form_parts) == 6
                    and form_parts[:2] == ["api", "cases"]
                    and form_parts[3] == "form-review"
                    and form_parts[5] == "proposal-freshness"
                )
            ):
                return self._forms(u, url.path, None)
            if url.path.startswith("/api/buildings/"):
                try:
                    parts = url.path.strip("/").split("/")
                    if len(parts) != 3:
                        return self._json(404, {"error": "Building not found."})
                    return self._json(200, s.building_view(u, unquote(parts[2])))
                except KeyError:
                    return self._json(
                        404, {"error": "Building not found; shared context is unknown."}
                    )
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path.startswith("/api/law"):
                if url.path == "/api/law/alerts":
                    return self._rule_alerts(u, url.path, None, q)
                if url.path == "/api/law/cards" or url.path.startswith("/api/law/cards/"):
                    return self._rulecards(u, url.path, None)
                if not projection.allowed(u, "law"):
                    return self._json(403, {"error": "Your role does not include this."})
                if app.law is None:
                    return self._json(503, {"error": "The law store is not loaded."})
                parts = [unquote(x) for x in url.path.strip("/").split("/")]
                try:
                    with app.law_lock:
                        day = datetime.now(UTC).date().isoformat()
                        if parts == ["api", "law", "watch"]:
                            raw_as_of = (q.get("as_of") or [""])[0].strip()
                            as_of = rulecards._day(raw_as_of) if raw_as_of else day
                            return self._json(
                                200,
                                watch_summary(app.law, today=as_of, telemetry=app.guard_telemetry),
                            )
                        if parts == ["api", "law", "sources"]:
                            return self._json(
                                200,
                                _guard_law_sources_payload(
                                    app.law.sources(), app.guard_telemetry, day
                                ),
                            )
                        if parts == ["api", "law", "sources.csv"]:
                            return self._csv(
                                "law-sources.csv",
                                law_source_rows(
                                    _guard_law_sources_payload(
                                        app.law.sources(), app.guard_telemetry, day
                                    )
                                ),
                            )
                        if len(parts) == 4 and parts[:3] == ["api", "law", "sources"]:
                            return self._json(
                                200,
                                _guard_law_source_detail(
                                    app.law.source(parts[3]), app.guard_telemetry, day
                                ),
                            )
                        if len(parts) == 4 and parts[:3] == ["api", "law", "provisions"]:
                            return self._json(
                                200,
                                _guard_law_provision(
                                    app.law.provision(parts[3]), app.guard_telemetry, day
                                ),
                            )
                        if len(parts) == 4 and parts[:3] == ["api", "law", "documents"]:
                            try:
                                doc = app.law.document(parts[3])
                            except lawstore.SnapshotIntegrityError:
                                return self._json(
                                    409,
                                    {
                                        "error": "This saved document could not be verified against its recorded copy, so nothing is shown. Owner: application support. Next action: report it; do not rely on another version."
                                    },
                                )
                            except OSError:
                                return self._json(
                                    503,
                                    {
                                        "error": "This saved document could not be read. Owner: application support. Next action: try again shortly."
                                    },
                                )
                            return self._json(
                                200, _guard_law_document(doc, app.guard_telemetry, day)
                            )
                        if parts == ["api", "law", "search"]:
                            return self._json(
                                200,
                                _guard_law_search(
                                    app.law.search(q.get("q", [""])[0][:200]),
                                    app.guard_telemetry,
                                    day,
                                ),
                            )
                except rulecards.RuleError as exc:
                    return self._json(400, {"error": str(exc)})
                except KeyError:
                    pass
                return self._json(404, {"error": "Not found."})
            if url.path.startswith("/api/assistants"):
                try:
                    if url.path == "/api/assistants/simulation/quality":
                        return self._json(200, app.simulation_state(u))
                    if url.path == "/api/assistants":
                        return self._json(200, app.assistants.registry(u))
                    if url.path == "/api/assistants/forecast":
                        return self._json(
                            200,
                            app.assistants.forecast(
                                u, num(q, "period_seconds", 86400, 60, 2592000)
                            ),
                        )
                    if url.path == "/api/assistants/rai-metrics":
                        now = datetime.now(UTC)
                        return self._json(
                            200,
                            app.assistants.rai_metrics(
                                u,
                                q.get("from", [(now - timedelta(days=1)).isoformat()])[0],
                                q.get("to", [now.isoformat()])[0],
                            ),
                        )
                    if url.path == "/api/assistants/proposals":
                        return self._json(
                            200,
                            app.assistants.listing(
                                u, q.get("case_id", [None])[0], q.get("after", [""])[0]
                            ),
                        )
                    if url.path == "/api/assistants/proposals.csv":
                        every = all_proposals(
                            lambda after: app.assistants.listing(
                                u, q.get("case_id", [None])[0], after
                            )
                        )
                        return self._csv(
                            "assistant-proposals.csv", [proposal_export_row(p) for p in every]
                        )
                    parts = url.path.strip("/").split("/")
                    if (
                        len(parts) == 5
                        and parts[:3] == ["api", "assistants", "proposals"]
                        and parts[4] == "assessment.html"
                    ):
                        if self.command == "HEAD":
                            return self._json(
                                405,
                                {
                                    "error": "This document is available by GET only. "
                                    "Owner: the person downloading. Next action: use the "
                                    "assessment draft download link."
                                },
                                extra={"Allow": "GET", "Cache-Control": "no-store"},
                            )
                        if set(q) - {"ai"} or q.get("ai", ["0"])[0] not in ("", "0", "1"):
                            raise ValueError("Choose ai=0 or ai=1 for the assessment draft.")
                        with_ai = q.get("ai", ["0"])[0] == "1"
                        name, raw = app.assistants.assessment_document(u, parts[3], with_ai=with_ai)
                        return self._send(
                            200,
                            raw,
                            "text/html; charset=utf-8",
                            {
                                "Content-Disposition": f'attachment; filename="{name}"',
                                "Cache-Control": "no-store",
                                "Content-Security-Policy": "default-src 'none'; "
                                "style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'",
                            },
                        )
                    if len(parts) == 4 and parts[:3] == ["api", "assistants", "proposals"]:
                        return self._json(
                            200,
                            app.assistants.detail(
                                u, parts[3], num(q, "history_offset", 0, 0, 1000000)
                            ),
                        )
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except ForecastTimeout:
                    return self._json(
                        503,
                        {
                            "state": "unavailable",
                            "error": "The forecast could not finish in time. Nothing was changed. Try again shortly, or continue ordinary case work manually.",
                        },
                        extra={"Retry-After": "30"},
                    )
                except KeyError:
                    return self._json(404, {"error": "Proposal not found."})
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except Exception as e:
                    if is_write_lock_busy(e):
                        raise  # The common safe-method path answers 503 with Retry-After and logs the cause (issue #350).
                    logging.getLogger(__name__).warning(
                        "http-error GET %s status=503 exc=%s",
                        _printable(url.path),
                        type(e).__name__,
                    )
                    return self._json(
                        503,
                        {
                            "error": "Assistant service unavailable; continue ordinary case work manually."
                        },
                    )
                return self._json(404, {"error": "Not found."})
            if url.path == "/api/me":
                admin_only = u.get("role") == identity.ADMIN_ROLE_NAME
                recipients = [
                    dict(code=p["code"], name=p["name"], email=p["email"], role=p["role"])
                    for p in identity.people(s)
                ]
                out = projection.me_payload(
                    u, {} if admin_only else s.counts(u), list(s.staff.values()) + recipients
                )
                out["account"] = app.provider.account(self.headers, u)
                token = (
                    self.headers.get("X-MS-TOKEN-AAD-ACCESS-TOKEN")
                    if app.provider.name == "trusted-proxy"
                    else None
                )
                out["services"] = dict(
                    photo=bool(token),
                    law_alerts=app.law is not None,
                    assistants=u.get("role") in projection.STAFF_ROLES,
                    cases=projection.allowed(u, "cases"),
                    ai_observability_url=ai_observability_url()
                    if u.get("role") in projection.STAFF_ROLES
                    else None,
                )
                out["map"] = dict(tiles=app.tiles["url"], attribution=app.tiles["attribution"])
                out["navigation"] = navigation(u)
                if not projection.is_contractor(u):
                    out["work_queues"] = taskqueues.contract(ranking.CURRENT)
                if projection.allowed(u, "law"):
                    out["regulatory_output_guard"] = app.guard_telemetry.snapshot()
                return self._json(200, out)
            if url.path == "/api/account/photo":
                try:
                    token = (
                        self.headers.get("X-MS-TOKEN-AAD-ACCESS-TOKEN")
                        if app.provider.name == "trusted-proxy"
                        else None
                    )
                    raw, kind = profile.own_photo(token)
                    return self._send(200, raw, kind)
                except profile.PhotoError as error:
                    return self._json(error.status, {"error": str(error)})
            if url.path in ("/api/cases", "/api/cases.csv"):
                view, text, sort = (
                    q.get("view", ["mine"])[0],
                    q.get("q", [""])[0],
                    q.get("sort", ["urgent"])[0],
                )
                try:
                    taskqueues.validate_queue(q.get("queue", [""])[0])
                    if url.path.endswith(".csv"):
                        rows = s.list_cases(u, view, text, filt(q), sort)
                        return self._send(
                            200,
                            s.export_csv(rows),
                            "text/csv; charset=utf-8",
                            {"Content-Disposition": 'attachment; filename="cases.csv"'},
                        )
                    limit, offset = num(q, "limit", 50, 1, 100), num(q, "offset", 0, 0, 10**9)
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                try:
                    after = q.get("after", [""])[0][:100] or None
                    return self._json(
                        200, s.page_cases(u, view, text, filt(q), sort, limit, offset, after)
                    )
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/ranking/policy":
                return self._json(200, s.ranking_policy())
            if url.path == "/api/ranking/snapshot":
                try:
                    return self._json(200, s.ranking_snapshot(u, q.get("policy", [""])[0] or None))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
            if url.path == "/api/ranking/publication":
                try:
                    return self._json(200, s.ranking_publication_status(u))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/ai/priority":
                return self._json(200, {"recommendation": s.latest_priority(u)})
            if url.path == "/api/time/status":
                return self._json(200, app.time.status(u))
            if url.path in (
                "/api/time/mine",
                "/api/time/report",
                "/api/time/mine.csv",
                "/api/time/report.csv",
            ):
                try:
                    as_csv = url.path.endswith(".csv")
                    if url.path.removesuffix(".csv").endswith("report"):
                        if u["role"] not in MANAGER_ROLES:
                            raise PermissionError("Only a manager can see the time report.")
                        report = app.time.report()
                        return (
                            self._csv("time-report.csv", report["by_activity"])
                            if as_csv
                            else self._json(200, report)
                        )
                    rows = app.time.mine(u)
                    return (
                        self._csv("my-time-entries.csv", rows) if as_csv else self._json(200, rows)
                    )
                except PermissionError as e:
                    return self._json(
                        403, {"error": str(e), "enabled": app.time.status()["enabled"]}
                    )
            if url.path in ("/api/continuity", "/api/continuity/export"):
                try:
                    if url.path == "/api/continuity":
                        return self._json(200, s.continuity_view(u))
                    return self._json(200, s.continuity_export(u, app.assistants.export()))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/exceptions":
                try:
                    return self._json(
                        200, s.exception_register(u, exception_register.staff_from_env(os.environ))
                    )
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/data-protection":
                return self._json(200, data_protection.register_report(os.environ))
            if url.path == "/api/retention":
                try:
                    return self._json(200, s.retention_due(u))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/finance":
                try:
                    return self._json(200, s.finance_queue(u))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/finance/exposure":
                try:
                    return self._json(200, s.exposure_signal(u))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/handoffs":
                return self._json(200, s.pending_handoffs(u))
            if url.path in ("/api/handoffs/unaccepted", "/api/handoffs/unaccepted.csv"):
                try:
                    limit = _max_age_hours(url)
                except ValueError:
                    return self._json(
                        400, {"error": "max_age_hours must be a positive number of hours."}
                    )
                try:
                    rows = s.unaccepted_handoffs(u, max_age_hours=limit)
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                if url.path.endswith(".csv"):
                    return self._send(
                        200,
                        list_export.to_csv(rows),
                        "text/csv; charset=utf-8",
                        {"Content-Disposition": 'attachment; filename="unaccepted-handoffs.csv"'},
                    )
                return self._json(200, rows)
            if url.path in ("/api/handoffs/unowned", "/api/handoffs/escalated"):
                try:
                    limit = _max_age_hours(url)
                except ValueError:
                    return self._json(
                        400, {"error": "max_age_hours must be a positive number of hours."}
                    )
                as_of_param = parse_qs(url.query, keep_blank_values=True).get("as_of", [None])[0]
                as_of_arg = as_of_param if as_of_param not in (None, "") else None
                try:
                    if url.path == "/api/handoffs/unowned":
                        rows = s.unowned_handoffs(u, as_of=as_of_arg, max_age_hours=limit)
                    else:
                        rows = s.escalated_handoffs(u, as_of=as_of_arg, max_age_hours=limit)
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                return self._json(200, rows)
            if url.path in ("/api/packages", "/api/workorders"):
                try:
                    limit = offset = None
                    paging = parse_qs(url.query, keep_blank_values=True)
                    if "limit" in paging or "offset" in paging:
                        try:
                            limit = int(paging["limit"][0]) if "limit" in paging else 50
                            offset = int(paging["offset"][0]) if "offset" in paging else 0
                        except ValueError:
                            return self._json(
                                400, {"error": "limit and offset must be whole numbers."}
                            )
                        if not 1 <= limit <= 100 or offset < 0:
                            return self._json(
                                400, {"error": "limit must be 1 to 100 and offset 0 or more."}
                            )
                    if url.path == "/api/packages":
                        rows = (
                            s.list_packages(u)
                            if limit is None
                            else s.list_packages(u, limit, offset)
                        )
                    else:
                        case = q.get("case", [None])[0]
                        rows = (
                            s.list_work_orders(u, case)
                            if limit is None
                            else s.list_work_orders(u, case, limit, offset)
                        )
                    return self._json(200, rows)
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if get_kind(url.path) == "job_pack":
                parts = url.path.strip("/").split("/")
                try:
                    if len(parts) != 4:
                        raise ValueError("Choose one of the work orders.")
                    return self._json(200, s.work_order_job_pack(u, parts[2]))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except ValueError as e:
                    return self._json(404, {"error": str(e)})
            if get_kind(url.path) == "field_intake":
                return self._json(
                    *staff_intake.handle(s, u, "GET", url.path.strip("/").split("/")[2:], None)
                )
            if url.path == "/api/checklists":
                return self._json(200, quality.CHECKLISTS)
            if url.path == "/api/facets":
                return self._json(200, s.facets())
            if url.path == "/api/stats":
                return self._json(200, s.stats())
            if url.path == "/api/map":
                try:
                    z = num(q, "zoom", None, 0, 20)
                    sensor_arg = q.get("sensors", ["0"])
                    if sensor_arg not in (["0"], ["1"]):
                        raise ValueError("sensors must be 0 or 1.")
                    sensors = (
                        (lambda ids: app.assistants.map_sensors(u, ids))
                        if sensor_arg == ["1"]
                        else (lambda ids: {i: sensor_map.fixed("not-loaded") for i in ids})
                    )
                    return self._json(200, s.map_view(filt(q), bbox(q), z, sensors))
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
            if url.path == "/api/visits":
                return self._json(200, s.visits(u, q.get("view", ["mine"])[0]))
            if url.path == "/api/funding":
                return self._json(200, s.funding_list(u))
            if url.path == "/api/briefing":
                return self._json(200, s.briefing(u, q.get("mode", [None])[0]))
            if url.path == "/api/asset/stock-queue":
                try:
                    rows = s.stock_queue(u)
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                return self._json(200, {"items": rows, "total": len(rows)})
            if url.path == "/api/resident/choice-queue":
                try:
                    return self._json(
                        200,
                        s.resident_choice_queue(
                            u, num(q, "limit", 50, 1, 100), num(q, "offset", 0, 0, 10**9)
                        ),
                    )
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path == "/api/resident/choice-queue.csv":
                from zava_forward.api import resident_choice_export

                try:
                    page = s.resident_choice_queue(
                        u, num(q, "limit", 50, 1, 100), num(q, "offset", 0, 0, 10**9)
                    )
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                body = resident_choice_export.choice_queue_csv(page)
                return self._send(
                    200,
                    body,
                    "text/csv; charset=utf-8",
                    {
                        "Content-Disposition": f'attachment; filename="{resident_choice_export.FILENAME}"'
                    },
                )
            if url.path == "/api/ai/meter":
                if u["role"] not in MANAGER_ROLES:
                    return self._json(
                        403, {"error": "Only a manager can see the AI meter headroom."}
                    )
                if url.query:
                    return self._json(400, {"error": "Unknown meter parameter."})
                if not app.assistants.sql:
                    return self._json(200, dict(available=False, reason="ledger-unavailable"))
                return self._json(200, chat_demo_meter.headroom(app.assistants.consumption))
            if url.path == "/api/ai/report":
                if u["role"] not in MANAGER_ROLES:
                    return self._json(
                        403, {"error": "Only a manager can see the AI evaluation report."}
                    )
                from zava_forward.core import ai_registry

                from zava_forward.agents import ai_eval, chat_eval

                try:
                    q = parse_qs(url.query, keep_blank_values=True)
                    if set(q) - {"start", "end", "as_of"} or any(
                        len(v) != 1 or not v[0] for v in q.values()
                    ):
                        raise ValueError("Invalid consumption reporting period.")
                    now = datetime.now(UTC)
                    start = q.get(
                        "start",
                        [now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()],
                    )[0]
                    end = q.get("end", [now.isoformat()])[0]
                    as_of = q.get("as_of", [now.isoformat()])[0]
                    ai_consumption.report_period(start, end, as_of)
                    consumption = dict(
                        coverage="unavailable",
                        token_cost="Unknown",
                        cost_per_accepted_proposal="Unknown",
                        cost_per_accepted_outcome=dict(
                            cost=None,
                            quality_floor="not-met-or-unknown",
                            reason="unpriced: reconciled billing record absent",
                        ),
                        reason="Durable SQL consumption ledger unavailable.",
                    )
                    if app.assistants.sql:
                        try:
                            consumption = app.assistants.consumption.report(
                                start=start, end=end, as_of=as_of
                            )
                        except ai_consumption.DispatchHeld as error:
                            consumption["reason"] = str(error)
                    evaluation = dict(eval_report_cache.cached(ai_eval.run_eval, ai_eval.GOLDEN))
                    heldout_suite = heldout_eval.canonical_offline_heldout_suite()
                    evaluation["held_out"] = heldout_eval.compact_report_summary(heldout_suite)
                    evaluation["tokenomics_comparison"] = (
                        tokenomics_comparison.compact_comparison_summary(
                            tokenomics_comparison.canonical_offline_candidate_comparison(
                                heldout_suite
                            )
                        )
                    )
                    live_bounds = {k: q[k][0] for k in ("start", "end", "as_of") if k in q}
                    return self._json(
                        200,
                        {
                            "evaluation": evaluation,
                            "chat_evaluation": eval_report_cache.cached(
                                chat_eval.run_eval, chat_eval.GOLDEN
                            ),
                            "live": (
                                s.ai_live_report(
                                    u, assistants_service=app.assistants, **live_bounds
                                )
                                if isinstance(s, Store)
                                else s.ai_live_report(u, **live_bounds)
                            ),
                            "registry": ai_registry.registry(),
                            "consumption": consumption,
                        },
                    )
                except ValueError as error:
                    return self._json(400, {"error": str(error)})
            if url.path == "/api/ai/cohort-evaluation":
                if u["role"] not in MANAGER_ROLES:
                    return self._json(
                        403, {"error": "Only a manager can see the cohort evaluation record."}
                    )
                if url.query:
                    return self._json(400, {"error": "Unknown cohort evaluation parameter."})
                from zava_forward.agents import ai_eval

                return self._json(200, ai_eval.cohort_evaluation_export())
            if url.path == "/api/ai/heldout-evaluation":
                if u["role"] not in MANAGER_ROLES:
                    return self._json(
                        403, {"error": "Only a manager can see the held-out AI evaluation record."}
                    )
                if url.query:
                    return self._json(400, {"error": "Unknown held-out evaluation parameter."})
                suite = heldout_eval.canonical_offline_heldout_suite()
                return self._json(
                    200,
                    {
                        "held_out": suite,
                        "tokenomics_comparison": tokenomics_comparison.canonical_offline_candidate_comparison(
                            suite
                        ),
                    },
                )
            if url.path.startswith("/api/docs/"):
                try:
                    _, _, _, cid, did = url.path.split("/")
                    name, mime, raw = s.get_document(cid, did, u)
                except (KeyError, ValueError):
                    return self._json(404, {"error": "File not found."})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except DocumentStoreError:
                    return self._json(
                        502, {"error": "The document store is not available. Try again shortly."}
                    )
                safe = "".join(ch for ch in name if ch.isalnum() or ch in " ._-")
                return self._send(
                    200, raw, mime, {"Content-Disposition": f'attachment; filename="{safe}"'}
                )
            if url.path.startswith("/api/cases/") and url.path.endswith("/doc-analysis"):
                parts = url.path.strip("/").split("/")
                if len(parts) != 4 or url.query:
                    return self._json(404, {"error": "Case not found."})
                cid = unquote(parts[2])
                if u.get("role") not in projection.STAFF_ROLES:
                    return self._json(403, {"error": "Your role cannot read documents."})
                rows = app.doc_analysis.view(u, cid)
                if rows is None:
                    return self._json(404, {"error": "Case not found."})
                return self._json(200, {"documents": rows})
            if url.path.startswith("/api/cases/") and url.path.endswith("/sensor-summary"):
                parts = url.path.strip("/").split("/")
                if len(parts) != 4:
                    return self._json(404, {"error": "Case not found."})
                cid = unquote(parts[2])
                if url.query or not 1 <= len(cid) <= 64:
                    return self._json(
                        400, {"error": "Choose one bounded case ID without query parameters."}
                    )
                return self._json(200, app.assistants.map_sensors(u, [cid])[cid])
            if url.path.startswith("/api/cases/") and url.path.endswith("/sensors"):
                parts = url.path.strip("/").split("/")
                if len(parts) != 4:
                    return self._json(404, {"error": "Case not found."})
                try:
                    return self._json(
                        200, sensor_badges.annotate(app.assistants.sensors(u, unquote(parts[2])))
                    )
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except KeyError:
                    return self._json(404, {"error": "Case not found."})
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except Exception as exc:
                    _log_sensor_unavailable(url.path, exc)
                    return self._json(
                        503,
                        {
                            "error": "Sensor readings unavailable; continue the ordinary quality check manually."
                        },
                    )
            if url.path.startswith("/api/cases/") and url.path.endswith("/sensor-drafts"):
                parts = url.path.strip("/").split("/")
                if len(parts) != 4:
                    return self._json(404, {"error": "Case not found."})
                try:
                    return self._json(200, sensor_review_draft.read_drafts(s, u, unquote(parts[2])))
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except KeyError:
                    return self._json(404, {"error": "Case not found."})
                except Exception as exc:
                    _log_sensor_unavailable(url.path, exc)
                    return self._json(
                        503,
                        {
                            "error": "Sensor review drafts unavailable; use the manual route: manual-sensor-review."
                        },
                    )
            if url.path.startswith("/api/cases/") and url.path.endswith("/home-case"):
                parts = url.path.strip("/").split("/")
                if len(parts) != 4:
                    return self._json(404, {"error": "Home case not found."})
                try:
                    return self._json(200, s.home_case_view(u, unquote(parts[2])))
                except KeyError:
                    return self._json(404, {"error": "Home case not found."})
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
            if url.path.startswith("/api/cases/") and url.path.endswith("/representative-view"):
                parts = url.path.strip("/").split("/")
                if len(parts) != 4:
                    return self._json(404, {"error": "Case not found."})
                if u.get("role") not in controls.RESIDENT_VIEW_ROLES:
                    return self._json(
                        403,
                        {"error": "Representative views need current resident-workflow staff."},
                    )
                try:
                    rep_ref = q.get("representative_ref", [None])[0]
                    session_id = q.get("session_id", [None])[0]
                    return self._json(
                        200,
                        s.representative_view(
                            u,
                            unquote(parts[2]),
                            rep_ref,
                            session_id=session_id,
                        ),
                    )
                except PermissionError as e:
                    return self._json(403, {"error": str(e)})
                except KeyError:
                    return self._json(404, {"error": "Case not found."})
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
            if url.path.startswith("/api/cases/"):
                from zava_forward.api import nomination_routes

                d = s.detail(url.path.rsplit("/", 1)[1], u)
                if not d:
                    return self._json(404, {"error": "Case not found."})
                d = nomination_routes.project_case_nomination_routes(d, user=u)
                if parse_qs(url.query).get("view", [None])[0] == "nomination-routes-html":
                    if not nomination_routes.nomination_routes_visible(u):
                        return self._json(
                            403,
                            {"error": "Your role does not include referral and challenge routes."},
                        )
                    html_doc = nomination_routes.render_accessible_nomination_route_html(d, user=u)
                    return self._send(200, html_doc.encode("utf-8"), "text/html; charset=utf-8")
                return self._json(200, d)
            if url.path == "/api/audit-check":
                return self._json(200, s.verify_ledger())
            return self._json(404, {"error": "Not found."})

        def _rule_alerts(self, user, path, body, query=None):
            if not projection.allowed(user, "law"):
                return self._json(403, {"error": "Your role does not include this."})
            parts = [unquote(p) for p in path.strip("/").split("/")]
            try:
                with app.law_lock:
                    engine = app.rule_engine()
                    day = datetime.now(UTC).date().isoformat()
                    if body is None and parts == ["api", "law", "alerts"]:
                        case_id = (query or {}).get("case", [None])[0]
                        if case_id:
                            app.store.detail(case_id, user)
                        return self._json(
                            200,
                            _guard_alerts_payload(
                                engine.alerts(user, case_id), app.guard_telemetry, day
                            ),
                        )
                    if body is not None and len(parts) == 4 and parts[2] == "checks":
                        if body:
                            raise ValueError("Check inputs, trigger and time are server-derived.")
                        app.store.detail(parts[3], user)
                        checkpoint = engine.run(app.store, parts[3])
                        checkpoint["checks"] = [
                            c
                            for c in checkpoint["checks"]
                            if user["role"] in c["audience"] or user["email"] == c["decision_owner"]
                        ]
                        return self._json(
                            200, _guard_checkpoint_payload(checkpoint, app.guard_telemetry, day)
                        )
                    if body is not None and len(parts) == 5 and parts[2] == "alerts":
                        if app.provider.name != "trusted-proxy":
                            raise PermissionError("Alert decisions require a trusted named owner.")
                        if set(body) != {"note"}:
                            raise ValueError(
                                "Only note is accepted; actor and date are server-derived."
                            )
                        engine.disposition(user, parts[3], parts[4], body["note"])
                        return self._json(200, {"ok": True})
            except PermissionError as exc:
                return self._json(403, {"error": str(exc)})
            except KeyError:
                return self._json(404, {"error": "Case not found."})
            except ValueError as exc:
                if app.law is not None and hasattr(app.store, "db"):
                    return self._json(400, {"error": str(exc)})
                return self._json(
                    503,
                    {"status": "unknown", "error": str(exc), "safe_route": rule_engine.SAFE_ROUTE},
                )
            except Exception:
                logging.getLogger(__name__).exception("Rule alert service unavailable")
                return self._json(
                    503,
                    {
                        "status": "unknown",
                        "error": "Rule alert service unavailable.",
                        "safe_route": rule_engine.SAFE_ROUTE,
                    },
                )
            return self._json(404, {"error": "Rule alert route not found."})

        def _rulecards(self, user, path, body):
            if not projection.allowed(user, "law"):
                return self._json(403, {"error": "Your role does not include this."})
            parts = [unquote(p) for p in path.strip("/").split("/")]
            if body is not None:
                capability = rulecards.AUTHOR if len(parts) == 3 else rulecards.OWNER
                if app.provider.name != "trusted-proxy" or capability not in user.get(
                    "rule_roles", []
                ):
                    return self._json(
                        403,
                        {
                            "error": "A provisioned rule author or named owner capability is required."
                        },
                    )
            if app.law is None:
                return self._json(503, {"error": "The law store is not loaded."})
            rules = app.law.rules
            rules.canonical = lambda name: identity.canonical(app.store, name, strict=True)
            rules.distinct = lambda actor, author: identity.distinct(app.store, actor, author)
            try:
                with app.law_lock:
                    day = datetime.now(UTC).date().isoformat()
                    if body is None:
                        if len(parts) == 3:
                            pairs = [
                                _guard_rulecard_dict(app.law, c, day, app.guard_telemetry)
                                for c in rules.cards()
                            ]
                            return self._json(
                                200,
                                {
                                    "cards": [p[0] for p in pairs],
                                    "output_guard": merge_guard_statuses(
                                        [p[1] for p in pairs], telemetry=app.guard_telemetry
                                    ),
                                },
                            )
                        if len(parts) == 4 and parts[3] == "reviews":
                            return self._json(
                                200,
                                _guard_rule_reviews_payload(
                                    rules.reviews(), app.guard_telemetry, day
                                ),
                            )
                        if len(parts) == 4:
                            history = rules.history(parts[3])
                            if not history:
                                return self._json(404, {"error": "Card not found."})
                            pairs = [
                                _guard_rulecard_dict(app.law, c, day, app.guard_telemetry)
                                for c in history
                            ]
                            return self._json(
                                200,
                                {
                                    "versions": [p[0] for p in pairs],
                                    "active_version": rules.is_active(parts[3]),
                                    "output_guard": merge_guard_statuses(
                                        [p[1] for p in pairs], telemetry=app.guard_telemetry
                                    ),
                                },
                            )
                    elif len(parts) == 3:
                        allowed = {"card_id", *rulecards.FIELDS}
                        if set(body) - allowed:
                            raise ValueError(
                                "Only card fields are accepted; authority is server-derived."
                            )
                        owner = body.get("approver")
                        if not isinstance(owner, str):
                            raise ValueError("approver must be a provisioned staff email.")
                        owner = owner.strip().lower()
                        person = app.store.staff.get(owner)
                        if identity.ENTRA_EMAIL.fullmatch(owner):
                            # An Entra-derived identity names one tenant object id; it cannot equal any staff email.
                            person = dict(email=owner, role=projection.STAFF_ROLES[0])
                        if not person or person.get("role") not in projection.STAFF_ROLES:
                            raise ValueError(
                                "approver must be a provisioned staff email or an Entra staff identity."
                            )
                        fields = {k: v for k, v in body.items() if k != "card_id"}
                        fields["approver"] = person["email"].strip().lower()
                        cid = body.get("card_id")
                        cid = cid.strip() if isinstance(cid, str) else cid
                        if identity.is_entra(user) and not identity.link(
                            app.store, user, strict=True
                        ):
                            raise rulecards.RuleError("identity continuity is unavailable")
                        version = rules.propose(
                            cid, user["email"].strip().lower(), rulecards.AUTHOR, **fields
                        )
                        pairs = [
                            _guard_rulecard_dict(app.law, c, day, app.guard_telemetry)
                            for c in rules.history(cid)
                        ]
                        return self._json(
                            201,
                            {
                                "version": version,
                                "versions": [p[0] for p in pairs],
                                "output_guard": merge_guard_statuses(
                                    [p[1] for p in pairs], telemetry=app.guard_telemetry
                                ),
                            },
                        )
                    elif len(parts) == 6:
                        if set(body) - {"note"}:
                            raise ValueError(
                                "Only note is accepted; authority and event dates are server-derived."
                            )
                        cid, version, action = parts[3], int(parts[4]), parts[5]
                        actions = {
                            "approve": rules.approve,
                            "activate": rules.activate,
                            "hold": rules.hold,
                            "release": rules.release,
                            "retire": rules.retire,
                        }
                        if action not in actions or not 1 <= version <= 2147483647:
                            return self._json(404, {"error": "Rule action not found."})
                        if identity.is_entra(user) and not identity.link(
                            app.store, user, strict=True
                        ):
                            raise rulecards.RuleError("identity continuity is unavailable")
                        args = (cid, version, user["email"].strip().lower(), rulecards.OWNER)
                        if action == "hold":
                            rules.hold(*args, note=body.get("note"))
                        else:
                            actions[action](*args)
                        pairs = [
                            _guard_rulecard_dict(app.law, c, day, app.guard_telemetry)
                            for c in rules.history(cid)
                        ]
                        return self._json(
                            200,
                            {
                                "versions": [p[0] for p in pairs],
                                "output_guard": merge_guard_statuses(
                                    [p[1] for p in pairs], telemetry=app.guard_telemetry
                                ),
                            },
                        )
            except rulecards.RuleError as e:
                return self._json(409, {"error": str(e)})
            except ValueError as e:
                return self._json(400, {"error": str(e)})
            return self._json(404, {"error": "Rule route not found."})

        def _chat(self, user, path, body):
            """Chat and memory. The owner is always the signed-in user; no request field names an owner."""
            c, s, parts = app.chat, app.store, path.strip("/").split("/")[2:]
            post = body is not None
            if post and not isinstance(body, dict):
                return self._json(400, {"error": "Chat request must be an object."})
            try:
                if not post and parts == ["skills"]:
                    c.current_user(user)
                    return self._json(200, {"skills": chat_skills()})
                if not post and parts == ["status"]:
                    c.current_user(user)
                    demo = ai_registry.demo_activation_honoured(CHAT_TASK)
                    dec = c.privacy.decision()
                    return self._json(
                        200,
                        {
                            "warning": CHAT_WARNING,
                            "retention": dec["retention"],
                            "storage_approved": dec["approved"],
                            "provider_position": dec["provider_position"],
                            "activation": "demo-only"
                            if demo
                            else "disabled; approval evidence required",
                            "demo_activation": demo,
                            "demo_disclaimer": (
                                ai_registry.DEMO_ACTIVATION["disclaimer"]
                                + (
                                    " AI answers are on hold: an open suspension covers AI work, so replies use rules only."
                                    if s.continuity_block(CHAT_TASK)
                                    else ""
                                )
                            )
                            if demo
                            else None,
                            "role_limits": all_role_limits(output_tokens=app.panel.output_tokens),
                            "your_role_limits": role_limits(
                                c.current_user(user).get("role"),
                                output_tokens=app.panel.output_tokens,
                            ),
                            "output_guard": app.guard_telemetry.snapshot(),
                            "limits": {
                                "calls_per_turn": 1,
                                "calls_per_request": CALLS_PER_REQUEST,
                                "retries": 1,
                                "output_tokens": app.panel.output_tokens,
                                "turns_per_thread": MAX_THREAD_TURNS,
                                "context_chars": MAX_INPUT_CHARS,
                                "history_chars": MAX_HISTORY_CHARS,
                                "memory_used": False,
                                "memory_caps": dict(MEMORY_CAPS),
                                "agent_depth": AGENT_DEPTH,
                                "calls_per_request_basis": CALLS_PER_REQUEST_BASIS,
                                "authority": "engineering caps, not spend authorization",
                            },
                        },
                    )
                if parts and parts[0] == "regulatory":
                    self._regulatory_access(user)
                    if not post and parts == ["regulatory", "status"]:
                        return self._json(
                            200,
                            {
                                "label": "synthetic-demo",
                                "enabled": True,
                                "privacy": app.regulatory.privacy_status(user),
                                "usage": app.regulatory.usage_status(user),
                                "output_guard": app.guard_telemetry.snapshot(),
                                "warning": CHAT_WARNING,
                            },
                        )
                    if not post and parts == ["regulatory", "inbox"]:
                        return self._json(200, app.regulatory.inbox(user))
                    if not post and parts == ["regulatory", "usage"]:
                        return self._json(200, app.regulatory.usage_status(user))
                    if post and parts == ["regulatory", "threads"]:
                        if set(body) != {"case_id"}:
                            raise ValueError("Only case_id is accepted.")
                        return self._json(200, {"id": app.regulatory.start(user, body["case_id"])})
                    if len(parts) == 3 and parts[1] == "threads" and not post:
                        return self._json(200, app.regulatory.history(user, parts[2]))
                    if len(parts) == 4 and parts[1] == "threads" and post:
                        if parts[3] == "ask" and set(body) - {plain_language.FIELD} == {"content"}:
                            plain, body = plain_language.split_flag(body)
                            with app.law_lock:
                                return self._json(
                                    200,
                                    plain_language.apply(
                                        app.regulatory.ask(user, parts[2], body["content"]),
                                        plain,
                                        telemetry=app.guard_telemetry,
                                    ),
                                )
                        if parts[3] == "doubt" and set(body) == {"turn"}:
                            return self._json(
                                200, app.regulatory.doubt(user, parts[2], body["turn"])
                            )
                        raise ValueError("Only content for ask or turn for doubt is accepted.")
                    return self._json(404, {"error": "Regulatory chat route not found."})
                if not post and parts == ["threads"]:
                    current = c.current_user(user)
                    threads = s.chat_list_threads(current)
                    trusted = app.provider.name == "trusted-proxy"
                    role = user["role"] if trusted else current["role"]
                    permitted = not trusted or "regulatory_chat" in user.get("rule_roles", [])
                    threads = [
                        t
                        for t in threads
                        if not t["title"].startswith(REGULATORY_TASK + ":")
                        or permitted
                        and t["owner_role"] == role
                    ]
                    return self._json(200, threads)
                if not post and len(parts) == 2 and parts[0] == "threads":
                    current = c.current_user(user)
                    thread = s.chat_resume(current, parts[1])
                    if thread["title"].startswith(REGULATORY_TASK + ":"):
                        self._regulatory_access(user)
                        thread = app.regulatory.history(user, parts[1])
                    else:
                        thread = c.scrub_thread(current, thread)
                    return self._json(200, thread)
                if not post and parts == ["memory"]:
                    return self._json(200, c.privacy.list_memory(c.current_user(user)))
                if not post and parts == ["memory", "status"]:
                    return self._json(
                        200,
                        c.privacy.memory_status(
                            c.current_user(user),
                            (parse_qs(urlparse(self.path).query).get("task") or [""])[0],
                        ),
                    )
                if post and parts == ["unstored-ask"]:
                    if set(body) - {"content", "skill", "case_id", plain_language.FIELD}:
                        app.panel.record_validation_refused(user)
                        raise ValueError("Only content, skill and case_id are accepted.")
                    try:
                        plain, body = plain_language.split_flag(body)
                    except ValueError:
                        app.panel.record_validation_refused(user)
                        raise
                    u = c.current_user(user)
                    if c.privacy.decision()["approved"]:
                        raise ValueError("Chat storage is approved. Use a chat thread.")
                    return self._json(
                        200,
                        plain_language.apply(
                            app.panel.ask_unstored(
                                u,
                                str(body.get("case_id") or ""),
                                body.get("content"),
                                skill=body.get("skill"),
                            ),
                            plain,
                            telemetry=app.guard_telemetry,
                        ),
                    )
                if post and parts == ["threads"]:
                    u = c.current_user(user)
                    if body.get("case_id") and s.detail(body["case_id"], u) is None:
                        raise ChatNotFound("case")
                    return self._json(
                        200,
                        {
                            "id": c.privacy.start_thread(
                                u, body.get("case_id", ""), body.get("task", "")
                            )
                        },
                    )
                if post and len(parts) == 3 and parts[0] == "threads":
                    tid = parts[1]
                    try:
                        u = c.current_user(user)
                        thread = s.chat_resume(u, tid)
                    except (PermissionError, LookupError):
                        if parts[2] in ("messages", "ask"):
                            app.panel.record_rejected(user, tid)
                        raise
                    if thread["title"].startswith(REGULATORY_TASK + ":"):
                        try:
                            self._regulatory_access(user)
                        except ChatForbidden:
                            if parts[2] in ("messages", "ask"):
                                app.panel.record_rejected(user, tid)
                            raise
                        u, _ = app.regulatory.thread(user, tid)
                        if parts[2] not in ("archive", "delete"):
                            raise ValueError("Use the bounded regulatory endpoint for this thread.")
                    if parts[2] == "messages":
                        answer = app.panel.ask(u, tid, body.get("content"))
                        return self._json(200, dict(answer, withheld=answer["kind"] == "withheld"))
                    if parts[2] == "ask":
                        if set(body) - {"content", "skill", plain_language.FIELD}:
                            app.panel.record_validation_refused(u, tid)
                            raise ValueError("Only content and skill are accepted.")
                        try:
                            plain, body = plain_language.split_flag(body)
                        except ValueError:
                            app.panel.record_validation_refused(u, tid)
                            raise
                        if "skill" in body and body["skill"] is None:
                            app.panel.record_validation_refused(u, tid)
                            raise ValueError("Choose a listed skill or omit skill for legacy chat.")
                        return self._json(
                            200,
                            plain_language.apply(
                                app.panel.ask(u, tid, body.get("content"), skill=body.get("skill")),
                                plain,
                                telemetry=app.guard_telemetry,
                            ),
                        )
                    if parts[2] == "proposals":
                        # Proposal-only: the existing assistants path queues it for the independent review.
                        c.privacy._require()
                        t = s.chat_resume(u, tid)
                        if not t["case_id"]:
                            raise ValueError("Open the panel from a case to request a proposal.")
                        p = app.assistants.invoke(
                            u, str(body.get("capability") or ""), t["case_id"]
                        )
                        s.chat_add_message(
                            u,
                            tid,
                            "assistant",
                            "Proposal requested. It needs a separate source check and role review before anything changes.",
                            evidence=[p["id"]] if isinstance(p, dict) and p.get("id") else (),
                        )
                        return self._json(202, p)
                    if parts[2] == "archive":
                        return self._json(200, s.chat_archive(u, tid))
                    if parts[2] == "delete":
                        s.chat_delete(u, tid)
                        return self._json(200, {"ok": True})
                if not post and parts == ["breakglass", "notices"]:
                    return self._json(
                        200, {"notices": c.access_notices(user), "disclaimer": DEMO_DISCLAIMER}
                    )
                if post and parts == ["memory"]:
                    return self._json(
                        200,
                        {
                            "id": c.privacy.add_memory(
                                c.current_user(user),
                                body.get("content", ""),
                                task=str(body.get("task") or ""),
                            )
                        },
                    )
                if post and parts == ["memory", "opt-in"]:
                    c.privacy.opt_in(c.current_user(user), body.get("acknowledged"))
                    return self._json(200, {"ok": True})
                if post and parts == ["memory", "opt-out"]:
                    return self._json(200, {"deleted": c.privacy.opt_out(c.current_user(user))})
                if (
                    post
                    and len(parts) == 3
                    and parts[0] == "memory"
                    and parts[2] in ("edit", "delete")
                ):
                    u = c.current_user(user)
                    if parts[2] == "edit":
                        c.privacy.edit_memory(u, parts[1], body.get("content", ""))
                    else:
                        c.privacy.delete_memory(u, parts[1])
                    return self._json(200, {"ok": True})
                if post and parts == ["memory", "global"]:
                    c.privacy.set_global(c.current_user(user), body.get("enabled") is True)
                    return self._json(200, {"ok": True})
                if post and parts == ["memory", "task"]:
                    c.privacy.set_task(
                        c.current_user(user),
                        str(body.get("task") or ""),
                        body.get("enabled") is True,
                    )
                    return self._json(200, {"ok": True})
                if post and parts == ["memory", "erase"]:
                    return self._json(200, {"erased": c.erase_memory(user)})
                if post and parts == ["breakglass"]:
                    return self._json(
                        200,
                        c.break_glass(
                            user, body.get("target"), body.get("purpose"), body.get("minutes", 15)
                        ),
                    )
            except (ChatNotFound, LookupError):
                return self._json(404, {"error": "Not found."})
            except (ChatForbidden, ChatNotApproved, PermissionError) as e:
                return self._json(403, {"error": str(e)})
            except (ValueError, TypeError) as e:
                return self._json(400, {"error": str(e)})
            except ConflictError:
                return self._json(
                    409,
                    {
                        "error": "Someone else changed this at the same moment. Reload and try again."
                    },
                )
            except Exception:
                if parts and parts[0] == "regulatory":
                    logging.getLogger(__name__).exception("Synthetic regulatory chat unavailable")
                    return self._json(
                        503,
                        {
                            "error": "Regulatory chat failed. A stored turn or inbox receipt may already exist; reload before retrying. Use the independent human safety route."
                        },
                    )
                raise
            return self._json(404, {"error": "Not found."})

        def _regulatory_access(self, user):
            if app.provider.name == "trusted-proxy" and "regulatory_chat" not in user.get(
                "rule_roles", []
            ):
                raise ChatForbidden("A separately assigned RegulatoryChat capability is required.")

        def _forms(self, user, path, body):
            parts = path.strip("/").split("/")
            try:
                if path == "/api/form-schemas":
                    if body is None:
                        return self._json(200, {"schemas": forms.list_schemas(app.store, user)})
                    return self._json(201, forms.register_schema(app.store, user, body))
                if (
                    len(parts) == 5
                    and parts[:2] == ["api", "form-schemas"]
                    and parts[4] == "approval"
                ):
                    if (
                        not isinstance(body, dict)
                        or set(body) != {"evidence"}
                        or not parts[3].isdigit()
                    ):
                        return self._json(400, {"error": "Send only the approval evidence text."})
                    return self._json(
                        200,
                        forms.approve_schema(
                            app.store, user, parts[2], int(parts[3]), body["evidence"]
                        ),
                    )
                if len(parts) == 7:
                    if not held_download_enabled(app.provider.name):
                        return self._json(404, {"error": "Not found."})
                    if not isinstance(body, dict) or body.get("draft_id") != unquote(parts[4]):
                        return self._json(
                            400, {"error": "Supply the saved Held export of this working review."}
                        )
                    saved = body if saved_export_ids_are_text(body) else {}
                    checked = form_export.export_freshness(
                        app.store, user, unquote(parts[2]), saved
                    )
                    return self._send(
                        200,
                        json.dumps(checked),
                        "application/json; charset=utf-8",
                        {"Cache-Control": "private, no-store"},
                    )
                if len(parts) == 6 and parts[5] == "proposal-freshness":
                    return self._send(
                        200,
                        json.dumps(
                            form_review.proposal_freshness(
                                app.store, user, unquote(parts[2]), unquote(parts[4])
                            )
                        ),
                        "application/json; charset=utf-8",
                        {"Cache-Control": "private, no-store"},
                    )
                if len(parts) == 6:
                    if not held_download_enabled(app.provider.name):
                        return self._json(404, {"error": "Not found."})
                    export = form_export.draft_export(
                        app.store, user, unquote(parts[2]), unquote(parts[4])
                    )
                    if export.get("status") != "Held":
                        return self._json(
                            409, {"error": export.get("notice") or "The Held draft is unavailable."}
                        )
                    return self._send(
                        200,
                        json.dumps(export),
                        "application/json; charset=utf-8",
                        {
                            "Content-Disposition": f'attachment; filename="{HELD_EXPORT_FILENAME}"',
                            "Cache-Control": "private, no-store",
                        },
                    )
                if parts[3] == "form-review":
                    if body is None:
                        view = form_review.view(app.store, user, parts[2])
                        if held_download_enabled(app.provider.name):
                            view["held_download_enabled"] = True
                        return self._json(200, view)
                    return self._json(201, form_review.action(app.store, user, parts[2], body))
                if body is None:
                    return self._json(
                        200, {"batches": forms.list_candidates(app.store, user, parts[2])}
                    )
                return self._json(201, forms.stage_candidates(app.store, user, parts[2], body))
            except DocumentStoreError:
                return self._json(
                    502,
                    {
                        "error": "The document store is unavailable. Reload before retrying; no approval or submission occurred."
                    },
                )
            except ConflictError:
                return self._json(
                    409, {"error": "The form or source changed. Reload before retrying."}
                )
            except PermissionError as error:
                return self._json(403, {"error": str(error)})
            except KeyError:
                return self._json(404, {"error": "Form source or case not found."})
            except ValueError as error:
                return self._json(400, {"error": str(error)})
            except Exception as error:
                logging.getLogger(__name__).error(
                    "Form operation failed (%s)", type(error).__name__
                )
                return self._json(
                    503,
                    {
                        "error": "Form storage failed. Reload before retrying; no approval or submission occurred."
                    },
                )

        def _procurement(self, s, u, parts, body):
            """Package, capacity and work-order writes. Returns the refreshed list the screen shows."""
            controls.refuse_bulk(body)
            kind, rest = parts[1], parts[2:]
            if kind == "packages" and not rest:
                s.create_package(
                    u,
                    body.get("name"),
                    body.get("period_from"),
                    body.get("period_to"),
                    body.get("scope"),
                    body.get("contract_ref"),
                    body.get("contract_version"),
                )
            elif kind == "packages" and len(rest) == 2 and rest[1] == "rescope":
                s.rescope_package(u, rest[0], body.get("scope"), body.get("reason"))
            elif kind == "packages" and len(rest) == 2 and rest[1] == "capacity":
                s.set_capacity(
                    u,
                    rest[0],
                    body.get("contractor"),
                    body.get("offered"),
                    body.get("committed"),
                    body.get("evidence", ""),
                    body.get("details"),
                )
            elif kind == "packages" and len(rest) == 2 and rest[1] == "consultation":
                s.record_consultation(u, rest[0], body)
            elif kind == "workorders" and not rest:
                s.issue_work_order(
                    u,
                    body.get("package"),
                    body.get("case_id"),
                    body.get("scope", ""),
                    body.get("resident_bindings"),
                )
            elif kind == "workorders" and len(rest) == 2 and rest[1] in WO_ACTIONS:
                WO_ACTIONS[rest[1]](s, u, rest[0], body)
            else:
                raise KeyError("route")
            try:
                return dict(packages=s.list_packages(u), work_orders=s.list_work_orders(u))
            except Exception as error:
                from zava_forward.core.appointments import AppointmentCommittedError

                raise AppointmentCommittedError(
                    "The procurement change committed. Reload its history; do not repeat it."
                ) from error

        def do_POST(self):
            url = urlparse(self.path)
            try:
                body = self._body()
                if not isinstance(body, dict):
                    raise ValueError("Request must be an object.")
            except ValueError:
                if url.path in ("/api/bulk-edits/preview", "/api/bulk-edits/apply"):
                    actor = self._user()
                    if actor:
                        app.store.audit(
                            actor["email"],
                            "bulk_edit_rejected",
                            "-",
                            "Malformed bulk request object.",
                        )
                if (self.headers.get("Content-Type") or "").split(";")[
                    0
                ].strip().lower() == "application/x-www-form-urlencoded":
                    return self._json(
                        400,
                        {
                            "error": "This form needs scripts turned on to send. Nothing was recorded; turn scripts on and try again, or use the manual route."
                        },
                    )
                return self._json(400, {"error": "Could not read that."})
            if url.path == "/api/login":
                if not hasattr(app.provider, "login"):
                    return self._json(
                        404, {"error": "Sign-in is handled by your organisation's single sign-on."}
                    )
                tok = app.provider.login(body.get("email"), body.get("password"))
                if not tok:
                    return self._json(401, {"error": "Email or password not recognised."})
                ck = f"zf_session={tok}; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800" + (
                    "; Secure" if os.environ.get("ZF_SECURE_COOKIE") else ""
                )
                return self._json(200, {"ok": True}, {"Set-Cookie": ck})
            u = self._user()
            if not u:
                return self._json(401, {"error": "Please sign in."})
            if app.provider.name == "trusted-proxy" and self.headers.get("X-ZF-CSRF") != "1":
                return self._json(403, {"error": "Missing request header."})
            if u.get("view_only") and url.path != "/api/logout":
                return self._json(
                    403,
                    {
                        "error": "Administrator access shows every option but changes nothing; a staff role is needed to act."
                    },
                )
            if simulator_admin.handles(url.path):
                return self._json(*simulator_admin.handle(app.store, u, "POST", url.path, body))
            if url.path == "/api/logout":
                if app.provider.name == "trusted-proxy":
                    if body.get("switchAccount") is True:
                        print("auth flow: account-switch-requested", flush=True)
                    else:
                        print("auth flow: sign-out-requested", flush=True)
                return self._json(
                    200,
                    app.provider.logout_response(switch=body.get("switchAccount") is True),
                    {"Set-Cookie": "zf_session=; Max-Age=0; Path=/"},
                )
            s = app.store
            if not projection.allowed(u, "post", "POST"):
                turn = url.path.strip("/").split("/")
                if (
                    len(turn) == 5
                    and turn[:3] == ["api", "chat", "threads"]
                    and turn[4] in ("messages", "ask")
                ):
                    app.panel.record_rejected(u, turn[3])
                if turn == ["api", "chat", "unstored-ask"]:
                    app.panel.record_rejected_unstored(u)
                if url.path in ("/api/bulk-edits/preview", "/api/bulk-edits/apply"):
                    s.audit(
                        u["email"],
                        "bulk_edit_rejected",
                        "-",
                        "Role cannot use administrative bulk edits.",
                    )
                return self._json(403, {"error": "Your role does not include this."})
            if url.path.startswith("/api/law/alerts/") or url.path.startswith("/api/law/checks/"):
                return self._rule_alerts(u, url.path, body)
            if url.path == "/api/law/cards" or url.path.startswith("/api/law/cards/"):
                return self._rulecards(u, url.path, body)
            if url.path == "/api/aftercare" or url.path.startswith("/api/aftercare/"):
                return self._aftercare("POST", u, url.path, body, {})
            if url.path.startswith("/api/chat"):
                return self._chat(u, url.path, body)
            parts = url.path.strip("/").split("/")
            if (
                url.path == "/api/form-schemas"
                or (
                    len(parts) == 5
                    and parts[:2] == ["api", "form-schemas"]
                    and parts[4] == "approval"
                )
                or (
                    len(parts) == 4
                    and parts[:2] == ["api", "cases"]
                    and parts[3] in ("form-candidates", "form-review")
                )
                or (
                    len(parts) == 7
                    and parts[:2] == ["api", "cases"]
                    and parts[3] == "form-review"
                    and parts[5:] == ["held-export", "freshness"]
                )
            ):
                return self._forms(u, url.path, body)
            try:
                if url.path == "/api/ranking/publish":
                    from zava_forward.core.ranking_publication import (
                        ArchiveWriteUncertainError,
                        DurabilityUnconfirmedError,
                    )

                    try:
                        return self._json(200, s.publish_ranking_snapshot(u))
                    except ArchiveWriteUncertainError:
                        return self._json(
                            409,
                            {
                                "error": "The ranking record may or may not be stored: the archive did not confirm the write and nothing was rolled back. It has been audited as unconfirmed; publish again to confirm it, or ask a named owner to check the archive before relying on it.",
                                "outcome": "committed_unconfirmed",
                            },
                        )
                    except DurabilityUnconfirmedError:
                        return self._json(
                            409,
                            {
                                "error": "The ranking record was written but its archive folder could not be confirmed as durable. It has been audited as unconfirmed; ask a named owner to check the archive before relying on it.",
                                "outcome": "committed_unconfirmed",
                            },
                        )
                if url.path == "/api/exceptions/recovery":
                    try:
                        return self._json(
                            200,
                            s.request_exception_recovery(
                                u,
                                exception_register.staff_from_env(os.environ),
                                body.get("key"),
                                body.get("action"),
                                body.get("reason"),
                            ),
                        )
                    except PermissionError as e:
                        return self._json(403, {"error": str(e)})
                    except ValueError as e:
                        return self._json(400, {"error": str(e)})
                if url.path == "/api/bulk-edits/preview":
                    return self._json(200, s.bulk_edit_preview(u, body))
                if url.path == "/api/bulk-edits/apply":
                    return self._json(200, s.bulk_edit_apply(u, body))
                if url.path == "/api/handoffs/escalate-overdue":
                    if u["role"] not in MANAGER_ROLES:
                        raise PermissionError(
                            "Only a programme manager can escalate overdue handoffs."
                        )
                    limit = _parse_max_age_hours(body.get("max_age_hours"))
                    as_of_raw = body.get("as_of")
                    if as_of_raw is not None and not isinstance(as_of_raw, str):
                        raise ValueError("Ageing needs an as-of time with a timezone.")
                    from zava_forward.core.sqlstore import CommittedReloadError

                    try:
                        return self._json(
                            200,
                            s.escalate_overdue_handoffs(
                                u,
                                as_of=as_of_raw or None,
                                max_age_hours=limit,
                                reason=body.get("reason"),
                            ),
                        )
                    except CommittedReloadError as error:
                        return self._json(409, {"error": str(error), "outcome": "committed"})
                if len(parts) == 4 and parts[:2] == ["api", "assistants"] and parts[3] == "invoke":
                    return self._json(202, app.assistants.invoke(u, parts[2], body.get("case_id")))
                if url.path in (
                    "/api/assistants/simulation/quality/observe",
                    "/api/assistants/simulation/quality/request",
                ):
                    return self._json(200, app.simulation_act(u, url.path.rsplit("/", 1)[1]))
                if url.path == "/api/assistants/releases":
                    return self._json(201, app.assistants.record_release(u, body))
                if (
                    len(parts) == 5
                    and parts[:3] == ["api", "assistants", "releases"]
                    and parts[4] in ("suspend", "revoke")
                ):
                    return self._json(
                        200,
                        app.assistants.change_release(
                            u,
                            parts[3],
                            "suspended" if parts[4] == "suspend" else "revoked",
                            body.get("reason"),
                        ),
                    )
                if (
                    len(parts) == 5
                    and parts[:3] == ["api", "assistants", "proposals"]
                    and parts[4] == "review"
                ):
                    return self._json(
                        200,
                        app.assistants.review(
                            u,
                            parts[3],
                            body.get("action"),
                            body.get("revision"),
                            body.get("note", ""),
                            body.get("output"),
                            body.get("source_verified", False),
                        ),
                    )
                if (
                    len(parts) == 5
                    and parts[:3] == ["api", "assistants", "proposals"]
                    and parts[4] == "challenge"
                ):
                    return self._json(200, app.assistants.challenge(u, parts[3], body))
                if url.path == "/api/time/acknowledge":
                    ver = app.time.acknowledge(u)
                    s.audit(u["email"], "time_notice_acknowledged", "-", f"notice {ver}")
                    return self._json(200, app.time.status(u))
                if url.path == "/api/time/request-enable":
                    if u["role"] not in MANAGER_ROLES:
                        raise PermissionError("Only a manager can request the enabling action.")
                    refs = app.time.request_enable(u)
                    s.audit(
                        u["email"],
                        "time_capture_enable_requested",
                        "-",
                        f"as {u['role']}; DPIA {refs['dpia_ref']}; consultation {refs['consultation_ref']}; notice {refs['notice_ref']}",
                    )
                    return self._json(200, app.time.status(u))
                if url.path == "/api/time/enable":
                    if u["role"] not in MANAGER_ROLES:
                        raise PermissionError("Only a manager can take the enabling action.")
                    refs = app.time.activate(u)
                    s.audit(
                        u["email"],
                        "time_capture_enabled",
                        "-",
                        f"requested by {refs['requested_by']} ({refs['requested_role']}), enabled as {u['role']}; DPIA {refs['dpia_ref']}; consultation {refs['consultation_ref']}; notice {refs['notice_ref']}",
                    )
                    return self._json(200, app.time.status(u))
                if url.path == "/api/time":
                    s._case(body.get("case_id"))
                    app.time.record(
                        u, body.get("case_id"), body.get("minutes"), body.get("activity")
                    )
                    return self._json(200, {"ok": True})
                if url.path == "/api/ledger/digest":
                    if u["role"] not in MANAGER_ROLES:
                        raise PermissionError("Only a manager can write a ledger digest.")
                    return self._json(
                        200,
                        {
                            "written": os.path.basename(s.write_digest()),
                            "report": s.verify_ledger(),
                        },
                    )
                if parts[:2] == ["api", "continuity"] and len(parts) == 3 and parts[2] == "suspend":
                    from zava_forward.core.continuity import IncidentCommittedError

                    try:
                        result = s.suspend(u, body)
                    except IncidentCommittedError as error:
                        return self._json(409, {"error": str(error), "outcome": "committed"})
                    return self._json(200, result)
                if (
                    parts[:2] == ["api", "continuity"]
                    and len(parts) == 3
                    and parts[2] in CONTINUITY_ACTIONS
                ):
                    from zava_forward.core.continuity import IncidentCommittedError

                    try:
                        if parts[2] == "restart-decide":
                            result = s.restart_decide(
                                u, body, trusted_route=app.provider.name == "trusted-proxy"
                            )
                        else:
                            result = getattr(s, CONTINUITY_ACTIONS[parts[2]])(u, body)
                    except IncidentCommittedError as error:
                        return self._json(409, {"error": str(error), "outcome": "committed"})
                    return self._json(200, result)
                if (
                    parts[:2] == ["api", "governance"]
                    and len(parts) == 3
                    and parts[2] in GOVERNANCE_ACTIONS
                ):
                    if parts[2] == "evidence-record":
                        from zava_forward.core.governance import GovernanceCommittedError

                        try:
                            result = s.rai_evidence_record(u, body)
                        except GovernanceCommittedError as error:
                            return self._json(409, {"error": str(error), "outcome": "committed"})
                        try:
                            encoded = json.dumps(result)
                        except Exception:
                            logging.getLogger(__name__).exception(
                                "RAI claim persisted; response encoding failed"
                            )
                            return self._json(
                                409,
                                {
                                    "error": "The claim was recorded. Reload and reconcile its event reference before another action.",
                                    "outcome": "committed",
                                },
                            )
                        return self._send(200, encoded)
                    return self._json(200, getattr(s, GOVERNANCE_ACTIONS[parts[2]])(u, body))
                if url.path == "/api/import-check":
                    if "xlsx_base64" in body:
                        try:
                            data = base64.b64decode(body["xlsx_base64"], validate=True)
                        except (ValueError, TypeError):
                            raise ValueError(
                                "We could not read that file. Choose an .xlsx or CSV file."
                            )
                        return self._json(200, s.import_check_workbook(body.get("name"), data))
                    return self._json(200, s.import_check(body.get("text", "")))
                if url.path == "/api/ai/candidate-comparison":
                    if u["role"] not in MANAGER_ROLES:
                        raise PermissionError("Only a manager can run an AI candidate comparison.")
                    if url.query:
                        raise ValueError("Unknown candidate comparison parameter.")
                    allowed_keys = {
                        "candidates",
                        "manifest",
                        "baseline",
                        "rendered_prompts",
                        "tuning_examples",
                        "finance_confirmed_saving",
                        "default_tariff",
                    }
                    if set(body) - allowed_keys:
                        raise ValueError("Unknown candidate comparison field.")
                    manifest_in = body.get("manifest")
                    baseline_in = body.get("baseline")
                    if manifest_in is None or baseline_in is None:
                        default_manifest = heldout_eval.canonical_heldout_manifest()
                        if manifest_in is None:
                            manifest_in = default_manifest
                        if baseline_in is None:
                            default_suite = heldout_eval.canonical_offline_heldout_suite()
                            baseline_in = default_suite["baseline_candidate"]
                    rendered_prompts = body.get("rendered_prompts", ())
                    if not isinstance(rendered_prompts, (list, tuple)) or not all(
                        isinstance(item, str) for item in rendered_prompts
                    ):
                        raise ValueError("rendered_prompts must be a list of strings.")
                    tuning_examples = body.get("tuning_examples", ())
                    if not isinstance(tuning_examples, (list, tuple)) or not all(
                        isinstance(item, (str, dict)) for item in tuning_examples
                    ):
                        raise ValueError("tuning_examples must be a list of strings or objects.")
                    tariff_in = body.get("default_tariff", heldout_eval.DEFAULT_OFFLINE_TARIFF)
                    if tariff_in is not None and not isinstance(tariff_in, dict):
                        raise ValueError("default_tariff must be an object or null.")
                    comparison = tokenomics_comparison.compare_candidates(
                        manifest_in,
                        baseline_in,
                        body.get("candidates"),
                        rendered_prompts=rendered_prompts,
                        tuning_examples=tuning_examples,
                        finance_confirmed_saving=body.get("finance_confirmed_saving", False),
                        default_tariff=tariff_in,
                    )
                    summary = comparison["summary"]
                    s.audit(
                        u["email"],
                        "ai_candidate_comparison",
                        "-",
                        f"baseline={comparison['baseline_id']} total={summary['total_candidates']} "
                        f"passed={summary['passed_candidates']} savings={summary['verified_saving_candidates']}",
                    )
                    return self._json(200, comparison)
                if url.path == "/api/ai/priority":
                    from zava_forward.core.sqlstore import CommittedReloadError

                    try:
                        return self._json(200, s.ai_priority(u, body.get("n", 5), body.get("mode")))
                    except CommittedReloadError as error:
                        return self._json(409, {"error": str(error), "outcome": "committed"})
                if len(parts) == 5 and parts[:3] == ["api", "ai", "review"]:
                    return self._json(
                        200,
                        s.review_ai(
                            u, parts[3], parts[4], body.get("reason", ""), body.get("text")
                        ),
                    )
                if (
                    len(parts) == 4
                    and parts[:2] == ["api", "workorders"]
                    and parts[3] in staff_intake.ACTIONS
                ):
                    return self._json(*staff_intake.handle(s, u, "POST", parts[2:], body))
                if parts[:2] == ["api", "packages"] or parts[:2] == ["api", "workorders"]:
                    from zava_forward.core.appointments import AppointmentCommittedError

                    try:
                        result = self._procurement(s, u, parts, body)
                    except AppointmentCommittedError as error:
                        return self._json(409, {"error": str(error), "outcome": "committed"})
                    try:
                        raw = json.dumps(result).encode("utf-8")
                    except Exception:
                        return self._json(
                            409,
                            {
                                "error": "The procurement change committed. Reload its history; do not repeat it.",
                                "outcome": "committed",
                            },
                        )
                    return self._send(200, raw)
                if len(parts) == 5 and parts[:3] == ["api", "ai", "priority"]:
                    from zava_forward.core.resident_decisions import ResidentCommittedError
                    from zava_forward.core.sqlstore import CommittedReloadError

                    response_mode = body.get("response")
                    if response_mode not in (None, "acknowledgement"):
                        raise ValueError(
                            "Choose acknowledgement or omit response for full details."
                        )
                    try:
                        return self._json(
                            200,
                            s.resolve_priority(
                                u,
                                parts[3],
                                parts[4],
                                body.get("reason", ""),
                                body.get("items"),
                                acknowledge_only=response_mode == "acknowledgement",
                            ),
                        )
                    except (ResidentCommittedError, CommittedReloadError) as error:
                        return self._json(409, {"error": str(error), "outcome": "committed"})
                if len(parts) == 4 and parts[:2] == ["api", "cases"]:
                    cid, act = parts[2], parts[3]
                    if act == "representative-view":
                        from zava_forward.core.resident_journey_design import (
                            RepresentativeAccessBlockedError,
                            RepresentativeScopeDeniedError,
                        )

                        if not projection.allowed(u, "case", "POST") and not projection.allowed(
                            u, "case"
                        ):
                            return self._json(403, {"error": "Your role does not include this."})
                        if u.get("role") not in controls.RESIDENT_VIEW_ROLES:
                            return self._json(
                                403,
                                {
                                    "error": (
                                        "Representative views need current resident-workflow staff."
                                    )
                                },
                            )
                        try:
                            return self._json(
                                200, s.representative_action_check(u, unquote(cid), body)
                            )
                        except (
                            RepresentativeAccessBlockedError,
                            RepresentativeScopeDeniedError,
                        ) as blocked_err:
                            return self._json(403, blocked_err.to_payload())
                    if act == "sensor-draft":
                        from zava_forward.core.sqlstore import CommittedReloadError

                        try:
                            return self._json(
                                200, sensor_review_draft.draft_from_request(s, u, cid, body)
                            )
                        except CommittedReloadError:
                            return self._json(
                                409,
                                {
                                    "error": "The draft change committed. Reload; do not repeat it.",
                                    "outcome": "committed",
                                },
                            )
                    with s.lock:
                        prior_stage = s._case(cid)["stage"]
                    if act == "call":
                        s.log_call(
                            u,
                            cid,
                            body.get("outcome"),
                            body.get("note"),
                            body.get("channel", "Phone"),
                        )
                    elif act == "decision":
                        s.set_decision(u, cid, body.get("status"), body.get("note", ""))
                    elif act == "handover":
                        s.hand_over(u, cid, body.get("to"), body.get("note", ""), metadata=body)
                    elif act == "return":
                        s.return_case(
                            u, cid, body.get("to_stage"), body.get("reason"), metadata=body
                        )
                    elif act == "reopen":
                        s.reopen_case(u, cid, body.get("reason"), metadata=body)
                    elif act == "offer-handoff":
                        s.offer_handoff(u, cid, body.get("to"), body.get("note", ""), metadata=body)
                    elif act == "receive-handoff":
                        s.receive_handoff(u, cid)
                    elif act == "escalate-handoff":
                        s.escalate_handoff(u, cid, body.get("to"), body.get("reason"))
                    elif act == "complete-handoff":
                        s.complete_handoff(u, cid, body.get("note"))
                    elif act == "accept-handoff":
                        s.accept_handoff(u, cid, metadata=body)
                    elif act == "decline-handoff":
                        s.decline_handoff(u, cid, body.get("reason"))
                    elif act == "withdraw-handoff":
                        s.withdraw_handoff(u, cid)
                    elif act == "home-case-version":
                        s.home_case_record_version(u, cid, body)
                        return self._json(200, s.home_case_view(u, cid))
                    elif act == "hazard-raise":
                        s.raise_hazard(
                            u,
                            cid,
                            body.get("category"),
                            body.get("priority"),
                            body.get("note", ""),
                            metadata=body,
                        )
                    elif act == "hazard-refer":
                        s.refer_hazard(
                            u,
                            cid,
                            body.get("index"),
                            body.get("to"),
                            body.get("job"),
                            metadata=body,
                        )
                    elif act == "hazard-receive":
                        s.receive_hazard(u, cid, body.get("index"), body.get("evidence"))
                    elif act == "hazard-accept":
                        s.accept_hazard(u, cid, body.get("index"), body.get("evidence"))
                    elif act == "hazard-times":
                        s.observe_hazard_times(u, cid, body.get("index"), body)
                    elif act == "hazard-repaired":
                        s.record_repair(u, cid, body.get("index"), body.get("evidence"))
                    elif act == "hazard-release":
                        s.release_hazard(
                            u, cid, body.get("index"), body.get("note", ""), body.get("evidence")
                        )
                    elif act in QUALITY_ACTIONS:
                        QUALITY_ACTIONS[act](s, u, cid, body)
                    elif act == "advance":
                        s.advance(u, cid)
                    elif act == "stock-reconciliation":
                        s.stock_reconcile(u, cid, body)
                    elif act == "stock-query-event":
                        s.stock_query_event(u, cid, body)
                    elif act == "ai":
                        s._case(cid)
                        return self._json(200, s.ai_run(u, cid, body.get("task"), body.get("mode")))
                    elif act == "upload":
                        try:
                            raw = base64.b64decode(body.get("data", ""), validate=True)
                        except (binascii.Error, ValueError):
                            raise ValueError("Could not read that file.")
                        added = s.add_document(
                            u, cid, body.get("name"), body.get("kind"), raw, metadata=body
                        )
                        app.doc_analysis.schedule(u, cid, added["id"])
                    elif act == "rescan-doc":
                        return self._json(200, s.rescan_document(u, cid, body.get("id")))
                    elif act == "legal-hold":
                        s.place_legal_hold(u, cid, body.get("reference"))
                    elif act == "legal-hold-release":
                        s.release_legal_hold(u, cid)
                    elif act == "retention-approve":
                        s.approve_retention_deletion(u, cid, body.get("id"))
                    elif act == "read-doc":
                        read = s.read_document(
                            u,
                            cid,
                            body.get("id"),
                            body.get("mode"),
                            derivative=body.get("ai_derivative", body.get("derivative")),
                            derivative_text=body.get("derivative_text"),
                            necessity_exception=body.get("necessity_exception"),
                        )
                        kind = next(
                            (
                                d.get("kind")
                                for d in (s.detail(cid, u) or {}).get("documents", [])
                                if d.get("id") == body.get("id")
                            ),
                            None,
                        )
                        return self._json(
                            200, dict(read, references=document_references(app.references, kind))
                        )
                    elif act == "gap-check":
                        checked = s.gap_check(u, cid)
                        return self._json(
                            200,
                            dict(
                                checked,
                                items=[
                                    dict(
                                        i, references=document_references(app.references, i["kind"])
                                    )
                                    for i in checked["items"]
                                ],
                            ),
                        )
                    elif act == "resident":
                        from zava_forward.api import nomination_routes
                        from zava_forward.core.resident_decisions import ResidentCommittedError

                        action_name = body.get("action") if isinstance(body, dict) else None
                        if (
                            isinstance(action_name, str)
                            and action_name in nomination_routes.NOMINATION_ROUTE_ACTIONS
                        ):
                            body = nomination_routes.build_route_action_payload(
                                action_name, body, user=u
                            )
                        try:
                            s.resident_action(u, cid, body)
                        except ResidentCommittedError as error:
                            return self._json(409, {"error": str(error), "outcome": "committed"})
                        try:
                            detail = nomination_routes.project_case_nomination_routes(
                                s.detail(cid, u), user=u
                            )
                            detail["rule_checks"] = app.check_case(cid, "data_change")
                        except Exception:
                            logging.getLogger(__name__).exception(
                                "Resident record persisted; response projection failed"
                            )
                            return self._json(
                                409,
                                {
                                    "error": "The resident change was recorded, but confirmation failed. Reload and reconcile its history before another action.",
                                    "outcome": "committed",
                                },
                            )
                        try:
                            raw = json.dumps(detail).encode("utf-8")
                        except Exception:
                            logging.getLogger(__name__).exception(
                                "Resident record persisted; response encoding failed"
                            )
                            return self._json(
                                409,
                                {
                                    "error": "The resident change was recorded, but confirmation failed. Reload its history before another action.",
                                    "outcome": "committed",
                                },
                            )
                        return self._send(200, raw)
                    elif act in ("finance", "grant", "technical"):
                        getattr(
                            s,
                            {
                                "finance": "finance_action",
                                "grant": "grant_action",
                                "technical": "technical_action",
                                "resident": "resident_action",
                            }[act],
                        )(u, cid, body)
                    elif act == "funding-draft":
                        return self._json(
                            200,
                            dict(s.detail(cid, u), ai=s.funding_draft(u, cid, body.get("mode"))),
                        )
                    elif act == "funding":
                        s.funding_step(u, cid, body.get("action"), body.get("text", ""), body=body)
                    elif act == "draft":
                        s._case(cid)
                        return self._json(200, s.draft(cid, body.get("kind", "update"), user=u))
                    else:
                        return self._json(404, {"error": "Not found."})
                    detail = s.detail(cid, u)
                    detail["rule_checks"] = app.check_case(
                        cid, "step_transition" if detail["stage"] != prior_stage else "data_change"
                    )
                    return self._json(200, detail)
            except quality.QualityOutcomeError as e:
                return self._json(503, {"error": str(e), "outcome": "committed"})
            except DocumentStoreError:
                return self._json(
                    502, {"error": "The document store is not available. Try again shortly."}
                )
            except ArchiveStorageError as e:
                return self._json(503, {"error": str(e)})
            except ConflictError:
                if url.path in ("/api/bulk-edits/preview", "/api/bulk-edits/apply"):
                    return self._json(
                        409,
                        {
                            "error": "Preview blocked, changed or already used. Request a fresh preview before applying."
                        },
                    )
                return self._json(
                    409,
                    {
                        "error": "Someone else changed this at the same moment. Reload and try again."
                    },
                )
            except GateError as e:
                refusal = {"error": "Not ready yet.", "reasons": e.reasons}
                if e.rules:
                    refusal["rules"] = e.rules
                return self._json(409, refusal)
            except PermissionError as e:
                refusal = {"error": str(e)}
                if getattr(e, "rule", None):
                    refusal["rule"] = e.rule.as_record()
                return self._json(403, refusal)
            except KeyError:
                return self._json(404, {"error": "Case not found."})
            except ValueError as e:
                from zava_forward.core.nomination_route import HazardRouted

                if isinstance(e, HazardRouted):
                    return self._json(400, dict(e.route, error=str(e)))
                return self._json(400, {"error": str(e)})
            except Exception:
                if url.path in ("/api/bulk-edits/preview", "/api/bulk-edits/apply"):
                    logging.getLogger(__name__).exception("Administrative bulk edit failed")
                    return self._json(
                        503,
                        {
                            "error": "Bulk edit failed; the outcome may be unknown. Reload case history and request a fresh preview before retrying."
                        },
                    )
                if url.path.startswith("/api/assistants"):
                    return self._json(
                        503,
                        {
                            "error": "Assistant service unavailable; continue ordinary case work manually."
                        },
                    )
                raise
            return self._json(404, {"error": "Not found."})

    return H


class _Server(NonBlockingAcceptMixin, ThreadingHTTPServer):
    # The stdlib backlog of 5 drops bursts of parallel proxy connections.
    request_queue_size = 128


def main() -> None:
    try:
        prepare_private_scratch()
        enforce_from_env()
    except ContainerHardeningError as error:
        print(f"Refusing to start: {error}", file=sys.stderr, flush=True)
        raise SystemExit(2) from None
    install_diagnostic_redaction()
    telemetry.initialize("zava-forward-api")
    try:
        _serve()
    finally:
        telemetry.shutdown()


def _warm_report_evaluations() -> None:
    """Fill the report evaluation cache at start-up; on failure the first request recomputes."""
    from zava_forward.agents import ai_eval, chat_eval

    try:
        eval_report_cache.cached(ai_eval.run_eval, ai_eval.GOLDEN)
        eval_report_cache.cached(chat_eval.run_eval, chat_eval.GOLDEN)
    except Exception:
        logging.getLogger(__name__).warning("report evaluation warm-up failed", exc_info=True)


def _serve() -> None:
    password = os.environ.get("ZF_PASSWORD") or secrets.token_urlsafe(9)
    try:
        store = open_store()
    except FileNotFoundError:
        sys.exit("No data file. Run build_mvp_dataset.py first (see src/api/README.md).")
    law = lawstore.LawStore.from_env()
    app = App(store, password, law=law)
    host, port = os.environ.get("ZF_BIND", "127.0.0.1"), int(os.environ.get("PORT", "8088"))
    print(f"Zava Forward is running at http://{host}:{port}")
    print(build_info.startup_line(), flush=True)
    if app.provider.name == "password" and not os.environ.get("ZF_PASSWORD"):
        print(f"Sign in with any staff email and the password {password}")
    app.assistants.start()
    threading.Thread(
        target=_warm_report_evaluations, name="report-eval-warmup", daemon=True
    ).start()
    try:
        _Server((host, port), make_handler(app)).serve_forever()
    finally:
        app.assistants.stop()


if __name__ == "__main__":
    main()
