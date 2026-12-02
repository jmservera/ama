"""Issue 2708: a statement with unread results must not break the next one on the shared link."""

import unittest
from typing import Any

from zava_forward.core.mssqlstore import _BUSY, _Conn, is_link_busy


class DriverError(Exception):
    pass


class Cursor:
    def __init__(self, link: "Link") -> None:
        self.link, self.rowcount, self.closed = link, 1, False
        self.description: tuple[tuple[str]] | None = None

    def execute(self, sql: str, args: Any = ()) -> None:
        self.link.statements.append(sql)
        if self.link.unread and not sql.startswith("UNREAD"):
            if self.link.busy_left > 0:
                self.link.busy_left -= 1
                raise DriverError(_BUSY)
        if sql.startswith("UNREAD"):
            self.link.unread = self.link.pending = 2
        if sql.startswith("SELECT"):
            self.description = (("n",),)

    def fetchall(self) -> list[tuple[int]]:
        return [(1,), (2,), (3,)]

    def nextset(self) -> bool:
        if self.link.pending > 0:
            self.link.pending -= 1
            self.link.unread = self.link.pending
            return True
        return False

    def close(self) -> None:
        self.closed = True


class Link:
    Error = DriverError

    def __init__(self, busy_left: int = 0) -> None:
        self.statements: list[str] = []
        self.unread = self.pending = 0
        self.busy_left = busy_left

    def cursor(self) -> Cursor:
        return Cursor(self)


def conn(link: Link) -> Any:
    c: Any = _Conn.__new__(_Conn)
    c.driver, c.raw, c.in_tran, c.attrs = link, link, False, {}
    c.startup_retries, c.conn_str = 0, ""
    return c


class BusyLinkTests(unittest.TestCase):
    def test_write_with_trailing_results_is_drained_so_the_next_statement_runs(self) -> None:
        link = Link(busy_left=99)
        c = conn(link)
        c.execute("UNREAD INSERT")
        self.assertEqual(link.unread, 0)
        self.assertEqual(c.execute("SELECT 1").fetchone(), (1,))

    def test_one_busy_refusal_is_repeated_once_then_succeeds(self) -> None:
        link = Link(busy_left=1)
        link.unread = 1
        self.assertEqual(conn(link).execute("SELECT 1").fetchone(), (1,))
        self.assertEqual(link.statements, ["SELECT 1", "SELECT 1"])

    def test_a_second_busy_refusal_is_raised(self) -> None:
        link = Link(busy_left=5)
        link.unread = 1
        with self.assertRaises(DriverError):
            conn(link).execute("SELECT 1")
        self.assertEqual(len(link.statements), 2)

    def test_busy_refusal_inside_a_transaction_is_repeated(self) -> None:
        link = Link(busy_left=1)
        link.unread = 1
        c = conn(link)
        c.in_tran = True
        self.assertEqual(c.execute("SELECT 1").fetchone(), (1,))

    def test_link_busy_is_recognised_only_for_driver_errors(self) -> None:
        driver_error = type("Error", (Exception,), {"__module__": "mssql_python.exceptions"})
        self.assertTrue(is_link_busy(driver_error(_BUSY)))
        self.assertFalse(is_link_busy(DriverError(_BUSY)))
        self.assertFalse(is_link_busy(driver_error("other")))


if __name__ == "__main__":
    unittest.main()
