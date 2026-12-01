"""Unit tests for tools/ci-mssql-parallel.py."""

from __future__ import annotations

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    "ci_mssql_parallel", Path(__file__).parent / "ci-mssql-parallel.py"
)
assert SPEC and SPEC.loader
mod = sys.modules[SPEC.name] = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class ParallelShardingTests(unittest.TestCase):
    def test_expand_selectors_splits_module_classes_and_preserves_counts(self) -> None:
        fake = types.ModuleType("fake_sql_suite")

        class AlphaTests(unittest.TestCase):
            def test_one(self) -> None:
                pass

            def test_two(self) -> None:
                pass

        class BetaTests(unittest.TestCase):
            def test_three(self) -> None:
                pass

        AlphaTests.__module__ = "fake_sql_suite"
        BetaTests.__module__ = "fake_sql_suite"
        fake.AlphaTests = AlphaTests  # type: ignore[attr-defined]
        fake.BetaTests = BetaTests  # type: ignore[attr-defined]

        with mock.patch.dict(sys.modules, {"fake_sql_suite": fake}):
            items = mod.expand_selectors(["fake_sql_suite"])
        self.assertEqual(
            [(item.selector, item.count) for item in items],
            [("fake_sql_suite.AlphaTests", 2), ("fake_sql_suite.BetaTests", 1)],
        )

    def test_split_items_balances_weights_without_dropping_suites(self) -> None:
        items = [
            mod.SuiteItem("s.Big", 78, 78),
            mod.SuiteItem("s.MedA", 26, 26),
            mod.SuiteItem("s.MedB", 25, 25),
            mod.SuiteItem("s.MedC", 24, 48),
            mod.SuiteItem("s.Ledger", 2, 16),
            mod.SuiteItem("s.Small", 10, 10),
        ]
        buckets = mod.split_items(items, 4)
        self.assertEqual(len(buckets), 4)
        flattened = sorted(item.selector for bucket in buckets for item in bucket)
        self.assertEqual(flattened, sorted(item.selector for item in items))
        self.assertEqual(
            sum(item.count for bucket in buckets for item in bucket),
            sum(item.count for item in items),
        )

    def test_prepare_databases_refuses_non_local_sql_server(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "Refusing parallel test database setup"):
            mod.prepare_databases(
                2, {"ZF_SQL_SERVER": "sql-cutover-test-rzsrg.database.windows.net"}
            )

    def test_main_fails_when_worker_ran_count_mismatches_expected(self) -> None:
        items = [mod.SuiteItem("pkg.Alpha", 3, 3), mod.SuiteItem("pkg.Beta", 2, 2)]
        bad_worker = mod.WorkerResult(
            worker=1,
            selectors=("pkg.Alpha",),
            expected_count=3,
            ran_count=2,
            returncode=0,
            elapsed_s=0.1,
            output="Ran 2 tests in 0.100s\n\nOK\n",
        )
        ok_worker = mod.WorkerResult(
            worker=2,
            selectors=("pkg.Beta",),
            expected_count=2,
            ran_count=2,
            returncode=0,
            elapsed_s=0.1,
            output="Ran 2 tests in 0.100s\n\nOK\n",
        )
        with (
            mock.patch.object(mod, "expand_selectors", return_value=items),
            mock.patch.object(
                mod,
                "prepare_databases",
                return_value=[
                    ("zf_ci_store_1", "zf_ci_assistants_1"),
                    ("zf_ci_store_2", "zf_ci_assistants_2"),
                ],
            ),
            mock.patch.object(mod, "_run_worker", side_effect=[bad_worker, ok_worker]),
        ):
            self.assertEqual(mod.main(["--workers", "2", "pkg"]), 1)


if __name__ == "__main__":
    unittest.main()
