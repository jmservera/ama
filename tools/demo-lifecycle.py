#!/usr/bin/env python3
"""Pause or start the synthetic Azure demo. Preview unless --apply is supplied."""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from functools import partial
from typing import Any

GROUP = "ama"
SERVER = "sql-cutover-test-rzsrg"
DATABASE = "retrofit"
API = "ca-cutover-test-demo-api"
RESIDENT = "ca-resident-demo"
AGENTS = "ca-cutover-test-demo-agents"
JOBS = ("job-live-simulator", "job-live-receiver")
NEVER = "0 0 30 2 *"
SQL_TAG = "zf-demo-original-sql-objective"
CRON_TAG = "zf-paused-cron"
OBJECTIVES = {"S0", "S1", "S2", "S3", "S4", "S6", "S7", "S9", "S12"}
TRANSIENT_ERROR = re.compile(
    r"\b(?:429|500|502|503|504)\b|service\s*unavailable|too\s*many\s*requests|"
    r"bad gateway|gateway\s*timeout|connection (?:reset|aborted)|"
    r"temporar(?:y|ily) (?:unavailable|failure)|read timed out",
    re.IGNORECASE,
)


class LifecycleError(RuntimeError):
    pass


class Azure:
    def __init__(self, subscription: str, apply: bool) -> None:
        self.subscription = subscription
        self.apply = apply

    def call(
        self, *args: str, write: bool = False, retry_not_found: bool = False
    ) -> Any:
        command = [
            "az",
            *args,
            "--subscription",
            self.subscription,
            "--only-show-errors",
            "-o",
            "json",
        ]
        if write:
            print(("" if self.apply else "PREVIEW ") + shlex.join(command), flush=True)
            if not self.apply:
                return None
        for attempt in range(5):
            try:
                result = subprocess.run(
                    command,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=1800 if write else 120,
                )
                break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                transient = (
                    isinstance(exc, subprocess.TimeoutExpired)
                    or bool(TRANSIENT_ERROR.search(str(exc.stderr or "")))
                    or (
                        retry_not_found
                        and "(ResourceNotFound)" in str(exc.stderr or "")
                    )
                )
                if write or not transient or attempt == 4:
                    raise
                delay = 5 * 2**attempt
                print(
                    f"Transient Azure read failure; retry {attempt + 1}/4 in {delay}s: "
                    f"{shlex.join(command)}",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(delay)
        return json.loads(result.stdout) if result.stdout.strip() else None


class Demo:
    def __init__(self, azure: Azure, timeout: int = 3600) -> None:
        self.az = azure
        self.timeout = timeout

    def db(self, *, retry_not_found: bool = False) -> dict[str, Any]:
        return self.az.call(
            "sql",
            "db",
            "show",
            "-g",
            GROUP,
            "-s",
            SERVER,
            "-n",
            DATABASE,
            "--query",
            "{id:id,tags:tags,sku:sku,status:status,maxSizeBytes:maxSizeBytes,"
            "elasticPoolId:elasticPoolId,current:currentServiceObjectiveName,"
            "requested:requestedServiceObjectiveName}",
            retry_not_found=retry_not_found,
        )

    def app(self, name: str) -> dict[str, Any]:
        return self.az.call(
            "containerapp",
            "show",
            "-g",
            GROUP,
            "-n",
            name,
            "--query",
            "{latest:properties.latestRevisionName,ready:properties.latestReadyRevisionName,"
            "mode:properties.configuration.activeRevisionsMode,"
            "provisioning:properties.provisioningState,scale:properties.template.scale}",
        )

    def revisions(self, name: str) -> list[dict[str, Any]]:
        return self.az.call(
            "containerapp",
            "revision",
            "list",
            "--all",
            "-g",
            GROUP,
            "-n",
            name,
            "--query",
            "[].{name:name,active:properties.active,replicas:properties.replicas,"
            "health:properties.healthState}",
        )

    def job(self, name: str) -> dict[str, Any]:
        return self.az.call(
            "containerapp",
            "job",
            "show",
            "-g",
            GROUP,
            "-n",
            name,
            "--query",
            "{id:id,tags:tags,trigger:properties.configuration.triggerType,"
            "cron:properties.configuration.scheduleTriggerConfig.cronExpression}",
        )

    def executions(self, name: str) -> list[dict[str, Any]]:
        return self.az.call(
            "containerapp",
            "job",
            "execution",
            "list",
            "-g",
            GROUP,
            "-n",
            name,
            "--query",
            "[].{name:name,status:properties.status}",
        )

    def running(self, name: str) -> list[dict[str, Any]]:
        return [
            execution
            for execution in self.executions(name)
            if execution["status"] == "Running"
        ]

    def tag(
        self, resource_id: str, key: str, value: str, *, delete: bool = False
    ) -> None:
        self.az.call(
            "tag",
            "update",
            "--resource-id",
            resource_id,
            "--operation",
            "Delete" if delete else "Merge",
            "--tags",
            f"{key}={value}",
            write=True,
        )
        if self.az.apply:

            def persisted() -> bool:
                tags = self.az.call("tag", "list", "--resource-id", resource_id)[
                    "properties"
                ]["tags"]
                return key not in tags if delete else tags.get(key) == value

            self.wait(
                f"restore tag {key} {'removed' if delete else 'saved'}", persisted
            )

    def wait(self, description: str, predicate: Callable[[], bool]) -> None:
        if not self.az.apply:
            print(f"PREVIEW wait for {description}")
            return
        started = last_report = time.monotonic()
        deadline = started + self.timeout
        print(f"Waiting for {description} (up to {self.timeout}s)...", flush=True)
        while not predicate():
            now = time.monotonic()
            if now >= deadline:
                raise LifecycleError(
                    f"Timed out waiting for {description}; inspect status before retrying."
                )
            if now - last_report >= 30:
                print(
                    f"Still waiting for {description}: {int(now - started)}s elapsed, "
                    f"{int(deadline - now)}s remaining.",
                    flush=True,
                )
                last_report = now
            time.sleep(5)

    def settle_sql(self, db: dict[str, Any]) -> dict[str, Any]:
        if db["status"] == "Online" and db["requested"] == db["current"]:
            return db

        def settled() -> bool:
            nonlocal db
            db = self.db(retry_not_found=True)
            return db["status"] == "Online" and db["requested"] == db["current"]

        self.wait(
            f"SQL existing tier change {db['current']} -> {db['requested']} to finish",
            settled,
        )
        return db

    def snapshot(self) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        db = self.db()
        apps = {name: self.app(name) for name in (API, RESIDENT, AGENTS)}
        jobs = {name: self.job(name) for name in JOBS}
        return db, apps, jobs

    def status(self) -> None:
        db, apps, jobs = self.snapshot()
        capacity = db["sku"].get("capacity")
        dtus = f", {capacity} DTUs" if capacity is not None else ""
        print(f"\nSQL: {SERVER}/{DATABASE}")
        print(f"  Current: {db['current']}{dtus} ({db['status']})")
        if db["requested"] != db["current"]:
            print(f"  Changing to: {db['requested']}")
        saved = (db.get("tags") or {}).get(SQL_TAG)
        print(f"  Restore on start: {saved or db['current']}")

        print("\nContainer apps:")
        rows = []
        for name, app in apps.items():
            revisions = self.revisions(name)
            active = [r for r in revisions if r["active"]]
            replicas = sum(r["replicas"] or 0 for r in revisions)
            health = ", ".join(sorted({r["health"] or "Unknown" for r in active}))
            state = health if active else ("Draining" if replicas else "Paused")
            scale = app["scale"]
            rows.append(
                (
                    name,
                    state,
                    str(replicas),
                    f"{scale['minReplicas']}/{scale['maxReplicas']}",
                )
            )
        print_table(("App", "State", "Replicas", "Min/max"), rows)

        print("\nIoT jobs:")
        rows = []
        for name, job in jobs.items():
            parked = job["cron"] == NEVER
            saved_cron = (job.get("tags") or {}).get(CRON_TAG)
            schedule = (
                (saved_cron.replace("_", " ") if saved_cron else "Missing restore tag")
                if parked
                else job["cron"]
            )
            rows.append(
                (
                    name,
                    "Paused" if parked else "Scheduled",
                    str(len(self.running(name))),
                    schedule,
                )
            )
        print_table(
            ("Job", "Schedule state", "Running", "Cron (restored on start if paused)"),
            rows,
        )

    def preflight(self) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        db, apps, jobs = self.snapshot()
        if (
            db["sku"]["tier"] != "Standard"
            or db["current"] not in OBJECTIVES
            or db["elasticPoolId"]
            or int(db["maxSizeBytes"]) > 250 * 1024**3
        ):
            raise LifecycleError(
                "Expected standalone Standard DTU SQL with maximum size <=250 GiB."
            )
        if db["status"] != "Online" or db["requested"] != db["current"]:
            self.settle_sql(db)
            if self.az.apply:
                db, apps, jobs = self.snapshot()
        saved = (db.get("tags") or {}).get(SQL_TAG)
        if saved is not None and saved not in OBJECTIVES:
            raise LifecycleError(
                f"Invalid SQL restoration tag {SQL_TAG}; repair it before continuing."
            )
        for name, app in apps.items():
            if (
                app["mode"] != "Single"
                or not app["latest"]
                or app["latest"] != app["ready"]
                or app["provisioning"] != "Succeeded"
            ):
                raise LifecycleError(
                    f"{name}: require Single mode and a completed, ready rollout."
                )
        for name, job in jobs.items():
            saved_cron = (job.get("tags") or {}).get(CRON_TAG)
            if job["trigger"] != "Schedule" or not job["cron"]:
                raise LifecycleError(f"{name}: expected a scheduled job.")
            if job["cron"] == NEVER and (
                not saved_cron or saved_cron.replace("_", " ") == NEVER
            ):
                raise LifecycleError(
                    f"{name}: parked without a recoverable {CRON_TAG} tag."
                )
            if saved_cron and len(saved_cron.replace("_", " ").split()) != 5:
                raise LifecycleError(f"{name}: invalid saved cron.")
        return db, apps, jobs

    def check_app(self, name: str, expected: dict[str, Any]) -> None:
        if self.app(name) != expected:
            raise LifecycleError(
                f"{name} changed since preflight; coordinate with other operators."
            )

    def park_app(self, name: str, expected: dict[str, Any]) -> None:
        self.check_app(name, expected)
        for revision in self.revisions(name):
            if revision["active"]:
                self.az.call(
                    "containerapp",
                    "revision",
                    "deactivate",
                    "-g",
                    GROUP,
                    "-n",
                    name,
                    "--revision",
                    revision["name"],
                    write=True,
                )
        self.wait(
            f"{name} inactive with zero replicas",
            lambda: all(
                not r["active"] and not r["replicas"] for r in self.revisions(name)
            ),
        )

    def scale_sql(self, objective: str) -> None:
        db = self.settle_sql(self.db())
        changing = db["current"] != objective
        if changing:
            self.az.call(
                "sql",
                "db",
                "update",
                "-g",
                GROUP,
                "-s",
                SERVER,
                "-n",
                DATABASE,
                "--service-objective",
                objective,
                "--no-wait",
                write=True,
            )

        def ready() -> bool:
            db = self.db(retry_not_found=changing)
            return (
                db["current"] == db["requested"] == objective
                and db["status"] == "Online"
            )

        self.wait(f"SQL Online at {objective}", ready)

    def start_app(self, name: str, replicas: int, expected: dict[str, Any]) -> None:
        self.check_app(name, expected)
        scale = expected["scale"]
        if scale["minReplicas"] != replicas or scale["maxReplicas"] != replicas:
            result = self.az.call(
                "containerapp",
                "update",
                "-g",
                GROUP,
                "-n",
                name,
                "--min-replicas",
                str(replicas),
                "--max-replicas",
                str(replicas),
                "--query",
                "properties.latestRevisionName",
                write=True,
            )
            revision = result if self.az.apply else f"<new-{name}-revision>"
        else:
            revision = expected["latest"]
        if not any(
            item["name"] == revision and item["active"] for item in self.revisions(name)
        ):
            self.az.call(
                "containerapp",
                "revision",
                "activate",
                "-g",
                GROUP,
                "-n",
                name,
                "--revision",
                revision,
                write=True,
            )

        def ready() -> bool:
            app = self.app(name)
            if app["latest"] != revision:
                raise LifecycleError(
                    f"{name}: concurrent rollout detected; refusing to continue."
                )
            active = [r for r in self.revisions(name) if r["active"]]
            return (
                app["ready"] == revision
                and len(active) == 1
                and active[0]["name"] == revision
                and active[0]["health"] == "Healthy"
                and active[0]["replicas"] == replicas
            )

        self.wait(f"{name} Healthy with {replicas} replicas", ready)

    def pause(
        self, db: dict[str, Any], apps: dict[str, Any], jobs: dict[str, Any]
    ) -> None:
        if self.db() != db:
            raise LifecycleError(
                "SQL changed since preflight; refusing to save stale capacity."
            )
        saved = (db.get("tags") or {}).get(SQL_TAG)
        if saved is None:
            self.tag(db["id"], SQL_TAG, db["current"])
        for name, job in jobs.items():
            if job["cron"] != NEVER:
                self.tag(job["id"], CRON_TAG, job["cron"].replace(" ", "_"))
                self.az.call(
                    "containerapp",
                    "job",
                    "update",
                    "-g",
                    GROUP,
                    "-n",
                    name,
                    "--cron-expression",
                    NEVER,
                    write=True,
                )
            for execution in self.running(name):
                self.az.call(
                    "containerapp",
                    "job",
                    "stop",
                    "-g",
                    GROUP,
                    "-n",
                    name,
                    "--job-execution-name",
                    execution["name"],
                    write=True,
                )

            def stopped(job_name: str = name) -> bool:
                return not self.running(job_name)

            self.wait(f"{name} executions stopped", stopped)
            if self.az.apply and self.job(name)["cron"] != NEVER:
                raise LifecycleError(f"{name}: schedule was not parked.")
        for name, app in apps.items():
            self.park_app(name, app)
        self.scale_sql("S0")

    def start(
        self, db: dict[str, Any], apps: dict[str, Any], jobs: dict[str, Any]
    ) -> None:
        saved = (db.get("tags") or {}).get(SQL_TAG)
        print(
            f"SQL restore target: {saved or db['current']} (saved tag: {saved is not None})"
        )
        self.park_app(AGENTS, apps[AGENTS])
        self.scale_sql(saved or db["current"])
        self.start_app(API, 2, apps[API])
        self.start_app(RESIDENT, 1, apps[RESIDENT])
        for name in reversed(JOBS):
            job = jobs[name]
            cron = job["cron"]
            if cron == NEVER:
                cron = job["tags"][CRON_TAG].replace("_", " ")
                self.az.call(
                    "containerapp",
                    "job",
                    "update",
                    "-g",
                    GROUP,
                    "-n",
                    name,
                    "--cron-expression",
                    cron,
                    write=True,
                )
            if self.az.apply and self.job(name)["cron"] != cron:
                raise LifecycleError(f"{name}: schedule restoration failed.")
            if not self.running(name):
                execution = self.az.call(
                    "containerapp",
                    "job",
                    "start",
                    "-g",
                    GROUP,
                    "-n",
                    name,
                    write=True,
                )
                execution_name = (
                    execution["name"] if self.az.apply else "<new-execution>"
                )
                self.wait(
                    f"{name} execution started",
                    partial(self.execution_started, name, execution_name),
                )
        if saved is not None:
            self.tag(db["id"], SQL_TAG, saved, delete=True)

    def execution_started(self, job: str, name: str) -> bool:
        for execution in self.executions(job):
            if execution["name"] == name:
                status = execution["status"]
                if status in {"Failed", "Stopped", "Degraded"}:
                    raise LifecycleError(f"{job}/{name}: execution {status}.")
                return status in {"Running", "Succeeded"}
        return False


def print_table(headers: tuple[str, ...], rows: Sequence[tuple[str, ...]]) -> None:
    widths = [
        max(len(row[index]) for row in [headers, *rows])
        for index in range(len(headers))
    ]
    for row in [headers, *rows]:
        print(
            "  "
            + "  ".join(
                value.ljust(width) for value, width in zip(row, widths)
            ).rstrip()
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "pause", "start"))
    parser.add_argument(
        "--apply", action="store_true", help="Apply changes; otherwise preview only."
    )
    parser.add_argument(
        "--subscription", help="Azure subscription ID (default: current az account)."
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=3600,
        help="Convergence timeout in seconds (default: 3600; SQL scaling can be slow).",
    )
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if args.action == "status" and args.apply:
        parser.error("status is read-only; omit --apply")
    try:
        subscription = args.subscription
        if not subscription:
            result = subprocess.run(
                ["az", "account", "show", "--query", "id", "-o", "tsv"],
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            subscription = result.stdout.strip()
        if not subscription:
            raise LifecycleError("No Azure subscription selected; run az login first.")
        azure = Azure(subscription, args.apply)
        demo = Demo(azure, args.timeout)
        print(f"Subscription: {subscription}; resource group: {GROUP}")
        if args.action == "status":
            demo.status()
            return 0
        db, apps, jobs = demo.preflight()
        print(json.dumps({"sql": db, "apps": apps, "jobs": jobs}, indent=2))
        activity = azure.call(
            "monitor",
            "activity-log",
            "list",
            "-g",
            GROUP,
            "--offset",
            "1h",
            "--max-events",
            "10",
            "--query",
            "[].{time:eventTimestamp,operation:operationName.value,status:status.value}",
        )
        print("Recent resource-group activity:", json.dumps(activity, indent=2))
        if args.action == "pause":
            demo.pause(db, apps, jobs)
        else:
            demo.start(db, apps, jobs)
        print(
            "Applied and verified."
            if args.apply
            else "Preview only; use --apply to change Azure."
        )
        return 0
    except (
        LifecycleError,
        OSError,
        ValueError,
        KeyError,
        subprocess.SubprocessError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            print(exc.stderr.strip(), file=sys.stderr)
        print(
            "Partial changes may remain; inspect status and existing restore tags before retrying.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
