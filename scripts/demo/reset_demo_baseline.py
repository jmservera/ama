"""Reset the synthetic demo to its baseline (issue 2783, refs 2781 spec and 2785 wow tile).

Dry run is the default. A write needs --apply and --target demo, the demo deployment profile
(ZF_DEPLOYMENT_PROFILE=demo) and resource group ama. The script calls the deployed staff API
with a session cookie saved by scripts/demo/demo_session.py (never reading a password), and uses
audited container-store document removal only for uploaded test documents dated 2026-12-09 or later
on ZF-2026-0973 (keeping D1 and D2). It never touches roles, network, spend, model allowances,
release limits, telemetry or ledger history.
What cannot be repaired is reported as a manual finding with the command to run, never claimed
as reset. Output carries case ids, states and counts only.

Usage:
    python3 scripts/demo/reset_demo_baseline.py --target demo              # dry run
    python3 scripts/demo/reset_demo_baseline.py --target demo --apply
    python3 scripts/demo/reset_demo_baseline.py --target demo --check      # exit 1 on drift

Exit codes: 0 baseline met, 1 drift found (dry run or check), 2 refused, 3 applied with manual items left.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import select
import signal
import subprocess
import sys
import textwrap
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Protocol

try:
    import pty
except ImportError:  # pragma: no cover - Windows lacks pty
    pty = None  # type: ignore[assignment]

RESOURCE_GROUP = "ama"
API_APP = "ca-cutover-test-demo-api"
DEFAULT_URL = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
DEFAULT_COOKIE = Path.home() / ".local/share/ama/demo-session.cookie"
DEFAULT_DEMO_DATE = date(2026, 12, 14)
CONSENT_EXPIRY_TARGET = date(2026, 12, 21)
REASON = "demo reset"
OWNER = "Aadi Kapoor"
MAIN_CASE = "ZF-2025-0031"
RESIDENT_CASE = "ZF-2025-0029"
SURVEY_CASE = "ZF-2026-0973"
SURVEY_KEEP_DOC_IDS = frozenset({"D1", "D2"})
SURVEY_DOC_CUTOFF = date(2026, 12, 9)
FRESH_CASES = ("ZF-2025-0030", "ZF-2025-0355")
ALLOWLIST_CASES = frozenset({MAIN_CASE, RESIDENT_CASE, SURVEY_CASE, *FRESH_CASES})
SPEC_FILE = Path(__file__).resolve().parents[2] / "docs" / "capstone" / "demo" / "demo-baseline.md"
COHORT_GRANTED = 10
COHORT_DECLINED = 10
READ_ONLY_VERBS = {"list", "show"}

# entity, field, required value, demo beat (single source for the planner and the report)
BASELINE: tuple[tuple[str, str, str, str], ...] = (
    (MAIN_CASE, "checklist EPC, Survey", "present", "queue then pre-opened case"),
    (MAIN_CASE, "checklist Design, Consent", "missing", "gap check abstains or lists both"),
    (MAIN_CASE, "owner and waiting on", OWNER, "accountable owner and next action"),
    (
        MAIN_CASE,
        "handoff",
        "Offered to Miguel Garcia, unconfirmed, overdue at demo date",
        "overdue handoff",
    ),
    (MAIN_CASE, "unreviewed AI proposals", "0", "no AI suggestions before the live run"),
    (RESIDENT_CASE, "unreviewed AI proposals", "0", "resident own-record beat"),
    (RESIDENT_CASE, "sensor sharing choice", "not granted", "resident ticks the choice live"),
    (
        SURVEY_CASE,
        f"uploaded documents from {SURVEY_DOC_CUTOFF}",
        "0 (keep D1, D2 only)",
        "clean survey and assessment demo case",
    ),
    (FRESH_CASES[0], "sensor readings", "fresh", "fresh sensor home"),
    (FRESH_CASES[1], "sensor readings", "fresh", "quality telemetry beat"),
    (
        "sensor cohort",
        "consent mix",
        f"{COHORT_GRANTED} granted, {COHORT_DECLINED} declined",
        "map filter",
    ),
    (
        "sensor cohort",
        "consent expiry",
        f"after demo date (target {CONSENT_EXPIRY_TARGET})",
        "demo window",
    ),
)


class ApiError(Exception):
    def __init__(self, status: int, detail: str = "") -> None:
        super().__init__(f"HTTP {status}")
        self.status, self.detail = status, detail


class Refused(Exception):
    pass


class Api(Protocol):
    def case(self, case_id: str) -> dict[str, Any]: ...
    def sensors(self, case_id: str) -> dict[str, Any]: ...
    def proposals(self, case_id: str) -> list[dict[str, Any]]: ...
    def reject(self, proposal_id: str, revision: int, note: str) -> None: ...
    def refresh_read_model(self) -> str: ...


class HttpApi:
    def __init__(self, base_url: str, cookie: str, timeout: int = 300) -> None:
        self.base, self._cookie, self.timeout = base_url.rstrip("/"), cookie, timeout

    def _call(self, method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        data = None if body is None else json.dumps(body).encode()
        headers = {"Cookie": self._cookie, "Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
            headers["X-ZF-CSRF"] = "1"
        request = urllib.request.Request(
            self.base + path, data=data, method=method, headers=headers
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as error:
            raise ApiError(error.code, error.read(200).decode("utf-8", "replace")) from None
        except (TimeoutError, urllib.error.URLError) as error:
            raise Refused(f"request failed ({type(error).__name__}); no further writes") from None
        return json.loads(raw) if raw else None

    def case(self, case_id: str) -> dict[str, Any]:
        return dict(self._call("GET", f"/api/cases/{case_id}"))

    def sensors(self, case_id: str) -> dict[str, Any]:
        return dict(self._call("GET", f"/api/cases/{case_id}/sensors"))

    def proposals(self, case_id: str) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        after = ""
        for _ in range(100):
            suffix = f"&after={after}" if after else ""
            page = self._call("GET", f"/api/assistants/proposals?case_id={case_id}{suffix}")
            rows.extend(page.get("proposals", []))
            after = page.get("next_after") or ""
            if not after:
                return rows
        raise RuntimeError("proposal paging did not end")

    def reject(self, proposal_id: str, revision: int, note: str) -> None:
        self._call(
            "POST",
            f"/api/assistants/proposals/{proposal_id}/review",
            {"action": "reject", "revision": revision, "note": note},
        )

    def refresh_read_model(self) -> str:
        try:
            self._call("GET", "/api/progress")
        except ApiError as error:
            return "absent" if error.status == 404 else f"unavailable (HTTP {error.status})"
        return "refreshed"


class GuardedApi:
    """Refuses a write for any case outside the allowlist, whatever the planner produced."""

    def __init__(self, inner: Api, proposal_cases: dict[str, str]) -> None:
        self.inner, self.proposal_cases = inner, proposal_cases

    def __getattr__(self, name: str) -> Any:
        return getattr(self.inner, name)

    def reject(self, proposal_id: str, revision: int, note: str) -> None:
        case_id = self.proposal_cases.get(proposal_id)
        if case_id not in ALLOWLIST_CASES:
            raise Refused("write target outside the allowlist")
        self.inner.reject(proposal_id, revision, note)


@dataclass
class Finding:
    case: str
    field: str
    expected: str
    observed: str
    status: str  # ok | fixable | manual
    fix: str = ""


@dataclass
class Action:
    case: str
    kind: str
    proposal_id: str = ""
    revision: int = 0
    doc_ids: tuple[str, ...] = ()


@dataclass
class Plan:
    findings: list[Finding] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)

    def manual(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "manual"]

    def drift(self) -> bool:
        return any(f.status != "ok" for f in self.findings)


def spec_cohort(path: Path = SPEC_FILE) -> list[str]:
    """The 20 cohort homes named in the baseline spec; empty when the spec cannot be read."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    found = re.search(r"The cohort is these \d+ homes: (ZF-\d{4}-\d{4}[^.]*)\.", text)
    if not found:
        return []
    first, _, rest = found.group(1).partition(",")
    year = first[3:7]
    return [first, *(f"ZF-{year}-{n}" for n in re.findall(r"\b\d{4}\b", rest))]


