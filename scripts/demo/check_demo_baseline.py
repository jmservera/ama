"""Read-only demo baseline check (issue 2784).

Reports PASS, FAIL, BLOCKED or NOT RUN for each demo area: deployment, Aadi, ZF-2025-0031,
ZF-2025-0029, sensors, AI, the wow figure and displayed time-dependent values. Exit code 0 only when
every required check passes. FAIL means a value was read and differs from the baseline; BLOCKED means
the value cannot be read from here; NOT RUN means the check was switched off.

Reads only, except under --with-model-call, which also asks the Awaab's Law question on the case
page and the home page (3 runs each, one model call per run; issue 2828). Reads: az show/list calls (through tools/demo_preflight.py) and HTTP GET on the staff API after a
sign-in with the owner's test user. Sign-in values are read from the home files at run time and never
printed. Output carries case ids, counts and states only.

The baseline spec (docs/capstone/demo/demo-baseline.md, issue 2781) was absent when this was written,
so every expected value below is an ASSUMED constant taken from the issue text and the runbook.

Usage: python3 scripts/demo/check_demo_baseline.py [--skip-deployment] [--with-model-call]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

PASS, FAIL, BLOCKED, NOT_RUN = "PASS", "FAIL", "BLOCKED", "NOT RUN"
AREAS = (
    "deployment",
    "Aadi",
    "ZF-2025-0031",
    "ZF-2025-0029",
    "sensors",
    "AI",
    "wow figure",
    "time-dependent values",
    "map",
    "briefing and second opinion",
    "runbook and script",
)
FLAGSHIP, RESIDENT_HOME, FRESH_HOME, QUALITY_HOME = (
    "ZF-2025-0031",
    "ZF-2025-0029",
    "ZF-2025-0030",
    "ZF-2025-0355",
)
HANDOFF_RECEIVER = "Miguel Garcia"
# ASSUMED values (spec 2781 absent): from the issue text and the runbook.
EXPECT_MINE = 133
EXPECT_COHORT, EXPECT_GRANTED = 20, 10
# The 20-home sensor cohort of docs/capstone/demo/demo-baseline.md; the map lists up to 100 homes.
COHORT_HOMES = tuple(
    f"ZF-2025-{n}"
    for n in [
        "0029",
        "0030",
        "0031",
        "0032",
        "0041",
        "0054",
        "0090",
        "0098",
        "0101",
        "0111",
        "0113",
        "0119",
        "0122",
        "0123",
        "0141",
        "0148",
        "0150",
        "0151",
        "0152",
        "0153",
    ]
)
EXPECT_SOURCES, EXPECT_PROVISIONS = 16, 1313
RELEASE_MAX_DAYS = 14
DEMO_TIME = datetime(2026, 12, 14, 11, 30, tzinfo=ZoneInfo("Europe/Paris"))
GRANTED_STATES = {"fresh", "stale", "offline", "future-dated", "no-readings"}
DECLINED_STATE = "consent-withheld"
CHECKLIST_EXPECTED = {"EPC": True, "Survey": True, "Design": False, "Consent": False}
# Issue 2832: fixed queue ranks behind the rehearsed second opinion (Wendy, Kevin, Jack, Malcolm, Linda).
SECOND_OPINION_RANKS = (
    ("ZF-2025-0331", 7),
    ("ZF-2025-0031", 27),
    ("ZF-2025-0032", 28),
    ("ZF-2025-0148", 4),
    ("ZF-2025-0150", 5),
)
# API label prefixes; the screen adds "Summarised by AI" or "Written by rules" wording from source.
BRIEFING_LABELS = {"ai": "AI suggestion, not approved", "template": "Summary by rules"}
FRESH_SECONDS = 900
# Text the runbook and the generated speaker script must both carry (issue 2832).
DOC_REQUIRED = (
    "rank 27",
    "Summarised by AI",
    "not stored while sharing is off",
    "09:00 UTC pre-flight",
)
DOC_FORBIDDEN = ("rank 26",)

BASELINE_DOCUMENTS = ("epic113-probe-clean.txt", "demo-assessment-ZF-2025-0031.txt")
NEXT_ACTION_LEAD = "Chase or escalate the overdue handoff to "
VOLATILE = {"elapsed_hours", "overdue_hours"}
WEB = Path(__file__).resolve().parents[2] / "src/api/src/zava_forward/api/web"
GAP_PRESENT, GAP_MISSING = ("EPC", "Survey"), ("Design", "Consent")
# Meter headroom (issue 2829). The rehearsal hold was the ledger row cap, not a window call limit:
# one call writes up to five rows (reserved, completed, output, plus authority and price when a new
# slot starts), and 3 Dec 2026 wrote 2,862 rows at its worst.
MIN_WINDOW_CALLS = 20
MIN_LEDGER_ROWS = 20 * 5
PEAK_ROWS_PER_DAY = 3000
MAX_RECENT_ALERTS = 200  # owner 2026-12-04: allowances far exceed demand

Getter = Callable[[str], Any]
# Issue 2828: the question the demo asks on the case page and on the home page, and the three
# timescales its answer must state, each next to a cited Awaab's Law provision.
LAW_QUESTION = "What does Awaab's Law require for damp and mould?"
LAW_TIMESCALES = ("24 hours", "10 working days", "5 working days")
LAW_ENTRIES = (("case page", FLAGSHIP), ("home page", ""))
LAW_RUNS = 3
# Issue 2839: the longest wait the rehearsal accepts for one answer (live runs took 14 to 32 s).
CHAT_WAIT_BUDGET_S = 20.0
Asker = Callable[[str, str], tuple[dict[str, Any], float]]

# Issue 2831: the Overview map route to the flagship flat and the map/list count rule.
MAP_AREA = "Newcastle upon Tyne"
MAP_FILTER = "flag=long&area=Newcastle%20upon%20Tyne"
MAX_MAP_CLICKS = 5
READER_SOURCE = (
    Path(__file__).resolve().parents[2] / "src/api/src/zava_forward/api/web/grounding-reader.js"
)


CHAT_SOURCE = Path(__file__).resolve().parents[2] / "src/api/src/zava_forward/api/web/chat.js"


@dataclass
class Check:
    area: str
    name: str
    status: str
    detail: str
    required: bool = True


class ReadOnlyViolation(Exception):
    pass


class StaffReader:
    """GET-only wrapper: any other HTTP verb is refused before it reaches the network."""

    def __init__(self, request_context: Any, base_url: str, page: Any = None) -> None:
        self._ctx, self._base, self.page = request_context, base_url.rstrip("/"), page

    @property
    def context(self) -> Any:
        return self._ctx

    def request(self, method: str, path: str) -> Any:
        if method.upper() != "GET":
            raise ReadOnlyViolation(method)
        return self._ctx.get(self._base + path)

    def run_gap_check(self) -> Any:
        """The one allowed write-shaped call: the gap check, which the API documents as read-only."""
        base = self._base
        for attempt in range(2):
            resp = self._ctx.post(
                f"{base}/api/cases/{FLAGSHIP}/gap-check",
                data="{}",
                headers={
                    "Content-Type": "application/json",
                    "X-ZF-CSRF": "1",
                    "Origin": base,
                    "Referer": f"{base}/app",
                },
                timeout=120000,
            )
            # A busy SQL write lock answers 500 on this POST (503 only on GET); the call is read-only, so one retry is safe.
            if resp.ok or resp.status not in (500, 503) or attempt:
                break
            time.sleep(10)
        if not resp.ok:
            raise RuntimeError(f"HTTP {resp.status} for gap-check")
        return resp.json()

    def get(self, path: str) -> Any:
        resp = self.request("GET", path)
        if not resp.ok:
            raise RuntimeError(f"HTTP {resp.status} for {path.split('?')[0]}")
        return resp.json()


class ModelAsker:
    """Opt-in chat caller for --with-model-call: creates a thread and asks one question.

    The only POST in this script. StaffReader stays GET-only; this class runs only when the
    operator passes --with-model-call, because each ask spends one model call.
    """

    def __init__(self, request_context: Any, base_url: str) -> None:
        self._ctx, self._base = request_context, base_url.rstrip("/")

    def _post(self, path: str, body: dict[str, Any]) -> Any:
        resp = self._ctx.post(
            self._base + path,
            data=json.dumps(body),
            timeout=180_000,
            headers={
                "Content-Type": "application/json",
                "Origin": self._base,
                "Referer": self._base + "/app",
                "X-ZF-CSRF": "1",
            },
        )
        if not resp.ok:
            raise RuntimeError(f"HTTP {resp.status} for {path.split('?')[0]}")
        return resp.json()

    def ask(self, case_id: str, question: str) -> tuple[dict[str, Any], float]:
        thread = self._post("/api/chat/threads", {"case_id": case_id})
        started = time.monotonic()
        answer = self._post(
            f"/api/chat/threads/{thread['id']}/ask",
            {"content": question, "skill": "quality-evidence"},
        )
        return answer, time.monotonic() - started


def _c(area: str, name: str, ok: bool, detail: str, required: bool = True) -> Check:
    return Check(area, name, PASS if ok else FAIL, detail, required)


def _read(area: str, name: str, get: Getter, path: str) -> tuple[Any, Check | None]:
    try:
        return get(path), None
    except Exception as exc:  # noqa: BLE001 - an unreadable source is BLOCKED, never a pass
        return None, Check(area, name, BLOCKED, f"{type(exc).__name__}: {exc}"[:160])


def check_aadi(me: dict[str, Any], expect_mine: int = EXPECT_MINE) -> list[Check]:
    user = me.get("user") or {}
    mine = (me.get("counts") or {}).get("mine")
    return [
        _c(
            "Aadi",
            "identity",
            user.get("name") == "Aadi Kapoor" and user.get("role") == "Retrofit Programme Manager",
            f"{user.get('name')} / {user.get('role')}",
        ),
        _c("Aadi", "assigned open cases", mine == expect_mine, f"mine {mine}, want {expect_mine}"),
    ]


def check_flagship(case: dict[str, Any], proposals: list[dict[str, Any]]) -> list[Check]:
    a = FLAGSHIP
    kinds = {c.get("kind"): bool(c.get("present")) for c in case.get("checklist") or []}
    wrong = [k for k, want in CHECKLIST_EXPECTED.items() if kinds.get(k) is not want]
    handoff = case.get("handoff") or {}
    # Disabled, failed and reviewed rows are append-only ledger history, not suggestions to the user.
    ai = [
        p
        for p in proposals
        if p.get("case_id") == FLAGSHIP and p.get("state") == "ready" and not p.get("review")
    ]
    decision = (case.get("decision") or {}).get("status")
    survey = (case.get("stock_epc") or {}).get("survey_status")
    owners = {"owner": case.get("owner"), "handoff accountable": handoff.get("accountable_owner")}
    # The gap check reads every model-readable file; a file the seed did not store skews its answer.
    stray = [
        str(d.get("id"))
        for d in case.get("documents") or []
        if d.get("ai_derivative") and not d.get("demo_document_seed")
    ]
    return [
        _c(
            a,
            "EPC and Survey present, Design and Consent absent",
            not wrong,
            "checklist " + ", ".join(f"{k}={kinds.get(k)}" for k in CHECKLIST_EXPECTED),
        ),
        _c(
            a,
            "gap check reads only the seeded EPC and Survey files",
            not stray,
            f"{len(stray)} readable files outside the seed"
            + (f": {', '.join(stray)}" if stray else ""),
        ),
        _c(
            a,
            "Assessment not done",
            survey == "Not surveyed",
            f"survey_status {survey} (assumed proxy)",
        ),
        _c(
            a,
            "Funding and resident agreement blocked",
            case.get("funding_ok") is False and decision == "Not yet asked",
            f"funding_ok {case.get('funding_ok')}, resident decision {decision}",
        ),
        _c(
            a,
            "owner and accountable owner are Aadi Kapoor",
            all(v == "Aadi Kapoor" for v in owners.values()),
            ", ".join(f"{k} {v}" for k, v in owners.items()),
        ),
        _c(
            a,
            "handoff to Miguel Garcia overdue and unconfirmed",
            handoff.get("proposed_receiver") == HANDOFF_RECEIVER
            and handoff.get("overdue") is True
            and not handoff.get("confirmed_receiver"),
            f"status {handoff.get('status')}, overdue {handoff.get('overdue')}, "
            f"confirmed {bool(handoff.get('confirmed_receiver'))}",
        ),
        _c(a, "0 AI suggestions", not ai, f"{len(ai)} unreviewed AI proposals for the case"),
    ]


def assessment_step_text(case: dict[str, Any]) -> str | None:
    """The Assessment step text the shipped case journey shows for this case; None if unreadable."""
    script = (
        "const vm=require('vm'),fs=require('fs');"
        "const c=JSON.parse(fs.readFileSync(0,'utf8'));"
        f"const src=fs.readFileSync({json.dumps(str(WEB / 'case-workspace.js'))},'utf8');"
        "console.log(vm.runInNewContext(src+';JSON.stringify(CaseWorkspace.journey('"
        "+JSON.stringify(c)+')[1].text)',{}))"
    )
    try:
        done = subprocess.run(
            ["node", "-e", script],
            input=json.dumps(case),
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        return str(json.loads(done.stdout))
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def _next_action_ok(case: dict[str, Any]) -> tuple[bool, str]:
    handoff = case.get("handoff") or {}
    text = str(handoff.get("escalation_next_action") or "")
    owner, receiver = handoff.get("accountable_owner"), handoff.get("proposed_receiver")
    want = f"{NEXT_ACTION_LEAD}{receiver}. {owner} remains accountable."
    return text.startswith(want) and "must keep chasing" not in text, text[:140]


def check_drift(
    case: dict[str, Any], strip: str | None, case_0029: dict[str, Any] | None
) -> list[Check]:
    """Data drift rows of the 4 December rehearsal (issue 2830)."""
    a = FLAGSHIP
    stray = sorted(
        str(d.get("name"))
        for d in case.get("documents") or []
        if not d.get("generated")
        and "demo_document_seed" not in d
        and d.get("name") not in BASELINE_DOCUMENTS
    )
    out = [
        _c(
            a,
            "only the baseline documents on file",
            not stray,
            f"{len(stray)} files outside the baseline" + (f": {', '.join(stray)}" if stray else ""),
        )
    ]
    if strip is None:
        out.append(Check(a, "Assessment step is not Done", BLOCKED, "case journey not readable"))
    else:
        out.append(_c(a, "Assessment step is not Done", strip != "Done", f"strip shows {strip}"))
    ok, text = _next_action_ok(case)
    out.append(_c(a, "next action wording", ok, text))
    if case_0029 is None:
        out.append(Check(RESIDENT_HOME, "ZF-2025-0029 next action wording", BLOCKED, "not read"))
    else:
        ok, text = _next_action_ok(case_0029)
        out.append(_c(RESIDENT_HOME, "ZF-2025-0029 next action wording", ok, text))
    return out


def _stable(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _stable(v) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, list):
        return [_stable(v) for v in value]
    return value


def check_gap(result: dict[str, Any], before: dict[str, Any], after: dict[str, Any]) -> list[Check]:
    """One gap-check run on the baseline case (issue 2830)."""
    a = FLAGSHIP
    if result.get("outcome") != "proposed":
        return [
            Check(
                a,
                "gap check answered",
                BLOCKED,
                f"{result.get('outcome')}: {result.get('reason')}, {result.get('model_calls')} calls"
                "; wait a minute and run once more",
            )
        ]
    items = {i["kind"]: i for i in result.get("items") or []}
    pattern = all(items.get(k, {}).get("status") == "likely present" for k in GAP_PRESENT) and all(
        items.get(k, {}).get("status") == "likely missing" for k in GAP_MISSING
    )
    unsourced = [
        k
        for k, i in items.items()
        if not (i.get("source") or {}).get("id") and not str(i.get("note") or "").startswith("No ")
    ]
    wrong_kind = [k for k in GAP_MISSING if (items.get(k) or {}).get("source")]
    return [
        _c(
            a,
            "EPC and Survey likely present, Design and Consent likely missing",
            pattern,
            ", ".join(f"{k} {i.get('status')} {i.get('probability')}" for k, i in items.items()),
        ),
        _c(
            a,
            "each item carries a real source",
            not unsourced and not wrong_kind,
            "no source and no 'No X document on file' note: "
            + (", ".join(f"{k} ({items[k].get('note') or 'no note'})" for k in unsourced) or "none")
            + "; a source cited for an absent kind: "
            + (", ".join(wrong_kind) or "none"),
        ),
        _c(a, "1 model call", result.get("model_calls") == 1, f"{result.get('model_calls')} calls"),
        _c(
            a,
            "case unchanged",
            _stable(before) == _stable(after),
            "case record compared before and after, clock fields ignored",
        ),
    ]


def check_resident_home(sensors: dict[str, Any]) -> list[Check]:
    withheld = sensors.get("state") == DECLINED_STATE and not sensors.get("readings")
    return [
        _c(
            RESIDENT_HOME,
            "sensor sharing unchecked (employee readings withheld)",
            withheld,
            f"employee view state {sensors.get('state')}, readings {len(sensors.get('readings') or [])}",
        ),
        _c(
            RESIDENT_HOME,
            "staff see no 'Reading out of date' alert while sharing is off",
            sensors.get("state") == DECLINED_STATE and sensors.get("freshness") != "stale",
            f"state {sensors.get('state')}, freshness {sensors.get('freshness')}",
        ),
        Check(
            RESIDENT_HOME,
            "AI summary permission unchecked",
            BLOCKED,
            "visible only in the resident app; no staff read path and no resident sign-in supplied",
            required=False,
        ),
    ]


def check_sensors(
    items: list[dict[str, Any]],
    fresh_home: dict[str, Any],
    quality_home: dict[str, Any],
    cohort: int = EXPECT_COHORT,
    granted: int = EXPECT_GRANTED,
) -> list[Check]:
    states = Counter(
        (i.get("sensor") or {}).get("state", "not-loaded")
        for i in items
        if i.get("sensor") and i.get("id") in COHORT_HOMES
    )
    in_cohort = {k: v for k, v in states.items() if k != "not-loaded"}
    size = sum(in_cohort.values())
    grant = sum(v for k, v in in_cohort.items() if k in GRANTED_STATES)
    declined = in_cohort.get(DECLINED_STATE, 0)
    latest = (fresh_home.get("latest") or {}).get("observed_at")
    return [
        _c(
            "sensors",
            "cohort size and consent mix",
            size == cohort and grant == granted and declined == cohort - granted,
            f"cohort {size} (want {cohort}), granted {grant} (want {granted}), declined {declined}; "
            f"states {dict(sorted(in_cohort.items()))}",
        ),
        Check(
            "sensors",
            "consent expiry after 14 December",
            BLOCKED,
            "control expiry is stored in private SQL; no staff API exposes it",
        ),
        _c(
            "sensors",
            f"{FRESH_HOME} fresh",
            fresh_home.get("state") == "ok" and fresh_home.get("freshness") == "fresh",
            f"state {fresh_home.get('state')}, freshness {fresh_home.get('freshness')}, latest {latest}",
        ),
        _c(
            "sensors",
            f"{QUALITY_HOME} readings present",
            quality_home.get("state") == "ok" and bool(quality_home.get("readings")),
            f"state {quality_home.get('state')}, readings {len(quality_home.get('readings') or [])}",
        ),
        _c(
            "sensors",
            f"{QUALITY_HOME} reading within {FRESH_SECONDS} seconds",
            quality_home.get("freshness") == "fresh",
            f"freshness {quality_home.get('freshness')}",
        ),
    ]


def release_expiry_bound(assistants: dict[str, Any]) -> tuple[int, datetime | None]:
    versions = [
        str(t["release"].get("version", ""))
        for t in assistants.get("registered_tasks") or []
        if isinstance(t.get("release"), dict)
    ]
    bounds = []
    for version in versions:
        try:
            y, m, d = (int(x) for x in version.rsplit("-", 3)[-3:])
            bounds.append(datetime(y, m, d, tzinfo=UTC) + timedelta(days=RELEASE_MAX_DAYS))
        except ValueError:
            continue
    return len(versions), min(bounds) if bounds else None


def check_ai(
    sources: dict[str, Any], provisions: int, assistants: dict[str, Any], with_model_call: bool
) -> list[Check]:
    n = len(sources.get("sources") or [])
    count, bound = release_expiry_bound(assistants)
    out = [
        _c(
            "AI",
            "law store sources and provisions",
            n == EXPECT_SOURCES and provisions == EXPECT_PROVISIONS,
            f"{n} sources, {provisions} provisions (want {EXPECT_SOURCES}/{EXPECT_PROVISIONS})",
        ),
        _c("AI", "demo releases in force", count > 0, f"{count} registered tasks carry a release"),
    ]
    if bound is None:
        out.append(
            Check("AI", "release expiry covers the demo", BLOCKED, "no dated release version")
        )
    else:
        note = (
            "; the issuance cap alone would end before the demo, so confirm the stored expiry"
            if bound < DEMO_TIME
            else ""
        )
        out.append(
            Check(
                "AI",
                "release expiry covers the demo",
                BLOCKED,
                f"expiry is not exposed by any GET; issuance cap {bound.date()} (version date plus "
                f"{RELEASE_MAX_DAYS} days) is not the stored expiry, which the 2026-12-03 owner "
                f"extension moved and only a private SQL read shows{note}",
            )
        )
    if not with_model_call:
        out.append(Check("AI", "model call", NOT_RUN, "opt in with --with-model-call", False))
    return out


def check_law_answer(entry: str, run: int, answer: dict[str, Any], seconds: float) -> Check:
    """One live Awaab's Law answer: one model call, a source-checked answer, three cited timescales."""
    name = f"Awaab's Law answer, {entry}, run {run}"
    consumption = answer.get("consumption") or {}
    text = str(answer.get("reply") or "").lower()
    cited = [
        cid
        for cid in (
            str(c.get("id") or "").removeprefix("reference/") for c in answer.get("citations") or []
        )
        if cid.startswith("awaabs-law")
    ]
    conversation = str(consumption.get("thread_id") or "")
    problems = []
    if consumption.get("model_calls") != 1:
        problems.append(f"model calls {consumption.get('model_calls')} (want 1)")
        outcome = str(consumption.get("provider_outcome") or "")
        hold = re.search(r"Hold reason: ([a-z-]+)\.", str(answer.get("reply") or ""))
        if outcome and outcome != "returned":
            problems.append(f"provider {outcome}" + (f", hold {hold.group(1)}" if hold else ""))
    if answer.get("kind") != "answer" or answer.get("answer_origin") != "generative_model":
        problems.append(
            f"kind {answer.get('kind')}, origin {answer.get('answer_origin')} "
            "(want an answer from the generative model that passed the source check)"
        )
    problems += [f"missing {t}" for t in LAW_TIMESCALES if t not in text]
    if not cited:
        problems.append("no Awaab's Law provision cited")
    if not conversation.startswith("CT-"):
        problems.append("no conversation id")
    if seconds > CHAT_WAIT_BUDGET_S:
        problems.append(f"wait {seconds:.0f} s over the {CHAT_WAIT_BUDGET_S:.0f} s budget")
    detail = f"{seconds:.0f} s, conversation {conversation or 'none'}" + (
        "; " + "; ".join(problems) if problems else f"; cited {', '.join(sorted(set(cited)))}"
    )
    return _c("AI", name, not problems, detail)


