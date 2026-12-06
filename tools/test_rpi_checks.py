"""Focused orchestration failures; application behavior stays in existing suites."""

from __future__ import annotations

import ast
import copy
import fcntl
import importlib.util
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import types
import unittest
import venv
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

SPEC = importlib.util.spec_from_file_location(
    "rpi_checks", Path(__file__).with_name("rpi-checks.py")
)
assert SPEC is not None and SPEC.loader is not None
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)

BROWSER_LINTED = (
    "design_system_browser_check",
    "regulatory_ux_check",
    "case_journey_browser_check",
    "employee_chat_browser_check",
)
CHAT_SCANS = [
    {"state": state, "violations": [], "passes": 5} for state in gate.EMPLOYEE_CHAT_STATES
]


def sql_chat_log(extra: str = "", names: tuple[str, ...] = gate.SQL_CHAT_REQUIRED_TESTS) -> str:
    results = "".join(f"{name} ... ok\n" for name in names)
    count = len(names)
    return f"{results}{extra}Ran {count} tests in 0.1s\n\nOK\n"


def class_log(classes: tuple[str, ...]) -> str:
    results = "".join(f"test_x ({name}.test_x) ... ok\n" for name in classes)
    return f"{results}Ran {len(classes)} tests in 0.1s\n\nOK\n"