def collect(api: Api, cohort: Sequence[str] = ()) -> dict[str, Any]:
    snapshot: dict[str, Any] = {"cases": {}, "cohort": {}}
    for case_id in sorted(ALLOWLIST_CASES):
        detail = api.case(case_id)
        if case_id == SURVEY_CASE:
            snapshot["cases"][case_id] = {
                "stage": detail.get("stage"),
                "documents": [
                    {
                        "id": str(d.get("id", "")),
                        "kind": str(d.get("kind", "")),
                        "at": str(d.get("at", "")),
                        "generated": bool(d.get("generated")),
                    }
                    for d in detail.get("documents", [])
                    if isinstance(d, dict)
                ],
                "ready_proposals": [],
            }
            continue
        sensors = api.sensors(case_id)
        handoff = detail.get("handoff") or {}
        snapshot["cases"][case_id] = {
            "stage": detail.get("stage"),
            "owner": detail.get("owner"),
            "waiting_on": detail.get("waiting_on"),
            "checklist": {c["kind"]: bool(c["present"]) for c in detail.get("checklist", [])},
            "handoff": {
                "state": handoff.get("state"),
                "to": handoff.get("to_name"),
                "confirmed_receiver": handoff.get("confirmed_receiver"),
                "due_at": handoff.get("due_at"),
            },
            "sensor_state": sensors.get("state"),
            "sensor_freshness": sensors.get("freshness"),
            "ready_proposals": [
                {"id": p["id"], "revision": p["revision"]}
                for p in api.proposals(case_id)
                if p.get("state") == "ready" and not p.get("review")
            ],
        }
    for home in cohort:
        snapshot["cohort"][home] = api.sensors(home).get("state")
    return snapshot