def run_law_checks(ask: Asker, runs: int = LAW_RUNS) -> list[Check]:
    checks: list[Check] = []
    for entry, case_id in LAW_ENTRIES:
        for run in range(1, runs + 1):
            try:
                answer, seconds = ask(case_id, LAW_QUESTION)
            except Exception as exc:  # noqa: BLE001 - an unanswered ask is BLOCKED, never a pass
                checks.append(
                    Check(
                        "AI",
                        f"Awaab's Law answer, {entry}, run {run}",
                        BLOCKED,
                        f"{type(exc).__name__}: {exc}"[:160],
                    )
                )
                continue
            checks.append(check_law_answer(entry, run, answer, seconds))
    return checks


def check_meter(meter: dict[str, Any], now: datetime) -> list[Check]:
    window, ledger = meter.get("window") or {}, meter.get("ledger") or {}
    recent = meter.get("recent") or {}
    left, rows_left = window.get("calls_left"), ledger.get("rows_left")
    held = ledger.get("held")
    days = max(0.0, (DEMO_TIME - now).total_seconds() / 86400)
    need_rows = int(days * PEAK_ROWS_PER_DAY) + 1
    alerts = int((recent.get("rows_by_kind") or {}).get("alert", 0))
    ok_rows = held is None and isinstance(rows_left, int) and rows_left >= MIN_LEDGER_ROWS
    ok_horizon = held is None and isinstance(rows_left, int) and rows_left >= need_rows
    return [
        _c(
            "AI",
            "meter headroom: window calls",
            isinstance(left, int) and left >= MIN_WINDOW_CALLS,
            f"{left} calls left in this 15-minute window (want at least {MIN_WINDOW_CALLS})",
        ),
        _c(
            "AI",
            "meter headroom: ledger rows",
            ok_rows,
            f"{rows_left} of {ledger.get('capacity')} ledger rows left, hold {held or 'none'} "
            f"(want at least {MIN_LEDGER_ROWS} and no hold)",
        ),
        _c(
            "AI",
            "meter headroom: rows to the panel",
            ok_horizon,
            f"{rows_left} rows left; {days:.1f} days to the panel at {PEAK_ROWS_PER_DAY} rows a "
            f"day needs {need_rows}",
        ),
        _c(
            "AI",
            "meter background alerts",
            alerts <= MAX_RECENT_ALERTS,
            f"{alerts} alert rows in the last {recent.get('hours')} hours "
            f"(want at most {MAX_RECENT_ALERTS}); calls by capability "
            f"{recent.get('calls_by_capability')}",
        ),
    ]


