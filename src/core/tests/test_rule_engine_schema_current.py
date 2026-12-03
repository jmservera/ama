"""The alert engine must not queue on the SQL write lock when its schema exists (issue #2736)."""

from __future__ import annotations

import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from zava_forward.core import rule_engine

TABLES = rule_engine.TABLES


class LockBusy(Exception):
    pass


class FakeSql:
    dialect = "mssql"

    def __init__(self, *, ledger: bool, tables: dict[str, str], triggers: set[str]) -> None:
        self.ledger = ledger
        self.tables = tables
        self.triggers = triggers
        self.writes: list[str] = []

    def all(self, sql: str, args: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        if "FROM sys.tables" in sql and "ledger_type_desc" in sql and "WHERE" not in sql:
            return [{"name": n, "ledger_type_desc": k} for n, k in self.tables.items()]
        if "FROM sys.triggers" in sql:
            return [{"name": n} for n in self.triggers]
        if "WHERE name=?" in sql:
            return [{"ledger_type_desc": self.tables[args[0]]}]
        raise AssertionError(sql)

    def run(self, sql: str, args: tuple[Any, ...] = ()) -> None:
        self.writes.append(sql)


class FakeRules:
    def __init__(self, busy: bool) -> None:
        self.busy = busy
        self.transactions = 0

    @contextmanager
    def transaction(self) -> Iterator[None]:
        self.transactions += 1
        if self.busy:
            raise LockBusy("could not take the write lock")
        yield


class FakeLaw:
    def __init__(self, sql: FakeSql, busy: bool = True) -> None:
        self.sql = sql
        self.rules = FakeRules(busy)


def ledger_sql(kind: str = "APPEND_ONLY_LEDGER_TABLE") -> FakeSql:
    return FakeSql(ledger=True, tables={t: kind for t in TABLES}, triggers=set())


def trigger_sql() -> FakeSql:
    return FakeSql(
        ledger=False,
        tables={t: "NON_LEDGER_TABLE" for t in TABLES},
        triggers={f"{t}_append_only" for t in TABLES},
    )


class SchemaCurrentTests(unittest.TestCase):
    def test_current_schema_builds_without_the_write_lock(self) -> None:
        for sql in (ledger_sql(), trigger_sql()):
            law = FakeLaw(sql, busy=True)
            rule_engine.RuleEngine(law)
            self.assertEqual(law.rules.transactions, 0)
            self.assertEqual(sql.writes, [])

    def test_missing_table_guard_or_wrong_ledger_kind_still_takes_the_locked_path(self) -> None:
        missing = trigger_sql()
        del missing.tables["reg_alert"]
        no_trigger = trigger_sql()
        no_trigger.triggers.discard("reg_check_append_only")
        for sql in (missing, no_trigger, ledger_sql("UPDATABLE_LEDGER_TABLE")):
            law = FakeLaw(sql, busy=True)
            with self.assertRaises(LockBusy):
                rule_engine.RuleEngine(law)
            self.assertEqual(law.rules.transactions, 1)

    def test_a_failed_schema_read_is_not_hidden(self) -> None:
        sql = ledger_sql()

        def broken(*_: Any, **__: Any) -> list[dict[str, Any]]:
            raise RuntimeError("sql down")

        sql.all = broken  # type: ignore[method-assign]
        with self.assertRaises(RuntimeError):
            rule_engine.RuleEngine(FakeLaw(sql))


if __name__ == "__main__":
    unittest.main()