def _due_before(due_at: str | None, demo_date: date) -> bool:
    try:
        return datetime.fromisoformat(str(due_at)).date() < demo_date
    except ValueError:
        return False


def _at_or_after(at: object, cutoff: date) -> bool:
    try:
        return date.fromisoformat(str(at or "")[:10]) >= cutoff
    except ValueError:
        return False


def _removable_survey_docs(
    documents: Sequence[dict[str, Any]], cutoff: date = SURVEY_DOC_CUTOFF
) -> list[dict[str, Any]]:
    """Non-generated uploads on ZF-2026-0973 dated on or after cutoff, never D1 or D2."""
    return [
        d
        for d in documents
        if str(d.get("id", ""))
        and str(d.get("id", "")) not in SURVEY_KEEP_DOC_IDS
        and not d.get("generated")
        and _at_or_after(d.get("at"), cutoff)
    ]


def plan(snapshot: dict[str, Any], demo_date: date, cohort_expiry: date | None = None) -> Plan:
    result = Plan()
    add = result.findings.append
    for case_id, data in snapshot["cases"].items():
        ready = data["ready_proposals"]
        if case_id in (MAIN_CASE, RESIDENT_CASE):
            add(
                Finding(
                    case_id,
                    "unreviewed AI proposals",
                    "0",
                    str(len(ready)),
                    "fixable" if ready else "ok",
                    f"reject with reason '{REASON}'" if ready else "",
                )
            )
            result.actions += [
                Action(case_id, "reject-proposal", p["id"], p["revision"]) for p in ready
            ]
        elif ready:
            # Other allowlisted cases keep their ready proposals: they are not demo artifacts.
            pass
    main = snapshot["cases"].get(MAIN_CASE, {})
    checklist = main.get("checklist", {})
    for kinds, want in ((("EPC", "Survey"), True), (("Design", "Consent"), False)):
        wrong = [k for k in kinds if checklist.get(k) is not want]
        add(
            Finding(
                MAIN_CASE,
                f"checklist {', '.join(kinds)}",
                "present" if want else "missing",
                "as expected" if not wrong else f"unexpected: {', '.join(wrong)}",
                "ok" if not wrong else "manual",
                ""
                if not wrong
                else (
                    "no API removes a document; run `python3 -m zava_forward.core.demo_document_seed revert` "
                    "with the SQL store (it reverts every seeded case, then re-seed the others)"
                    if not want
                    else "re-file the document as a person; the reset does not create evidence"
                ),
            )
        )
    owner_ok = main.get("owner") == OWNER and main.get("waiting_on") in (None, "", OWNER)
    add(
        Finding(
            MAIN_CASE,
            "owner and waiting on",
            OWNER,
            f"owner {main.get('owner')}; waiting on {main.get('waiting_on') or 'nobody'}",
            "ok" if owner_ok else "manual",
            ""
            if owner_ok
            else "no staff API route resets this; use the case Hand over action as the accountable owner, or the store seed",
        )
    )
    handoff = main.get("handoff", {})
    handoff_ok = (
        handoff.get("state") == "Offered"
        and handoff.get("to") == "Miguel Garcia"
        and not handoff.get("confirmed_receiver")
        and _due_before(handoff.get("due_at"), demo_date)
    )
    add(
        Finding(
            MAIN_CASE,
            "handoff",
            f"Offered to Miguel Garcia, unconfirmed, due before {demo_date}",
            f"{handoff.get('state')} to {handoff.get('to')}, due {handoff.get('due_at')}",
            "ok" if handoff_ok else "manual",
            ""
            if handoff_ok
            else "withdraw and re-offer as the owner, then re-seed the due time before the demo date",
        )
    )
    resident = snapshot["cases"].get(RESIDENT_CASE, {})
    granted = resident.get("sensor_state") == "ok"
    add(
        Finding(
            RESIDENT_CASE,
            "sensor sharing choice",
            "not granted",
            "granted" if granted else "not granted",
            "manual" if granted else "ok",
            "untick it in the resident app, or SensorConsumer.set_home_consent(home, 'declined')"
            if granted
            else "",
        )
    )
    survey = snapshot["cases"].get(SURVEY_CASE, {})
    removable = _removable_survey_docs(survey.get("documents", []))
    add(
        Finding(
            SURVEY_CASE,
            f"uploaded documents from {SURVEY_DOC_CUTOFF}",
            "0 (keep D1, D2 only)",
            str(len(removable)),
            "fixable" if removable else "ok",
            f"remove {len(removable)} uploaded document(s) via demo container store"
            if removable
            else "",
        )
    )
    if removable:
        result.actions.append(
            Action(SURVEY_CASE, "remove-documents", doc_ids=tuple(d["id"] for d in removable))
        )
    for case_id in FRESH_CASES:
        data = snapshot["cases"].get(case_id, {})
        fresh = data.get("sensor_state") == "ok" and data.get("sensor_freshness") == "fresh"
        add(
            Finding(
                case_id,
                "sensor readings",
                "fresh",
                f"{data.get('sensor_state')}/{data.get('sensor_freshness')}",
                "ok" if fresh else "manual",
                ""
                if fresh
                else "check job-live-simulator and job-live-receiver executions; do not change their schedule from here",
            )
        )
    if snapshot["cohort"]:
        states = list(snapshot["cohort"].values())
        withheld = sum(s == "consent-withheld" for s in states)
        got = len(states) - withheld, withheld
        mix_ok = got == (COHORT_GRANTED, COHORT_DECLINED)
        add(
            Finding(
                "sensor cohort",
                "consent mix",
                f"{COHORT_GRANTED} granted, {COHORT_DECLINED} declined",
                f"{got[0]} granted, {got[1]} withheld",
                "ok" if mix_ok else "manual",
                ""
                if mix_ok
                else "python3 tools/demo_consent_mix.py apply --granted 10 --window-days N HOME_ID... (SQL principal)",
            )
        )
    else:
        add(
            Finding(
                "sensor cohort",
                "consent mix",
                f"{COHORT_GRANTED} granted, {COHORT_DECLINED} declined",
                "not read (no --cohort-file and no cohort in demo-baseline.md)",
                "manual",
                "pass --cohort-file with the 20 home ids (the default is the list in demo-baseline.md)",
            )
        )
    expiry_ok = cohort_expiry is not None and cohort_expiry > demo_date
    add(
        Finding(
            "sensor cohort",
            "consent expiry",
            f"after {demo_date}",
            str(cohort_expiry) if cohort_expiry else "not read (control expiry is in SQL)",
            "ok" if expiry_ok else "manual",
            ""
            if expiry_ok
            else f"tools/demo_consent_mix.py apply with --window-days so the window ends on or after {CONSENT_EXPIRY_TARGET}",
        )
    )
    return result