def check_second_opinion(rec: dict[str, Any] | None) -> list[Check]:
    a = "briefing and second opinion"
    if not rec:
        return [Check(a, "second opinion stored", BLOCKED, "no stored comparison for Aadi")]
    got = tuple((i.get("case_id"), i.get("rank")) for i in rec.get("items") or [])
    # A rules fallback is a legitimate story only when it carries its recorded validation code.
    coherent = rec.get("source") == "ai" or bool(rec.get("validation_failure"))
    return [
        _c(a, "second opinion order and fixed ranks", got == SECOND_OPINION_RANKS, f"{got}"),
        _c(
            a,
            "rules fallback carries its validation failure code",
            coherent,
            f"source {rec.get('source')}, validated {rec.get('validated')}, "
            f"code {rec.get('validation_failure')}",
        ),
    ]


def check_briefing(b: dict[str, Any]) -> list[Check]:
    want = BRIEFING_LABELS.get(str(b.get("source")))
    return [
        _c(
            "briefing and second opinion",
            "Programme Manager briefing label follows its source",
            want is not None
            and str(b.get("label")).startswith(want)
            and b.get("scope") == "programme",
            f"source {b.get('source')}, label {b.get('label')}, scope {b.get('scope')}, "
            f"removed uncited {b.get('dropped_uncited')}",
        )
    ]


