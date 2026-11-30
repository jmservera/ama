#!/usr/bin/env python3
"""Run SQL Server unittest suites concurrently across isolated databases.

Each worker receives its own store and assistant databases on the disposable
local SQL Server container, eliminating cross-worker lock and table-drop
contention while preserving exact test discovery and failure reporting.
"""

from __future__ import annotations

import argparse
import importlib
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

LOCAL_SERVERS = frozenset({"localhost", "127.0.0.1", "sql"})
RAN_RE = re.compile(r"^Ran (\d+) tests? in ([0-9.]+)s$", re.MULTILINE)
HEAVY_MULTIPLIERS: dict[str, int] = {
    "test_assistants.MssqlLedgerTests": 8,
    "test_mssqlstore.MssqlLedgerMigration": 4,
    "test_assistants.MssqlApiTests": 3,
    "test_assistants.MssqlDurabilityTests": 5,
    "test_resident_aoai_sql.AccountingSqlTests": 2,
}


@dataclass(frozen=True)
class SuiteItem:
    selector: str
    count: int
    weight: int


@dataclass(frozen=True)
class WorkerResult:
    worker: int
    selectors: tuple[str, ...]
    expected_count: int
    ran_count: int | None
    returncode: int
    elapsed_s: float
    output: str


def _iter_cases(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    cases: list[unittest.TestCase] = []
    for entry in suite:
        if isinstance(entry, unittest.TestSuite):
            cases.extend(_iter_cases(entry))
        else:
            cases.append(entry)
    return cases


def _ensure_no_load_failures(selector: str, suite: unittest.TestSuite) -> None:
    for case in _iter_cases(suite):
        if type(case).__name__ == "_FailedTest":
            err = getattr(case, "_exception", None)
            raise RuntimeError(f"Failed to load {selector}: {err or case.id()}")


def weight_for(selector: str, count: int) -> int:
    return max(count, 1) * HEAVY_MULTIPLIERS.get(selector, 1)


def expand_selectors(
    selectors: list[str], loader: unittest.TestLoader | None = None
) -> list[SuiteItem]:
    active_loader = loader or unittest.defaultTestLoader
    items: list[SuiteItem] = []
    for selector in selectors:
        suite = active_loader.loadTestsFromName(selector)
        _ensure_no_load_failures(selector, suite)
        expected = suite.countTestCases()
        if expected <= 0:
            raise RuntimeError(f"Selector {selector!r} matched 0 tests.")
        if "." not in selector:
            module = importlib.import_module(selector)
            expanded: list[SuiteItem] = []
            for name in sorted(dir(module)):
                obj = getattr(module, name)
                if (
                    isinstance(obj, type)
                    and issubclass(obj, unittest.TestCase)
                    and obj.__module__ == module.__name__
                ):
                    cls_suite = active_loader.loadTestsFromTestCase(obj)
                    _ensure_no_load_failures(f"{selector}.{name}", cls_suite)
                    cls_count = cls_suite.countTestCases()
                    if cls_count > 0:
                        cls_sel = f"{selector}.{name}"
                        expanded.append(
                            SuiteItem(cls_sel, cls_count, weight_for(cls_sel, cls_count))
                        )
            expanded_total = sum(item.count for item in expanded)
            if expanded_total != expected:
                raise RuntimeError(
                    f"Expanded count for {selector} ({expanded_total}) != module count ({expected})"
                )
            items.extend(expanded)
        else:
            items.append(SuiteItem(selector, expected, weight_for(selector, expected)))
    return items


def split_items(items: list[SuiteItem], workers: int) -> list[list[SuiteItem]]:
    if workers < 1:
        raise ValueError("workers must be >= 1")
    bucket_count = min(workers, max(len(items), 1))
    buckets: list[list[SuiteItem]] = [[] for _ in range(bucket_count)]
    loads = [0] * bucket_count
    ordered = sorted(items, key=lambda item: (-item.weight, -item.count, item.selector))
    for item in ordered:
        target = loads.index(min(loads))
        buckets[target].append(item)
        loads[target] += item.weight
    return [bucket for bucket in buckets if bucket]


def prepare_databases(worker_count: int, env: dict[str, str]) -> list[tuple[str, str]]:
    server = env.get("ZF_SQL_SERVER", "")
    if server not in LOCAL_SERVERS:
        raise RuntimeError(
            f"Refusing parallel test database setup on non-local ZF_SQL_SERVER={server!r}."
        )
    mssql_mod = importlib.import_module("zava_forward.core.mssqlstore")
    conn_cls = mssql_mod._Conn
    conn_str_fn = mssql_mod.connection_string

    master_env = {**env, "ZF_SQL_DATABASE": "master"}
    pairs = [
        (f"zf_ci_store_{idx}", f"zf_ci_assistants_{idx}") for idx in range(1, worker_count + 1)
    ]
    last_error: Exception | None = None
    for _attempt in range(30):
        try:
            conn = conn_cls(conn_str_fn(master_env))
            try:
                for store_db, assist_db in pairs:
                    for db_name in (store_db, assist_db):
                        if not re.fullmatch(r"\w+", db_name):
                            raise ValueError(f"Invalid database identifier: {db_name}")
                        conn.execute(f"IF DB_ID(N'{db_name}') IS NULL CREATE DATABASE [{db_name}]")
            finally:
                conn.close()
            return pairs
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"Disposable SQL Server did not become ready: {last_error}")