def rollout_in_progress(
    runner: Callable[[list[str]], str], group: str = RESOURCE_GROUP
) -> str | None:
    argv = ["containerapp", "revision", "list", "-g", group, "-n", API_APP, "--all", "-o", "json"]
    if not READ_ONLY_VERBS & set(argv[:3]):
        raise ValueError("NOT_READ_ONLY")
    rows = json.loads(runner(argv) or "[]")
    active = [r.get("properties", {}) for r in rows if r.get("properties", {}).get("active")]
    if not active:
        return "no active revision"
    traffic = sum(int(p.get("trafficWeight") or 0) for p in active)
    if len(active) > 1 or traffic != 100:
        return f"{len(active)} active revisions, traffic {traffic}%"
    state = active[0]
    if state.get("healthState") != "Healthy" or state.get("runningState") not in (
        "Running",
        "RunningAtMaxScale",
        "ScaledToZero",  # idle, not a rollout; the first API call wakes it
    ):
        return f"revision {state.get('healthState')}/{state.get('runningState')}"
    return None


def run_az(argv: list[str]) -> str:
    done = subprocess.run(["az", *argv], capture_output=True, text=True, timeout=90, check=False)
    if done.returncode:
        raise RuntimeError(f"az exit {done.returncode}")
    return done.stdout