def check_docs(texts: dict[str, str]) -> list[Check]:
    out = []
    for name, text in texts.items():
        missing = [t for t in DOC_REQUIRED if t not in text]
        stale = [t for t in DOC_FORBIDDEN if t in text]
        out.append(
            _c(
                "runbook and script",
                f"{name} matches the 4 December build",
                not missing and not stale,
                f"missing {missing}, stale {stale}",
            )
        )
    return out


def check_wow(unaccepted: list[dict[str, Any]], aadi_code: str | None) -> list[Check]:
    overdue = sorted(h["case_id"] for h in unaccepted if h.get("needs_escalation"))
    mine = sorted(
        h["case_id"]
        for h in unaccepted
        if h.get("needs_escalation") and h.get("chase_owner_code") == aadi_code
    )
    return [
        _c(
            "wow figure",
            "N overdue unconfirmed handoffs, X chased by Aadi, includes ZF-2025-0031",
            FLAGSHIP in mine,
            f"N {len(overdue)}, X {len(mine)}; ids {','.join(overdue[:12])}",
        )
    ]


def check_time(case: dict[str, Any], now: datetime) -> list[Check]:
    handoff = case.get("handoff") or {}
    try:
        due = datetime.fromisoformat(str(handoff.get("due_at")))
    except ValueError:
        return [Check("time-dependent values", "handoff due date", BLOCKED, "due_at unreadable")]
    return [
        _c(
            "time-dependent values",
            "handoff due date precedes the demo date",
            due < DEMO_TIME,
            f"due {due.date()}, overdue_hours {handoff.get('overdue_hours')}",
        ),
        _c(
            "time-dependent values",
            "days in stage is a number",
            isinstance(case.get("days_in_stage"), int),
            f"days_in_stage {case.get('days_in_stage')}, read {now.date()}",
        ),
    ]