def parse_ran_count(output: str) -> int | None:
    matches = RAN_RE.findall(output)
    if not matches:
        return None
    return int(matches[-1][0])


def _run_worker(
    worker: int,
    bucket: list[SuiteItem],
    dbs: tuple[str, str],
    base_env: dict[str, str],
) -> WorkerResult:
    selectors = tuple(item.selector for item in bucket)
    expected = sum(item.count for item in bucket)
    store_db, assist_db = dbs
    with tempfile.TemporaryDirectory(prefix=f"mssql-worker-{worker}-") as scratch:
        state_dir = Path(scratch) / "state"
        tmp_dir = Path(scratch) / "tmp"
        state_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        env = {
            **base_env,
            "ZF_SQL_DATABASE": store_db,
            "ZF_ASSISTANTS_TEST_DB": assist_db,
            "ZF_STATE": str(state_dir),
            "TMPDIR": str(tmp_dir),
        }
        start = time.monotonic()
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", *selectors],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
            check=False,
        )
        elapsed = round(time.monotonic() - start, 2)
    return WorkerResult(
        worker=worker,
        selectors=selectors,
        expected_count=expected,
        ran_count=parse_ran_count(proc.stdout),
        returncode=proc.returncode,
        elapsed_s=elapsed,
        output=proc.stdout,
    )


def _configure_import_paths(env: dict[str, str]) -> dict[str, str]:
    cwd = Path.cwd()
    parts = [str(cwd), str(cwd / "src"), str(cwd / "tests")]
    raw = env.get("PYTHONPATH", "")
    if raw:
        parts.extend(part for part in raw.split(os.pathsep) if part)
    deduped: list[str] = []
    for part in parts:
        resolved = str(Path(part).resolve())
        if resolved not in deduped:
            deduped.append(resolved)
            if resolved not in sys.path:
                sys.path.insert(0, resolved)
    updated = dict(env)
    updated["PYTHONPATH"] = os.pathsep.join(deduped)
    return updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("selectors", nargs="+")
    args = parser.parse_args(argv)

    env = _configure_import_paths(dict(os.environ))
    items = expand_selectors(list(args.selectors))
    total_expected = sum(item.count for item in items)
    buckets = split_items(items, args.workers)
    db_pairs = prepare_databases(len(buckets), env)

    print(
        f"Running {total_expected} SQL tests across {len(buckets)} parallel workers...",
        flush=True,
    )
    overall_start = time.monotonic()
    with ThreadPoolExecutor(max_workers=len(buckets)) as pool:
        futures = [
            pool.submit(_run_worker, idx + 1, bucket, db_pairs[idx], env)
            for idx, bucket in enumerate(buckets)
        ]
        results = [future.result() for future in futures]
    overall_elapsed = round(time.monotonic() - overall_start, 2)

    failed = False
    total_ran = 0
    for res in results:
        status = "OK" if res.returncode == 0 and res.ran_count == res.expected_count else "FAIL"
        print(
            f"\n=== Worker {res.worker}/{len(results)} [{status}] "
            f"expected={res.expected_count} ran={res.ran_count} "
            f"elapsed={res.elapsed_s}s classes={len(res.selectors)} ===",
            flush=True,
        )
        sys.stdout.write(res.output)
        if not res.output.endswith("\n"):
            sys.stdout.write("\n")
        sys.stdout.flush()
        if res.returncode != 0 or res.ran_count != res.expected_count:
            failed = True
        if res.ran_count is not None:
            total_ran += res.ran_count

    print(
        f"\nParallel SQL summary: ran {total_ran}/{total_expected} tests "
        f"across {len(results)} workers in {overall_elapsed}s.",
        flush=True,
    )
    if failed or total_ran != total_expected:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