def refuse_unless_demo(args: argparse.Namespace, env: dict[str, str]) -> None:
    if args.target != "demo":
        raise Refused("--target demo is required")
    if env.get("ZF_DEPLOYMENT_PROFILE") != "demo":
        raise Refused("ZF_DEPLOYMENT_PROFILE must be demo")
    if args.resource_group != RESOURCE_GROUP:
        raise Refused(f"resource group must be {RESOURCE_GROUP}")


def render_report(
    started: str,
    mode: str,
    before: Plan,
    after: Plan | None,
    executed: list[str],
    read_model: str,
    notes: list[str],
) -> str:
    lines = [
        "# Demo baseline reset report",
        "",
        f"Run: {started}; mode: {mode}. Case ids only; synthetic data.",
        "",
        "## Baseline",
        "",
        "| Entity | Field | Required value | Demo beat |",
        "| --- | --- | --- | --- |",
        *[f"| {e} | {f} | {v} | {b} |" for e, f, v, b in BASELINE],
        "",
        "## Findings before",
        "",
        *finding_table(before.findings),
        "",
    ]
    lines += ["## Actions", "", *(f"* {line}" for line in (executed or ["none"])), ""]
    if after is not None:
        lines += ["## Findings after", "", *finding_table(after.findings), ""]
    lines += [f"Read model refresh: {read_model}.", ""]
    lines += [f"* {note}" for note in notes]
    return "\n".join(lines) + "\n"


def finding_table(findings: list[Finding]) -> list[str]:
    rows = [
        "| Case | Field | Expected | Observed | Status | Next step |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    rows += [
        f"| {f.case} | {f.field} | {f.expected} | {f.observed} | {f.status} | {f.fix or '-'} |"
        for f in findings
    ]
    return rows


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")


def active_revision(runner: Callable[[list[str]], str], group: str = RESOURCE_GROUP) -> str:
    argv = ["containerapp", "revision", "list", "-g", group, "-n", API_APP, "--all", "-o", "json"]
    if not READ_ONLY_VERBS & set(argv[:3]):
        raise ValueError("NOT_READ_ONLY")
    rows = json.loads(runner(argv) or "[]")
    active = [r for r in rows if r.get("properties", {}).get("active")]
    if len(active) != 1 or not active[0].get("name"):
        raise Refused("cannot determine single active demo revision")
    return str(active[0]["name"])