def collect(
    get: Getter,
    now: datetime,
    with_model_call: bool = False,
    run_gap: Callable[[], Any] | None = None,
    ask: Asker | None = None,
) -> list[Check]:
    checks: list[Check] = []

    def need(area: str, name: str, path: str) -> Any:
        data, blocked = _read(area, name, get, path)
        if blocked:
            checks.append(blocked)
        return data

    me = need("Aadi", "identity", "/api/me")
    if me is not None:
        checks += check_aadi(me)
    case = need(FLAGSHIP, "case record", f"/api/cases/{FLAGSHIP}")
    props = need(FLAGSHIP, "AI proposals", "/api/assistants/proposals")
    if case is not None and props is not None:
        checks += check_flagship(case, props.get("proposals", []))
    if case is not None:
        checks += check_time(case, now)
        case29, _ = _read(RESIDENT_HOME, "case record", get, f"/api/cases/{RESIDENT_HOME}")
        checks += check_drift(case, assessment_step_text(case), case29)
        if with_model_call and run_gap is not None:
            try:
                result = run_gap()
                after = get(f"/api/cases/{FLAGSHIP}")
                checks += check_gap(result, case, after)
            except Exception as exc:  # noqa: BLE001 - an unreadable run is BLOCKED, never a pass
                checks.append(Check(FLAGSHIP, "gap check answered", BLOCKED, str(exc)[:160]))
    s29 = need(RESIDENT_HOME, "employee sensor view", f"/api/cases/{RESIDENT_HOME}/sensors")
    if s29 is not None:
        checks += check_resident_home(s29)
    smap = need("sensors", "map sensor states", "/api/map?sensors=1")
    fresh = need("sensors", FRESH_HOME, f"/api/cases/{FRESH_HOME}/sensors")
    quality = need("sensors", QUALITY_HOME, f"/api/cases/{QUALITY_HOME}/sensors")
    if smap is not None and fresh is not None and quality is not None:
        checks += check_sensors(smap.get("items", []), fresh, quality)
    prio = need("briefing and second opinion", "second opinion", "/api/ai/priority")
    if prio is not None:
        checks += check_second_opinion(prio.get("recommendation"))
    if with_model_call:
        brief = need("briefing and second opinion", "briefing", "/api/briefing")
        if brief is not None:
            checks += check_briefing(brief)
    else:
        checks.append(
            Check(
                "briefing and second opinion",
                "briefing",
                NOT_RUN,
                "opt in with --with-model-call (the GET may call the model and records a briefing)",
                required=False,
            )
        )
    sources = need("AI", "law sources", "/api/law/sources")
    assistants = need("AI", "assistants", "/api/assistants")
    if sources is not None and assistants is not None:
        total, broken = 0, None
        for src in sources.get("sources", []):
            detail, broken = _read("AI", "law source", get, f"/api/law/sources/{src['id']}")
            if broken:
                break
            total += len(detail.get("provisions") or [])
        checks += [broken] if broken else check_ai(sources, total, assistants, with_model_call)
        if with_model_call and ask is not None and not broken:
            checks += run_law_checks(ask)
    meter = need("AI", "meter headroom", "/api/ai/meter")
    if meter is not None:
        checks += check_meter(meter, now)
    unaccepted = need("wow figure", "handoffs", "/api/handoffs/unaccepted")
    if unaccepted is not None and me is not None:
        checks += check_wow(unaccepted, (me.get("user") or {}).get("code"))
    checks += collect_map(get)
    return checks


