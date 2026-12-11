import contextlib
import copy
import importlib.util
import io
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "demo_lifecycle", Path(__file__).with_name("demo-lifecycle.py")
)
assert SPEC and SPEC.loader
demo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(demo)


class FakeAzure(demo.Azure):
    def __init__(self, *, apply=True):
        super().__init__("test-subscription", apply)
        self.writes = []
        self.fail = None
        self.sql = {
            "id": "/sql/retrofit",
            "tags": {"unrelated": "keep"},
            "sku": {"tier": "Standard"},
            "current": "S3",
            "requested": "S3",
            "status": "Online",
            "elasticPoolId": None,
            "maxSizeBytes": 30 * 1024**3,
        }
        self.apps = {
            name: {
                "mode": "Single",
                "latest": f"{name}--v1",
                "ready": f"{name}--v1",
                "provisioning": "Succeeded",
                "scale": {
                    "minReplicas": 0,
                    "maxReplicas": 1 if name == demo.RESIDENT else 6,
                },
            }
            for name in (demo.API, demo.RESIDENT, demo.AGENTS)
        }
        self.revisions = {
            name: [
                {
                    "name": app["latest"],
                    "active": True,
                    "replicas": 1,
                    "health": "Healthy",
                }
            ]
            for name, app in self.apps.items()
        }
        self.jobs = {
            name: {
                "id": f"/jobs/{name}",
                "tags": {"unrelated": "keep"},
                "trigger": "Schedule",
                "cron": "*/7 * * * *" if name == demo.JOBS[0] else "*/30 * * * *",
            }
            for name in demo.JOBS
        }
        self.executions = {
            name: [{"name": f"{name}-old", "status": "Running"}] for name in demo.JOBS
        }
        self.complete_immediately = False

    def call(self, *args, write=False):
        args = list(args)
        if write:
            self.writes.append(args)
            if not self.apply:
                return None
            if self.fail and self.fail(args):
                raise demo.LifecycleError("injected failure")
        name = args[args.index("-n") + 1] if "-n" in args else None
        if args[:2] == ["tag", "update"]:
            resource = args[args.index("--resource-id") + 1]
            target = (
                self.sql
                if resource == self.sql["id"]
                else self.jobs[resource.split("/")[-1]]
            )
            key, value = args[args.index("--tags") + 1].split("=", 1)
            if args[args.index("--operation") + 1] == "Merge":
                target["tags"][key] = value
            else:
                target["tags"].pop(key)
            return None
        if args[:2] == ["tag", "list"]:
            resource = args[args.index("--resource-id") + 1]
            target = (
                self.sql
                if resource == self.sql["id"]
                else self.jobs[resource.split("/")[-1]]
            )
            return {"properties": {"tags": copy.deepcopy(target["tags"])}}
        if args[:3] == ["sql", "db", "show"]:
            return copy.deepcopy(self.sql)
        if args[:3] == ["sql", "db", "update"]:
            self.sql["current"] = self.sql["requested"] = args[
                args.index("--service-objective") + 1
            ]
            return None
        if args[:2] == ["containerapp", "show"]:
            return copy.deepcopy(self.apps[name])
        if args[:3] == ["containerapp", "revision", "list"]:
            return copy.deepcopy(
                [
                    revision
                    for revision in self.revisions[name]
                    if "--all" in args or revision["active"]
                ]
            )
        if args[:3] in (
            ["containerapp", "revision", "deactivate"],
            ["containerapp", "revision", "activate"],
        ):
            revision_name = args[args.index("--revision") + 1]
            for revision in self.revisions[name]:
                if revision["name"] == revision_name:
                    revision["active"] = args[2] == "activate"
                    revision["replicas"] = (
                        self.apps[name]["scale"]["minReplicas"]
                        if revision["active"]
                        else 0
                    )
            return None
        if args[:2] == ["containerapp", "update"]:
            app = self.apps[name]
            app["scale"] = {
                "minReplicas": int(args[args.index("--min-replicas") + 1]),
                "maxReplicas": int(args[args.index("--max-replicas") + 1]),
            }
            app["latest"] = app["ready"] = f"{name}--v2"
            self.revisions[name] = [
                {
                    "name": app["latest"],
                    "active": True,
                    "replicas": app["scale"]["minReplicas"],
                    "health": "Healthy",
                }
            ]
            return app["latest"]
        if args[:3] == ["containerapp", "job", "show"]:
            return copy.deepcopy(self.jobs[name])
        if args[:4] == ["containerapp", "job", "execution", "list"]:
            return copy.deepcopy(self.executions[name])
        if args[:3] == ["containerapp", "job", "update"]:
            self.jobs[name]["cron"] = args[args.index("--cron-expression") + 1]
            return None
        if args[:3] == ["containerapp", "job", "stop"]:
            execution_name = args[args.index("--job-execution-name") + 1]
            for execution in self.executions[name]:
                if execution["name"] == execution_name:
                    execution["status"] = "Stopped"
            return None
        if args[:3] == ["containerapp", "job", "start"]:
            execution = {
                "name": f"{name}-new",
                "status": "Succeeded" if self.complete_immediately else "Running",
            }
            self.executions[name].append(execution)
            return copy.deepcopy(execution)
        raise AssertionError(f"Unexpected command: {args}")


class DemoLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.azure = FakeAzure()
        self.demo = demo.Demo(self.azure)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def pause(self):
        self.demo.pause(*self.demo.preflight())

    def start(self):
        self.demo.start(*self.demo.preflight())

    def test_pause_stops_jobs_and_all_apps_before_sql_and_preserves_capacity(self):
        self.pause()
        self.assertEqual("S0", self.azure.sql["current"])
        self.assertEqual("S3", self.azure.sql["tags"][demo.SQL_TAG])
        self.assertEqual("keep", self.azure.sql["tags"]["unrelated"])
        for name in self.azure.apps:
            self.assertFalse(
                any(r["active"] or r["replicas"] for r in self.azure.revisions[name])
            )
        for name, job in self.azure.jobs.items():
            self.assertEqual(demo.NEVER, job["cron"])
            self.assertFalse(self.demo.running(name))
        self.assertEqual(["sql", "db", "update"], self.azure.writes[-1][:3])

    def test_start_restores_capacity_exact_scales_and_receiver_before_simulator(self):
        self.pause()
        self.azure.writes.clear()
        self.azure.complete_immediately = True
        self.start()
        self.assertEqual("S3", self.azure.sql["current"])
        self.assertNotIn(demo.SQL_TAG, self.azure.sql["tags"])
        for name, replicas in ((demo.API, 2), (demo.RESIDENT, 1)):
            self.assertEqual(
                {"minReplicas": replicas, "maxReplicas": replicas},
                self.azure.apps[name]["scale"],
            )
        self.assertFalse(self.azure.revisions[demo.AGENTS][0]["active"])
        writes = self.azure.writes
        sql_index = next(i for i, a in enumerate(writes) if a[:2] == ["sql", "db"])
        app_index = next(
            i for i, a in enumerate(writes) if a[:2] == ["containerapp", "update"]
        )
        starts = [
            a[a.index("-n") + 1]
            for a in writes
            if a[:3] == ["containerapp", "job", "start"]
        ]
        self.assertLess(sql_index, app_index)
        self.assertEqual(list(reversed(demo.JOBS)), starts)
        self.assertEqual("*/7 * * * *", self.azure.jobs[demo.JOBS[0]]["cron"])

    def test_repeated_pause_preserves_original_and_start_does_not_duplicate_running_jobs(
        self,
    ):
        self.pause()
        self.pause()
        self.assertEqual("S3", self.azure.sql["tags"][demo.SQL_TAG])
        self.start()
        self.azure.writes.clear()
        self.start()
        self.assertFalse(
            [a for a in self.azure.writes if a[:3] == ["containerapp", "job", "start"]]
        )

    def test_failure_retains_state_and_retry_restores_original(self):
        self.pause()
        self.azure.fail = lambda a: a[:2] == ["containerapp", "update"]
        with self.assertRaisesRegex(demo.LifecycleError, "injected"):
            self.start()
        self.assertEqual("S3", self.azure.sql["tags"][demo.SQL_TAG])
        self.azure.fail = None
        self.start()
        self.assertEqual("S3", self.azure.sql["current"])

    def test_preview_runs_no_mutating_subprocess_and_keeps_state(self):
        azure = demo.Azure("pinned", False)
        with patch.object(demo.subprocess, "run") as run:
            azure.call("sql", "db", "update", write=True)
            run.assert_not_called()
        self.azure.apply = False
        before = copy.deepcopy((self.azure.sql, self.azure.apps, self.azure.jobs))
        self.pause()
        self.start()
        self.assertEqual(before, (self.azure.sql, self.azure.apps, self.azure.jobs))

    def test_preflight_refuses_invalid_state_without_writes(self):
        for alter in (
            lambda a: a.sql.update(elasticPoolId="/pool"),
            lambda a: a.sql.update(maxSizeBytes=500 * 1024**3),
            lambda a: a.sql["sku"].update(tier="GeneralPurpose"),
            lambda a: a.sql.update(requested="S1"),
            lambda a: a.sql["tags"].update({demo.SQL_TAG: "broken"}),
            lambda a: a.apps[demo.API].update(ready="old-revision"),
            lambda a: a.apps[demo.API].update(mode="Multiple"),
            lambda a: a.jobs[demo.JOBS[0]].update(cron=demo.NEVER),
            lambda a: a.jobs[demo.JOBS[0]]["tags"].update({demo.CRON_TAG: "broken"}),
        ):
            with self.subTest(alter=alter):
                azure = FakeAzure()
                alter(azure)
                with self.assertRaises(demo.LifecycleError):
                    demo.Demo(azure).preflight()
                self.assertEqual([], azure.writes)

    def test_concurrent_rollout_or_sql_change_is_refused(self):
        state = self.demo.preflight()
        self.azure.apps[demo.API]["latest"] = "other-operator"
        with self.assertRaisesRegex(demo.LifecycleError, "changed since preflight"):
            self.demo.start_app(demo.API, 2, state[1][demo.API])
        self.azure.sql["current"] = "S2"
        with self.assertRaisesRegex(demo.LifecycleError, "SQL changed"):
            self.demo.pause(*state)
        self.assertEqual([], self.azure.writes)

    def test_timeout_and_failed_execution_are_explicit_errors(self):
        with (
            patch.object(demo.time, "monotonic", side_effect=[0, 1000]),
            self.assertRaisesRegex(demo.LifecycleError, "Timed out"),
        ):
            self.demo.wait("replicas", lambda: False)
        self.azure.executions[demo.JOBS[0]][0]["status"] = "Failed"
        with self.assertRaisesRegex(demo.LifecycleError, "execution Failed"):
            self.demo.execution_started(demo.JOBS[0], f"{demo.JOBS[0]}-old")

    def test_pause_waits_for_inactive_replicas_before_downgrading_sql(self):
        revision = self.azure.revisions[demo.API][0]
        revision["active"] = False
        revision["replicas"] = 1
        with (
            patch.object(demo.time, "monotonic", side_effect=range(0, 10000, 1000)),
            self.assertRaisesRegex(demo.LifecycleError, "inactive with zero replicas"),
        ):
            self.pause()
        self.assertEqual("S3", self.azure.sql["current"])
        self.assertEqual("S3", self.azure.sql["tags"][demo.SQL_TAG])

    def test_cli_errors_return_nonzero_and_status_never_mutates(self):
        with patch.object(demo, "Azure", return_value=self.azure):
            self.azure.apps[demo.API]["ready"] = "in-progress"
            self.assertEqual(0, demo.main(["status", "--subscription", "pinned"]))
            self.assertEqual([], self.azure.writes)
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(
                    1, demo.main(["pause", "--subscription", "pinned", "--apply"])
                )
            self.assertIn("ready rollout", err.getvalue())

    def test_azure_pins_subscription_and_propagates_cli_failure(self):
        azure = demo.Azure("pinned", True)
        error = subprocess.CalledProcessError(1, ["az"], stderr="denied")
        with (
            patch.object(demo.subprocess, "run", side_effect=error) as run,
            self.assertRaises(subprocess.CalledProcessError),
        ):
            azure.call("sql", "db", "show")
        self.assertIn("pinned", run.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