def _container_remove_script(case_id: str, doc_ids: Sequence[str], cutoff: date) -> str:
    return (
        "import json, os\n"
        "from datetime import date\n"
        "from zava_forward.core.factory import open_store\n"
        f"CID = {case_id!r}\n"
        f"WANTED = {sorted(doc_ids)!r}\n"
        f"KEEP = {sorted(SURVEY_KEEP_DOC_IDS)!r}\n"
        f"CUTOFF = date.fromisoformat({cutoff.isoformat()!r})\n"
        "assert os.environ.get('ZF_DEPLOYMENT_PROFILE') == 'demo', 'demo profile required'\n"
        "assert os.environ.get('ZF_STORE') == 'mssql', 'mssql store required'\n"
        "assert os.environ.get('ZF_DOC_STORE') == 'azure-blob', 'azure-blob doc store required'\n"
        f"assert CID == {SURVEY_CASE!r}, 'case outside allowlist'\n"
        "store = open_store()\n"
        "removed = []\n"
        "with store.lock:\n"
        "    case = store._case(CID)\n"
        "    assert not (case.get('legal_hold') or {}).get('active'), 'legal hold active'\n"
        "    wanted = set(WANTED) - set(KEEP)\n"
        "    selected = [\n"
        "        d for d in list(case.get('documents', []))\n"
        "        if str(d.get('id', '')) in wanted\n"
        "        and not d.get('generated')\n"
        "        and len(str(d.get('at', ''))) >= 10\n"
        "        and date.fromisoformat(str(d.get('at', ''))[:10]) >= CUTOFF\n"
        "    ]\n"
        "    for doc in selected:\n"
        "        store._remove_document(\n"
        "            CID, doc, 'demo_document_reset_removed', 'demo-reset',\n"
        "            f\"{doc['id']}: {doc['kind']}: synthetic demo reset; cutoff={CUTOFF.isoformat()} inclusive\",\n"
        "        )\n"
        "        removed.append(str(doc['id']))\n"
        "print('DEMO_DOC_CLEANUP_RESULT ' + json.dumps({'case_id': CID, 'removed_ids': removed}), flush=True)\n"
    )


def _parse_container_cleanup(output: str) -> list[str]:
    lines = [line.strip() for line in output.splitlines()]
    if any(line.startswith("REMOTE_RUN_ERROR") for line in lines):
        raise Refused("demo container document cleanup failed")
    if not any(line == "REMOTE_RUN_OK" for line in lines):
        raise Refused("demo container document cleanup did not confirm completion")
    for line in lines:
        if line.startswith("DEMO_DOC_CLEANUP_RESULT "):
            try:
                payload = json.loads(line.removeprefix("DEMO_DOC_CLEANUP_RESULT "))
            except json.JSONDecodeError as error:
                raise Refused(
                    f"demo container document cleanup returned invalid JSON ({error})"
                ) from None
            return [str(i) for i in payload.get("removed_ids", [])]
    raise Refused("demo container document cleanup returned no result")


def _container_exec_command(script: str) -> bytes:
    wrapped = (
        "try:\n"
        + textwrap.indent(script, "    ")
        + "\nexcept BaseException as error:\n"
        + "    print('REMOTE_RUN_ERROR ' + type(error).__name__ + ': ' + str(error), flush=True)\n"
        + "    raise SystemExit(1)\n"
        + "else:\n"
        + "    print('REMOTE_RUN_OK', flush=True)\n"
        + "    raise SystemExit(0)\n"
    )
    encoded = base64.b64encode(wrapped.encode("utf-8")).decode("ascii")
    return f"import base64;exec(base64.b64decode({encoded!r}).decode());exit()\n".encode("ascii")