def check_map_count(map_view: dict[str, Any], list_total: int) -> list[Check]:
    """The map count follows the viewport; it must equal the list count or say what differs."""
    in_view, selected = map_view.get("total"), map_view.get("selected")
    if selected is None:
        return [
            _c(
                "map",
                "map and list count",
                in_view == list_total,
                f"map in view {in_view}, list {list_total}; the map does not report the selected count",
            )
        ]
    return [
        _c(
            "map",
            "map and list count",
            selected == list_total,
            f"map selected {selected} (in view {in_view}), list {list_total}",
        )
    ]


def check_shared_coordinates(items: list[dict[str, Any]]) -> list[Check]:
    """Report how many homes share a marker position; the route check proves they stay reachable."""
    places = Counter((i.get("lat"), i.get("lon")) for i in items)
    shared = sorted((n for n in places.values() if n > 1), reverse=True)
    own = [i for i in items if i.get("id") == FLAGSHIP]
    where = (own[0].get("lat"), own[0].get("lon")) if own else None
    group = places[where] if where else 0
    return [
        _c(
            "map",
            "flagship shares a marker position",
            bool(own),
            f"{FLAGSHIP} {'in the filtered map' if own else 'missing from the filtered map'}; "
            f"{group} homes at its position; shared positions {shared[:3]}",
        )
    ]