class GateTests(unittest.TestCase):
    def test_employee_acceptance_cli_is_required_without_extras_and_dispatched(
        self,
    ) -> None:
        module = "checks.employee_acceptance_check"
        self.assertIn("browser", gate.required_groups([]))
        checks = gate.required_checks(
            self.root,
            {
                "owner": "a" * 24,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": ["browser"],
            },
        )
        selected = [row for row in checks if module in row["argv"]]
        self.assertEqual(len(selected), 1)
        contract = selected[0]
        self.assertEqual(contract["argv"], ["<output>/venvs/api/bin/python", "-m", module])
        self.assertEqual(contract["cwd"], "src/api")
        self.assertEqual(
            contract["env"],
            {"PYTHONPATH": ".:src:tests:../core/src:../agents/src:../core/tests:../agents/tests"},
        )
        self.assertTrue(contract["suite"])
        self.assertTrue(contract["integration"])
        self.assertEqual(
            checks[checks.index(contract) - 1]["argv"],
            [
                "<output>/venvs/api/bin/python",
                "-m",
                "playwright",
                "install",
                "chromium",
            ],
        )
        runner = self.runner()
        runner.snapshot = self.root
        commands = []

        def command(argv: list[str], cwd: str = ".", **kwargs: Any) -> str:
            commands.append(argv)
            if module in argv:
                self.assertEqual(argv, [runner.python("api"), *contract["argv"][1:]])
                self.assertEqual(cwd, contract["cwd"])
                self.assertEqual(
                    kwargs,
                    {"env": contract["env"], "suite": True, "integration": True},
                )
                self.assertEqual(
                    commands[-2],
                    [runner.python("api"), "-m", "playwright", "install", "chromium"],
                )
                raise gate.GateError("fixture stops after employee acceptance dispatch")
            return ""

        with (
            patch.object(runner, "lint"),
            patch.object(runner, "command", side_effect=command),
        ):
            runner.browser()
        self.assertEqual(
            runner.failures,
            ["browser: fixture stops after employee acceptance dispatch"],
        )

    def test_employee_acceptance_receipt_requires_cli_paths_flags_and_zero_skips(
        self,
    ) -> None:
        original = self.scoped_receipt(["browser"])
        gate.verify_commands(self.root, self.out, original)
        for mutation in (
            "missing",
            "module",
            "paths",
            "suite",
            "integration",
            "exit",
            "zero",
            "count",
            "discovery-skip",
            "sql-skip",
        ):
            with self.subTest(mutation=mutation):
                receipt = copy.deepcopy(original)
                row = next(
                    row
                    for row in receipt["commands"]
                    if "checks.employee_acceptance_check" in row["argv"]
                )
                path = self.out / row["log"]
                saved = path.read_text()
                if mutation == "missing":
                    receipt["commands"].remove(row)
                elif mutation == "module":
                    row["argv"][-1] = "checks.design_system_browser_check"
                elif mutation == "paths":
                    row["env"]["PYTHONPATH"] = ".:src"
                elif mutation in ("suite", "integration"):
                    row[mutation] = False
                elif mutation == "exit":
                    row["exit_code"] = 1
                else:
                    count = 0 if mutation == "zero" else 2 if mutation == "count" else 3
                    results = "test_x ... ok\n" * count
                    skips = []
                    if mutation.endswith("skip"):
                        test, reason = (
                            next(iter(gate.SQL_NOT_APPLICABLE))
                            if mutation == "sql-skip"
                            else (
                                "test_x",
                                "Chromium is installed by the later browser-check step",
                            )
                        )
                        results = "test_x ... ok\n" * 2 + f"{test} ... skipped '{reason}'\n"
                        skips = [{"test": test, "reason": reason}]
                    text = (
                        f"{results}Ran {count} tests in 0.1s\n\nOK"
                        + (" (skipped=1)" if skips else "")
                        + "\n"
                    )
                    path.write_text(text)
                    row.update(
                        tests=count,
                        executed=count - len(skips),
                        skips=skips,
                        sha256=gate.digest(path),
                    )
                    receipt["files"][row["log"]] = row["sha256"]
                try:
                    with self.assertRaises(gate.GateError):
                        gate.verify_commands(self.root, self.out, receipt)
                finally:
                    path.write_text(saved)

    def test_core_unit_suite_gets_the_longer_timeout_in_the_planned_contract(self) -> None:
        self.assertEqual((gate.suite_timeout("core"), gate.suite_timeout("api")), (3600, 3600))
        receipt = {
            "owner": "a" * 24,
            "sql": {},
            "images": {},
            "extras": [],
            "executed_groups": ["project-core", "project-agents"],
        }
        suites = [row for row in gate.required_checks(self.root, receipt) if row["suite"]]
        self.assertEqual(
            {row["group"]: row["timeout_seconds"] for row in suites},
            {"project-core": 3600, "project-agents": 1800},
        )

    def test_employee_chat_check_is_in_the_browser_contract_and_dispatched(self) -> None:
        checks = gate.required_checks(
            self.root,
            {
                "owner": "a" * 24,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": ["browser"],
            },
        )
        selected = [row for row in checks if gate.EMPLOYEE_CHAT_BROWSER_MODULE in row["argv"]]
        self.assertEqual(len(selected), 1)
        contract = selected[0]
        python = "<output>/venvs/api/bin/python"
        self.assertEqual(
            contract["argv"],
            [
                python,
                "-c",
                gate.BROWSER_ENTRY,
                "checks.employee_chat_browser_check",
                "--axe",
                "<output>/axe-4.10.3.min.js",
                "--out",
                "<output>/employee-chat",
            ],
        )
        self.assertEqual(contract["cwd"], "src/api")
        self.assertEqual(
            contract["env"], {"PYTHONPATH": "<output>/safety:" + gate.test_paths("api", True)}
        )
        self.assertEqual((contract["suite"], contract["integration"]), (False, False))
        self.assertEqual(contract["timeout_seconds"], 900)
        order = [
            next(arg for arg in row["argv"] if arg.startswith("checks."))
            for row in checks
            if row["group"] == "browser" and any(str(a).startswith("checks.") for a in row["argv"])
        ]
        self.assertEqual(
            order,
            [
                "checks.employee_acceptance_check",
                "checks.design_system_browser_check",
                "checks.case_journey_browser_check",
                "checks.employee_chat_browser_check",
                "checks.regulatory_ux_check",
            ],
        )
        runner = self.runner()
        runner.snapshot = self.root
        modules = []

        def command(argv: list[str], cwd: str = ".", **kwargs: Any) -> str:
            if gate.EMPLOYEE_CHAT_BROWSER_MODULE in argv:
                self.assertEqual(argv[:3], [runner.python("api"), "-c", gate.BROWSER_ENTRY])
                self.assertEqual(
                    argv[3:],
                    [
                        gate.EMPLOYEE_CHAT_BROWSER_MODULE,
                        "--axe",
                        str(runner.out / "axe-4.10.3.min.js"),
                        "--out",
                        str(runner.out / "employee-chat"),
                    ],
                )
                self.assertEqual(cwd, "src/api")
                self.assertEqual(kwargs["timeout"], 900)
                self.assertTrue(kwargs["env"]["PYTHONPATH"].startswith(str(runner.safety) + ":"))
            modules.append(next((a for a in argv if str(a).startswith("checks.")), None))
            return gate.EMPLOYEE_CHAT_PASS if gate.EMPLOYEE_CHAT_BROWSER_MODULE in argv else ""

        def copy(source: Path, target: Path) -> None:
            Path(target).write_text(json.dumps(CHAT_SCANS))

        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = b"fixture axe"
        with (
            patch.object(runner, "lint"),
            patch.object(runner, "install_chromium"),
            patch.object(runner, "command", side_effect=command),
            patch.object(gate, "urlopen", return_value=response),
            patch.object(gate, "digest", return_value=gate.AXE_SHA256),
            patch.object(gate.shutil, "copyfile", side_effect=copy),
        ):
            runner.browser()
        self.assertEqual(
            runner.failures, ["browser: Required group browser has no execution evidence"]
        )
        self.assertEqual(
            [m for m in modules if m and m != "checks.employee_acceptance_check"],
            [
                "checks.design_system_browser_check",
                "checks.case_journey_browser_check",
                "checks.employee_chat_browser_check",
                "checks.regulatory_ux_check",
            ],
        )

    def test_late_success_settles_case_list_before_baseline_snapshot(self) -> None:
        source = (
            Path(__file__).resolve().parents[1] / "src/api/checks/employee_chat_browser_check.py"
        ).read_text(encoding="utf-8")
        func = next(
            n
            for n in ast.walk(ast.parse(source))
            if isinstance(n, ast.FunctionDef) and n.name == "late_success"
        )
        settle = [
            c.lineno
            for c in ast.walk(func)
            if isinstance(c, ast.Call)
            and isinstance(c.func, ast.Name)
            and c.func.id == "settle_route"
        ]
        baseline = [
            c.lineno
            for c in ast.walk(func)
            if isinstance(c, ast.Constant)
            and isinstance(c.value, str)
            and "state.snapshot = " in c.value
        ]
        self.assertEqual(len(settle), 1)
        self.assertEqual(len(baseline), 1)
        self.assertLess(settle[0], baseline[0])

    def test_skills_wait_precedes_option_count_with_loaded_host_timeout(self) -> None:
        source = (
            Path(__file__).resolve().parents[1] / "src/api/checks/employee_chat_browser_check.py"
        ).read_text(encoding="utf-8")
        tree = ast.parse(source)
        func = next(
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "wait_for_skills"
        )
        calls = [
            c
            for c in ast.walk(func)
            if isinstance(c, ast.Call)
            and isinstance(c.func, ast.Attribute)
            and c.func.attr in {"to_be_enabled", "to_have_count"}
        ]
        self.assertEqual(
            [
                c.func.attr
                for c in sorted(calls, key=lambda c: c.lineno)
                if isinstance(c.func, ast.Attribute)
            ],
            [
                "to_be_enabled",
                "to_have_count",
            ],
        )
        timeout = next(k.value for k in calls[0].keywords if k.arg == "timeout")
        self.assertGreaterEqual(ast.literal_eval(timeout), 20_000)
        counts = [
            c
            for c in ast.walk(tree)
            if isinstance(c, ast.Call)
            and isinstance(c.func, ast.Attribute)
            and c.func.attr == "to_have_count"
            and "select option" in ast.unparse(c)
        ]
        self.assertEqual(len(counts), 1)

    def test_first_chat_reply_wait_is_bounded_for_loaded_hosts(self) -> None:
        source = (
            Path(__file__).resolve().parents[1] / "src/api/checks/employee_chat_browser_check.py"
        ).read_text(encoding="utf-8")
        waits = [
            call
            for call in ast.walk(ast.parse(source))
            if isinstance(call, ast.Call)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "to_contain_text"
            and call.args
            and isinstance(call.args[0], ast.Constant)
            and call.args[0].value == "ordinary case workflow"
        ]
        self.assertEqual(len(waits), 1)
        self.assertEqual(
            [
                kw.value.value
                for kw in waits[0].keywords
                if kw.arg == "timeout" and isinstance(kw.value, ast.Constant)
            ],
            [20_000],
        )

    def test_employee_chat_checker_is_linted_in_planned_and_executed_browser_contracts(
        self,
    ) -> None:
        target = "checks/employee_chat_browser_check.py"
        checks = gate.required_checks(
            self.root,
            {
                "owner": "a" * 24,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": ["browser"],
            },
        )
        planned = [row for row in checks if row["group"] == "browser" and target in row["argv"]]
        self.assertEqual(
            [row["argv"][2:4] for row in planned], [["ruff", "check"], ["ruff", "format"]]
        )
        self.assertTrue(all(row["cwd"] == "src/api" for row in planned))
        runner = self.runner()
        runner.snapshot = self.root
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = b"fixture axe"
        with (
            patch.object(runner, "lint") as lint,
            patch.object(runner, "install_chromium"),
            patch.object(runner, "command", return_value=gate.EMPLOYEE_CHAT_PASS),
            patch.object(gate, "urlopen", return_value=response),
            patch.object(gate, "digest", return_value=gate.AXE_SHA256),
            patch.object(
                gate.shutil,
                "copyfile",
                side_effect=lambda _source, target: Path(target).write_text(json.dumps(CHAT_SCANS)),
            ),
        ):
            runner.browser()
        self.assertEqual(
            [call.args[1] for call in lint.call_args_list],
            [(f"checks/{name}.py",) for name in BROWSER_LINTED],
        )
        self.assertIn((target,), [call.args[1] for call in lint.call_args_list])

    def test_employee_chat_receipt_requires_exact_command_pass_line_and_results(self) -> None:
        original = self.scoped_receipt(["browser"])
        gate.verify_commands(self.root, self.out, original)
        for mutation in ("missing", "module", "paths", "axe", "exit", "no-pass", "skipped"):
            with self.subTest(mutation=mutation):
                receipt = copy.deepcopy(original)
                row = next(
                    row
                    for row in receipt["commands"]
                    if gate.EMPLOYEE_CHAT_BROWSER_MODULE in row["argv"]
                )
                path = self.out / row["log"]
                saved = path.read_text()
                if mutation == "missing":
                    receipt["commands"].remove(row)
                elif mutation == "module":
                    row["argv"][3] = "checks.case_journey_browser_check"
                elif mutation == "paths":
                    row["env"]["PYTHONPATH"] = "<output>/safety"
                elif mutation == "axe":
                    row["argv"][5] = "<output>/other.js"
                elif mutation == "exit":
                    row["exit_code"] = 1
                else:
                    path.write_text("done\n" if mutation == "no-pass" else saved + "skipped\n")
                    row["sha256"] = gate.digest(path)
                    receipt["files"][row["log"]] = row["sha256"]
                try:
                    with self.assertRaises(gate.GateError):
                        gate.verify_commands(self.root, self.out, receipt)
                finally:
                    path.write_text(saved)

    def test_employee_chat_results_require_exact_states_zero_violations_and_passes(self) -> None:
        path = self.out / "employee-chat-results.json"
        path.write_text(json.dumps(CHAT_SCANS))
        gate.check_employee_chat_results(path)
        broken = [
            CHAT_SCANS[:2],
            CHAT_SCANS[::-1],
            [*CHAT_SCANS, CHAT_SCANS[0]],
            [dict(CHAT_SCANS[0], violations=[{"id": "color-contrast"}]), *CHAT_SCANS[1:]],
            [dict(CHAT_SCANS[0], passes=0), *CHAT_SCANS[1:]],
            [dict(CHAT_SCANS[0], passes=True), *CHAT_SCANS[1:]],
            [dict(CHAT_SCANS[0], note="skipped"), *CHAT_SCANS[1:]],
            {"state": "synthetic-cited-answer"},
        ]
        for index, value in enumerate(broken):
            with self.subTest(index=index):
                path.write_text(json.dumps(value))
                with self.assertRaises(gate.GateError):
                    gate.check_employee_chat_results(path)

    def test_required_actual_sql_chat_tests_must_each_report_ok_once(self) -> None:
        names = gate.SQL_CHAT_REQUIRED_TESTS
        self.assertEqual(len(names), len(set(names)))
        selectors = gate.required_sql_tests(["python", "-m", "unittest", "-v", *gate.SQL_SELECTORS])
        self.assertEqual(selectors, names)
        self.assertIsNone(gate.required_sql_tests(["python", "-m", "unittest", "-v", "test_x"]))
        good = sql_chat_log()
        self.assertEqual(
            gate.check_skips(good, integration=True, required_tests=names)["skips"], []
        )
        interleaved = good.replace(f"{names[0]} ... ok\n", f"{names[0]} ... log line\nok\n", 1)
        gate.check_skips(interleaved, integration=True, required_tests=names)
        other = sql_chat_log().replace(f"{names[1]} ... ok\n", f"{names[1]} ... FAIL\n", 1)
        broken = {
            "missing": good.replace(f"{names[2]} ... ok\n", "", 1).replace("Ran 24", "Ran 23"),
            "duplicate": good.replace(f"{names[2]} ... ok\n", f"{names[2]} ... ok\n" * 2, 1),
            "failed": other.replace("OK\n", "OK\n"),
            "error-region": good.replace(f"{names[3]} ... ok\n", f"{names[3]} ... ERROR\n", 1),
            "skipped": good.replace(
                f"{names[4]} ... ok\n",
                f"{names[4]} ... skipped 'needs a SQL Server (ZF_TEST_MSSQL=1)'\n",
                1,
            ),
            "other-method": good.replace(names[5].split(" (")[0], "test_other", 1),
        }
        for label, text in broken.items():
            with self.subTest(label=label), self.assertRaises(gate.GateError):
                gate.check_skips(text, integration=True, required_tests=names)

    def test_required_actual_sql_chat_tests_exist_and_are_selected(self) -> None:
        source = (
            Path(__file__).resolve().parents[1] / "src/api/tests/test_mssqlstore.py"
        ).read_text()
        self.assertIn("test_mssqlstore", gate.SQL_SELECTORS)
        classes = {name.split(" (")[1].split(".")[1] for name in gate.SQL_CHAT_REQUIRED_TESTS}
        self.assertEqual(
            classes, {"MssqlChatPrivacy", "MssqlChatRoleProjection", "MssqlChatDemoMeter"}
        )
        for klass in classes:
            self.assertRegex(source, rf"(?m)^class {klass}\(")
        for name in gate.SQL_CHAT_REQUIRED_TESTS:
            self.assertTrue(
                name.endswith(")") and name.split(" (")[1].startswith("test_mssqlstore.")
            )

    def test_every_pinned_sql_test_id_resolves_to_a_real_test(self) -> None:
        """A renamed test (#2700) left a stale pin that no passing run could ever satisfy."""
        api = Path(__file__).resolve().parents[1] / "src/api"
        paths = os.pathsep.join(
            ["src", "tests", "../core/src", "../agents/src", "../core/tests", "../agents/tests"]
        )
        script = (
            "import sys, unittest\n"
            "ids = set()\n"
            "def walk(suite):\n"
            "    for t in suite:\n"
            "        walk(t) if isinstance(t, unittest.TestSuite) else ids.add(t.id())\n"
            "walk(unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:]))\n"
            "print('\\n'.join(sorted(ids)))\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", script, "test_mssqlstore", gate.SENSOR_MSSQL_SELECTOR],
            capture_output=True,
            text=True,
            cwd=api,
            env={**os.environ, "PYTHONPATH": paths},
            check=True,
        )
        real = set(result.stdout.split())
        self.assertFalse([i for i in real if "_FailedTest" in i], real)
        pinned = {n.split(" (")[1].rstrip(")") for n in gate.SQL_CHAT_REQUIRED_TESTS}
        pinned |= {n.split(" (")[1].rstrip(")") for n in gate.SENSOR_MSSQL_REQUIRED_TESTS}
        self.assertEqual(pinned - real, set())

    def test_sensor_mssql_discovery_skip_is_exact_and_fail_closed(self) -> None:
        names = gate.SENSOR_MSSQL_REQUIRED_TESTS
        reason = gate.SENSOR_MSSQL_SKIP_REASON
        self.assertNotIn(reason, gate.EXPECTED_SKIP_REASONS)

        def log(rows: list[tuple[str, str]]) -> str:
            lines = "".join(f"{name} ... skipped '{why}'\n" for name, why in rows)
            return f"{lines}Ran {len(rows)} tests in 0.1s\n\nOK (skipped={len(rows)})\n"

        text = log([(name, reason) for name in names])
        self.assertEqual(len(gate.check_skips(text, group="project-core")["skips"]), len(names))
        other = names[0].replace("test_any_declined", "test_other_declined")
        for label, value, group, integration in (
            ("other-group", text, "project-api", False),
            ("no-group", text, "", False),
            ("integration", text, "project-core", True),
            ("altered-id", log([(other, reason)]), "project-core", False),
            ("altered-reason", log([(names[0], reason + "x")]), "project-core", False),
            (
                "other-class",
                log([(names[0].replace("Mssql", "Other"), reason)]),
                "project-core",
                False,
            ),
        ):
            with self.subTest(label), self.assertRaises(gate.GateError):
                gate.check_skips(value, group=group, integration=integration)

    def test_pinned_sensor_mssql_tests_match_the_real_suite(self) -> None:
        def methods(path: str, klass: str) -> set[str]:
            tests = Path(__file__).resolve().parents[1] / "src/core/tests"
            tree = ast.parse((tests / path).read_text())
            node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == klass)
            return {
                n.name
                for n in node.body
                if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")
            }

        found = methods("test_sensor_analysis_store.py", "RetainedAnalysisTests") | methods(
            f"{gate.SENSOR_MSSQL_SELECTOR}.py", "MssqlRetainedAnalysisTests"
        )
        self.assertEqual(
            {
                f"{name} ({gate.SENSOR_MSSQL_SELECTOR}.MssqlRetainedAnalysisTests.{name})"
                for name in found
            },
            set(gate.SENSOR_MSSQL_REQUIRED_TESTS),
        )
        self.assertIn(
            "test_reopened_store_reproduces_signal_without_writes "
            "(test_sensor_analysis_mssql.MssqlRetainedAnalysisTests."
            "test_reopened_store_reproduces_signal_without_writes)",
            gate.SENSOR_MSSQL_REQUIRED_TESTS,
        )
        self.assertIn(
            "test_reproduce_retained_matches_pure_reproduction_and_fails_closed_read_only "
            "(test_sensor_analysis_mssql.MssqlRetainedAnalysisTests."
            "test_reproduce_retained_matches_pure_reproduction_and_fails_closed_read_only)",
            gate.SENSOR_MSSQL_REQUIRED_TESTS,
        )

    def test_sensor_mssql_is_a_required_flagged_command_after_the_existing_sql_suites(
        self,
    ) -> None:
        receipt = {
            "owner": "a" * 24,
            "sql": {"container": "b" * 64, "port": "25432"},
            "images": {"mssql": "sha256:" + "c" * 64},
            "extras": [],
            "executed_groups": ["mssql"],
        }
        suites = [c for c in gate.required_checks(self.root, receipt) if c["suite"]]
        self.assertEqual(len(suites), 3)
        existing, sensor, opt_in = suites
        self.assertEqual(opt_in["argv"][1:], ["-m", "unittest", "-v", *gate.SQL_OPT_IN_CLASSES])
        self.assertEqual(opt_in["env"], {**existing["env"], **gate.SQL_OPT_IN_FLAGS})
        self.assertTrue(opt_in["integration"])
        self.assertEqual(existing["argv"][-len(gate.SQL_SELECTORS) :], list(gate.SQL_SELECTORS))
        self.assertNotIn(gate.SENSOR_MSSQL_FLAG, existing["env"])
        self.assertEqual(sensor["argv"][1:], ["-m", "unittest", "-v", gate.SENSOR_MSSQL_SELECTOR])
        self.assertEqual(sensor["cwd"], "src/api")
        self.assertEqual(sensor["env"], {**existing["env"], gate.SENSOR_MSSQL_FLAG: "1"})
        self.assertTrue(sensor["integration"])
        self.assertEqual(gate.required_sql_tests(sensor["argv"]), gate.SENSOR_MSSQL_REQUIRED_TESTS)
        self.assertEqual(
            gate.required_sql_count(sensor["argv"]), len(gate.SENSOR_MSSQL_REQUIRED_TESTS)
        )
        self.assertIsNone(gate.required_sql_count(existing["argv"]))

    def test_discovery_skips_are_bound_to_exact_class_reason_and_group(self) -> None:
        def log(test: str, reason: str) -> str:
            return f"{test} ... skipped '{reason}'\nRan 1 test in 0.1s\n\nOK (skipped=1)\n"

        draft = "test_x (test_sensor_review_draft.MssqlDraftCases.test_x)"
        reason = "requires ZF_SENSOR_DRAFT_MSSQL=1"
        self.assertEqual(
            gate.check_skips(log(draft, reason), group="project-core")["skips"][0]["test"], draft
        )
        for kwargs, text in (
            ({"group": "project-api"}, log(draft, reason)),
            ({"group": "project-core"}, log("test_x (test_other.MssqlDraftCases.test_x)", reason)),
            ({"group": "project-core", "integration": True}, log(draft, reason)),
            (
                {"group": "project-api"},
                log(
                    "test_x (test_unknown.Browser.test_x)",
                    "opt-in local Chromium",
                ),
            ),
        ):
            with self.subTest(kwargs=kwargs, text=text), self.assertRaises(gate.GateError):
                gate.check_skips(text, **kwargs)
        browser = f"test_x ({gate.BROWSER_OPT_IN_CLASSES[0]}.test_x)"
        gate.check_skips(log(browser, "opt-in local Chromium"), group="project-api")
        simulation = f"test_x ({gate.PUBLIC_SIMULATION_CLASS}.test_x)"
        gate.check_skips(
            log(simulation, gate.PUBLIC_SIMULATION_SKIP), group="infra", integration=True
        )
        with self.assertRaises(gate.GateError):
            gate.check_skips(
                log(simulation, gate.PUBLIC_SIMULATION_SKIP), group="image-api", integration=True
            )

    def test_docstring_tests_keep_their_class_for_skip_and_execution_evidence(self) -> None:
        simulation = gate.PUBLIC_SIMULATION_CLASS
        header = f"test_x ({simulation}.test_x)"
        reason = gate.PUBLIC_SIMULATION_SKIP
        skipped = (
            f"{header}\nFirst docstring line ... skipped '{reason}'\n"
            "Ran 1 test in 0.1s\n\nOK (skipped=1)\n"
        )
        gate.check_skips(skipped, group="infra", integration=True)
        with self.assertRaises(gate.GateError):
            gate.check_skips(skipped, group="project-api")
        passed = f"{header}\nFirst docstring line ... ok\nRan 1 test in 0.1s\n\nOK\n"
        gate.check_skips(passed, integration=True, required_classes=(simulation,))

    def test_required_opt_in_classes_need_ok_tests_and_no_skips(self) -> None:
        classes = gate.SQL_OPT_IN_CLASSES
        argv = ["python", "-m", "unittest", "-v", *classes]
        self.assertEqual(gate.required_classes(argv), classes)
        good = class_log(classes)
        gate.check_skips(good, integration=True, required_classes=classes)
        missing = class_log(classes[:-1])
        failed = good.replace(") ... ok", ") ... FAIL", 1)
        skipped = good.replace(
            f"({classes[0]}.test_x) ... ok", f"({classes[0]}.test_x) ... skipped 'x'", 1
        ).replace("OK\n", "OK (skipped=1)\n")
        for text in (missing, failed, skipped):
            with self.subTest(text=text), self.assertRaises(gate.GateError):
                gate.check_skips(text, required_classes=classes)

    def test_verbose_results_tolerate_thread_logs_after_ok_and_dotted_log_text(self) -> None:
        cls = gate.SQL_OPT_IN_CLASSES[0]
        header = f"test_x ({cls}.test_x)"
        names = gate.SQL_CHAT_REQUIRED_TESTS
        tail = "Ran 2 tests in 0.1s\n\nOK\n"
        log = "http-response GET /x status=200"
        dotted = "waiting ... retry"
        accepted = (
            f"{header} ... ok\n{log}\n{log}\ntest_y ({cls}.test_y) ... ok\n{tail}",
            f"{header} ... {dotted}\nok\n{log}\ntest_y ({cls}.test_y) ... ok\n{tail}",
            f"{header} ... ok\n{dotted}\ntest_y ({cls}.test_y) ... ok\n{tail}",
        )
        for text in accepted:
            with self.subTest(text=text):
                gate.check_skips(text, required_classes=(cls,))
        required = sql_chat_log().replace(
            f"{names[0]} ... ok\n", f"{names[0]} ... ok\n{log}\n{dotted}\n", 1
        )
        gate.check_skips(required, integration=True, required_tests=names)
        doc = f"{names[0]}\nFirst docstring line ... ok\n{log}\n"
        docstring = sql_chat_log(extra="").replace(f"{names[0]} ... ok\n", doc, 1)
        gate.check_skips(docstring, integration=True, required_tests=names[1:])
        exact = gate.CHAT_PANEL_DISCOVERY_SKIP[0]
        single = f"{exact} ... ok\n{log}\n{dotted}\nRan 1 test in 0.1s\n\nOK\n"
        gate.check_skips(single, integration=True, group="browser", expected_test=exact)

    def test_log_noise_never_hides_a_failed_skipped_or_missing_result(self) -> None:
        cls = gate.SQL_OPT_IN_CLASSES[0]
        header = f"test_x ({cls}.test_x)"
        log = "http-response GET /x status=200"
        tail = "Ran 1 test in 0.1s\n\nOK\n"
        rejected = (
            f"{header} ... {log}\n{log}\n{tail}",
            f"{header} ... {log}\nstate FAIL\n{log}\n{tail}",
            f"{header} ... FAIL\n{log} ok\n{tail}",
            f"{header} ... ERROR\n{log} ok\n{tail}",
            f"{header} ... skipped 'x'\n{log} ok\n{tail.replace('OK', 'OK (skipped=1)')}",
            f"{header} ... expected failure\n{log} ok\n{tail}",
            f"{header} ... {log}\n{log}\nwaiting ... retry\n{tail}",
            f"{header} ... {log}\nhttp-response status ok\n{tail}",
            f"{header} ... {log} ok\n{log}\n{tail}",
            f"{header} ... {log}\nstate=ok\n{tail}",
        )
        for text in rejected:
            with self.subTest(text=text), self.assertRaises(gate.GateError):
                gate.check_skips(text, required_classes=(cls,))

    def test_opt_in_test_paths_select_their_required_group(self) -> None:
        for path, group in gate.OPT_IN_TEST_GROUPS.items():
            with self.subTest(path=path):
                self.assertIn(group, gate.changed_groups([path], []))
        self.assertIn("image-api", gate.changed_groups(["infra/main.bicep"], []))
        self.assertIn(
            "image-api",
            gate.changed_groups(["infra/tests/test_public_simulation_startup.py"], []),
        )

    def test_changed_core_sensor_paths_select_mssql_and_the_flagged_command(self) -> None:
        core = "src/core/src/zava_forward/core/"
        for path in (
            f"{core}sensor_analysis.py",
            f"{core}sensor_consumer.py",
            f"{core}chatthreads.py",
            f"{core}synthetic/sensor_faults.py",
            "src/core/tests/sensor_consumer_fixture.py",
            "src/core/tests/test_sensor_analysis_mssql.py",
        ):
            with self.subTest(path=path):
                groups = gate.changed_groups([path], [])
                self.assertIn("mssql", groups)
                receipt = {
                    "owner": "a" * 24,
                    "sql": {"container": "b" * 64, "port": "25432"},
                    "images": {"mssql": "sha256:" + "c" * 64},
                    "extras": [],
                    "executed_groups": ["mssql"],
                }
                sensor = [
                    c
                    for c in gate.required_checks(self.root, receipt)
                    if c["suite"] and gate.SENSOR_MSSQL_SELECTOR in c["argv"]
                ]
                self.assertEqual(len(sensor), 1)
                self.assertEqual(sensor[0]["env"][gate.SENSOR_MSSQL_FLAG], "1")
                self.assertEqual(
                    gate.required_sql_count(sensor[0]["argv"]),
                    len(gate.SENSOR_MSSQL_REQUIRED_TESTS),
                )

    def test_unrelated_paths_do_not_select_mssql_through_the_sensor_rule(self) -> None:
        for path in (
            "src/core/src/zava_forward/core/timeline.py",
            "src/api/src/zava_forward/api/sensor_ingestion.py",
            "src/agents/src/zava_forward/agents/sensor_notes.py",
        ):
            with self.subTest(path=path):
                self.assertNotIn("mssql", gate.changed_groups([path], []))
        skipped = gate.skipped_groups(
            gate.changed_groups(["src/api/src/zava_forward/api/sensor_ingestion.py"], []), []
        )
        self.assertIn("core sensor", skipped["mssql"])

    def test_direct_sensor_suite_dependencies_select_mssql(self) -> None:
        repo = Path(__file__).resolve().parents[1]
        tests = repo / "src/core/tests"
        pkg_root = repo / "src/core/src"

        def resolve(module: str, names: list[str]) -> set[Path]:
            base = tests if "." not in module and (tests / f"{module}.py").is_file() else None
            found: set[Path] = set()
            if base is not None:
                found.add(tests / f"{module}.py")
            if not module.startswith("zava_forward.core"):
                return found
            pkg = pkg_root.joinpath(*module.split("."))
            for candidate in (pkg / "__init__.py", pkg.with_suffix(".py")):
                if candidate.is_file():
                    found.add(candidate)
            for name in names:
                for candidate in (pkg / f"{name}.py", pkg / name / "__init__.py"):
                    if candidate.is_file():
                        found.add(candidate)
            return found

        resolved: set[Path] = set()
        for suite in (
            "test_sensor_analysis_mssql.py",
            "test_sensor_analysis_store.py",
            "sensor_consumer_fixture.py",
        ):
            for node in ast.walk(ast.parse((tests / suite).read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    resolved |= resolve(node.module, [alias.name for alias in node.names])
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        resolved |= resolve(alias.name, [])
        relative = {path.relative_to(repo).as_posix() for path in resolved}
        for expected in (
            "src/core/tests/dataset.py",
            "src/core/src/zava_forward/core/synthetic/__init__.py",
            "src/core/src/zava_forward/core/mssqlstore.py",
            "src/core/src/zava_forward/core/synthetic/sensor_backfill.py",
        ):
            self.assertIn(expected, relative)
        missed = set()
        for path in relative:
            self.assertIn("mssql", gate.changed_groups([path], []), path)
            if not any(
                word in path.lower() for word in ("store", "schema", "sql", "assistants", "sensor")
            ):
                missed.add(path)
        self.assertEqual(
            missed
            | {
                "src/core/src/zava_forward/core/synthetic/indoor_projection.py",
                "src/core/src/zava_forward/core/chatthreads.py",
            },
            set(gate.SENSOR_MSSQL_DIRECT_DEPENDENCIES),
        )

    def test_sensor_store_chat_schema_dependency_selects_mssql(self) -> None:
        repo = Path(__file__).resolve().parents[1]
        core = "src/core/src/zava_forward/core"
        fixture = ast.parse(
            (repo / "src/core/tests/sensor_consumer_fixture.py").read_text(encoding="utf-8")
        )
        self.assertTrue(
            any(
                isinstance(node, ast.ImportFrom)
                and node.module == "zava_forward.core.mssqlstore"
                and "MssqlStore" in {alias.name for alias in node.names}
                for node in ast.walk(fixture)
            )
        )
        store = ast.parse((repo / core / "mssqlstore.py").read_text(encoding="utf-8"))
        imported = {
            alias.name: alias.asname
            for node in ast.walk(store)
            if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module == "chatthreads"
            for alias in node.names
        }
        self.assertEqual(
            imported,
            {
                "MEMORY_ADDED": "CHAT_MEMORY_ADDED",
                "MSSQL_DDL": "CHAT_DDL",
                "MSSQL_INDEX": "CHAT_INDEX",
            },
        )
        used = {node.id for node in ast.walk(store) if isinstance(node, ast.Name)}
        self.assertLessEqual(set(imported.values()), used)
        path = f"{core}/chatthreads.py"
        self.assertTrue((repo / path).is_file())
        self.assertIn(path, gate.SENSOR_MSSQL_DIRECT_DEPENDENCIES)
        self.assertFalse(
            any(word in path.lower() for word in ("store", "schema", "sql", "assistants", "sensor"))
        )
        self.assertIn("mssql", gate.changed_groups([path], []))
        for other in ("chat_panel.py", "chat_privacy.py"):
            self.assertNotIn("mssql", gate.changed_groups([f"{core}/{other}"], []))

    def test_exercised_sensor_fixture_dependency_selects_mssql(self) -> None:
        repo = Path(__file__).resolve().parents[1]
        synthetic = "src/core/src/zava_forward/core/synthetic"
        backfill = ast.parse((repo / synthetic / "sensor_backfill.py").read_text(encoding="utf-8"))
        indoor = next(
            node
            for node in ast.walk(backfill)
            if isinstance(node, ast.FunctionDef) and node.name == "_indoor"
        )
        self.assertTrue(
            any(
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "project"
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id == "indoor_projection"
                for call in ast.walk(indoor)
            )
        )
        self.assertIn("mssql", gate.changed_groups([f"{synthetic}/indoor_projection.py"], []))
        self.assertNotIn("mssql", gate.changed_groups([f"{synthetic}/household_conditions.py"], []))

    def test_non_dependency_paths_do_not_select_mssql_through_the_dependency_rule(self) -> None:
        for path in (
            "src/core/tests/building_fixture.py",
            "src/core/src/zava_forward/core/synthetic/climate_history.py",
            "src/api/tests/scale_load.py",
        ):
            with self.subTest(path=path):
                self.assertTrue((Path(__file__).resolve().parents[1] / path).is_file())
                self.assertNotIn("mssql", gate.changed_groups([path], []))

    def test_sensor_mssql_execution_evidence_rejects_missing_substituted_skipped_or_failed(
        self,
    ) -> None:
        names = gate.SENSOR_MSSQL_REQUIRED_TESTS
        argv = ["python", "-m", "unittest", "-v", gate.SENSOR_MSSQL_SELECTOR]
        count = gate.required_sql_count(argv)

        def check(text: str) -> dict[str, Any]:
            result: dict[str, Any] = gate.check_skips(
                text,
                integration=True,
                expected_count=count,
                required_tests=gate.required_sql_tests(argv),
            )
            return result

        good = sql_chat_log(names=names)
        self.assertEqual(check(good)["skips"], [])
        named = names[4]
        skipped_one = good.replace(
            f"{named} ... ok\n",
            f"{named} ... skipped '{gate.SENSOR_MSSQL_SKIP_REASON}'\n",
            1,
        ).replace("OK\n", "OK (skipped=1)\n")
        broken = {
            "missing": good.replace(f"{named} ... ok\n", "", 1).replace(
                f"Ran {len(names)}", f"Ran {len(names) - 1}"
            ),
            "duplicate": good.replace(f"{named} ... ok\n", f"{named} ... ok\n" * 2, 1),
            "substituted": good.replace(named.split(" (")[0], "test_other", 1),
            "failed": good.replace(f"{named} ... ok\n", f"{named} ... FAIL\n", 1),
            "errored": good.replace(f"{named} ... ok\n", f"{named} ... ERROR\n", 1),
            "skipped": skipped_one,
            "extra-test": good.replace(f"Ran {len(names)}", f"Ran {len(names) + 1}"),
            "no-summary": good.replace("OK\n", ""),
            "zero-run": "Ran 0 tests in 0.0s\n\nOK\n",
        }
        for label, text in broken.items():
            with self.subTest(label=label), self.assertRaises(gate.GateError):
                check(text)

    def test_sensor_mssql_receipt_rejects_tampered_or_incomplete_evidence(self) -> None:
        receipt: dict[str, Any] = {
            "owner": "a" * 24,
            "sql": {"container": "b" * 64, "port": "25432"},
            "images": {"mssql": "sha256:" + "c" * 64},
            "extras": [],
            "executed_groups": ["mssql"],
            "commands": [],
            "files": {},
        }
        for index, check in enumerate(gate.required_checks(self.root, receipt)):
            row = {k: v for k, v in check.items() if k not in ("probe", "attempts")}
            name = f"{index:04d}-{check['group']}.log"
            text = "ok\n"
            required = gate.required_sql_tests(check["argv"])
            if required:
                text = sql_chat_log(names=required)
            elif check["suite"]:
                text = "test_x ... ok\nRan 1 test in 0.1s\n\nOK\n"
                if gate.required_classes(check["argv"]):
                    text = class_log(gate.required_classes(check["argv"]))
            (self.out / name).write_text(text)
            if check["suite"]:
                row.update(
                    gate.check_skips(
                        text,
                        integration=check["integration"],
                        expected_count=gate.required_sql_count(check["argv"]),
                    )
                )
            row.update(exit_code=0, log=name, sha256=gate.digest(self.out / name))
            receipt["commands"].append(row)
            receipt["files"][name] = row["sha256"]
        gate.verify_commands(self.root, self.out, receipt)
        sensor_log = next(
            r["log"] for r in receipt["commands"] if r["argv"][-1:] == [gate.SENSOR_MSSQL_SELECTOR]
        )
        named = gate.SENSOR_MSSQL_REQUIRED_TESTS[4]
        n = len(gate.SENSOR_MSSQL_REQUIRED_TESTS)
        skipped_named = f"{named} ... skipped '{gate.SENSOR_MSSQL_SKIP_REASON}'\n"

        def sensor(changed: dict[str, Any]) -> dict[str, Any]:
            row: dict[str, Any] = next(r for r in changed["commands"] if r["log"] == sensor_log)
            return row

        def log_edit(old: str, new: str, tail: tuple[str, str] = ("", "")) -> Any:
            def apply(changed: dict[str, Any]) -> None:
                path = self.out / sensor_log
                text = path.read_text().replace(old, new, 1).replace(*tail)
                path.write_text(text)
                sensor(changed)["sha256"] = changed["files"][sensor_log] = gate.digest(path)

            return apply

        mutations: dict[str, Any] = {
            "missing": lambda c: c["commands"].remove(sensor(c)),
            "selector": lambda c: sensor(c)["argv"].__setitem__(-1, "test_sensor_consistency"),
            "flag-removed": lambda c: sensor(c)["env"].pop(gate.SENSOR_MSSQL_FLAG),
            "flag-zero": lambda c: sensor(c)["env"].__setitem__(gate.SENSOR_MSSQL_FLAG, "0"),
            "cwd": lambda c: sensor(c).__setitem__("cwd", "src/core"),
            "counts": lambda c: sensor(c).__setitem__(
                "tests", len(gate.SENSOR_MSSQL_REQUIRED_TESTS) - 1
            ),
            "skips": lambda c: sensor(c).__setitem__("skips", [{"test": named, "reason": "x"}]),
            "named-test-missing": log_edit(f"{named} ... ok\n", "", (f"Ran {n}", f"Ran {n - 1}")),
            "named-test-skipped": log_edit(
                f"{named} ... ok\n", skipped_named, ("OK\n", "OK (skipped=1)\n")
            ),
        }
        saved = (self.out / sensor_log).read_text()
        for label, mutate in mutations.items():
            with self.subTest(label=label):
                changed = copy.deepcopy(receipt)
                try:
                    mutate(changed)
                    with self.assertRaises(gate.GateError):
                        gate.verify_commands(self.root, self.out, changed)
                finally:
                    (self.out / sensor_log).write_text(saved)

    def test_employee_acceptance_runtime_requires_three_tests_and_zero_skips(
        self,
    ) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        runner.group = "browser"
        sql_test, sql_reason = next(iter(gate.SQL_NOT_APPLICABLE))
        success = "test_x ... ok\n" * 3 + "Ran 3 tests in 0.1s\n\nOK\n"
        discovery = (
            "test_x ... skipped 'Chromium is installed by the later browser-check step'\n" * 3
            + "Ran 3 tests in 0.1s\n\nOK (skipped=3)\n"
        )
        sql_skip = (
            "test_x ... ok\n" * 2
            + f"{sql_test} ... skipped '{sql_reason}'\n"
            + "Ran 3 tests in 0.1s\n\nOK (skipped=1)\n"
        )
        for output, valid in (
            (success, True),
            (success.replace("Ran 3", "Ran 0"), False),
            (success.replace("Ran 3", "Ran 2"), False),
            (discovery, False),
            (sql_skip, False),
        ):
            with self.subTest(output=output), patch("builtins.print"):
                argv = [
                    sys.executable,
                    "-c",
                    f"print({output!r})",
                    "checks.employee_acceptance_check",
                ]
                if valid:
                    runner.command(argv, suite=True, integration=True)
                    self.assertEqual(runner.rows[-1]["tests"], 3)
                    self.assertEqual(runner.rows[-1]["executed"], 3)
                    self.assertEqual(runner.rows[-1]["skips"], [])
                else:
                    with self.assertRaises(gate.GateError):
                        runner.command(argv, suite=True, integration=True)

    def test_chat_panel_browser_command_is_required_and_dispatched_with_opt_in(
        self,
    ) -> None:
        checks = gate.required_checks(
            self.root,
            {
                "owner": "a" * 24,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": ["browser"],
            },
        )
        selected = [row for row in checks if gate.CHAT_PANEL_BROWSER_SELECTOR in row["argv"]]
        self.assertEqual(len(selected), 1)
        contract = selected[0]
        self.assertEqual(
            contract["argv"],
            [
                "<output>/venvs/api/bin/python",
                "-m",
                "unittest",
                "-v",
                gate.CHAT_PANEL_BROWSER_SELECTOR,
            ],
        )
        self.assertEqual(contract["cwd"], "src/api")
        self.assertEqual(
            contract["env"],
            {
                "PYTHONPATH": "<checkout>/src/api/tests:<checkout>/src/core/tests:"
                "<checkout>/src/agents/tests",
                "ZF_BROWSER_TESTS": "1",
            },
        )
        self.assertTrue(contract["suite"])
        self.assertTrue(contract["integration"])
        runner = self.runner()
        runner.snapshot = self.root

        def command(argv: list[str], cwd: str = ".", **kwargs: Any) -> str:
            if gate.CHAT_PANEL_BROWSER_SELECTOR in argv:
                self.assertEqual(argv, [runner.python("api"), *contract["argv"][1:]])
                self.assertEqual(cwd, contract["cwd"])
                self.assertEqual(
                    kwargs,
                    {
                        "env": {
                            **runner.tests_env("api", True),
                            "ZF_BROWSER_TESTS": "1",
                        },
                        "suite": True,
                        "integration": True,
                    },
                )
                raise gate.GateError("fixture stops after exact dispatch")
            return ""

        with (
            patch.object(runner, "lint"),
            patch.object(runner, "command", side_effect=command),
        ):
            runner.browser()
        self.assertEqual(runner.failures, ["browser: fixture stops after exact dispatch"])

    def test_chat_panel_discovery_skip_is_exact_and_integration_fails_closed(
        self,
    ) -> None:
        test, reason = gate.CHAT_PANEL_DISCOVERY_SKIP
        text = f"{test} ... skipped '{reason}'\nRan 1 test in 0.1s\n\nOK (skipped=1)\n"
        self.assertIn(reason, gate.EXPECTED_SKIP_REASONS)
        self.assertEqual(
            gate.check_skips(text, group="project-api"),
            {"tests": 1, "executed": 0, "skips": [{"test": test, "reason": reason}]},
        )
        for value, group, integration in (
            (text, "", False),
            (text, "project-core", False),
            (text, "browser", True),
            (text, "project-api", True),
            (text.replace("PanelTests", "OtherTests"), "project-api", False),
            (text.replace(reason, "missing Chromium"), "project-api", False),
        ):
            with self.subTest(value=value, group=group, integration=integration):
                with self.assertRaises(gate.GateError):
                    gate.check_skips(value, group=group, integration=integration)
        runner = self.runner()
        runner.snapshot = self.root
        runner.group = "project-api"
        captured = io.StringIO()
        with redirect_stdout(captured):
            runner.command([sys.executable, "-c", f"print({text!r})"], suite=True)
        self.assertIn(text, captured.getvalue())
        self.assertEqual(runner.rows[-1]["skips"], [{"test": test, "reason": reason}])
        runner.group = "browser"
        captured = io.StringIO()
        with redirect_stdout(captured), self.assertRaises(gate.GateError):
            runner.command([sys.executable, "-c", f"print({text!r})"], suite=True, integration=True)
        self.assertIn(text, captured.getvalue())
        self.assertEqual(captured.getvalue().count(text), 1)

    def test_synthetic_skip_fixture_does_not_contaminate_outer_suite(self) -> None:
        transcript = io.StringIO()
        suite = unittest.TestSuite(
            [GateTests("test_chat_panel_discovery_skip_is_exact_and_integration_fails_closed")]
        )
        with redirect_stdout(transcript), redirect_stderr(transcript):
            result = unittest.TextTestRunner(stream=transcript, verbosity=2).run(suite)
        self.assertTrue(result.wasSuccessful(), transcript.getvalue())
        self.assertEqual(
            gate.check_skips(transcript.getvalue(), group="static"),
            {"tests": 1, "executed": 1, "skips": []},
        )

    def test_chat_panel_required_receipt_rejects_missing_flag_selector_or_execution(
        self,
    ) -> None:
        original = self.scoped_receipt(["browser"])
        gate.verify_commands(self.root, self.out, original)
        for mutation in (
            "missing",
            "flag",
            "selector",
            "skip",
            "zero",
            "unexpected-skip",
            "wrong-success",
            "missing-success",
            "duplicate-success",
            "extra-success",
            "wrong-count",
        ):
            with self.subTest(mutation=mutation):
                receipt = copy.deepcopy(original)
                row = next(
                    row
                    for row in receipt["commands"]
                    if gate.CHAT_PANEL_BROWSER_SELECTOR in row["argv"]
                )
                path = self.out / row["log"]
                saved = path.read_text()
                if mutation == "missing":
                    receipt["commands"].remove(row)
                elif mutation == "flag":
                    row["env"].pop("ZF_BROWSER_TESTS")
                elif mutation == "selector":
                    row["argv"][-1] = "test_chat_panel.PanelTests"
                elif mutation.endswith("success") or mutation == "wrong-count":
                    test = gate.CHAT_PANEL_DISCOVERY_SKIP[0]
                    result = f"{test} ... ok\n"
                    if mutation == "wrong-success":
                        result = result.replace("PanelTests", "OtherTests")
                    elif mutation == "missing-success":
                        result = ""
                    elif mutation == "duplicate-success":
                        result *= 2
                    elif mutation == "extra-success":
                        result += "test_x (test_x.Fixture.test_x) ... ok\n"
                    count = 2 if mutation == "wrong-count" else 1
                    text = f"{result}Ran {count} tests in 0.1s\n\nOK\n"
                    path.write_text(text)
                    row.update(
                        gate.check_skips(text),
                        sha256=gate.digest(path),
                    )
                    receipt["files"][row["log"]] = row["sha256"]
                else:
                    test, reason = gate.CHAT_PANEL_DISCOVERY_SKIP
                    if mutation == "unexpected-skip":
                        reason = "missing dependency"
                    text = f"{test} ... skipped '{reason}'\nRan 1 test in 0.1s\n\nOK (skipped=1)\n"
                    if mutation == "zero":
                        text = "Ran 0 tests in 0.1s\n\nOK\n"
                    path.write_text(text)
                    row["sha256"] = gate.digest(path)
                    receipt["files"][row["log"]] = row["sha256"]
                    row.update(
                        tests=0 if mutation == "zero" else 1,
                        executed=0,
                        skips=[] if mutation == "zero" else [{"test": test, "reason": reason}],
                    )
                try:
                    with self.assertRaises(gate.GateError):
                        gate.verify_commands(self.root, self.out, receipt)
                finally:
                    path.write_text(saved)

    def test_chat_panel_exact_success_parser_preserves_other_suite_contracts(
        self,
    ) -> None:
        test = gate.CHAT_PANEL_DISCOVERY_SKIP[0]
        text = f"{test} ... ok\nRan 1 test in 0.1s\n\nOK\n"
        self.assertEqual(
            gate.check_skips(text, integration=True, group="browser", expected_test=test),
            {"tests": 1, "executed": 1, "skips": []},
        )
        unrelated = text.replace("PanelTests", "OtherTests")
        self.assertEqual(
            gate.check_skips(unrelated, integration=True, group="browser"),
            {"tests": 1, "executed": 1, "skips": []},
        )
        for output in (unrelated, text.replace(" ... ok", " ... expected failure")):
            with self.subTest(output=output):
                with self.assertRaises(gate.GateError):
                    gate.check_skips(output, integration=True, group="browser", expected_test=test)

    def test_chat_panel_exact_parser_tolerates_interleaved_output_but_rejects_bad_results(
        self,
    ) -> None:
        test = gate.CHAT_PANEL_DISCOVERY_SKIP[0]
        tail = "\n" + "-" * 70 + "\nRan 1 test in 0.1s\n\nOK\n"
        noise = "http-response GET /api/law/alerts status=503"
        for body in (
            f"{test} ... {noise}\n{noise}\nok",
            f"{test} ... {noise}\n{noise}ok",
            f"{noise}\n{test} ... ok",
        ):
            with self.subTest(body=body):
                self.assertEqual(
                    gate.check_skips(
                        body + tail,
                        integration=True,
                        group="browser",
                        expected_test=test,
                    )["executed"],
                    1,
                )
        skip = "opt-in local Chromium"
        rejected = (
            f"{test} ... {noise}\nFAIL" + tail,
            f"{test} ... {noise}\nERROR" + tail,
            f"{test} ... {noise}\n" + tail,
            f"{test} ... {noise}expected failure\n{noise}ok"
            + tail.replace("OK\n", "OK (expected failures=1)\n"),
            f"{test} ... expected failurehttp-response status=503\n{noise}status=503ok"
            + tail.replace("OK\n", "OK (expected failures=1)\n"),
            f"{test} ... debug: processing webhook" + tail,
            f"{test} ... skipped '{skip}'" + tail.replace("OK\n", "OK (skipped=1)\n"),
            f"{test} ... ok\n{test} ... ok" + tail,
            f"{test} ... {noise}\nok".replace("PanelTests", "OtherTests") + tail,
            "" + tail,
        )
        for output in rejected:
            with self.subTest(output=output), self.assertRaises(gate.GateError):
                gate.check_skips(output, integration=True, group="browser", expected_test=test)

    def test_log_fragment_glued_before_next_header_keeps_each_result_separate(self) -> None:
        cls = "checks.mod.Cls"
        names = (f"test_a ({cls}.test_a)", f"test_b ({cls}.test_b)")
        tail = "\n" + "-" * 70 + "\nRan 2 tests in 1s\n\nOK\n"
        noise = "http-response GET /x status=503"
        good = f"{names[0]} ... ok\n{noise}{names[1]} ... ok" + tail
        self.assertTrue(gate._required_tests_passed(good, names))
        self.assertTrue(gate._classes_executed(good, (cls,)))
        for result in ("FAIL", "ERROR", "skipped 'x'"):
            bad = f"{names[0]} ... ok\n{noise}{names[1]} ... {result}" + tail
            with self.subTest(result=result):
                self.assertFalse(gate._required_tests_passed(bad, names))
                self.assertFalse(gate._classes_executed(bad, (cls,)))
        self.assertFalse(
            gate._classes_executed(f"{names[0]} ... ok\n{noise}{names[1]} ... " + tail, (cls,))
        )

    def test_chat_panel_runtime_requires_exact_success_evidence(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        runner.group = "browser"
        test = gate.CHAT_PANEL_DISCOVERY_SKIP[0]
        text = f"{test} ... ok\nRan 1 test in 0.1s\n\nOK\n"
        for output, valid in (
            (text, True),
            (text.replace("PanelTests", "OtherTests"), False),
        ):
            with self.subTest(valid=valid):
                argv = [
                    sys.executable,
                    "-c",
                    f"print({output!r})",
                    gate.CHAT_PANEL_BROWSER_SELECTOR,
                ]
                if valid:
                    runner.command(argv, suite=True, integration=True)
                    self.assertEqual(runner.rows[-1]["executed"], 1)
                    self.assertEqual(runner.rows[-1]["skips"], [])
                else:
                    with self.assertRaises(gate.GateError):
                        runner.command(argv, suite=True, integration=True)

    def test_chat_panel_discovery_receipt_recomputes_scoped_skip_evidence(self) -> None:
        receipt = self.scoped_receipt(["project-api"])
        row = next(row for row in receipt["commands"] if row["suite"])
        test, reason = gate.CHAT_PANEL_DISCOVERY_SKIP
        text = (
            "test_x (test_x.Fixture.test_x) ... ok\n"
            f"{test} ... skipped '{reason}'\nRan 2 tests in 0.1s\n\nOK (skipped=1)\n"
        )
        path = self.out / row["log"]
        path.write_text(text)
        row.update(gate.check_skips(text, group="project-api"), sha256=gate.digest(path))
        receipt["files"][row["log"]] = row["sha256"]
        gate.verify_commands(self.root, self.out, receipt)
        row["skips"] = []
        with self.assertRaises(gate.GateError):
            gate.verify_commands(self.root, self.out, receipt)

    def test_browser_asset_discovery_skip_is_exact_and_integration_fails_closed(
        self,
    ) -> None:
        test = (
            "test_native_routes_waits_dom_observation_and_actual_coverage "
            "(test_browser_asset_urls.BrowserAssetUrls."
            "test_native_routes_waits_dom_observation_and_actual_coverage)"
        )
        reason = "Chromium is installed by the later browser-check step"
        text = (
            "test_x (test_x.Fixture.test_x) ... ok\n"
            f"{test} ... skipped '{reason}'\nRan 2 tests in 0.1s\n\nOK (skipped=1)\n"
        )
        self.assertIn(reason, gate.EXPECTED_SKIP_REASONS)
        expected = {
            "tests": 2,
            "executed": 1,
            "skips": [{"test": test, "reason": reason}],
        }
        self.assertEqual(gate.check_skips(text), expected)
        self.assertEqual(gate.check_skips(text, group="project-api"), expected)
        for value, group, integration in (
            (text, "browser", True),
            (text, "project-api", True),
            (
                text.replace(reason, reason + " (missing dependency)"),
                "project-api",
                False,
            ),
            (text.replace(reason, "needs " + reason), "project-api", False),
            (text.replace(reason, reason.lower()), "project-api", False),
            (text.replace(reason, "missing Chromium"), "project-api", False),
            (text.replace("skipped=1", "skipped=2"), "project-api", False),
            (
                text.replace(
                    "... ok", "... skipped 'unrecognised integration/dependency reason'"
                ).replace("skipped=1", "skipped=2"),
                "project-api",
                False,
            ),
        ):
            with self.subTest(value=value, group=group, integration=integration):
                with self.assertRaises(gate.GateError):
                    gate.check_skips(value, group=group, integration=integration)

    def test_browser_asset_discovery_receipt_recomputes_skip_evidence(self) -> None:
        receipt = self.scoped_receipt(["project-api"])
        row = next(row for row in receipt["commands"] if row["suite"])
        test = (
            "test_native_routes_waits_dom_observation_and_actual_coverage "
            "(test_browser_asset_urls.BrowserAssetUrls."
            "test_native_routes_waits_dom_observation_and_actual_coverage)"
        )
        reason = "Chromium is installed by the later browser-check step"
        text = (
            "test_x (test_x.Fixture.test_x) ... ok\n"
            f"{test} ... skipped '{reason}'\nRan 2 tests in 0.1s\n\nOK (skipped=1)\n"
        )
        path = self.out / row["log"]
        path.write_text(text)
        row.update(gate.check_skips(text, group="project-api"), sha256=gate.digest(path))
        receipt["files"][row["log"]] = row["sha256"]
        gate.verify_commands(self.root, self.out, receipt)
        row["skips"] = []
        with self.assertRaises(gate.GateError):
            gate.verify_commands(self.root, self.out, receipt)

    def test_journey_import_paths_keep_safety_and_shared_fixtures(self) -> None:
        checks = gate.required_checks(
            Path("."),
            {
                "owner": "a" * 24,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": ["browser"],
            },
        )
        journey = next(row for row in checks if "checks.case_journey_browser_check" in row["argv"])
        self.assertEqual(
            journey["env"]["PYTHONPATH"],
            "<output>/safety:<checkout>/src/api/tests:<checkout>/src/core/tests:"
            "<checkout>/src/agents/tests",
        )

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="rpi-contract-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        self.out = Path(self.temp.name) / "out"
        self.out.mkdir()
        for name in (
            "tools/rpi-checks.py",
            "src/check-container.py",
            "infra/main.bicep",
            *[f".github/workflows/{name}" for name in gate.WORKFLOWS],
        ):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# fixture\n")
        self.git("init", "-q")
        self.git("add", ".")
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "commit",
            "-qm",
            "fixture",
        )
        self.base = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        self.git("switch", "-qc", "feat/receipt-fixture")

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(self.root), *args], text=True, stderr=subprocess.PIPE
        ).strip()

    def runner(self, output: Path | None = None) -> Any:
        # Individual methods and mocked dispatch do not launch a browser suite.
        return gate.Runner(self.root, output or self.out, self.base, [], selected={"groups": []})

    def pathname_root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="r-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        self.assertLess(len(os.fsencode(str(root) + "/")), 58)
        return root

    def scoped_receipt(self, groups: list[str], *, passed: bool = False) -> dict[str, Any]:
        selected = gate.selection(self.root, self.base, "changed", [])
        receipt: dict[str, Any] = {
            "schema": 4,
            "scope": "partial",
            "status": "passed" if passed else "failed",
            "resume_eligible": not passed,
            "resume": None,
            "selection": selected,
            "groups": groups,
            "executed_groups": groups,
            "identity": gate.clean_identity(self.root, self.base),
            "tools": {},
            "owner": "a" * 24,
            "sql": {},
            "images": {},
            "extras": [],
            "commands": [],
            "files": {},
        }
        for name in gate.selected_environments(groups):
            environment = self.out / "venvs" / name
            venv.EnvBuilder(with_pip=False, symlinks=True).create(environment)
            metadata = environment / "lib/python3.12/site-packages/fixture.dist-info"
            metadata.mkdir()
            (metadata / "METADATA").write_text("Name: fixture\nVersion: 1.0\n")
        for index, check in enumerate(gate.required_checks(self.root, receipt)):
            row = {k: v for k, v in check.items() if k not in ("probe", "attempts")}
            name = f"{index:04d}-{check['group']}.log"
            text = ""
            if check["suite"]:
                text = "test_x ... ok\nRan 1 test in 0.1s\n\nOK\n"
                if gate.CHAT_PANEL_BROWSER_SELECTOR in check["argv"]:
                    text = f"{gate.CHAT_PANEL_DISCOVERY_SKIP[0]} ... ok\nRan 1 test in 0.1s\n\nOK\n"
                if gate.EMPLOYEE_ACCEPTANCE_BROWSER_MODULE in check["argv"]:
                    text = "test_x ... ok\n" * 3 + "Ran 3 tests in 0.1s\n\nOK\n"
                if gate.required_classes(check["argv"]):
                    text = class_log(gate.required_classes(check["argv"]))
                row.update(gate.check_skips(text))
            if gate.EMPLOYEE_CHAT_BROWSER_MODULE in check["argv"]:
                text = gate.EMPLOYEE_CHAT_PASS + "3 states\n"
            (self.out / name).write_text(text)
            row.update(exit_code=0, log=name, sha256=gate.digest(self.out / name))
            receipt["commands"].append(row)
        (self.out / "snapshot-inputs.log").write_text("")
        receipt["environments"] = gate.environment_identity(
            self.out, gate.selected_environments(groups)
        )
        receipt["files"] = {
            path.name: gate.digest(path) for path in self.out.iterdir() if path.is_file()
        }
        self.seal(receipt)
        return receipt

    def seal(self, receipt: dict[str, Any]) -> Path:
        path = self.out / "receipt.json"
        gate.atomic_json(path, receipt)
        (self.out / "receipt.sha256").write_text(gate.digest(path))
        return path

    def test_chromium_output_byte_boundary_matches_linux_socket(self) -> None:
        prefix = str(self.pathname_root()) + "/"
        output = Path(prefix + "x" * (58 - len(os.fsencode(prefix))))
        self.assertEqual(len(os.fsencode(output)), 58)
        gate.admit_browser_output(output, ["browser"])
        socket_path = str(output / "tmp") + gate.CHROMIUM_SOCKET_SUFFIX
        self.assertEqual(len(os.fsencode(socket_path)), 107)
        Path(socket_path).parent.mkdir(parents=True)
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(socket_path)
        with self.assertRaisesRegex(gate.GateError, "maximum 58"):
            gate.admit_browser_output(Path(str(output) + "x"), ["browser"])
        with (
            socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server,
            self.assertRaises(OSError),
        ):
            server.bind(socket_path + "x")

    def test_chromium_output_counts_filesystem_bytes_not_characters(self) -> None:
        prefix = str(self.pathname_root()) + "/"
        output = Path(prefix + "x" * (57 - len(os.fsencode(prefix))) + "\u00e9")
        self.assertLessEqual(len(str(output)), 58)
        self.assertEqual(len(os.fsencode(output)), 59)
        with self.assertRaisesRegex(gate.GateError, "is 59 bytes"):
            gate.admit_browser_output(output, ["browser"])

    def test_main_rejects_long_browser_output_before_probes_writes_or_lock(
        self,
    ) -> None:
        browser = self.root / "src/api/checks/fixture.py"
        browser.parent.mkdir(parents=True)
        browser.write_text("# browser selection fixture\n")
        self.git("add", ".")
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "commit",
            "-qm",
            "browser fixture",
        )
        parent = self.scoped_receipt([])
        self.assertIn("browser", parent["selection"]["groups"])
        receipt_path = self.out / "receipt.json"
        prefix = str(self.pathname_root()) + "/"
        for mode in (["--all"], ["--changed"], ["--resume", str(receipt_path)]):
            for size in (59, 130):
                output = Path(prefix + "x" * (size - len(os.fsencode(prefix))))
                with (
                    self.subTest(mode=mode, size=size),
                    patch.object(gate.Path, "cwd", return_value=self.root),
                    patch.object(
                        sys,
                        "argv",
                        [
                            "rpi-checks.py",
                            *mode,
                            "--base",
                            self.base,
                            "--out",
                            str(output),
                        ],
                    ),
                    patch.object(gate, "tool_identity") as tools,
                    patch.object(
                        gate.subprocess,
                        "check_output",
                        wraps=gate.subprocess.check_output,
                    ) as probes,
                    patch.object(gate, "heavy_lock") as lock,
                    patch.object(gate, "Runner") as runner,
                    patch.object(gate, "verify") as verify,
                    redirect_stderr(io.StringIO()) as stderr,
                ):
                    self.assertEqual(gate.main(), 1)
                    self.assertIn("Chromium singleton socket path", stderr.getvalue())
                    self.assertIn("maximum 58", stderr.getvalue())
                    self.assertIn("maximum 62", stderr.getvalue())
                    self.assertIn("/tmp/rpi-608-final", stderr.getvalue())
                    tools.assert_not_called()
                    self.assertTrue(all(call.args[0][0] == "git" for call in probes.call_args_list))
                    lock.assert_not_called()
                    runner.assert_not_called()
                    verify.assert_not_called()
                    self.assertFalse(output.exists())
                    self.assertFalse((output / "receipt.json").exists())
        self.assertEqual(json.loads(receipt_path.read_text()), parent)

    def test_main_resolves_alias_and_preserves_external_new_output_boundary(
        self,
    ) -> None:
        target = self.out / ("x" * 90)
        target.mkdir()
        alias = Path(self.temp.name) / "alias"
        alias.symlink_to(target, target_is_directory=True)
        for output, expected in (
            (alias / "new", "Chromium singleton socket path"),
            (self.root / ("x" * 90), "new external directory"),
            (target, "new external directory"),
        ):
            with (
                self.subTest(output=output),
                patch.object(gate.Path, "cwd", return_value=self.root),
                patch.object(
                    sys,
                    "argv",
                    [
                        "rpi-checks.py",
                        "--all",
                        "--base",
                        self.base,
                        "--out",
                        str(output),
                    ],
                ),
                patch.object(gate, "tool_identity") as tools,
                patch.object(gate, "heavy_lock") as lock,
                redirect_stderr(io.StringIO()) as stderr,
            ):
                self.assertEqual(gate.main(), 1)
                self.assertIn(expected, stderr.getvalue())
                tools.assert_not_called()
                lock.assert_not_called()
        self.assertTrue(alias.is_symlink())
        self.assertEqual(list(target.iterdir()), [])

    def test_runner_rejects_before_scratch_but_browser_free_long_output_is_allowed(
        self,
    ) -> None:
        output = self.out / ("x" * 100)
        output.mkdir(mode=0o700)
        with self.assertRaisesRegex(gate.GateError, "Chromium singleton socket path"):
            gate.Runner(self.root, output, self.base, [], selected={"groups": ["browser"]})
        self.assertEqual(list(output.iterdir()), [])
        gate.admit_browser_output(output, ["preflight", "static"])
        runner = gate.Runner(
            self.root,
            output,
            self.base,
            [],
            selected={"groups": ["preflight", "static"]},
        )
        self.assertEqual(runner.env["TMPDIR"], str(output / "tmp"))
        self.assertTrue((output / "tmp").is_dir())
        self.assertEqual(output.stat().st_mode & 0o777, 0o700)
        self.assertFalse((output / "receipt.json").exists())

    def test_resume_admitted_path_still_checks_tools_source_and_receipt_integrity(
        self,
    ) -> None:
        receipt = self.scoped_receipt([])
        receipt["selection"] = gate.selection(self.root, self.base, "all", [])
        receipt["scope"] = "full"
        path = self.seal(receipt)
        output = self.pathname_root() / "retry"
        with (
            patch.object(
                gate, "tool_identity", side_effect=gate.GateError("fixture tool probe")
            ) as tools,
            self.assertRaisesRegex(gate.GateError, "fixture tool probe"),
        ):
            gate.validate_receipt(self.root, path, self.base, passing=False, new_output=output)
        tools.assert_called_once()
        for tamper in ("source", "integrity"):
            self.seal(receipt)
            if tamper == "source":
                changed = dict(receipt, identity=dict(receipt["identity"], head="0" * 40))
                self.seal(changed)
            else:
                path.write_text(path.read_text() + " ")
            with (
                self.subTest(tamper=tamper),
                patch.object(gate, "tool_identity") as tools,
                self.assertRaisesRegex(gate.GateError, "identity mismatch|integrity mismatch"),
            ):
                gate.validate_receipt(self.root, path, self.base, passing=False, new_output=output)
            tools.assert_not_called()
        self.assertFalse(output.exists())

    def test_fixtures_under_gate_owned_tmpdir(self) -> None:
        prefix = str(self.pathname_root()) + "/"
        methods = (
            "test_chromium_output_byte_boundary_matches_linux_socket",
            "test_chromium_output_counts_filesystem_bytes_not_characters",
            "test_main_rejects_long_browser_output_before_probes_writes_or_lock",
            "test_runner_rejects_before_scratch_but_browser_free_long_output_is_allowed",
            "test_resume_admitted_path_still_checks_tools_source_and_receipt_integrity",
            "test_employee_acceptance_cli_is_required_without_extras_and_dispatched",
            "test_unique_resources_and_sql_ownership",
            "test_interruption_cleanup_only_removes_owned_container",
            "test_api_extra_suites_wait_for_shared_environment_writers",
            "test_resume_reuses_successes_without_replaying_commands",
        )
        for size in (len(os.fsencode("/tmp/rpi-608-final")), 58, 100):
            with self.subTest(output_bytes=size):
                output = Path(prefix + "x" * (size - len(os.fsencode(prefix))))
                self.assertEqual(len(os.fsencode(output)), size)
                outer = gate.Runner(
                    self.root, output, self.base, [], selected={"groups": ["static"]}
                )
                self.assertEqual(outer.env["TMPDIR"], str(output / "tmp"))
                transcript = io.StringIO()
                suite = unittest.TestSuite(GateTests(method) for method in methods)
                with (
                    patch.dict(os.environ, {"TMPDIR": outer.env["TMPDIR"]}),
                    patch.object(tempfile, "tempdir", None),
                    redirect_stdout(transcript),
                    redirect_stderr(transcript),
                ):
                    self.assertEqual(tempfile.gettempdir(), outer.env["TMPDIR"])
                    result = unittest.TextTestRunner(stream=transcript).run(suite)
                self.assertTrue(result.wasSuccessful(), transcript.getvalue())

    def test_nonzero_command_blocks(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        with self.assertRaises(gate.GateError):
            runner.command([sys.executable, "-c", "raise SystemExit(7)"])
        self.assertEqual(runner.rows[0]["exit_code"], 7)

    def test_missing_tools_and_dependencies_block(self) -> None:
        with (
            patch.object(gate.shutil, "which", return_value=None),
            self.assertRaises(gate.GateError),
        ):
            gate.tool_identity()
        self.assertIn("shellcheck", gate.TOOLS)
        runner = self.runner()
        runner.snapshot = self.root
        with (
            patch.object(
                gate.shutil,
                "which",
                side_effect=lambda name: None if name == "shellcheck" else sys.executable,
            ),
            patch.object(runner, "command") as command,
        ):
            with self.assertRaisesRegex(gate.GateError, "Missing required tool: shellcheck"):
                gate.tool_identity()
            runner.preflight()
            command.assert_not_called()
        self.assertEqual(runner.failures, ["preflight: Missing required tool: shellcheck"])
        binary = self.out / "shellcheck"
        binary.write_bytes(b"original tool identity")
        with (
            patch.object(
                gate.shutil,
                "which",
                side_effect=lambda name: str(binary) if name == "shellcheck" else sys.executable,
            ),
            patch.object(gate.subprocess, "check_output", return_value="fixture-docker\n"),
        ):
            before = gate.tool_identity()
            binary.write_bytes(b"changed tool identity")
            after = gate.tool_identity()
        self.assertNotEqual(before["shellcheck"], after["shellcheck"])
        self.assertEqual(
            {name: value for name, value in before.items() if name != "shellcheck"},
            {name: value for name, value in after.items() if name != "shellcheck"},
        )
        for argv in (
            ["/nonexistent/rpi-binary"],
            [sys.executable, "-c", "import absent_rpi_package"],
        ):
            with self.subTest(argv=argv), self.assertRaises(gate.GateError):
                runner.command(argv)

    def test_local_docker_endpoint_reaches_isolated_subprocess(self) -> None:
        for index, host in enumerate((None, "unix:///run/user/1000/docker.sock")):
            with self.subTest(host=host), patch.dict(os.environ):
                os.environ.pop("DOCKER_HOST", None)
                if host is not None:
                    os.environ["DOCKER_HOST"] = host
                os.environ["DOCKER_CONTEXT"] = "untrusted-remote"
                os.environ["AZURE_TOKEN"] = "must-not-propagate"
                runner = self.runner(self.out / str(index))
                runner.snapshot = self.root
                result = runner.command(
                    [
                        sys.executable,
                        "-c",
                        (
                            "import os; print(os.environ['DOCKER_HOST']); "
                            "assert 'DOCKER_CONTEXT' not in os.environ; "
                            "assert 'AZURE_TOKEN' not in os.environ"
                        ),
                    ]
                )
                self.assertEqual(result.strip(), host or "unix:///var/run/docker.sock")

    def test_remote_or_malformed_docker_endpoints_block(self) -> None:
        for host in (
            "",
            "tcp://127.0.0.1:2375",
            "ssh://example.invalid",
            "unix://user@host/socket",
            "unix://relative",
            "unix:///tmp/socket?option=1",
            "unix:///tmp/socket#fragment",
            "unix:///tmp/socket\n",
        ):
            with (
                self.subTest(host=host),
                patch.dict(os.environ, {"DOCKER_HOST": host}),
                self.assertRaisesRegex(gate.GateError, "absolute local Unix socket"),
            ):
                self.runner()

    def test_docker_endpoint_is_bound_to_tool_identity(self) -> None:
        identities = []
        with (
            patch.object(gate.shutil, "which", return_value=sys.executable),
            patch.object(gate.subprocess, "check_output", return_value="29.9.3\n") as probe,
        ):
            for host in ("unix:///var/run/docker.sock", "unix:///run/user/1000/docker.sock"):
                with patch.dict(os.environ, {"DOCKER_HOST": host}):
                    identities.append(gate.tool_identity())
                    probe.assert_called_with(
                        ["docker", "--host", host, "version", "--format={{.Server.Version}}"],
                        text=True,
                    )
        self.assertNotEqual(identities[0], identities[1])

    def test_timeout_blocks(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        with self.assertRaises(gate.GateError):
            runner.command([sys.executable, "-c", "import time; time.sleep(20)"], timeout=1)
        self.assertEqual(runner.rows[-1]["exit_code"], 124)

    def test_unexpected_skip_blocks_but_declared_discovery_skip_is_recorded(
        self,
    ) -> None:
        text = (
            "test_x (test_x.SQL.test_x) ... skipped 'needs a SQL Server (ZF_TEST_MSSQL=1)'\n"
            "Ran 1 test in 0.1s\n\nOK (skipped=1)\n"
        )
        self.assertEqual(len(gate.check_skips(text)["skips"]), 1)
        for value, integration in (
            (text, True),
            (
                text.replace("needs a SQL Server (ZF_TEST_MSSQL=1)", "missing tool"),
                False,
            ),
            (text.replace("skipped=1", "skipped=2"), False),
        ):
            with (
                self.subTest(value=value, integration=integration),
                self.assertRaises(gate.GateError),
            ):
                gate.check_skips(value, integration=integration)

    def test_commit_identity_change_invalidates(self) -> None:
        before = gate.clean_identity(self.root, self.base)
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "commit",
            "--allow-empty",
            "-qm",
            "correction",
        )
        after = gate.clean_identity(self.root, self.base)
        self.assertNotEqual(before, after)

    def test_base_movement_invalidates(self) -> None:
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "commit",
            "--allow-empty",
            "-qm",
            "main moved",
        )
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        with self.assertRaises(gate.GateError):
            gate.clean_identity(self.root, self.base)

    def test_dirty_tracked_untracked_and_ignored_inputs_block(self) -> None:
        for name in (
            "module.py",
            "test_extra.py",
            "pyproject.toml",
            ".ignored.py",
            "src/check-container.py",
        ):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes() if path.exists() else None
                path.write_text("uncommitted\n")
                if name.startswith(".ignored"):
                    (self.root / ".git/info/exclude").write_text(".ignored.py\n")
                with self.assertRaises(gate.GateError):
                    gate.clean_identity(self.root, self.base)
                if original is None:
                    path.unlink()
                else:
                    path.write_bytes(original)

    def test_unique_resources_and_sql_ownership(self) -> None:
        first = self.runner()
        other = self.out / "other"
        other.mkdir()
        second = self.runner(other)
        self.assertNotEqual(first.token, second.token)
        document: dict[str, Any] = {
            "Id": "a" * 64,
            "State": {"Running": True},
            "Config": {"Labels": {"ama.rpi.owner": first.token}},
            "NetworkSettings": {
                "Ports": {"1433/tcp": [{"HostIp": "127.0.0.1", "HostPort": "25432"}]}
            },
        }
        self.assertEqual(gate.owned_sql(document, "a" * 64, first.token), "25432")
        for owner, container in ((second.token, "a" * 64), (first.token, "b" * 64)):
            with self.assertRaises(gate.GateError):
                gate.owned_sql(document, container, owner)
        document["NetworkSettings"]["Ports"]["1433/tcp"][0]["HostIp"] = "0.0.0.0"
        with self.assertRaises(gate.GateError):
            gate.owned_sql(document, "a" * 64, first.token)
        real_open = os.open
        lock_paths = []

        def open_lock(path: Path, flags: int, mode: int) -> int:
            lock_paths.append(path)
            return real_open(self.out / "owned-host-lock", flags, mode)

        for directory in ("/caller-one/scratch", "/caller-two/scratch"):
            with (
                patch.dict(
                    os.environ,
                    {"TMPDIR": directory, "TEMP": directory, "TMP": directory},
                ),
                patch.object(gate.os, "open", side_effect=open_lock),
                gate.heavy_lock(1),
            ):
                pass
        self.assertEqual(lock_paths, [Path("/tmp/ama-rpi-heavy.lock")] * 2)

    def test_heavy_lock_only_for_docker_sql_or_browser_groups(self) -> None:
        for groups in (["static"], ["project-api", "project-core"], ["tooling", "infra"]):
            self.assertFalse(gate.needs_heavy_lock(groups), groups)
        for groups in (["mssql"], ["image-api"], ["logo-0600"], ["browser"], ["static", "mssql"]):
            self.assertTrue(gate.needs_heavy_lock(groups), groups)

    def test_main_skips_lock_without_heavy_group_and_takes_it_with_one(self) -> None:
        for groups, expected in ((["project-core"], 0), (["static", "image-api"], 1)):
            output = self.out / f"focused-{expected}"
            with (
                patch.object(gate.Path, "cwd", return_value=self.root),
                patch.object(
                    sys,
                    "argv",
                    ["rpi-checks.py", "--changed", "--base", self.base, "--out", str(output)],
                ),
                patch.object(gate, "clean_identity"),
                patch.object(gate, "selection", return_value={"groups": groups}),
                patch.object(gate, "admit_browser_output"),
                patch.object(gate, "tool_identity"),
                patch.object(gate, "required_groups", return_value=["all"]),
                patch.object(gate, "Runner") as runner,
                patch.object(gate, "verify"),
                patch.object(gate, "heavy_lock") as lock,
                redirect_stdout(io.StringIO()),
            ):
                runner.return_value.run.return_value = output / "receipt.json"
                self.assertEqual(gate.main(), 0)
                self.assertEqual(lock.call_count, expected, groups)

    def test_focused_main_ignores_a_held_lock_but_heavy_group_is_blocked(self) -> None:
        lock_path = self.out / "held-heavy-lock"
        for groups, expected in ((["project-core"], 0), (["mssql"], 1)):
            output = self.out / f"held-{expected}"
            held = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
            self.addCleanup(os.close, held)
            fcntl.flock(held, fcntl.LOCK_EX)
            with (
                patch.object(gate, "HEAVY_LOCK_PATH", lock_path),
                patch.object(gate.Path, "cwd", return_value=self.root),
                patch.object(
                    sys,
                    "argv",
                    [
                        "rpi-checks.py",
                        "--changed",
                        "--base",
                        self.base,
                        "--out",
                        str(output),
                        "--lock-timeout",
                        "0",
                    ],
                ),
                patch.object(gate, "clean_identity"),
                patch.object(gate, "selection", return_value={"groups": groups}),
                patch.object(gate, "admit_browser_output"),
                patch.object(gate, "tool_identity"),
                patch.object(gate, "required_groups", return_value=["all"]),
                patch.object(gate, "Runner") as runner,
                patch.object(gate, "verify"),
                redirect_stdout(io.StringIO()),
                redirect_stderr(io.StringIO()),
            ):
                runner.return_value.run.return_value = output / "receipt.json"
                self.assertEqual(gate.main(), expected, groups)
            fcntl.flock(held, fcntl.LOCK_UN)

    def test_outer_flock_composes_and_descendants_do_not_inherit_lock(self) -> None:
        lock = self.out / "outer-lock"
        script = """
import fcntl, importlib.util, os, subprocess, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("gate", sys.argv[1])
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
gate.HEAVY_LOCK_PATH = Path(sys.argv[2])
with gate.heavy_lock(0, 3):
    with open(sys.argv[2], "w") as other:
        try:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pass
        else:
            raise AssertionError("outer lock was released")
    subprocess.run(
        [sys.executable, "-c",
         "import os; from pathlib import Path; "
         "assert not any(os.readlink(p) == " + repr(sys.argv[2]) +
         " for p in Path('/proc/self/fd').iterdir() if p.exists())"],
        check=True,
    )
os.fstat(3)
"""
        subprocess.run(
            [
                "flock",
                "-w",
                "5",
                str(lock),
                sys.executable,
                "-c",
                script,
                str(Path(__file__).with_name("rpi-checks.py")),
                str(lock),
            ],
            check=True,
            timeout=15,
            capture_output=True,
            text=True,
        )
        with lock.open("w") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_inherited_lock_rejects_invalid_identity(self) -> None:
        lock = self.out / "inherited-lock"
        lock.touch()
        wrong = self.out / "wrong-lock"
        wrong.touch()
        link = self.out / "symlink-lock"
        link.symlink_to(lock)
        closed = os.open(lock, os.O_RDWR)
        os.close(closed)
        with patch.object(gate, "HEAVY_LOCK_PATH", lock):
            for descriptor in (-1, closed):
                with (
                    self.subTest(descriptor=descriptor),
                    self.assertRaises((gate.GateError, OSError)),
                    gate.heavy_lock(0, descriptor),
                ):
                    self.fail("invalid descriptor admitted")
            for path in (wrong, self.out):
                descriptor = os.open(path, os.O_RDONLY)
                try:
                    with self.subTest(path=path):
                        with (
                            self.assertRaises((gate.GateError, OSError)),
                            gate.heavy_lock(0, descriptor),
                        ):
                            self.fail("wrong or nonregular descriptor admitted")
                finally:
                    os.close(descriptor)
        with lock.open("w") as stream, patch.object(gate, "HEAVY_LOCK_PATH", link):
            with self.assertRaises(gate.GateError), gate.heavy_lock(0, stream.fileno()):
                self.fail("symlink lock admitted")

    def test_inherited_lock_contention_closes_duplicate_before_yield(self) -> None:
        lock = self.out / "contended-lock"
        with lock.open("w") as owner, lock.open("w") as other:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            duplicate = os.dup(other.fileno())
            with (
                patch.object(gate, "HEAVY_LOCK_PATH", lock),
                patch.object(gate.os, "dup", return_value=duplicate),
                self.assertRaisesRegex(gate.GateError, "another owner"),
                gate.heavy_lock(1800, other.fileno()),
            ):
                self.fail("contended lock admitted")
            os.fstat(other.fileno())
            with self.assertRaises(OSError):
                os.fstat(duplicate)
            duplicate = os.dup(other.fileno())
            with (
                patch.object(gate, "HEAVY_LOCK_PATH", self.out / "missing-lock"),
                patch.object(gate.os, "dup", return_value=duplicate),
                self.assertRaises(OSError),
                gate.heavy_lock(0, other.fileno()),
            ):
                self.fail("missing shared path admitted")
            with self.assertRaises(OSError):
                os.fstat(duplicate)

    def test_inherited_lock_preserves_caller_and_closes_duplicate_on_all_exits(
        self,
    ) -> None:
        lock = self.out / "lifetime-lock"
        with lock.open("w") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            for interrupted in (False, True):
                with self.subTest(interrupted=interrupted):
                    duplicate = os.dup(owner.fileno())
                    with (
                        patch.object(gate, "HEAVY_LOCK_PATH", lock),
                        patch.object(gate.os, "dup", return_value=duplicate),
                    ):
                        try:
                            with gate.heavy_lock(0, owner.fileno()):
                                self.assertFalse(os.get_inheritable(duplicate))
                                if interrupted:
                                    raise RuntimeError("fixture interruption")
                        except RuntimeError as error:
                            self.assertTrue(interrupted)
                            self.assertEqual(str(error), "fixture interruption")
                    os.fstat(owner.fileno())
                    with self.assertRaises(OSError):
                        os.fstat(duplicate)
                    with lock.open("w") as other:
                        with self.assertRaises(BlockingIOError):
                            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with lock.open("w") as other:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_main_forwards_inherited_fd_and_locks_run_and_verify(self) -> None:
        lock = self.out / "main-lock"
        output = self.out / "new-gate"
        observations = []

        def locked(*args: Any, **kwargs: Any) -> Path:
            with lock.open("w") as other:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
            observations.append("locked")
            return output / "receipt.json"

        with lock.open("w") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with (
                patch.object(
                    sys,
                    "argv",
                    [
                        "rpi-checks.py",
                        "--all",
                        "--base",
                        self.base,
                        "--out",
                        str(output),
                        "--heavy-lock-fd",
                        str(owner.fileno()),
                    ],
                ),
                patch.object(gate, "HEAVY_LOCK_PATH", lock),
                patch.object(gate, "git", return_value=str(self.root)),
                patch.object(gate, "clean_identity"),
                patch.object(gate, "tool_identity"),
                patch.object(gate, "selection", return_value={"groups": ["project-core"]}),
                patch.object(gate, "worker_limit", return_value=1),
                patch.object(gate, "Runner") as runner,
                patch.object(gate, "verify", side_effect=locked),
                patch.object(gate.signal, "signal"),
            ):
                runner.return_value.run.side_effect = locked
                self.assertEqual(gate.main(), 0)
            os.fstat(owner.fileno())
        self.assertEqual(observations, ["locked", "locked"])
        with lock.open("w") as other:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_interruption_cleanup_only_removes_owned_container(self) -> None:
        runner = self.runner()
        runner.containers.add("a" * 64)
        document = {
            "Id": "a" * 64,
            "Config": {"Labels": {"ama.rpi.owner": runner.token}},
        }
        completed = subprocess.CompletedProcess([], 0, json.dumps([document]), "")
        with patch.object(gate.subprocess, "run", return_value=completed) as run:
            runner.cleanup()
        self.assertEqual(run.call_args_list[-1].args[0], ["docker", "rm", "-f", "a" * 64])
        runner.containers.add("b" * 64)
        with (
            patch.object(gate.subprocess, "run", return_value=completed),
            self.assertRaises(gate.GateError),
        ):
            runner.cleanup()
        real_run = gate.subprocess.run
        for retry in (False, True):
            with self.subTest(retry=retry):
                output = self.out / f"cancel-{retry}"
                output.mkdir()
                cancelled = gate.Runner(
                    self.root, output, self.base, [], selected={"groups": ["preflight"]}
                )
                child = Mock(pid=987654321)
                child.communicate.side_effect = [
                    KeyboardInterrupt("Interrupted by signal 15"),
                    ("owned child stopped\n", None),
                ]
                metadata = {
                    "Id": "c" * 64,
                    "Config": {"Labels": {"ama.rpi.owner": cancelled.token}},
                }
                docker_commands: list[list[str]] = []

                def owned_run(
                    argv: list[str],
                    *,
                    metadata: dict[str, Any] = metadata,
                    docker_commands: list[list[str]] = docker_commands,
                    **kwargs: Any,
                ) -> Any:
                    if argv[0] != "docker":
                        return real_run(argv, **kwargs)
                    docker_commands.append(argv)
                    return subprocess.CompletedProcess(argv, 0, json.dumps([metadata]), "")

                def interrupt(
                    cancelled: Any = cancelled, child: Any = child, retry: bool = retry
                ) -> None:
                    with (
                        patch.object(gate.subprocess, "Popen", return_value=child),
                        patch.object(gate.os, "killpg") as killpg,
                        cancelled.gate("mssql"),
                    ):
                        cancelled.containers.add("c" * 64)
                        try:
                            cancelled.command(["fixture-child"], retry=retry)
                        finally:
                            killpg.assert_called_once_with(child.pid, gate.signal.SIGINT)
                        self.fail("Cancellation continued to the next command")

                with (
                    patch.object(cancelled, "preflight", side_effect=interrupt),
                    patch.object(cancelled, "projects") as projects,
                    patch.object(cancelled, "namespace_static_infra") as later,
                    patch.object(gate, "tool_identity", return_value={}),
                    patch.object(gate.subprocess, "run", side_effect=owned_run),
                    self.assertRaisesRegex(gate.GateError, "Interrupted by signal 15"),
                ):
                    cancelled.run()
                projects.assert_not_called()
                later.assert_not_called()
                self.assertEqual(
                    docker_commands,
                    [["docker", "inspect", "c" * 64], ["docker", "rm", "-f", "c" * 64]],
                )
                receipt = json.loads((output / "receipt.json").read_text())
                self.assertEqual(receipt["status"], "failed")
                self.assertEqual(receipt["groups"], [])
                self.assertEqual(len(receipt["commands"]), 1)
                row = receipt["commands"][0]
                self.assertEqual(row["exit_code"], 130)
                self.assertTrue(row["interrupted"])
                self.assertNotIn("expected_probe_failure", row)
                self.assertFalse(cancelled.snapshot.exists())
                self.assertFalse(cancelled.containers)

    def test_tampered_or_failed_receipt_refuses_without_executing_content(self) -> None:
        path = self.out / "receipt.json"
        gate.atomic_json(path, {"status": "passed", "argv": ["do-not-execute"]})
        (self.out / "receipt.sha256").write_text("wrong\n")
        with (
            patch.object(gate.subprocess, "run") as run,
            self.assertRaises(gate.GateError),
        ):
            gate.verify(self.root, path, self.base)
        run.assert_not_called()
        gate.atomic_json(path, {"schema": 3, "status": "failed"})
        (self.out / "receipt.sha256").write_text(gate.digest(path))
        with self.assertRaises(gate.GateError):
            gate.verify(self.root, path, self.base)
        for name in (*gate.PROJECTS, "namespace"):
            environment = self.out / "venvs" / name
            venv.EnvBuilder(with_pip=False, symlinks=True).create(environment)
            site = environment / "lib/python3.12/site-packages"
            distribution = site / "fixture-1.0.dist-info"
            distribution.mkdir()
            (distribution / "METADATA").write_text("Name: fixture\nVersion: 1.0\n")
            (distribution / "direct_url.json").write_text('{"url":"file:///fixture"}\n')
            (site / "fixture.pth").write_text("# inert fixture\n")
        receipt = {
            "schema": 4,
            "scope": "full",
            "selection": {
                "mode": "all",
                "paths": [],
                "groups": gate.required_groups([]),
            },
            "executed_groups": gate.required_groups([]),
            "resume": None,
            "status": "passed",
            "identity": gate.clean_identity(self.root, self.base),
            "tools": {"shellcheck": {"sha256": "e" * 64}},
            "environments": gate.environment_identity(self.out),
            "extras": [],
            "groups": gate.required_groups([]),
            "owner": "a" * 24,
            "sql": {"container": "b" * 64, "port": "25432"},
            "commands": [],
            "files": {
                "axe-4.10.3.min.js": "fixture",
                "regulatory-ux-results.json": "fixture",
                "case-journey-results.json": "fixture",
                "employee-chat-results.json": "fixture",
                "workflow-coverage.json": "fixture",
                "browser-bytecode-policy.pth": "fixture",
                "snapshot-inputs.log": "fixture",
                **{f"{p}-{s}.json": "fixture" for p in gate.IMAGES for s in ("gate", "all")},
                **{f"{p}.spdx.json": "fixture" for p in gate.IMAGES},
            },
            "trivy_database": {},
            "images": {
                "mssql": "sha256:" + "c" * 64,
                **{
                    name: {
                        "id": "sha256:" + "d" * 64,
                        "tag": "zava-forward-"
                        + ("api" if name == "logo-0600" else name.removeprefix("image-"))
                        + ":rpi-"
                        + "a" * 24
                        + ("-logo0600" if name == "logo-0600" else ""),
                    }
                    for name in ("logo-0600", *[f"image-{p}" for p in gate.IMAGES])
                },
            },
        }
        checks = gate.required_checks(self.root, receipt)
        self.assertEqual(
            sum(gate.EMPLOYEE_ACCEPTANCE_BROWSER_MODULE in check["argv"] for check in checks),
            1,
        )
        for index, check in enumerate(checks):
            row = {key: value for key, value in check.items() if key not in ("probe", "attempts")}
            logfile = f"{index:04d}-{check['group']}.log"
            text = "fixture success\n"
            if check["suite"]:
                text = "test_x (test_x.Fixture.test_x) ... ok\nRan 1 test in 0.1s\n\nOK\n"
                if gate.CHAT_PANEL_BROWSER_SELECTOR in check["argv"]:
                    text = f"{gate.CHAT_PANEL_DISCOVERY_SKIP[0]} ... ok\nRan 1 test in 0.1s\n\nOK\n"
                if gate.EMPLOYEE_ACCEPTANCE_BROWSER_MODULE in check["argv"]:
                    text = "test_x ... ok\n" * 3 + "Ran 3 tests in 0.1s\n\nOK\n"
                if gate.required_classes(check["argv"]):
                    text = class_log(gate.required_classes(check["argv"]))
                required = gate.required_sql_tests(check["argv"])
                if required:
                    text = sql_chat_log(names=required)
                row.update(
                    gate.check_skips(
                        text,
                        integration=check["integration"],
                        expected_count=gate.required_sql_count(check["argv"]),
                    )
                )
            if gate.EMPLOYEE_CHAT_BROWSER_MODULE in check["argv"]:
                text = gate.EMPLOYEE_CHAT_PASS + "3 states\n"
            if check["argv"][0] == "git":
                text = ""
            if check["argv"][1:3] == ["-c", gate.WORKFLOW_INVENTORY]:
                text = json.dumps({name: {"test": {"steps": []}} for name in gate.WORKFLOWS})
            (self.out / logfile).write_text(text)
            row.update(exit_code=0, log=logfile, sha256=gate.digest(self.out / logfile))
            receipt["commands"].append(row)
            receipt["files"][logfile] = row["sha256"]
        for name in receipt["files"]:
            target = self.out / name
            if target.exists():
                continue
            if name.endswith(("-gate.json", "-all.json")):
                content: Any = {
                    "Trivy": {"Version": "0.76.0"},
                    "Metadata": {"ImageID": "sha256:" + "d" * 64},
                    "Results": [{}],
                }
            elif name.endswith(".spdx.json"):
                content = {
                    "spdxVersion": "SPDX-2.3",
                    "name": "sha256:" + "d" * 64,
                    "packages": [{}],
                    "creationInfo": {"creators": ["Tool: trivy-0.76.0"]},
                }
            elif name == "regulatory-ux-results.json":
                content = {
                    "outcome": "passed",
                    "axe_status": "executed",
                    "axe_version": "4.10.3",
                    "axe_sha256": gate.AXE_SHA256,
                    "scans": [{"violations": []}],
                }
            elif name == "case-journey-results.json":
                content = {
                    "browser": "fixture Chromium",
                    "axe_version": "4.10.3",
                    "page_errors": [],
                    "zoom": "chrome.tabs.setZoom=2; innerWidth<=640",
                    "scans": [{"violations": []} for _ in range(91)],
                }
            elif name == "employee-chat-results.json":
                content = CHAT_SCANS
            elif name == "workflow-coverage.json":
                content = {"steps": []}
            else:
                target.write_text("")
                continue
            target.write_text(json.dumps(content))
        receipt["files"] = {name: gate.digest(self.out / name) for name in receipt["files"]}
        receipt["files"]["axe-4.10.3.min.js"] = gate.AXE_SHA256
        gate.atomic_json(path, receipt)
        (self.out / "receipt.sha256").write_text(gate.digest(path))
        real_digest = gate.digest
        real_output = gate.subprocess.check_output

        def output(argv: list[str], **kwargs: Any) -> Any:
            self.assertIn(argv[0], ("git", "docker"), "Verification must not execute environments")
            if argv[0] == "docker":
                return "sha256:" + ("c" if argv[-1].startswith("mcr.") else "d") * 64 + "\n"
            return real_output(argv, **kwargs)

        with (
            patch.object(gate, "tool_identity", return_value=receipt["tools"]),
            patch.object(gate, "scan_database", return_value={}),
            patch.object(gate.subprocess, "check_output", side_effect=output),
            patch.object(
                gate,
                "digest",
                side_effect=lambda p: (
                    gate.AXE_SHA256 if p.name == "axe-4.10.3.min.js" else real_digest(p)
                ),
            ),
        ):
            gate.verify(self.root, path, self.base)
            with (
                patch.object(
                    gate,
                    "tool_identity",
                    return_value={"shellcheck": {"sha256": "f" * 64}},
                ),
                self.assertRaisesRegex(gate.GateError, "Receipt tool identity mismatch"),
            ):
                gate.verify(self.root, path, self.base)
            original_receipt = copy.deepcopy(receipt)
            # Each exact mandatory command must survive, even if groups/files stay consistent.
            for index, check in enumerate(checks):
                with self.subTest(missing_command=index, group=check["group"]):
                    changed = copy.deepcopy(original_receipt)
                    removed = changed["commands"].pop(index)
                    changed["files"].pop(removed["log"])
                    gate.atomic_json(path, changed)
                    (self.out / "receipt.sha256").write_text(real_digest(path))
                    with self.assertRaises(gate.GateError):
                        gate.verify(self.root, path, self.base)
            changed = copy.deepcopy(original_receipt)
            suites = [row for row in changed["commands"] if row["suite"]]
            for row in suites:
                changed["commands"].remove(row)
                changed["files"].pop(row["log"])
            self.assertEqual(len(suites), 15)
            gate.atomic_json(path, changed)
            (self.out / "receipt.sha256").write_text(real_digest(path))
            with self.assertRaises(gate.GateError):
                gate.verify(self.root, path, self.base)
            for mutation in ("selector", "counts", "probe", "infra-env", "suite-log"):
                with self.subTest(mutation=mutation):
                    changed = copy.deepcopy(original_receipt)
                    sqlrow = next(
                        row
                        for row in changed["commands"]
                        if row["group"] == "mssql" and row["suite"]
                    )
                    if mutation == "selector":
                        sqlrow["argv"].pop()
                    elif mutation == "counts":
                        sqlrow["executed"] = 0
                    elif mutation == "probe":
                        sqlrow.update(exit_code=1, expected_probe_failure=True)
                    elif mutation == "infra-env":
                        next(
                            row
                            for row in changed["commands"]
                            if row["group"] == "infra" and row["suite"]
                        )["env"] = {}
                    else:
                        (self.out / sqlrow["log"]).write_text("no suite executed\n")
                        sqlrow["sha256"] = real_digest(self.out / sqlrow["log"])
                        changed["files"][sqlrow["log"]] = sqlrow["sha256"]
                    gate.atomic_json(path, changed)
                    (self.out / "receipt.sha256").write_text(real_digest(path))
                    with self.assertRaises(gate.GateError):
                        gate.verify(self.root, path, self.base)
                    if mutation == "suite-log":
                        (self.out / sqlrow["log"]).write_text(sql_chat_log())
            for name, key, value in (
                ("regulatory-ux-results.json", "outcome", "failed"),
                ("case-journey-results.json", "zoom", "device scale only"),
                ("case-journey-results.json", "scans", []),
                ("case-journey-results.json", "scans", [{"violations": []}] * 90),
                ("case-journey-results.json", "scans", [{"violations": []}] * 92),
                (
                    "case-journey-results.json",
                    "scans",
                    [{"violations": [{"impact": "serious"}]}] * 91,
                ),
                ("case-journey-results.json", "page_errors", ["Uncaught failure"]),
                (
                    "api-gate.json",
                    "Results",
                    [{"Vulnerabilities": [{"Severity": "HIGH"}]}],
                ),
                ("api.spdx.json", "packages", []),
                ("workflow-coverage.json", "steps", [{"coverage": "fabricated"}]),
            ):
                with self.subTest(result_evidence=name):
                    target = self.out / name
                    original_content = target.read_text()
                    report = json.loads(original_content)
                    report[key] = value
                    target.write_text(json.dumps(report))
                    changed = copy.deepcopy(original_receipt)
                    changed["files"][name] = real_digest(target)
                    gate.atomic_json(path, changed)
                    (self.out / "receipt.sha256").write_text(real_digest(path))
                    with self.assertRaises(gate.GateError):
                        gate.verify(self.root, path, self.base)
                    target.write_text(original_content)
            target = self.out / "employee-chat-results.json"
            for index, value in enumerate(
                (CHAT_SCANS[:2], [dict(CHAT_SCANS[0], violations=[{"id": "x"}]), *CHAT_SCANS[1:]])
            ):
                with self.subTest(chat_result_evidence=index):
                    target.write_text(json.dumps(value))
                    changed = copy.deepcopy(original_receipt)
                    changed["files"][target.name] = real_digest(target)
                    gate.atomic_json(path, changed)
                    (self.out / "receipt.sha256").write_text(real_digest(path))
                    with self.assertRaises(gate.GateError):
                        gate.verify(self.root, path, self.base)
            target.write_text(json.dumps(CHAT_SCANS))
            retry_log = self.out / "0900-project-api.log"
            retry_log.write_text("FAIL: FlakyOnce.test_first_run_fails\n")
            retry = {
                "group": "project-api",
                "log": retry_log.name,
                "sha256": real_digest(retry_log),
                "exit_code": 1,
                "argv": ["py", "-m", "unittest"],
            }
            with_retry = copy.deepcopy(original_receipt)
            with_retry["retries"] = [retry]
            with_retry["files"][retry_log.name] = retry["sha256"]
            gate.atomic_json(path, with_retry)
            (self.out / "receipt.sha256").write_text(real_digest(path))
            gate.verify(self.root, path, self.base)
            retry_log.write_text("edited after the gate ran\n")
            with (
                self.subTest(retry_evidence="log edited on disk"),
                self.assertRaisesRegex(gate.GateError, "evidence file hash mismatch"),
            ):
                gate.verify(self.root, path, self.base)
            retry_log.write_text("FAIL: FlakyOnce.test_first_run_fails\n")
            reused = copy.deepcopy(with_retry)
            reused["commands"][0]["log"] = retry_log.name
            forged = copy.deepcopy(with_retry)
            forged["retries"][0]["exit_code"] = 124
            unhashed = copy.deepcopy(with_retry)
            unhashed["files"].pop(retry_log.name)
            for label, changed in (("reused", reused), ("timeout", forged), ("unhashed", unhashed)):
                with self.subTest(retry_evidence=label):
                    gate.atomic_json(path, changed)
                    (self.out / "receipt.sha256").write_text(real_digest(path))
                    with self.assertRaises(gate.GateError):
                        gate.verify(self.root, path, self.base)
            retry_log.unlink()
            gate.atomic_json(path, original_receipt)
            (self.out / "receipt.sha256").write_text(real_digest(path))
            environment = self.out / "venvs/core"
            site = environment / "lib/python3.12/site-packages"
            marker = self.out / "must-not-execute"
            malicious_startup = (
                f"import pathlib; pathlib.Path({str(marker)!r}).write_text('executed')\n"
            )
            for target, content in (
                (
                    environment / "bin/python",
                    f"#!/bin/sh\nprintf executed > {marker}\n".encode(),
                ),
                (site / "fixture.pth", malicious_startup.encode()),
                (site / "sitecustomize.py", malicious_startup.encode()),
                (site / "usercustomize.py", malicious_startup.encode()),
                (site / "__editable___fixture_finder.py", malicious_startup.encode()),
                (
                    site / "fixture-1.0.dist-info/METADATA",
                    b"Name: fixture\nVersion: 2.0\n",
                ),
                (
                    site / "fixture-1.0.dist-info/direct_url.json",
                    b'{"url":"file:///changed"}',
                ),
                (environment / "pyvenv.cfg", b"include-system-site-packages = true\n"),
            ):
                with self.subTest(tampered=target.relative_to(environment)):
                    link = os.readlink(target) if target.is_symlink() else None
                    original = target.read_bytes() if target.exists() and link is None else None
                    mode = target.stat().st_mode if target.exists() else 0o600
                    if target.is_symlink():
                        target.unlink()
                    target.write_bytes(content)
                    target.chmod(0o700 if target.name == "python" else mode)
                    with self.assertRaises(gate.GateError):
                        gate.verify(self.root, path, self.base)
                    self.assertFalse(marker.exists(), "Untrusted interpreter/startup code executed")
                    target.unlink()
                    if link is not None:
                        target.symlink_to(link)
                    elif original is not None:
                        target.write_bytes(original)
                        target.chmod(mode)
            bounded = site / "fixture-1.0.dist-info/oversized"
            with bounded.open("wb") as stream:
                stream.truncate(8 * 1024 * 1024 + 1)
            with self.assertRaisesRegex(gate.GateError, "bounded regular"):
                gate.verify(self.root, path, self.base)
            bounded.unlink()
            for target in (site / "linked.pth", site / "fixture-1.0.dist-info/linked"):
                target.symlink_to(site / "fixture.pth")
                with (
                    self.subTest(symlink=target.name),
                    self.assertRaises(gate.GateError),
                ):
                    gate.verify(self.root, path, self.base)
                target.unlink()
            fifo = site / "fifo.pth"
            os.mkfifo(fifo)
            with self.assertRaisesRegex(gate.GateError, "bounded regular"):
                gate.verify(self.root, path, self.base)
            fifo.unlink()
            metadata = site / "fixture-1.0.dist-info/METADATA"
            content = metadata.read_bytes()
            metadata.unlink()
            with self.assertRaisesRegex(gate.GateError, "METADATA is missing"):
                gate.verify(self.root, path, self.base)
            metadata.write_bytes(content)
            gate.verify(self.root, path, self.base)
            for name in ("untracked_source.py", "test_extra.py", "config.toml"):
                (self.root / name).touch()
                with self.assertRaises(gate.GateError):
                    gate.verify(self.root, path, self.base)
                (self.root / name).unlink()
            receipt["groups"].pop()
            gate.atomic_json(path, receipt)
            (self.out / "receipt.sha256").write_text(real_digest(path))
            with self.assertRaises(gate.GateError):
                gate.verify(self.root, path, self.base)

    def test_scanned_image_builds_skip_layer_cache(self) -> None:
        fresh = gate.image_build_argv("D", "T", "C", fresh=True)
        cached = gate.image_build_argv("D", "T", "C", fresh=False)
        self.assertEqual(fresh[:4], ["docker", "build", "--no-cache", "--memory=3g"])
        self.assertIn("--cpu-quota=200000", fresh)
        self.assertNotIn("--no-cache", cached)
        self.assertEqual([a for a in fresh if a != "--no-cache"], cached)
        receipt = {
            "extras": [],
            "images": {
                "mssql": "sha256:" + "c" * 64,
                **{
                    name: {
                        "id": "sha256:" + "d" * 64,
                        "tag": "zava-forward-"
                        + ("api" if name == "logo-0600" else name.removeprefix("image-"))
                        + ":rpi-"
                        + "a" * 24
                        + ("-logo0600" if name == "logo-0600" else ""),
                    }
                    for name in ("logo-0600", *[f"image-{p}" for p in gate.IMAGES])
                },
            },
            "owner": "a" * 24,
            "sql": {"container": "b" * 64, "port": "25432"},
        }
        builds = {}
        for check in gate.required_checks(self.root, receipt):
            if check["argv"][:2] == ["docker", "build"]:
                builds[check["group"]] = check["argv"]
        self.assertEqual(len(builds), 5)
        for group, argv in builds.items():
            self.assertEqual("--no-cache" in argv, group != "logo-0600", group)

    def test_changed_selection_mapping_and_closure(self) -> None:
        cases = {
            "docs/example.md": {"preflight", "namespace", "static"},
            ".github/agents/ama-backlog-delivery-coordinator.agent.md": {
                "preflight",
                "namespace",
                "static",
            },
            ".copilot-tracking/rpi-sessions/state.json": {
                "preflight",
                "namespace",
                "static",
            },
            "tools/rpi-checks.py": {"preflight", "namespace", "static", "tooling"},
            "tools/test_rpi_checks.py": {"preflight", "namespace", "static", "tooling"},
            "infra/tests/test_deploy.py": {"preflight", "namespace", "static", "infra"},
            "src/agents/tests/test_example.py": {
                "preflight",
                "namespace",
                "static",
                "project-agents",
                "project-api",
            },
            "src/api/checks/example.py": {
                "preflight",
                "namespace",
                "static",
                "project-api",
                "browser",
            },
            "src/core/tests/test_example.py": {
                "preflight",
                "namespace",
                "static",
                *[f"project-{p}" for p in gate.PROJECTS],
            },
            "src/api/requirements.txt": {
                "preflight",
                "namespace",
                "static",
                "project-api",
                "image-api",
                "logo-0600",
                "mssql",
            },
            "src/orchestrator/Dockerfile": {
                "preflight",
                "namespace",
                "static",
                "project-orchestrator",
                "image-orchestrator",
            },
            "src/core/src/zava_forward/core/mssqlstore.py": set(gate.required_groups([]))
            - {"infra", "migration", "browser"},
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(set(gate.changed_groups([path], [])), expected)
        for path in (
            "unknown",
            "tools/another.py",
            ".github/workflows/src-ci.yml",
            "src/trivy.yaml",
            "src/check-container.py",
            "src/.dockerignore",
        ):
            with self.subTest(path=path):
                self.assertEqual(
                    gate.changed_groups(["docs/example.md", path], []),
                    gate.required_groups([]),
                )
        self.assertEqual(gate.changed_groups([], []), ["preflight", "namespace", "static"])
        extras = gate.changed_groups([], ["api:test_fixture.Case.test_method"])
        self.assertIn("project-api", extras)
        self.assertIn("extra-api:test_fixture.Case.test_method", extras)

    def test_changed_selection_tracks_deleted_renamed_and_unusual_paths(self) -> None:
        source = self.root / "tools/rpi-checks.py"
        renamed = self.root / "docs/name\nwith\ttabs.md"
        renamed.parent.mkdir()
        source.rename(renamed)
        self.git("add", "-A")
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "commit",
            "-qm",
            "rename",
        )
        selected = gate.selection(self.root, self.base, "changed", [])
        self.assertEqual(
            set(selected["paths"]), {"tools/rpi-checks.py", "docs/name\nwith\ttabs.md"}
        )
        self.assertIn("tooling", selected["groups"])

    def test_partial_scope_is_rejected_by_default_before_live_probes(self) -> None:
        path = self.out / "receipt.json"
        for scope in (None, "partial", "invalid"):
            gate.atomic_json(path, {"schema": 4, "status": "passed", "scope": scope})
            with (
                patch.object(gate, "tool_identity") as tools,
                self.assertRaises(gate.GateError),
            ):
                gate.verify(self.root, path, self.base)
            tools.assert_not_called()
        gate.atomic_json(path, {"scope": "partial"})
        with patch.object(
            gate,
            "validate_receipt",
            return_value={"scope": "partial", "identity": {"head": "h", "base": "b"}},
        ) as validate:
            gate.verify(self.root, path, self.base, required_scope="partial")
        validate.assert_called_once()

    def test_partial_contract_has_no_unselected_resources(self) -> None:
        receipt = {
            "owner": "a" * 24,
            "sql": {},
            "images": {},
            "extras": [],
            "executed_groups": ["preflight", "namespace", "static", "tooling"],
        }
        checks = gate.required_checks(self.root, receipt)
        self.assertEqual({c["group"] for c in checks}, set(receipt["executed_groups"]))
        self.assertFalse(any(c["argv"][:2] == ["docker", "build"] for c in checks))
        with patch.object(gate, "digest", return_value="not-axe"):
            (self.out / "snapshot-inputs.log").write_text("")
            gate.verify_results(self.out, receipt)

    def test_commands_accept_cross_group_interleaving_not_in_group_reordering(
        self,
    ) -> None:
        receipt: dict[str, Any] = {
            "owner": "a" * 24,
            "sql": {},
            "images": {},
            "extras": [],
            "executed_groups": ["preflight", "static"],
            "commands": [],
            "files": {},
        }
        for index, check in enumerate(gate.required_checks(self.root, receipt)):
            row = {k: v for k, v in check.items() if k not in ("probe", "attempts")}
            name = f"{index:04d}-{check['group']}.log"
            text = "fixture"
            if check["suite"]:
                text = "test_x ... ok\nRan 1 test in 0.1s\n\nOK\n"
                row.update(gate.check_skips(text))
            if check["argv"][0] == "git":
                text = ""
            (self.out / name).write_text(text)
            row.update(exit_code=0, log=name, sha256=gate.digest(self.out / name))
            receipt["commands"].append(row)
            receipt["files"][name] = row["sha256"]
        rows = receipt["commands"]
        receipt["commands"] = rows[7:8] + rows[:7] + rows[8:]
        gate.verify_commands(self.root, self.out, receipt)
        receipt["commands"][1:3] = reversed(receipt["commands"][1:3])
        with self.assertRaises(gate.GateError):
            gate.verify_commands(self.root, self.out, receipt)

    def test_parallel_scheduler_overlaps_independent_groups_and_blocks_dependents(
        self,
    ) -> None:
        runner = self.runner()
        runner.jobs = 2
        runner.groups = ["namespace"]
        barrier = threading.Barrier(2)
        seen = []

        def dispatch(group: str) -> None:
            barrier.wait(timeout=5)
            seen.append(group)
            runner.groups.append(group)

        with patch.object(runner, "dispatch", side_effect=dispatch):
            runner.schedule(["project-core", "project-agents"])
        self.assertEqual(set(seen), {"project-core", "project-agents"})
        runner.groups = ["namespace"]
        seen.clear()

        def fail(group: str) -> None:
            seen.append(group)
            runner.failures.append(f"{group}: fixture failure")

        with patch.object(runner, "dispatch", side_effect=fail):
            runner.schedule(["project-api", "browser", "mssql"])
        self.assertEqual(seen, ["project-api"])
        self.assertTrue(any("browser: blocked" in failure for failure in runner.failures))

    def test_parallel_commands_have_unique_logs_and_thread_local_groups(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        runner.jobs = 2
        barrier = threading.Barrier(2)

        def dispatch(group: str) -> None:
            with runner.gate(group):
                barrier.wait(timeout=5)
                runner.command([sys.executable, "-c", "print('parallel')"])

        with patch.object(runner, "dispatch", side_effect=dispatch):
            runner.schedule(["project-core", "project-agents"])
        self.assertEqual(len({row["log"] for row in runner.rows}), 2)
        self.assertEqual({row["group"] for row in runner.rows}, {"project-core", "project-agents"})
        self.assertFalse(runner.active)

    def test_images_build_concurrently_and_mssql_runs_alone(self) -> None:
        runner = self.runner()
        runner.jobs = 6
        runner.groups = ["namespace", "project-api"]
        mutex = threading.Lock()
        active: dict[str, int] = {"image": 0, "mssql": 0}
        peaks = {"image": 0, "overlap": 0}
        barrier = threading.Barrier(4, timeout=10)
        use_barrier = True

        def enter(kind: str) -> None:
            with mutex:
                active[kind] += 1
                peaks["image"] = max(peaks["image"], active["image"])
                if active["mssql"] and active["image"]:
                    peaks["overlap"] += 1

        def leave(kind: str) -> None:
            with mutex:
                active[kind] -= 1

        def sql() -> None:
            enter("mssql")
            threading.Event().wait(0.05)
            leave("mssql")
            runner.groups.append("mssql")

        def image(project: str, *, stress: bool = False) -> None:
            enter("image")
            if use_barrier:
                barrier.wait()
            threading.Event().wait(0.02)
            leave("image")
            runner.groups.append("logo-0600" if stress else f"image-{project}")

        with (
            patch.object(runner, "sql", side_effect=sql),
            patch.object(runner, "image", side_effect=image),
        ):
            runner.schedule(["image-api", "image-agents", "image-orchestrator", "logo-0600"])
            self.assertEqual(peaks["image"], 4)
            runner.groups = ["namespace", "project-api"]
            use_barrier = False
            runner.schedule(["mssql", "image-api", "image-agents", "image-importer"])
        self.assertEqual(peaks["overlap"], 0)

    def test_worker_limit_respects_cpu_memory_and_invalid_jobs(self) -> None:
        real_read = Path.read_text
        real_exists = Path.exists
        values = {
            "/sys/fs/cgroup/cpu.max": "400000 100000",
            "/proc/meminfo": "MemAvailable: 16000000 kB\n",
            "/sys/fs/cgroup/memory.max": str(16 * 1024**3),
            "/sys/fs/cgroup/memory.current": str(1024**3),
        }

        def read(path: Path, *args: Any, **kwargs: Any) -> str:
            return values[str(path)] if str(path) in values else real_read(path, *args, **kwargs)

        with (
            patch.object(Path, "read_text", read),
            patch.object(Path, "exists", lambda p: str(p) in values or real_exists(p)),
            patch.object(gate.os, "sched_getaffinity", return_value=set(range(8))),
            patch.object(gate, "cgroup_directories", return_value=[Path("/sys/fs/cgroup")]),
        ):
            self.assertEqual(gate.worker_limit(8), 2)
            values["/sys/fs/cgroup/cpu.max"] = "150000 100000"
            with self.assertRaises(gate.GateError):
                gate.worker_limit(2)
            values["/sys/fs/cgroup/cpu.max"] = "max 100000"
            values["/sys/fs/cgroup/memory.max"] = str(4 * 1024**3)
            with self.assertRaises(gate.GateError):
                gate.worker_limit(1)
            values["/sys/fs/cgroup/memory.max"] = "max"
            self.assertEqual(gate.worker_limit(8), 3)
            for jobs in (0, -1):
                with self.assertRaises(gate.GateError):
                    gate.worker_limit(jobs)

    def test_sql_dependency_manifests_select_the_real_consumer(self) -> None:
        for path in (
            "src/api/requirements.txt",
            "src/api/requirements.in",
            "src/api/pyproject.toml",
            "src/core/pyproject.toml",
        ):
            with self.subTest(path=path):
                selected = gate.changed_groups([path], [])
                self.assertIn("mssql", selected)
                self.assertIn("project-api", selected)

    def test_api_extra_suites_wait_for_shared_environment_writers(self) -> None:
        for completed in (
            ["namespace", "project-api"],
            ["namespace", "project-api", "setup-api"],
        ):
            output = self.out / str(len(completed))
            output.mkdir()
            runner = self.runner(output)
            runner.groups = completed
            runner.jobs = 3
            seen: list[str] = []
            active = 0
            peak = 0
            mutex = threading.Lock()

            def work(
                group: str,
                *,
                mutex: Any = mutex,
                seen: list[str] = seen,
                runner: Any = runner,
            ) -> None:
                nonlocal active, peak
                with mutex:
                    active += 1
                    peak = max(peak, active)
                    seen.append(group)
                threading.Event().wait(0.01)
                with mutex:
                    active -= 1
                runner.groups.append(group)

            groups = [
                "browser",
                "mssql",
                "extra-api:test_a.Case.test_a",
                "extra-api:test_b.Case.test_b",
            ]
            with patch.object(runner, "dispatch", side_effect=work):
                runner.schedule(groups)
            self.assertEqual(seen, groups)
            self.assertEqual(peak, 1)

    def test_worker_limit_intersects_nested_cgroups_and_ancestors(self) -> None:
        mount = self.out / "cgroups"
        nested = mount / "user/session"
        nested.mkdir(parents=True)
        for directory in (mount, nested.parent, nested):
            (directory / "cpu.max").write_text("max 100000")
            (directory / "memory.max").write_text("max")
            (directory / "memory.current").write_text(str(1024**3))
        (nested / "cpu.max").write_text("200000 100000")
        (nested / "memory.max").write_text(str(5 * 1024**3))
        real_read = Path.read_text
        values = {
            "/proc/self/cgroup": "0::/user/session\n",
            "/proc/self/mountinfo": f"29 23 0:26 / {mount} rw - cgroup2 cgroup rw\n",
            "/proc/meminfo": "MemAvailable: 64000000 kB\n",
        }

        def read(path: Path, *args: Any, **kwargs: Any) -> str:
            return values[str(path)] if str(path) in values else real_read(path, *args, **kwargs)

        with (
            patch.object(Path, "read_text", read),
            patch.object(gate.os, "sched_getaffinity", return_value=set(range(16))),
        ):
            self.assertEqual(gate.cgroup_directories(), [nested, nested.parent, mount])
            with self.assertRaises(gate.GateError):
                gate.worker_limit(8)
            (nested / "memory.max").write_text(str(6 * 1024**3))
            self.assertEqual(gate.worker_limit(8), 1)
            (nested.parent / "cpu.max").write_text("150000 100000")
            with self.assertRaises(gate.GateError):
                gate.worker_limit(8)
            (nested.parent / "cpu.max").write_text("max 100000")
            (nested.parent / "memory.max").write_text(str(5 * 1024**3))
            with self.assertRaises(gate.GateError):
                gate.worker_limit(8)
            values["/proc/self/cgroup"] = "0::/../../hidden\n"
            with self.assertRaisesRegex(gate.GateError, "membership"):
                gate.worker_limit(8)
            values["/proc/self/cgroup"] = "0::/user/session\n"
            values["/proc/self/mountinfo"] = ""
            with self.assertRaisesRegex(gate.GateError, "mount"):
                gate.worker_limit(8)

    def test_real_partial_fixture_requires_matching_selection_and_evidence(
        self,
    ) -> None:
        receipt = self.scoped_receipt(["preflight", "namespace", "static"], passed=True)
        path = self.out / "receipt.json"
        with patch.object(gate, "tool_identity", return_value={}):
            gate.verify(self.root, path, self.base, required_scope="partial")
            for key, value in (
                ("scope", "full"),
                ("groups", ["preflight"]),
                ("executed_groups", []),
                ("selection", {"mode": "changed", "paths": ["fake"], "groups": []}),
            ):
                mutated = dict(receipt, **{key: value})
                self.seal(mutated)
                with self.subTest(key=key), self.assertRaises(gate.GateError):
                    gate.verify(self.root, path, self.base, required_scope="partial")
            self.seal(receipt)
            (self.out / receipt["commands"][0]["log"]).write_text("tampered")
            with self.assertRaises(gate.GateError):
                gate.verify(self.root, path, self.base, required_scope="partial")

    def test_project_api_contract_installs_isolated_chromium_before_suite(self) -> None:
        install = ["<output>/venvs/api/bin/python", "-m", "playwright", "install", "chromium"]
        receipt = {
            "owner": "a" * 24,
            "sql": {},
            "images": {},
            "extras": [],
            "executed_groups": ["project-api"],
        }
        checks = gate.required_checks(self.root, receipt)
        installs = [i for i, row in enumerate(checks) if row["argv"] == install]
        suites = [i for i, row in enumerate(checks) if row["suite"]]
        self.assertEqual(len(installs), 1)
        self.assertEqual(checks[installs[0]]["group"], "project-api")
        self.assertLess(installs[0], suites[0])
        self.assertTrue(all(row["group"] == "project-api" for row in checks))

    def test_project_api_receipt_without_chromium_install_is_rejected(self) -> None:
        receipt = self.scoped_receipt(["project-api"])
        install = next(
            row
            for row in receipt["commands"]
            if row["argv"][1:] == ["-m", "playwright", "install", "chromium"]
        )
        receipt["commands"].remove(install)
        with self.assertRaises(gate.GateError):
            gate.verify_commands(self.root, self.out, receipt)

    def test_runner_installs_isolated_chromium_before_project_api_tests(self) -> None:
        runner = gate.Runner(
            self.root, self.out, self.base, [], selected={"groups": ["project-api"]}
        )
        events: list[tuple[str, Any]] = []

        def command(argv: list[str], cwd: str = ".", **kwargs: Any) -> str:
            events.append(("command", argv))
            return ""

        with (
            patch.object(gate, "tool_identity", return_value={}),
            patch.object(runner, "install", side_effect=lambda *a, **k: events.append(("pip", a))),
            patch.object(runner, "command", side_effect=command),
            patch.object(runner, "schedule", side_effect=lambda g: events.append(("schedule", g))),
            self.assertRaisesRegex(gate.GateError, "group coverage is incomplete"),
        ):
            runner.run()
        python = runner.python("api")
        install = ("command", [python, "-m", "playwright", "install", "chromium"])
        self.assertEqual(events.count(install), 1)
        self.assertLess([e[0] for e in events].index("pip"), events.index(install))
        self.assertLess(events.index(install), [e[0] for e in events].index("schedule"))
        self.assertEqual(runner.env["PLAYWRIGHT_BROWSERS_PATH"], str(self.out / "chromium"))

    def test_api_install_prevents_scrubbed_server_child_writing_source_bytecode(self) -> None:
        # The real api install step plus the real design-system harness server launch, whose
        # allowlisted child environment drops the Runner's no-bytecode flags (#1215).
        repo = Path(__file__).resolve().parents[1]
        scratch = Path(self.temp.name) / "snapshot"
        for project in ("core", "agents", "api"):
            shutil.copytree(
                repo / "src" / project / "src",
                scratch / "src" / project / "src",
                ignore=shutil.ignore_patterns("__pycache__"),
            )
        runner = gate.Runner(self.root, self.out, self.base, [], selected={"groups": []})

        def command(argv: list[str], cwd: str = ".", **kwargs: Any) -> str:
            if argv[1:3] == ["-m", "venv"]:
                subprocess.run([*argv, "--without-pip"], check=True)
            return ""

        with patch.object(runner, "command", side_effect=command):
            runner._install("api", ["core", "agents", "api"])
        interpreter = runner.python("api")
        self.assertTrue(Path(interpreter).is_file())

        playwright = types.ModuleType("playwright")
        sync_api = types.ModuleType("playwright.sync_api")
        sync_api.sync_playwright = Mock()  # type: ignore[attr-defined]
        checks = repo / "src/api/checks/design_system_browser_check.py"
        spec = importlib.util.spec_from_file_location("design_system_under_test", checks)
        assert spec is not None and spec.loader is not None
        harness = importlib.util.module_from_spec(spec)
        stdout = io.StringIO()
        original = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            with patch.dict(
                sys.modules, {"playwright": playwright, "playwright.sync_api": sync_api}
            ):
                spec.loader.exec_module(harness)
            with (
                patch.object(harness, "ROOT", scratch),
                patch.object(sys, "executable", interpreter),
                redirect_stdout(stdout),
            ):
                harness.main(lambda base: None, lambda: {"cases": [], "staff": []})
        finally:
            sys.dont_write_bytecode = original
        self.assertIn("PASS owned server is running and responsive on loopback", stdout.getvalue())
        self.assertEqual(sorted(scratch.rglob("__pycache__")), [])
        self.assertEqual(sorted(scratch.rglob("*.pyc")), [])
        self.assertTrue((self.out / "browser-bytecode-policy.pth").is_file())

    def test_every_venv_install_prevents_scrubbed_child_writing_source_bytecode(self) -> None:
        # Tests such as the core discovery demo spawn the venv interpreter with a scrubbed
        # environment; without an interpreter-level policy it wrote ignored .pyc files into
        # the gate checkout and failed clean_identity (#1297).
        runner = gate.Runner(self.root, self.out, self.base, [], selected={"groups": []})

        def command(argv: list[str], cwd: str = ".", **kwargs: Any) -> str:
            if argv[1:3] == ["-m", "venv"]:
                subprocess.run([*argv, "--without-pip"], check=True)
            return ""

        for name in ("core", "agents", "orchestrator", "importer", "namespace"):
            with self.subTest(venv=name):
                source = Path(self.temp.name) / f"source-{name}"
                source.mkdir()
                (source / "scrubbed_probe.py").write_text("VALUE = 1\n")
                with patch.object(runner, "command", side_effect=command):
                    runner._install(name, [name], dev=False)
                env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(source)}
                subprocess.run(
                    [runner.python(name), "-c", "import scrubbed_probe"],
                    check=True,
                    env=env,
                )
                self.assertEqual(sorted(source.rglob("__pycache__")), [])
                self.assertEqual(sorted(source.rglob("*.pyc")), [])

    def test_resume_reuses_successes_without_replaying_commands(self) -> None:
        parent = self.scoped_receipt(["preflight", "namespace"])
        parent_path = self.out / "receipt.json"
        before = {name: (self.out / name).read_bytes() for name in parent["files"]}
        new_out = Path(self.temp.name) / "resume"
        new_out.mkdir()
        runner = gate.Runner(
            self.root,
            new_out,
            self.base,
            [],
            selected=parent["selection"],
            resume=parent_path,
        )
        observed = []

        def fake_setup(name: str, packages: list[str], dev: bool = True) -> None:
            observed.append((runner.group, name))
            # Setup identity is independently bound; parent environments stay untouched.
            environment = runner.envs / name
            venv.EnvBuilder(with_pip=False, symlinks=True).create(environment)
            metadata = environment / "lib/python3.12/site-packages/fixture.dist-info"
            metadata.mkdir()
            (metadata / "METADATA").write_text("Name: fixture\nVersion: 1.0\n")
            template = {
                "owner": runner.token,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": [runner.group],
            }
            for check in gate.required_checks(self.root, template):
                fake_command(check)

        def fake_command(check: dict[str, Any]) -> None:
            row = {k: v for k, v in check.items() if k not in ("probe", "attempts")}
            name = f"{len(runner.rows):04d}-{check['group']}.log"
            text = ""
            if check["suite"]:
                text = "test_x ... ok\nRan 1 test in 0.1s\n\nOK\n"
                row.update(gate.check_skips(text))
            (new_out / name).write_text(text)
            row.update(exit_code=0, log=name, sha256=gate.digest(new_out / name))
            runner.rows.append(row)

        def fake_static(group: str) -> None:
            self.assertEqual(group, "static")
            observed.append(("executed", group))
            template = {
                "owner": runner.token,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": [group],
            }
            for check in gate.required_checks(self.root, template):
                fake_command(check)
            runner.groups.append(group)

        with (
            patch.object(gate, "tool_identity", return_value={}),
            patch.object(runner, "install", side_effect=fake_setup),
            patch.object(runner, "dispatch", side_effect=fake_static),
            patch.object(runner, "preflight") as preflight,
        ):
            path = runner.run()
            gate.verify(self.root, path, self.base, required_scope="partial")
            preflight.assert_not_called()
            final = json.loads(path.read_text())
            self.assertEqual(final["groups"], parent["selection"]["groups"])
            self.assertEqual(final["executed_groups"], ["static", "setup-namespace"])
            self.assertEqual(observed, [("setup-namespace", "namespace"), ("executed", "static")])
            self.assertEqual(final["resume"]["sha256"], gate.digest(parent_path))
            for name, content in before.items():
                self.assertEqual((self.out / name).read_bytes(), content)
            (self.out / parent["commands"][0]["log"]).write_text("parent tamper")
            with self.assertRaises(gate.GateError):
                gate.verify(self.root, path, self.base, required_scope="partial")

    def test_resume_rejects_identity_checkpoint_tool_and_environment_drift(
        self,
    ) -> None:
        parent = self.scoped_receipt(["preflight", "namespace"])
        path = self.out / "receipt.json"
        with patch.object(gate, "tool_identity", return_value={}):
            gate.validate_receipt(self.root, path, self.base, passing=False)
            self.seal(dict(parent, resume_eligible=False))
            with self.assertRaisesRegex(gate.GateError, "checkpoint"):
                gate.validate_receipt(self.root, path, self.base, passing=False)
            self.seal(parent)
            with (
                patch.object(gate, "tool_identity", return_value={"changed": {}}),
                self.assertRaises(gate.GateError),
            ):
                gate.validate_receipt(self.root, path, self.base, passing=False)
            metadata = (
                self.out / "venvs/namespace/lib/python3.12/site-packages/fixture.dist-info/METADATA"
            )
            original = metadata.read_text()
            metadata.write_text("changed")
            with self.assertRaises(gate.GateError):
                gate.validate_receipt(self.root, path, self.base, passing=False)
            metadata.write_text(original)
            self.git(
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "--allow-empty",
                "-qm",
                "changed head",
            )
            with self.assertRaises(gate.GateError):
                gate.validate_receipt(self.root, path, self.base, passing=False)

    def test_scheduler_orders_shared_environments_and_cancels_before_cleanup(
        self,
    ) -> None:
        runner = self.runner()
        runner.jobs = 3
        runner.groups = ["namespace", "project-api"]
        observed = []

        def record(group: str) -> None:
            observed.append(group)
            runner.groups.append(group)

        with patch.object(runner, "dispatch", side_effect=record):
            runner.schedule(["static", "infra", "migration", "tooling", "browser", "mssql"])
        self.assertLess(observed.index("static"), observed.index("infra"))
        self.assertLess(observed.index("infra"), observed.index("migration"))
        self.assertLess(observed.index("migration"), observed.index("tooling"))
        self.assertLess(observed.index("browser"), observed.index("mssql"))
        with (
            patch.object(runner, "dispatch", side_effect=KeyboardInterrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            runner.schedule(["project-core"])
        self.assertTrue(runner.cancelled.is_set())
        with self.assertRaises(gate.GateError):
            runner.command(["must-not-execute"])

    def test_runner_image_build_uses_shared_argv(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        seen: list[list[str]] = []

        def record(argv: list[str], **kwargs: Any) -> str:
            seen.append(argv)
            if argv[:2] == ["docker", "build"]:
                raise RuntimeError("stop after build")
            return ""

        for stress, cache in (
            (False, "fresh"),
            (True, "fresh"),
            (False, "layer"),
            (True, "layer"),
        ):
            seen.clear()
            runner.image_cache = cache
            with (
                patch.object(runner, "command", side_effect=record),
                patch.object(runner, "python", return_value="python3"),
                patch.object(gate.shutil, "copytree"),
                patch.object(Path, "chmod"),
                self.assertRaises(RuntimeError),
            ):
                runner.image("api", stress=stress)
            builds = [a for a in seen if a[:2] == ["docker", "build"]]
            self.assertEqual(len(builds), 1)
            self.assertEqual("--no-cache" in builds[0], cache == "fresh" and not stress)

    def test_src_ci_axe_download_is_bounded_and_verified_before_use(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / ".github/workflows/src-ci.yml").read_text()
        part = '"$RUNNER_TEMP/axe-4.10.3.min.js.part"'
        final = '"$RUNNER_TEMP/axe-4.10.3.min.js"'
        self.assertIn("--retry 5 --retry-all-errors", text)
        self.assertIn(f"--output {part}", text)
        check = f'echo "{gate.AXE_SHA256}  $RUNNER_TEMP/axe-4.10.3.min.js.part" | sha256sum'
        self.assertIn(check, text)
        self.assertLess(text.index(check), text.index(f"mv {part} {final}"))
        self.assertLess(text.index(f"mv {part} {final}"), text.index(f"--axe {final}"))

    def test_real_src_ci_jobs_are_pinned_and_every_step_classified(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / ".github/workflows/src-ci.yml").read_text()
        jobs: dict[str, Any] = {}
        job = ""
        in_steps = False
        for line in text.split("\njobs:\n", 1)[1].splitlines():
            if match := re.fullmatch(r"  ([\w-]+):", line):
                job = match[1]
                jobs[job] = {"steps": []}
                in_steps = False
            elif line == "    steps:":
                in_steps = True
            elif re.fullmatch(r"    [\w-]+:.*", line):
                in_steps = False
            elif in_steps and line.startswith("      - "):
                step = {}
                key, _, value = line[8:].partition(":")
                if key in ("name", "id", "uses"):
                    step[key] = value.strip()
                jobs[job]["steps"].append(step)
            elif in_steps and (match := re.fullmatch(r"        (uses|name|id): (.+)", line)):
                jobs[job]["steps"][-1][match[1]] = match[2].strip()
        self.assertIn("changes", jobs)
        self.assertEqual(
            gate.digest(root / ".github/workflows/src-ci.yml"), gate.WORKFLOW_HASHES["src-ci.yml"]
        )
        rows = gate.Runner.coverage_rows({"src-ci.yml": jobs})
        self.assertEqual(
            {r["job"] for r in rows},
            set(jobs),
        )
        self.assertEqual(sum(len(j["steps"]) for j in jobs.values()), len(rows))
        self.assertTrue(all(r["coverage"] for r in rows))
        self.assertTrue(
            all(r["workflow_sha256"] == gate.WORKFLOW_HASHES["src-ci.yml"] for r in rows)
        )

    def test_infra_image_build_workflow_is_in_matrix_and_classified(self) -> None:
        self.assertIn("infra-image-build.yml", gate.WORKFLOWS)
        rows = gate.Runner.coverage_rows(
            {
                "infra-image-build.yml": {
                    "build": {"steps": [{"uses": "actions/checkout@x"}, {"name": "Build"}]}
                }
            }
        )
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["coverage"] for r in rows))
        self.assertTrue(
            all(r["workflow_sha256"] == gate.WORKFLOW_HASHES["infra-image-build.yml"] for r in rows)
        )

    def test_matrix_drift_and_unreviewed_extra_commands_refuse(self) -> None:
        self.assertEqual(len(gate.required_groups([])), 17)
        self.assertEqual(gate.SQL_SELECTORS[0], "test_mssqlstore")
        self.assertIn("test_assistant_release.MssqlUnleasedRevocation", gate.SQL_SELECTORS)
        self.assertEqual(set(gate.WORKFLOW_HASHES), set(gate.WORKFLOWS))
        root = Path(__file__).resolve().parents[1]
        for name in gate.WORKFLOWS:
            with self.subTest(workflow=name):
                self.assertEqual(
                    gate.WORKFLOW_HASHES[name],
                    gate.digest(root / ".github/workflows" / name),
                )
        for value in (
            "api:test_module;curl external",
            "api:../../private",
            "bash:echo",
            "api:test_x\nid",
        ):
            with self.subTest(value=value), self.assertRaises(gate.GateError):
                gate.extra_selector(value)
        self.assertEqual(
            gate.extra_selector("api:test_x.Case.test_method"),
            ("api", "test_x.Case.test_method"),
        )
        runner = self.runner()
        runner.snapshot = self.root

        def version(argv: list[str], **kwargs: Any) -> str:
            runner.rows.append({"group": runner.group})
            return "Python 3.12.3" if argv[0] == "python3" else "Version: 0.76.0"

        with (
            patch.object(runner, "command", side_effect=version) as command,
            patch.object(gate, "tool_identity", return_value={}),
            patch.dict(
                gate.WORKFLOW_HASHES,
                {
                    name: gate.digest(self.root / ".github/workflows" / name)
                    for name in gate.WORKFLOWS
                },
            ),
        ):
            runner.preflight()
            self.assertEqual(runner.failures, [])
            for name in gate.WORKFLOWS:
                with self.subTest(drift=name):
                    path = self.root / ".github/workflows" / name
                    original = path.read_bytes()
                    path.write_bytes(original + b"# changed\n")
                    runner.preflight()
                    self.assertEqual(runner.failures, [f"preflight: Workflow matrix drift: {name}"])
                    path.write_bytes(original)
                    runner.failures.clear()
        command.assert_any_call(["shellcheck", "--version"], timeout=60)

    def test_axe_and_scan_database_cannot_silently_skip(self) -> None:
        with self.assertRaises(gate.GateError):
            gate.scan_database(self.out / "absent.json")
        path = self.out / "metadata.json"
        now = datetime.now(UTC)
        for delta in (-1, 1):
            path.write_text(
                json.dumps(
                    {
                        "UpdatedAt": (now - timedelta(hours=2)).isoformat(),
                        "NextUpdate": (now + timedelta(hours=delta)).isoformat(),
                    }
                )
            )
            if delta < 0:
                with self.assertRaises(gate.GateError):
                    gate.scan_database(path)
            else:
                self.assertIn("sha256", gate.scan_database(path))
        assert gate.__file__ is not None
        source = Path(gate.__file__).read_text()
        self.assertIn("if digest(axe) != AXE_SHA256:", source)
        runner = self.runner()
        with patch.dict(
            os.environ,
            {
                "ZF_SQL_SERVER": "real.invalid",
                "AZURE_TOKEN": "secret",
                "ZF_DATA": "/private/data",
            },
        ):
            self.assertNotIn("ZF_SQL_SERVER", runner.env)
            self.assertNotIn("AZURE_TOKEN", runner.env)
            self.assertNotEqual(runner.env["ZF_DATA"], "/private/data")

    def commit(self, message: str, *paths: str, root: Path | None = None) -> str:
        target = root or self.root
        for name in paths:
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {message}\n")
        subprocess.run(["git", "-C", str(target), "add", "-A"], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(target),
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                message,
            ],
            check=True,
        )
        return self.git("rev-parse", "HEAD")

    def move_main(self, *paths: str) -> str:
        """Advance origin/main from the fixture base on a side branch, then return to the PR."""
        pr = self.git("branch", "--show-current")
        self.git("switch", "-qc", "side-main", self.base)
        moved = self.commit("main moved", *paths)
        self.git("switch", "-q", pr)
        self.git("update-ref", "refs/remotes/origin/main", moved)
        return moved

    def test_skipped_groups_name_every_unselected_group_with_a_reason(self) -> None:
        selected = gate.selection(self.root, self.base, "all", [])
        self.assertNotIn("skipped", selected)
        paths = ["src/api/src/zava_forward/api/server.py"]
        groups = gate.changed_groups(paths, [])
        skipped = gate.skipped_groups(groups, [])
        self.assertEqual(set(skipped), set(gate.required_groups([])) - set(groups))
        for group in (
            "project-agents",
            "project-orchestrator",
            "project-importer",
            "image-agents",
            "image-orchestrator",
            "image-importer",
            "infra",
            "migration",
        ):
            self.assertIn(group, skipped)
            self.assertTrue(skipped[group])
        self.assertNotIn("image-api", skipped)
        self.assertNotIn("project-api", skipped)
        self.commit("api change", *paths)
        recorded = gate.selection(self.root, self.base, "changed", [])
        self.assertEqual(recorded["skipped"], skipped)
        self.assertEqual(gate.skipped_groups(gate.required_groups([]), []), {})

    def sharded_fixture(self, names: dict[str, int], *extra: str) -> None:
        for name, size in names.items():
            path = self.root / "src/api/tests" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("#" * size + "\n")
        self.commit("tests", *extra)

    def test_shard_partition_is_complete_disjoint_deterministic_and_balanced(
        self,
    ) -> None:
        sizes = {f"test_m{i}.py": 100 * (i + 1) for i in range(7)}
        self.sharded_fixture({**sizes, "scale_load.py": 50, "helper.txt": 5})
        self.assertEqual(gate.shard_count(1), 1)
        self.assertEqual(gate.shard_count(2), 3)
        self.assertEqual(gate.shard_count(8), max(gate.SHARDED_PROJECTS.values()))
        for count in (2, 3):
            parts = gate.shard_partition(self.root, "api", count)
            assert parts is not None
            flat = [module for part in parts for module in part]
            self.assertEqual(sorted(flat), sorted(name.removesuffix(".py") for name in sizes))
            self.assertEqual(len(flat), len(set(flat)))
            self.assertTrue(all(part == sorted(part) for part in parts))
            self.assertEqual(parts, gate.shard_partition(self.root, "api", count))
            loads = [sum(sizes[f"{m}.py"] for m in part) for part in parts]
            self.assertLessEqual(max(loads) - min(loads), 700)
        argv = gate.shard_argv("py", ["test_a", "test_b"])
        self.assertEqual(argv[-4:], ["-k", "test_a.*", "-k", "test_b.*"])
        self.assertEqual(argv[:7], ["py", "-m", "unittest", "discover", "-s", "tests", "-v"])

    def test_shard_partition_fails_closed_for_unrepresentable_layouts(self) -> None:
        self.sharded_fixture({"test_a.py": 10, "test_b.py": 10})
        self.assertIsNone(gate.shard_partition(self.root, "api", 3))
        for count in (1, 4):
            with self.assertRaises(gate.GateError):
                gate.shard_partition(self.root, "api", count)
        with self.assertRaises(gate.GateError):
            gate.shard_partition(self.root, "core", 2)
        self.sharded_fixture({"test_c.py": 10, "pkg/test_nested.py": 10})
        self.assertIsNone(gate.shard_partition(self.root, "api", 2))

    def test_required_checks_expand_api_shards_and_reject_invalid_policy(self) -> None:
        self.sharded_fixture({f"test_m{i}.py": 10 + i for i in range(6)})

        def receipt(**fields: Any) -> dict[str, Any]:
            return {
                "owner": "a" * 24,
                "sql": {},
                "images": {},
                "extras": [],
                "executed_groups": ["project-api", "project-core"],
                **fields,
            }

        def suites(value: dict[str, Any]) -> list[dict[str, Any]]:
            return [
                c
                for c in gate.required_checks(self.root, value)
                if c["suite"] and c["group"] == "project-api"
            ]

        self.assertEqual(len(suites(receipt())), 1)
        self.assertEqual(len(suites(receipt(test_shards={}))), 1)
        sharded = suites(receipt(test_shards={"api": 3}))
        self.assertEqual(len(sharded), 3)
        patterns = [a for check in sharded for a in check["argv"] if a.endswith(".*")]
        self.assertEqual(
            sorted(patterns),
            sorted(f"test_m{i}.*" for i in range(6)),
            "every module runs once",
        )
        for bad in ({"api": 4}, {"api": 0}, {"core": 2}, {"api": "3"}, ["api"]):
            with self.subTest(bad=bad), self.assertRaises(gate.GateError):
                gate.required_checks(self.root, receipt(test_shards=bad))
        helped = suites(receipt(test_shards={"api": 3}, shard_helpers={"api": ["dataset"]}))
        self.assertEqual(sum("dataset.*" in check["argv"] for check in helped), 1)
        for bad_helpers in ({"api": ["bad name"]}, {"core": ["x"]}, {"api": "dataset"}):
            with self.subTest(helpers=bad_helpers), self.assertRaises(gate.GateError):
                gate.required_checks(
                    self.root, receipt(test_shards={"api": 3}, shard_helpers=bad_helpers)
                )
        with self.assertRaises(gate.GateError):
            gate.required_checks(self.root, receipt(image_cache="stale"))
        self.git("rm", "-q", *[f"src/api/tests/test_m{i}.py" for i in range(2, 6)])
        self.commit("drop")
        with self.assertRaises(gate.GateError):
            gate.required_checks(self.root, receipt(test_shards={"api": 3}))

    def test_sharded_rows_keep_contract_order_when_shards_finish_out_of_order(
        self,
    ) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        runner.group = "project-api"
        recorded = {1: threading.Event(), 2: threading.Event()}

        def command(argv: list[str], *args: Any, **kwargs: Any) -> str:
            index = int(argv[-1].removesuffix(".*"))
            # Shard 2 records its row first and shard 0 last, so arrival order is reversed.
            if index < 2:
                recorded[index + 1].wait(timeout=5)
            entry = {"group": runner.group, "argv": argv, "index": index}
            with runner.row_lock:
                runner.rows.append(entry)
            runner.local.last_entry = entry
            if index > 0:
                recorded[index].set()
            return ""

        with (
            patch.object(runner, "command", side_effect=command),
            patch.object(runner, "discover_test_ids", return_value=["0.a", "1.a", "2.a"]),
            patch.object(gate, "shard_argv", side_effect=lambda py, mods: [py, f"{mods[0]}.*"]),
        ):
            runner.sharded_tests("api", "py", "src/api", [["0"], ["1"], ["2"]])
        self.assertEqual([row["index"] for row in runner.rows], [0, 1, 2])

    def test_sharded_failure_waits_for_all_shards_and_raises(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        finished: list[str] = []

        def command(argv: list[str], *args: Any, **kwargs: Any) -> str:
            runner.local.last_entry = {"argv": argv}
            if argv[-1] == "0.*":
                raise gate.GateError("shard failed")
            threading.Event().wait(0.05)
            finished.append(argv[-1])
            return ""

        with (
            patch.object(runner, "command", side_effect=command),
            patch.object(runner, "discover_test_ids", return_value=["0.a", "1.a", "2.a"]),
            patch.object(gate, "shard_argv", side_effect=lambda py, mods: [py, f"{mods[0]}.*"]),
            self.assertRaises(gate.GateError),
        ):
            runner.sharded_tests("api", "py", "src/api", [["0"], ["1"], ["2"]])
        self.assertEqual(sorted(finished), ["1.*", "2.*"])

    def _retry_runner(self, codes: list[int], name: str = "retry") -> Any:
        runner = self.runner(self.out / name)
        runner.snapshot = self.root
        runner.group = "project-api"
        calls = iter(codes)

        def command(argv: list[str], *args: Any, **kwargs: Any) -> str:
            code = next(calls)
            index = max(len(runner.rows), runner.log_seq)
            runner.log_seq = index + 1
            entry = {
                "group": runner.group,
                "argv": argv,
                "log": f"{index:04d}-project-api.log",
                "sha256": "0" * 64,
                "exit_code": code,
            }
            with runner.row_lock:
                runner.rows.append(entry)
            runner.local.last_entry = entry
            if code:
                raise gate.GateError("failed")
            return ""

        patch.object(runner, "command", side_effect=command).start()
        patch.object(runner, "discover_test_ids", return_value=["0.a"]).start()
        patch.object(gate, "shard_argv", side_effect=lambda py, mods: [py, "0.*"]).start()
        self.addCleanup(patch.stopall)
        return runner

    def test_failed_shard_is_retried_once_and_recorded(self) -> None:
        runner = self._retry_runner([1, 0])
        runner.sharded_tests("api", "py", "src/api", [["0"]])
        self.assertEqual([row["exit_code"] for row in runner.rows], [0])
        self.assertEqual([row["exit_code"] for row in runner.retries], [1])
        self.assertNotEqual(runner.retries[0]["log"], runner.rows[0]["log"])

    def test_flaky_test_class_passes_on_one_real_retry_and_record_validates(self) -> None:
        tests = self.root / "src/api/tests"
        tests.mkdir(parents=True)
        marker = self.root / "seen"
        (tests / "test_flaky.py").write_text(
            "import pathlib, unittest\n"
            f"M = pathlib.Path({str(marker)!r})\n"
            "class FlakyOnce(unittest.TestCase):\n"
            "    def test_first_run_fails(self):\n"
            "        first = not M.exists()\n"
            "        M.touch()\n"
            "        self.assertFalse(first)\n"
        )
        runner = self.runner(self.out / "real-retry")
        runner.snapshot = self.root
        runner.group = "project-api"
        with patch.object(runner, "discover_test_ids", return_value=["test_flaky.FlakyOnce.t"]):
            runner.sharded_tests("api", sys.executable, "src/api", [["test_flaky"]])
        self.assertEqual([row["exit_code"] for row in runner.rows], [0])
        self.assertEqual([row["exit_code"] for row in runner.retries], [1])
        retry = runner.retries[0]
        log = runner.out / retry["log"]
        self.assertIn("FlakyOnce", log.read_text())
        receipt = {
            "retries": runner.retries,
            "files": {retry["log"]: retry["sha256"]},
            "commands": runner.rows,
        }
        gate.validate_retries(receipt)

    def test_wall_seconds_spans_earliest_start_to_latest_finish_with_retries(self) -> None:
        rows = [
            {"started": "2026-11-23T10:00:00+00:00", "finished": "2026-11-23T10:00:30+00:00"},
            {"started": "2026-11-23T10:00:10+00:00", "finished": "2026-11-23T10:01:00.4+00:00"},
        ]
        retries = [
            {"started": "2026-11-23T10:01:00+00:00", "finished": "2026-11-23T10:02:00+00:00"}
        ]
        self.assertEqual(gate.wall_seconds(rows), 60.4)
        self.assertEqual(gate.wall_seconds([*rows, *retries]), 120.0)
        self.assertIsNone(gate.wall_seconds([{"started": "2026-11-23T10:00:00+00:00"}]))
        self.assertIsNone(gate.wall_seconds([]))

    def test_second_shard_failure_or_timeout_is_not_excused(self) -> None:
        for codes in ([1, 1], [124]):
            runner = self._retry_runner(codes, f"retry-{len(codes)}")
            with self.assertRaises(gate.GateError):
                runner.sharded_tests("api", "py", "src/api", [["0"]])
            self.assertEqual(len(runner.retries), len(codes) - 1)

    def test_validate_retries_rejects_tampered_or_forged_records(self) -> None:
        good = {
            "group": "project-api",
            "log": "0003-project-api.log",
            "sha256": "a" * 64,
            "exit_code": 1,
            "argv": ["py"],
        }
        receipt = {"retries": [good], "files": {good["log"]: good["sha256"]}, "commands": []}
        gate.validate_retries(receipt)
        for bad in (
            dict(receipt, files={good["log"]: "b" * 64}),
            dict(receipt, retries=[dict(good, exit_code=0)]),
            dict(receipt, retries=[dict(good, exit_code=124)]),
            dict(receipt, commands=[{"log": good["log"]}]),
            dict(receipt, retries=[dict(good, extra=1)]),
            dict(receipt, retries=[dict(good, sha256=None)], files={}),
            dict(receipt, retries=[dict(good, sha256="abc")], files={good["log"]: "abc"}),
            dict(receipt, files={}),
        ):
            with self.assertRaises(gate.GateError):
                gate.validate_retries(bad)

    def test_unsharded_test_ids_detect_tests_no_shard_pattern_selects(self) -> None:
        parts = [["test_a"], ["test_b", "test_c"]]
        ids = [
            "test_a.T.test_x",
            "test_c.T.test_y",
            "helper.Shared.test_z",
            "test_ab.T.t",
        ]
        self.assertEqual(
            gate.unsharded_test_ids(ids, parts), ["helper.Shared.test_z", "test_ab.T.t"]
        )
        self.assertEqual(gate.unsharded_test_ids(ids[:2], parts), [])

    def test_sharding_fails_closed_before_running_when_a_test_would_be_dropped(
        self,
    ) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        with (
            patch.object(runner, "command") as command,
            patch.object(runner, "discover_test_ids", return_value=[]),
            self.assertRaisesRegex(gate.GateError, "Sharding would drop"),
        ):
            runner.sharded_tests("api", "py", "src/api", [["0"], ["1"], ["2"]])
        command.assert_not_called()

    def test_helper_defined_tests_run_in_the_last_shard(self) -> None:
        runner = self.runner()
        runner.snapshot = self.root
        with (
            patch.object(runner, "command", side_effect=RuntimeError("stop")) as command,
            patch.object(runner, "discover_test_ids", return_value=["0.a", "helper.Shared.t"]),
            self.assertRaises(RuntimeError),
        ):
            runner.sharded_tests("api", "py", "src/api", [["0"], ["1"], ["2"]])
        argvs = [call.args[0] for call in command.call_args_list]
        self.assertEqual(sum("helper.*" in argv for argv in argvs), 1)
        self.assertIn("helper.*", next(a for a in argvs if "2.*" in a))

    def test_discovery_lists_real_ids_including_helper_defined_cases(self) -> None:
        tests = self.out / "disc/tests"
        tests.mkdir(parents=True)
        (tests / "helper.py").write_text(
            "import unittest\nclass Shared(unittest.TestCase):\n    def test_z(self): pass\n"
        )
        (tests / "test_a.py").write_text(
            "import unittest\nfrom helper import Shared\n"
            "class T(unittest.TestCase):\n    def test_x(self): pass\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", gate.DISCOVER_IDS],
            cwd=self.out / "disc",
            env={
                **os.environ,
                "PYTHONPATH": str(tests),
                "PYTHONDONTWRITEBYTECODE": "1",
            },
            capture_output=True,
            text=True,
            check=True,
        )
        ids = result.stdout.split()
        self.assertEqual(sorted(ids), ["helper.Shared.test_z", "test_a.T.test_x"])
        self.assertEqual(gate.unsharded_test_ids(ids, [["test_a"]]), ["helper.Shared.test_z"])

    def test_plan_shards_records_only_available_partitions(self) -> None:
        self.sharded_fixture({f"test_m{i}.py": 10 for i in range(5)})
        runner = self.runner()
        runner.snapshot = self.root
        runner.jobs = 1
        runner.plan_shards(["project-api"])
        self.assertEqual(runner.test_shards, {})
        runner.jobs = 2
        runner.plan_shards(["project-core"])
        self.assertEqual(runner.test_shards, {})
        runner.plan_shards(["project-api"])
        self.assertEqual(runner.test_shards, {"api": 3})

    def test_layer_cache_mode_omits_no_cache_for_every_scanned_image(self) -> None:
        receipt = {
            "extras": [],
            "image_cache": "layer",
            "images": {
                "mssql": "sha256:" + "c" * 64,
                **{
                    name: {
                        "id": "sha256:" + "d" * 64,
                        "tag": "zava-forward-"
                        + ("api" if name == "logo-0600" else name.removeprefix("image-"))
                        + ":rpi-"
                        + "a" * 24
                        + ("-logo0600" if name == "logo-0600" else ""),
                    }
                    for name in ("logo-0600", *[f"image-{p}" for p in gate.IMAGES])
                },
            },
            "owner": "a" * 24,
            "sql": {"container": "b" * 64, "port": "25432"},
        }
        builds = [
            c["argv"]
            for c in gate.required_checks(self.root, receipt)
            if c["argv"][:2] == ["docker", "build"]
        ]
        self.assertEqual(len(builds), 5)
        self.assertFalse(any("--no-cache" in argv for argv in builds))

    def test_base_relaxation_allows_only_provably_unrelated_main_moves(self) -> None:
        self.commit("pr", "src/api/src/zava_forward/api/server.py", "docs/pr.md")
        cases = {
            "docs and tracking only": (
                ("docs/other.md", ".copilot-tracking/x.json"),
                True,
            ),
            "unrelated project": (
                ("src/importer/src/zava_forward/importer/x.py",),
                True,
            ),
            "dependent project": (("src/core/src/zava_forward/core/x.py",), False),
            "same path as candidate": (
                ("src/api/src/zava_forward/api/server.py",),
                False,
            ),
            "same group as candidate": (("src/api/tests/test_other.py",), False),
            "unmapped path": (("src/trivy.yaml",), False),
            "universal group: compiled source of an unrelated project": (
                ("src/orchestrator/src/zava_forward/orchestrator/x.py",),
                False,
            ),
            "universal group: dependency manifest of an unrelated project": (
                ("src/importer/pyproject.toml",),
                False,
            ),
            "universal group: lint config": (("infra/tests/actionlint.yaml",), False),
            "tooling helper": (("tools/check_x.py",), False),
            "markdown under src": (("src/importer/README.md",), False),
            "unrelated project tests": (("src/importer/tests/test_x.py",), True),
            "workflow": ((".github/workflows/src-ci.yml",), False),
            "gate tool": (("tools/rpi-checks.py",), False),
            "mixed inert and dependent": (
                ("docs/a.md", "src/core/src/zava_forward/core/y.py"),
                False,
            ),
        }
        for label, (paths, allowed) in cases.items():
            with self.subTest(label):
                moved = self.move_main(*paths)
                try:
                    if allowed:
                        proof = gate.base_relaxation(self.root, self.base, moved, [])
                        self.assertEqual(proof["kind"], "disjoint-move")
                        self.assertEqual(set(proof["moved_paths"]), set(paths))
                    else:
                        with self.assertRaises(gate.GateError):
                            gate.base_relaxation(self.root, self.base, moved, [])
                finally:
                    self.git("branch", "-qD", "side-main")
                    self.git("update-ref", "refs/remotes/origin/main", self.base)

    def test_moved_path_blocker_reasons_for_universal_tooling_markdown_and_docs_only(
        self,
    ) -> None:
        pr_paths = {"src/api/src/zava_forward/api/server.py"}
        api = set(gate.changed_groups(sorted(pr_paths), []))
        docs_only = set(gate.changed_groups(["docs/pr.md"], []))
        self.assertEqual(docs_only, {"preflight", "namespace", "static"})
        self.assertEqual(gate.moved_path_blocker("docs/x.md", pr_paths, api, []), "")
        self.assertIn(
            "also changed",
            gate.moved_path_blocker("docs/pr.md", pr_paths | {"docs/pr.md"}, api, []),
        )
        for path in (
            "src/README.md",
            "src/api/tests/README.md",
            "src/importer/src/x/NOTES.md",
        ):
            self.assertIn("markdown", gate.moved_path_blocker(path, pr_paths, api, []))
        self.assertIn(
            "preflight, namespace or static",
            gate.moved_path_blocker(
                "src/core/src/zava_forward/core/x.py", set(), {"project-agents"}, []
            ),
        )
        with patch.object(gate, "changed_groups", return_value=["preflight", "static", "tooling"]):
            self.assertIn("tooling", gate.moved_path_blocker("tools/x.py", pr_paths, api, []))
        self.assertIn(
            "extra",
            gate.moved_path_blocker("src/importer/tests/test_x.py", pr_paths, api, ["api:test_x"]),
        )
        # A docs-only candidate ran no project group, so no non-inert move is provably unrelated.
        for path in (
            "src/importer/tests/test_x.py",
            "src/importer/src/zava_forward/x.py",
        ):
            self.assertTrue(gate.moved_path_blocker(path, {"docs/pr.md"}, docs_only, []))
        self.assertEqual(
            gate.moved_path_blocker("src/importer/tests/test_x.py", pr_paths, api, []),
            "",
        )

    def test_base_relaxation_rejects_stale_or_diverged_bases(self) -> None:
        self.commit("pr", "docs/pr.md")
        head = self.git("rev-parse", "HEAD")
        moved = self.move_main("docs/other.md")
        # The supplied base must be the live origin/main, and the receipt base an ancestor of it.
        with self.assertRaises(gate.GateError):
            gate.base_relaxation(self.root, self.base, self.base, [])
        with self.assertRaises(gate.GateError):
            gate.base_relaxation(self.root, head, moved, [])
        with self.assertRaises(gate.GateError):
            gate.base_relaxation(self.root, moved, moved, [])
        self.assertEqual(gate.base_relaxation(self.root, self.base, moved, [])["to"], moved)

    def test_base_relaxation_accepts_main_advanced_along_the_gated_stack(self) -> None:
        first = self.commit("first", "src/api/src/zava_forward/api/a.py")
        self.commit("second", "src/api/src/zava_forward/api/b.py")
        self.git("update-ref", "refs/remotes/origin/main", first)
        proof = gate.base_relaxation(self.root, self.base, first, [])
        self.assertEqual(proof["kind"], "gated-ancestor")
        identity = gate.clean_identity(self.root, first, reviewed_base=self.base)
        self.assertEqual(identity["base"], self.base)
        self.assertEqual(identity["merge_base"], self.base)

    def test_relaxed_identity_still_fails_closed_when_main_moved_elsewhere(
        self,
    ) -> None:
        self.commit("pr", "docs/pr.md")
        moved = self.move_main("docs/other.md")
        with self.assertRaises(gate.GateError):
            gate.clean_identity(self.root, moved)
        identity = gate.clean_identity(self.root, moved, reviewed_base=self.base)
        self.assertEqual(identity["base"], self.base)
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        with self.assertRaises(gate.GateError):
            gate.clean_identity(self.root, moved, reviewed_base=self.base)

    def relaxed_receipt(self, scope: str, stack: list[str] | None = None) -> Path:
        folder = self.out / (scope if stack is None else f"{scope}-stack")
        folder.mkdir()
        path = folder / "receipt.json"
        gate.atomic_json(
            path,
            {
                "schema": 4,
                "status": "passed",
                "scope": scope,
                "selection": gate.selection(
                    self.root, self.base, "all" if scope == "full" else "changed", []
                ),
                "extras": [],
                "identity": gate.clean_identity(self.root, self.base),
                "stack": stack or [],
                "tools": {},
            },
        )
        (folder / "receipt.sha256").write_text(gate.digest(path))
        return path

    def test_exact_base_option_never_relaxes(self) -> None:
        self.commit("pr", "docs/pr.md")
        for scope in ("partial", "full"):
            with self.subTest(scope=scope):
                receipt = self.relaxed_receipt(scope)
                moved = self.move_main("support/other.md")
                with patch.object(gate, "base_relaxation") as relax:
                    with self.assertRaises(gate.GateError):
                        gate.validate_receipt(self.root, receipt, moved, relax_base=False)
                    relax.assert_not_called()
                with (
                    patch.object(
                        gate, "tool_identity", side_effect=gate.GateError("reached identity")
                    ),
                    self.assertRaisesRegex(gate.GateError, "reached identity"),
                ):
                    gate.validate_receipt(self.root, receipt, moved)
                self.git("branch", "-qD", "side-main")
                self.git("update-ref", "refs/remotes/origin/main", self.base)

    def test_full_receipt_survives_only_inert_main_moves(self) -> None:
        self.commit("pr", "src/api/src/zava_forward/api/server.py")
        full = self.relaxed_receipt("full")
        cases = {
            "unread paths": (("support/x.md", ".copilot-tracking/x.json"), True),
            "rubric score files": (
                (".github/rubric/scores/latest.json", ".github/rubric/scores/badge.svg"),
                True,
            ),
            "rubric scripts": ((".github/rubric/scripts/prepare.py",), False),
            "docs markdown read by link test": (("docs/other.md",), False),
            "root README read by tests": (("README.md",), False),
            "infra README read by tests": (("infra/README.md",), False),
            "docs data file": (("docs/architecture/x.json",), False),
            "docs binary scanned by repo-wide checks": (("docs/presentations/x.pptx",), False),
            "unrelated project code": (("src/importer/src/zava_forward/importer/x.py",), False),
            "unrelated project tests": (("src/importer/tests/test_x.py",), False),
            "markdown under src": (("src/importer/README.md",), False),
            "gate tool": (("tools/rpi-checks.py",), False),
            "image definition": (("src/api/Dockerfile",), False),
            "mixed docs and code": (("docs/a.md", "src/core/src/zava_forward/core/y.py"), False),
        }
        for label, (paths, allowed) in cases.items():
            with self.subTest(label):
                moved = self.move_main(*paths)
                try:
                    if allowed:
                        with (
                            patch.object(
                                gate,
                                "tool_identity",
                                side_effect=gate.GateError("reached identity"),
                            ),
                            self.assertRaisesRegex(gate.GateError, "reached identity"),
                        ):
                            gate.validate_receipt(self.root, full, moved)
                        proof = gate.base_relaxation(
                            self.root, self.base, moved, [], inert_only=True
                        )
                        self.assertEqual(proof["kind"], "disjoint-move")
                    else:
                        with self.assertRaisesRegex(gate.GateError, "Base moved on"):
                            gate.validate_receipt(self.root, full, moved)
                finally:
                    self.git("branch", "-qD", "side-main")
                    self.git("update-ref", "refs/remotes/origin/main", self.base)

    def test_full_receipt_judges_the_net_main_move(self) -> None:
        self.commit("pr", "src/api/src/zava_forward/api/server.py")
        full = self.relaxed_receipt("full")
        pr = self.git("branch", "--show-current")
        self.git("switch", "-qc", "side-main", self.base)
        try:
            self.commit("add", "support/a.md", "src/importer/src/zava_forward/importer/x.py")
            self.git("rm", "-q", "src/importer/src/zava_forward/importer/x.py")
            self.git(
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "-qm",
                "drop code",
            )
            nets_inert = self.git("rev-parse", "HEAD")
            (self.root / "src/importer/src/zava_forward/importer").mkdir(parents=True)
            self.git("mv", "support/a.md", "src/importer/src/zava_forward/importer/y.py")
            self.git(
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.test",
                "commit",
                "-qm",
                "rename into code",
            )
            renamed = self.git("rev-parse", "HEAD")
            self.git("switch", "-q", pr)
            self.git("update-ref", "refs/remotes/origin/main", nets_inert)
            proof = gate.base_relaxation(self.root, self.base, nets_inert, [], inert_only=True)
            self.assertEqual(proof["moved_paths"], ["support/a.md"])
            self.git("update-ref", "refs/remotes/origin/main", renamed)
            with self.assertRaisesRegex(gate.GateError, "Base moved on .*importer/y.py"):
                gate.validate_receipt(self.root, full, renamed)
        finally:
            self.git("switch", "-q", pr)
            self.git("branch", "-qD", "side-main")
            self.git("update-ref", "refs/remotes/origin/main", self.base)

    def test_verify_reports_docs_only_relaxation_for_full_receipt(self) -> None:
        self.commit("pr", "src/api/src/zava_forward/api/server.py")
        moved = self.move_main("support/other.md")
        proof = gate.base_relaxation(self.root, self.base, moved, [], inert_only=True)
        receipt = {
            "scope": "full",
            "identity": {"head": self.base, "base": self.base},
            "base_relaxation": proof,
        }
        path = self.out / "receipt.json"
        gate.atomic_json(path, {"scope": "full"})
        out = io.StringIO()
        with (
            patch.object(gate, "validate_receipt", return_value=receipt),
            patch.object(gate, "require_fresh_images"),
            redirect_stdout(out),
        ):
            gate.verify(self.root, path, moved)
        self.assertIn("VERIFIED full local gate", out.getvalue())
        self.assertIn("BASE RELAXED (disjoint-move)", out.getvalue())
        self.assertIn("1 path(s)", out.getvalue())

    def test_relaxed_receipt_passes_selection_and_identity_but_not_tampering(
        self,
    ) -> None:
        self.commit("pr", "src/api/src/zava_forward/api/server.py")
        partial = self.relaxed_receipt("partial")
        moved = self.move_main("src/importer/tests/test_x.py")
        with (
            patch.object(gate, "tool_identity", side_effect=gate.GateError("reached identity")),
            self.assertRaisesRegex(gate.GateError, "reached identity"),
        ):
            gate.validate_receipt(self.root, partial, moved)
        proof = gate.base_relaxation(self.root, self.base, moved, [])
        self.assertEqual(proof["kind"], "disjoint-move")
        self.assertEqual(
            gate.selection(self.root, self.base, "changed", []),
            json.loads(partial.read_text())["selection"],
        )
        # A moved path the candidate's groups cover must stop validation before tool identity.
        self.git("branch", "-qD", "side-main")
        self.git("update-ref", "refs/remotes/origin/main", self.base)
        covered = self.move_main("src/api/tests/test_other.py")
        with (
            patch.object(gate, "tool_identity", side_effect=gate.GateError("reached identity")),
            self.assertRaisesRegex(gate.GateError, "Base moved on"),
        ):
            gate.validate_receipt(self.root, partial, covered)

    def test_real_validate_receipt_checks_stack_heads_against_the_receipt_base(
        self,
    ) -> None:
        first = self.commit("first", "docs/a.md")
        second = self.commit("second", "docs/b.md")
        third = self.commit("third", "docs/c.md")
        for stack, message in (
            ([first, second, third], "reached identity"),
            ([first, second], "last stack head"),
            ([second, first, third], "ordered by ancestry"),
        ):
            with self.subTest(stack=stack):
                receipt = self.relaxed_receipt("partial", stack)
                with (
                    patch.object(
                        gate,
                        "tool_identity",
                        side_effect=gate.GateError("reached identity"),
                    ),
                    self.assertRaisesRegex(gate.GateError, message),
                ):
                    gate.validate_receipt(self.root, receipt, self.base)
                receipt.parent.joinpath("receipt.json").unlink()
                receipt.parent.joinpath("receipt.sha256").unlink()
                receipt.parent.rmdir()

    def test_stack_member_must_be_gated_and_an_ancestor_of_the_verified_head(
        self,
    ) -> None:
        first = self.commit("first", "docs/a.md")
        second = self.commit("second", "docs/b.md")
        head = self.commit("third", "docs/c.md")
        other = self.move_main("docs/other.md")
        receipt = {"stack": [first, second, head, other], "identity": {"head": head}}
        for member in (first, second, head):
            gate.check_stack_member(self.root, receipt, member)
        # Ungated commit, and a recorded head that is not an ancestor of the verified HEAD.
        for member in (self.base, other):
            with self.subTest(member=member), self.assertRaises(gate.GateError):
                gate.check_stack_member(self.root, receipt, member)
        with self.assertRaisesRegex(gate.GateError, "ancestor"):
            gate.check_stack_member(self.root, receipt, other)

    def test_full_scope_receipts_require_fresh_images_across_the_resume_chain(
        self,
    ) -> None:
        def write(name: str, cache: str, resume: Path | None = None) -> Path:
            path = self.out / f"{name}.json"
            path.write_text(
                json.dumps(
                    {
                        "image_cache": cache,
                        "resume": {"path": str(resume)} if resume else None,
                    }
                )
            )
            return path

        fresh, layer = write("fresh", "fresh"), write("layer", "layer")
        gate.require_fresh_images(fresh)
        gate.require_fresh_images(write("child", "fresh", fresh))
        for bad in (
            layer,
            write("child-of-layer", "fresh", layer),
            write("layer-child", "layer", fresh),
        ):
            with (
                self.subTest(bad=bad.name),
                self.assertRaisesRegex(gate.GateError, "fresh"),
            ):
                gate.require_fresh_images(bad)
        legacy = self.out / "legacy.json"
        legacy.write_text(json.dumps({"resume": None}))
        gate.require_fresh_images(legacy)

    def test_stack_heads_must_be_ordered_distinct_and_end_at_head(self) -> None:
        first = self.commit("first", "docs/a.md")
        second = self.commit("second", "docs/b.md")
        third = self.commit("third", "docs/c.md")
        self.assertEqual(
            gate.validate_stack(self.root, self.base, [first, second, third]),
            [first, second, third],
        )
        self.assertEqual(gate.validate_stack(self.root, self.base, [third]), [third])
        for bad in ([], [first, second], [second, first, third], [first, first, third]):
            with self.subTest(bad=bad), self.assertRaises(gate.GateError):
                gate.validate_stack(self.root, self.base, bad)
        with self.assertRaises(gate.GateError):
            gate.validate_stack(self.root, first, [first, third])

    def test_verify_requires_stack_member_and_reports_relaxation(self) -> None:
        first = self.commit("first", "docs/a.md")
        head = self.commit("second", "docs/b.md")
        receipt = {
            "scope": "partial",
            "stack": [first, head],
            "identity": {"head": head, "base": self.base},
            "base_relaxation": {
                "kind": "disjoint-move",
                "from": "o",
                "to": "n",
                "moved_paths": ["x"],
            },
        }
        path = self.out / "receipt.json"
        gate.atomic_json(path, {"scope": "partial"})
        out = io.StringIO()
        with (
            patch.object(gate, "validate_receipt", return_value=receipt),
            redirect_stdout(out),
            self.assertRaises(gate.GateError),
        ):
            gate.verify(
                self.root,
                path,
                self.base,
                required_scope="partial",
                stack_member=self.base,
            )
        with (
            patch.object(gate, "validate_receipt", return_value=receipt),
            redirect_stdout(out),
        ):
            gate.verify(self.root, path, self.base, required_scope="partial", stack_member=first)
        self.assertIn("BASE RELAXED (disjoint-move)", out.getvalue())

    def test_verify_rejects_full_scope_receipt_built_with_layer_cache(self) -> None:
        path = self.out / "receipt.json"
        gate.atomic_json(path, {"scope": "full", "image_cache": "layer", "resume": None})
        receipt = {"scope": "full", "identity": {"head": "h", "base": "b"}}
        with (
            patch.object(gate, "validate_receipt", return_value=receipt),
            self.assertRaisesRegex(gate.GateError, "fresh"),
        ):
            gate.verify(self.root, path, self.base)