def _exec_container_python(group: str, revision: str, script: str, *, timeout: int = 300) -> str:
    if pty is None:
        raise Refused("container exec requires a POSIX pty")
    command = _container_exec_command(script)
    argv = [
        "az",
        "containerapp",
        "exec",
        "-g",
        group,
        "-n",
        API_APP,
        "--container",
        "api",
        "--revision",
        revision,
        "--command",
        "python -u",
        "--only-show-errors",
    ]
    try:
        pid, master = pty.fork()
    except OSError as error:
        raise Refused(f"demo container exec failed to start ({type(error).__name__})") from None
    if pid == 0:  # pragma: no cover - child process
        try:
            os.execvp(argv[0], argv)
        finally:
            os._exit(127)
    deadline = time.monotonic() + timeout
    received = b""
    sent = False
    waited = False
    try:
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 1)
            if not ready:
                continue
            try:
                chunk = os.read(master, 65536)
            except OSError as error:
                if error.errno == 5:
                    break
                raise Refused(f"demo container exec read failed ({type(error).__name__})") from None
            if not chunk:
                break
            received += chunk
            if not sent and b">>> " in received:
                view = memoryview(command)
                written = 0
                while written < len(view):
                    written += os.write(master, view[written:])
                sent = True
        else:
            raise Refused("demo container document cleanup timed out")
        _, status = os.waitpid(pid, 0)
        waited = True
    except OSError as error:
        raise Refused(f"demo container exec I/O failed ({type(error).__name__})") from None
    finally:
        os.close(master)
        if not waited:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                os.waitpid(pid, 0)
            except ChildProcessError:
                pass
    code = os.waitstatus_to_exitcode(status)
    text = received.decode("utf-8", "replace")
    if code != 0:
        raise Refused("demo container document cleanup failed")
    return text