def check_dialog_source(text: str) -> list[Check]:
    ok = "hashchange" in text and ".close()" in text
    return [
        _c(
            "map",
            "saved document dialog closes on navigation (checkout source)",
            ok,
            "grounding reader listens for hashchange"
            if ok
            else "no hashchange close in the reader",
        )
    ]


def check_chat_source(text: str) -> list[Check]:
    ok = "Conversation id:" in text
    return [
        _c(
            "AI",
            "chat shows the conversation id for the Foundry trace lookup (checkout source)",
            ok,
            "usage line shows 'Conversation id: CT-...'" if ok else "no conversation id in chat.js",
        )
    ]


def collect_map(get: Getter) -> list[Check]:
    checks: list[Check] = []
    listing, blocked = _read("map", "list count", get, f"/api/cases?view=all&{MAP_FILTER}&limit=1")
    if blocked:
        return [blocked]
    full, blocked = _read("map", "map read", get, f"/api/map?{MAP_FILTER}&zoom=9")
    if blocked:
        return [blocked]
    checks += check_map_count(full, int(listing["total"]))
    # A one-flat-wide viewport at full zoom, as the rehearsal saw (14 then 12 against 46).
    flat = next((i for i in full["items"] if i["id"] == FLAGSHIP), None)
    if flat:
        pad = 0.0005
        box = f"{flat['lat'] - pad},{flat['lon'] - pad},{flat['lat'] + pad},{flat['lon'] + pad}"
        view, blocked = _read(
            "map", "map viewport read", get, f"/api/map?{MAP_FILTER}&zoom=18&bbox={box}"
        )
        if blocked:
            checks.append(blocked)
        else:
            checks += check_map_count(view, int(listing["total"]))
    checks += check_shared_coordinates(full["items"])
    try:
        checks += check_dialog_source(READER_SOURCE.read_text(encoding="utf-8"))
    except OSError as exc:
        checks.append(
            Check(
                "map",
                "saved document dialog closes on navigation (checkout source)",
                BLOCKED,
                type(exc).__name__,
            )
        )
    try:
        checks += check_chat_source(CHAT_SOURCE.read_text(encoding="utf-8"))
    except OSError as exc:
        checks.append(
            Check(
                "AI",
                "chat shows the conversation id for the Foundry trace lookup (checkout source)",
                BLOCKED,
                type(exc).__name__,
            )
        )
    return checks


def map_route(page: Any, base_url: str) -> Check:
    """Overview to ZF-2025-0031 using only user clicks: tile, area, marker, flat, Open home."""
    name = f"reach {FLAGSHIP} from the map in {MAX_MAP_CLICKS} clicks or fewer"
    clicks = 0
    try:
        page.goto(base_url.rstrip("/") + "/app#/overview", wait_until="load")
        page.get_by_role("button", name="Waiting 60+ days").first.click(timeout=60000)
        clicks += 1
        page.select_option("#mapArea", MAP_AREA)
        clicks += 1
        groups = page.locator(".map-group")
        rendered = True
        try:
            # /api/map took 21 s under shared load on 2026-12-08, longer than a 20 s wait.
            groups.first.wait_for(timeout=60000)
        except Exception:  # noqa: BLE001 - a missing marker is classified below
            rendered = False
        if groups.count() == 0:
            if not rendered:
                return Check(
                    "map", name, BLOCKED, "no marker rendered within 60 s; the map read is slow"
                )
            return Check(
                "map", name, FAIL, "no grouped marker: shared-position homes cannot be picked"
            )
        picked = False
        for _ in range(3):
            # The overview refreshes on a timer and can re-render the picker mid-click; retry.
            found = False
            for index in range(groups.count()):
                try:
                    # A marker re-rendered mid-loop must cost seconds, not the 120 s context default.
                    groups.nth(index).locator("xpath=..").dispatch_event("click", timeout=5000)
                except Exception:  # noqa: BLE001, S112 - retried with the next marker or pass
                    continue
                if page.locator(".map-picker-list button", has_text=FLAGSHIP).count():
                    found = True
                    break
            if not found:
                continue
            try:
                page.locator(".map-picker-list button", has_text=FLAGSHIP).first.click(
                    timeout=10000
                )
                picked = True
                break
            except Exception:  # noqa: BLE001, S110 - retried, then reported below
                pass
        if not picked:
            return Check("map", name, FAIL, f"no picker lists {FLAGSHIP}")
        clicks += 2
        page.get_by_role("link", name="Open home").first.click()
        clicks += 1
        page.wait_for_url(f"**#/case/{FLAGSHIP}", timeout=15000)
    except Exception as exc:  # noqa: BLE001 - a page that cannot be driven is a fail, never a pass
        if clicks == 0 and type(exc).__name__ == "TimeoutError":
            # Nothing was read: an unresponsive overview is BLOCKED, not a baseline difference.
            return Check("map", name, BLOCKED, "overview did not respond before the first click")
        return Check("map", name, FAIL, f"after {clicks} clicks: {type(exc).__name__}"[:160])
    return _c("map", name, clicks <= MAX_MAP_CLICKS, f"{clicks} clicks")