class PreflightTests(unittest.TestCase):
    def test_malformed_selector_is_rejected_before_any_run(self) -> None:
        with (
            patch.object(gate.subprocess, "run") as run,
            self.assertRaisesRegex(gate.GateError, "reviewed PROJECT"),
        ):
            gate.preflight(Path("."), ["api:test_ok", "api;rm -rf /"])
        run.assert_not_called()

    def test_untracked_module_is_rejected(self) -> None:
        with (
            patch.object(gate, "git", return_value=""),
            self.assertRaisesRegex(gate.GateError, "not a tracked test module"),
        ):
            gate.preflight_unit(Path("."), "core:test_missing_module")

    def run_with(self, output: str, code: int = 0) -> None:
        done = subprocess.CompletedProcess([], code, stdout="", stderr=output)
        with (
            patch.object(gate, "git", return_value="x"),
            patch.object(gate.subprocess, "run", return_value=done),
            redirect_stdout(io.StringIO()),
        ):
            gate.preflight_unit(Path("."), "core:test_a")

    def test_zero_tests_skips_and_failures_fail_closed(self) -> None:
        for output, code, message in (
            ("Ran 0 tests in 0.0s\n\nNO TESTS RAN\n", 5, "failed"),
            ("Ran 0 tests in 0.0s\n\nOK\n", 0, "zero tests"),
            ("Ran 2 tests in 0.0s\n\nOK (skipped=1)\n", 0, "skipped"),
        ):
            with self.subTest(output=output), self.assertRaisesRegex(gate.GateError, message):
                self.run_with(output, code)

    def test_pass_is_labelled_as_non_receipt_feedback(self) -> None:
        done = subprocess.CompletedProcess([], 0, stdout="", stderr="Ran 1 test in 0.0s\n\nOK\n")
        out = io.StringIO()
        with (
            patch.object(gate, "git", return_value="x"),
            patch.object(gate.subprocess, "run", return_value=done),
            redirect_stdout(out),
        ):
            gate.preflight(Path("."), ["core:test_a"])
        self.assertIn("not a receipt", out.getvalue())

    def test_preflight_dedupes_runs_all_and_reports_every_failure(self) -> None:
        def fake(root: Path, value: str) -> None:
            if value != "core:test_a":
                raise gate.GateError(f"Preflight selector {value} failed")

        out = io.StringIO()
        with (
            patch.object(gate, "preflight_unit", side_effect=fake) as unit,
            redirect_stdout(out),
            self.assertRaisesRegex(gate.GateError, "failed for: api:test_b, api:test_c"),
        ):
            gate.preflight(
                Path("."), ["core:test_a", "api:test_b", "core:test_a", "api:test_c", "api:test_b"]
            )
        self.assertEqual(unit.call_count, 3)
        text = out.getvalue()
        self.assertIn("PASS", text)
        self.assertIn("FAIL", text)
        self.assertIn("total", text)
        self.assertNotIn("Preflight passed", text)

    def test_preflight_needs_neither_base_nor_output(self) -> None:
        with (
            patch.object(sys, "argv", ["rpi-checks.py", "--preflight", "core:test_a"]),
            patch.object(gate, "preflight") as run,
        ):
            self.assertEqual(gate.main(), 0)
        run.assert_called_once()

    def test_preflight_rejects_gate_only_options_instead_of_ignoring_them(self) -> None:
        for extra in (
            ["--extra-test", "core:test_b"],
            ["--base", "abc"],
            ["--out", "/tmp/x"],
            ["--jobs", "2"],
            ["--fresh-images"],
        ):
            argv = ["rpi-checks.py", "--preflight", "core:test_a", *extra]
            with (
                self.subTest(extra=extra),
                patch.object(sys, "argv", argv),
                patch.object(gate, "preflight") as run,
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(gate.main(), 1)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