def remove_documents_in_container(
    case_id: str,
    doc_ids: tuple[str, ...],
    *,
    group: str = RESOURCE_GROUP,
    runner: Callable[[list[str]], str] = run_az,
    timeout: int = 300,
) -> list[str]:
    if case_id != SURVEY_CASE:
        raise Refused("document removal target outside the allowlist")
    if not doc_ids or any(not d or d in SURVEY_KEEP_DOC_IDS for d in doc_ids):
        raise Refused("protected or empty document id")
    try:
        revision = active_revision(runner, group)
    except (OSError, RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as error:
        raise Refused(f"cannot resolve active demo revision ({type(error).__name__})") from None
    output = _exec_container_python(
        group,
        revision,
        _container_remove_script(case_id, doc_ids, SURVEY_DOC_CUTOFF),
        timeout=timeout,
    )
    return _parse_container_cleanup(output)


def execute(
    api: Api,
    actions: list[Action],
    *,
    doc_remover: Callable[[str, tuple[str, ...]], list[str]] | None = None,
) -> list[str]:
    owners = {a.proposal_id: a.case for a in actions if a.kind == "reject-proposal"}
    guarded = GuardedApi(api, owners)
    done: list[str] = []
    for action in actions:
        if action.kind == "remove-documents":
            if action.case != SURVEY_CASE:
                raise Refused("document removal target outside the allowlist")
            if not action.doc_ids or any(not d or d in SURVEY_KEEP_DOC_IDS for d in action.doc_ids):
                raise Refused("protected or empty document id")
            if doc_remover is None:
                raise Refused("no document remover configured")
            removed = doc_remover(action.case, action.doc_ids)
            done.append(
                f"{action.case}: removed {len(removed)} uploaded document(s) (cutoff {SURVEY_DOC_CUTOFF})"
            )
            continue
        try:
            guarded.reject(action.proposal_id, action.revision, REASON)
        except ApiError as error:
            if error.status != 409:
                raise
            fresh = {p["id"]: p["revision"] for p in api.proposals(action.case)}
            if action.proposal_id not in fresh:
                done.append(f"{action.case}: proposal already gone")
                continue
            guarded.reject(action.proposal_id, fresh[action.proposal_id], REASON)
        done.append(f"{action.case}: rejected one proposal ('{REASON}')")
    return done


def parse(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--target", default="")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--check", action="store_true", help="read only; exit 1 on drift")
    parser.add_argument("--resource-group", default=os.environ.get("ZF_AZURE_RESOURCE_GROUP", ""))
    parser.add_argument("--base-url", default=DEFAULT_URL)
    parser.add_argument("--timeout", type=int, default=300, help="seconds per API request")
    parser.add_argument("--cookie-file", type=Path, default=DEFAULT_COOKIE)
    parser.add_argument("--demo-date", type=date.fromisoformat, default=DEFAULT_DEMO_DATE)
    parser.add_argument(
        "--consent-expiry",
        type=date.fromisoformat,
        default=None,
        help="control expiry read from SQL, if known",
    )
    parser.add_argument(
        "--cohort-file",
        type=Path,
        default=None,
        help="one home id per line; default is the cohort in demo-baseline.md",
    )
    parser.add_argument("--prune-retry-events", action="store_true")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--skip-rollout-check", action="store_true", help="dry run only")
    return parser.parse_args(argv)


def main(
    argv: Sequence[str] | None = None,
    *,
    api: Api | None = None,
    runner: Callable[[list[str]], str] = run_az,
    doc_remover: Callable[[str, tuple[str, ...]], list[str]] | None = None,
    env: dict[str, str] | None = None,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> int:
    args = parse(argv)
    env = dict(os.environ) if env is None else env
    mode = "apply" if args.apply else "check" if args.check else "dry-run"
    try:
        refuse_unless_demo(args, env)
        if args.apply and args.skip_rollout_check:
            raise Refused("--skip-rollout-check is for dry runs only")
        if args.apply and args.check:
            raise Refused("choose --apply or --check")
        if not args.skip_rollout_check:
            busy = rollout_in_progress(runner, args.resource_group)
            if busy:
                raise Refused(f"rollout in progress: {busy}")
        if api is None:
            api = HttpApi(args.base_url, args.cookie_file.read_text().strip(), args.timeout)
    except (Refused, OSError, RuntimeError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    cohort = (
        [l.strip() for l in args.cohort_file.read_text().splitlines() if l.strip()]
        if args.cohort_file
        else spec_cohort()
    )
    started = now().strftime("%Y%m%dT%H%M%SZ")
    out = args.out or Path(f"demo-reset-{started}")
    try:
        snapshot = collect(api, cohort)
    except Refused as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    before = plan(snapshot, args.demo_date, args.consent_expiry)
    notes = ["Counts and ids only; no names, documents or tokens are recorded."]
    if args.prune_retry_events:
        notes.append(
            "--prune-retry-events: not supported; failed and disabled proposal rows are ledger history and are never deleted."
        )
    after: Plan | None = None
    executed: list[str] = []
    read_model = "not run"
    if args.apply:
        out.mkdir(parents=True, exist_ok=True)
        write_json(out / "before.json", snapshot)
        remover = doc_remover or (
            lambda cid, ids: remove_documents_in_container(
                cid, ids, group=args.resource_group, runner=runner, timeout=args.timeout
            )
        )
        try:
            executed = execute(api, before.actions, doc_remover=remover)
        except (Refused, ApiError) as error:
            print(f"stopped after a failed write: {error}", file=sys.stderr)
            return 2
        try:
            read_model = api.refresh_read_model()
            after_snapshot = collect(api, cohort)
        except Refused as error:
            print(f"stopped after writes, re-run to verify: {error}", file=sys.stderr)
            return 2
        after = plan(after_snapshot, args.demo_date, args.consent_expiry)
        write_json(out / "after.json", after_snapshot)
        (out / "report.md").write_text(
            render_report(started, mode, before, after, executed, read_model, notes)
        )
        print(
            f"applied {len(executed)} action(s); {len(after.manual())} manual item(s); report in {out}"
        )
        return 3 if after.manual() or after.drift() else 0
    planned = [
        (
            f"{a.case}: would remove {len(a.doc_ids)} uploaded document(s) (cutoff {SURVEY_DOC_CUTOFF})"
            if a.kind == "remove-documents"
            else f"{a.case}: would reject one proposal ('{REASON}')"
        )
        for a in before.actions
    ]
    print(render_report(started, mode, before, None, planned, "not run", notes))
    return 1 if before.drift() else 0


if __name__ == "__main__":
    raise SystemExit(main())
