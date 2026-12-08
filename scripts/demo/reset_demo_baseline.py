"""Reset the synthetic demo to its baseline (issue 2783, refs 2781 spec and 2785 wow tile).

Dry run is the default. A write needs --apply and --target demo, the demo deployment profile
(ZF_DEPLOYMENT_PROFILE=demo) and resource group ama. The script only calls the deployed staff API
with a session cookie saved by scripts/demo/demo_session.py; it never reads a password and never
touches roles, network, spend, model allowances, release limits, telemetry or ledger history.
What the API cannot repair is reported as a manual finding with the command to run, never claimed
as reset. Output carries case ids, states and counts only.

Usage:
    python3 scripts/demo/reset_demo_baseline.py --target demo              # dry run
    python3 scripts/demo/reset_demo_baseline.py --target demo --apply
    python3 scripts/demo/reset_demo_baseline.py --target demo --check      # exit 1 on drift

Exit codes: 0 baseline met, 1 drift found (dry run or check), 2 refused, 3 applied with manual items left.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, Protocol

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
FRESH_CASES = ("ZF-2025-0030", "ZF-2025-0355")
ALLOWLIST_CASES = frozenset({MAIN_CASE, RESIDENT_CASE, *FRESH_CASES})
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
    proposal_id: str
    revision: int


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


def execute(api: Api, actions: list[Action]) -> list[str]:
    owners = {a.proposal_id: a.case for a in actions}
    guarded = GuardedApi(api, owners)
    done: list[str] = []
    for action in actions:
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
        try:
            executed = execute(api, before.actions)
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
    planned = [f"{a.case}: would reject one proposal ('{REASON}')" for a in before.actions]
    print(render_report(started, mode, before, None, planned, "not run", notes))
    return 1 if before.drift() else 0


if __name__ == "__main__":
    raise SystemExit(main())