def deployment_checks(group: str) -> list[Check]:
    path = Path(__file__).resolve().parents[2] / "tools" / "demo_preflight.py"
    spec = importlib.util.spec_from_file_location("demo_preflight", path)
    if spec is None or spec.loader is None:
        return [Check("deployment", "preflight module", BLOCKED, "tools/demo_preflight.py missing")]
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = []
    for r in mod.collect(mod.run_az, mod.http_get, None, group):
        if r.status == "UNAVAILABLE":
            out.append(Check("deployment", r.name, BLOCKED, r.detail, required=False))
        else:
            out.append(Check("deployment", r.name, r.status, r.detail))
    return out


def exit_code(checks: list[Check]) -> int:
    return 0 if all(c.status == PASS for c in checks if c.required) else 1


def area_status(checks: list[Check], area: str) -> str:
    seen = [c.status for c in checks if c.area == area and c.required]
    for worst in (FAIL, BLOCKED, NOT_RUN):
        if worst in seen:
            return worst
    return PASS if seen else NOT_RUN


def render(checks: list[Check], now: datetime) -> str:
    lines = [
        f"Demo baseline check, {now.strftime('%Y-%m-%dT%H:%M:%SZ')}, read-only",
        "",
        "| Area | Status |",
        "| --- | --- |",
    ]
    lines += [f"| {a} | {area_status(checks, a)} |" for a in AREAS]
    lines += [
        "",
        "| Area | Check | Status | Required | Detail |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c in checks:
        req = "yes" if c.required else "no"
        lines.append(f"| {c.area} | {c.name} | {c.status} | {req} | {c.detail.replace('|', '/')} |")
    tally = Counter(c.status for c in checks)
    lines += [
        "",
        "Summary: " + ", ".join(f"{tally[s]} {s}" for s in (PASS, FAIL, BLOCKED, NOT_RUN)),
    ]
    return "\n".join(lines)


@contextmanager
def staff_session(base_url: str) -> Iterator[StaffReader]:
    """Sign in with the owner's test user (files read at run time) and yield a GET-only reader."""
    from playwright.sync_api import sync_playwright

    home = Path.home()
    user = (home / ".ama-test-user-id").read_text().strip()
    secret = (home / ".ama-test-user").read_text().strip()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            ctx = browser.new_context()
            ctx.set_default_timeout(120000)
            page = ctx.new_page()
            page.goto(base_url.rstrip("/") + "/sign-in")
            for _ in range(4):
                try:
                    if page.locator("input[name=loginfmt]").is_visible(timeout=3000):
                        page.fill("input[name=loginfmt]", user)
                        page.click("input[type=submit]")
                        page.wait_for_timeout(1500)
                    if page.locator("input[name=passwd]").is_visible(timeout=3000):
                        page.fill("input[name=passwd]", secret)
                        page.click("input[type=submit]")
                        page.wait_for_timeout(2000)
                    if page.locator("#idBtn_Back").is_visible(timeout=2000):
                        page.click("#idBtn_Back")
                        page.wait_for_timeout(2000)
                except Exception:  # noqa: BLE001, S110 - the sign-in page differs per step
                    pass
            try:
                page.wait_for_load_state("load", timeout=15000)
            except Exception:  # noqa: BLE001, S110 - a polling page may never settle
                pass
            yield StaffReader(ctx.request, base_url, page)
        finally:
            browser.close()


def discover_base_url(group: str, app: str) -> str:
    done = subprocess.run(
        [
            "az",
            "containerapp",
            "show",
            "-g",
            group,
            "-n",
            app,
            "--query",
            "properties.configuration.ingress.fqdn",
            "-o",
            "tsv",
        ],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if done.returncode or not done.stdout.strip():
        raise RuntimeError("fqdn lookup failed")
    return "https://" + done.stdout.strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--resource-group", default="ama")
    parser.add_argument("--api-app", default="ca-cutover-test-demo-api")
    parser.add_argument("--base-url", help="staff API base URL (default: read from az)")
    parser.add_argument("--skip-deployment", action="store_true")
    parser.add_argument("--with-model-call", action="store_true")
    parser.add_argument("--json", action="store_true", help="also print the checks as JSON")
    args = parser.parse_args(argv)
    now = datetime.now(UTC)
    checks: list[Check] = []
    if args.skip_deployment:
        checks.append(Check("deployment", "preflight", NOT_RUN, "--skip-deployment"))
    else:
        checks += deployment_checks(args.resource_group)
    try:
        base = args.base_url or discover_base_url(args.resource_group, args.api_app)
        with staff_session(base) as reader:
            asker = ModelAsker(reader.context, base) if args.with_model_call else None
            checks += collect(
                reader.get,
                now,
                args.with_model_call,
                reader.run_gap_check,
                asker.ask if asker else None,
            )
            if reader.page is not None:
                checks.append(map_route(reader.page, base))
    except Exception as exc:  # noqa: BLE001 - an unreachable API blocks every data area
        checks += [
            Check(area, "staff API", BLOCKED, f"{type(exc).__name__}: {exc}"[:160])
            for area in AREAS[1:]
        ]
    root = Path(__file__).resolve().parents[2] / "docs" / "capstone"
    try:
        checks += check_docs(
            {
                "runbook": (root / "demo" / "runbook.md").read_text(encoding="utf-8"),
                "script": (root / "pitch" / "speaker-script.md").read_text(encoding="utf-8"),
            }
        )
    except OSError as exc:
        checks.append(Check("runbook and script", "docs readable", BLOCKED, type(exc).__name__))
    print(render(checks, now))
    if args.json:
        print(json.dumps([asdict(c) for c in checks], indent=1))
    return exit_code(checks)


if __name__ == "__main__":
    sys.exit(main())
