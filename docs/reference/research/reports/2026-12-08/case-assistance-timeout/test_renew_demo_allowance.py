"""Focused transaction checks for the one-time owner-approved renewal."""

import json
import sqlite3
import unittest

import renew_demo_allowance as renewal
from zava_forward.core import ledger


class RenewalTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:", isolation_level=None)
        self.addCleanup(self.db.close)
        self.db.executescript(
            """
            CREATE TABLE assistant_allowance (
                id TEXT PRIMARY KEY, calls INTEGER, tokens INTEGER, expires REAL,
                used_calls INTEGER, reserved_tokens INTEGER);
            CREATE TABLE audit (
                seq INTEGER PRIMARY KEY, at TEXT, who TEXT, action TEXT, case_id TEXT,
                detail TEXT, prev TEXT, hash TEXT);
            CREATE TABLE audit_head (id INTEGER PRIMARY KEY, count INTEGER, hash TEXT);
            """
        )
        self.before = (*renewal.BEFORE, 1000, 9046293)
        self.db.execute(
            "INSERT INTO assistant_allowance VALUES (?,?,?,?,?,?)",
            ("approved", *self.before),
        )
        self.db.execute(
            "INSERT INTO assistant_allowance VALUES (?,?,?,?,?,?)",
            ("other", *self.before),
        )
        self.db.execute("INSERT INTO audit_head VALUES (1,0,?)", (ledger.GENESIS,))

    def test_preview_writes_nothing(self):
        result = renewal.renew(self.db, "approved")
        self.assertEqual(result["status"], "preview")
        self.assertEqual(
            self.db.execute(renewal.SELECT, ("approved",)).fetchone(), self.before
        )
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 0)

    def test_apply_preserves_usage_other_pools_and_valid_audit_then_is_idempotent(self):
        result = renewal.renew(self.db, "approved", apply=True)
        self.assertEqual(result["status"], "applied")
        self.assertEqual(
            self.db.execute(renewal.SELECT, ("approved",)).fetchone(),
            (*renewal.AFTER, *self.before[3:]),
        )
        self.assertEqual(
            self.db.execute(renewal.SELECT, ("other",)).fetchone(), self.before
        )
        row = self.db.execute(
            "SELECT at,who,action,case_id,detail,prev,hash FROM audit"
        ).fetchone()
        entry = dict(
            zip(("at", "who", "action", "case", "detail", "prev", "hash"), row)
        )
        self.assertTrue(ledger.verify_entries([entry])["intact"])
        self.assertEqual(json.loads(entry["detail"])["before"], list(self.before))
        self.assertEqual(
            self.db.execute("SELECT count,hash FROM audit_head").fetchone(),
            (1, result["audit_hash"]),
        )
        repeated = renewal.renew(self.db, "approved", apply=True)
        self.assertEqual(repeated["status"], "already-applied")
        self.assertEqual(repeated["audit_hash"], result["audit_hash"])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 1)

    def test_unexpected_bounds_refuse_without_a_write(self):
        self.db.execute("UPDATE assistant_allowance SET calls=999 WHERE id='approved'")
        with self.assertRaisesRegex(ValueError, "bounds changed"):
            renewal.renew(self.db, "approved", apply=True)
        self.assertEqual(
            self.db.execute(renewal.SELECT, ("approved",)).fetchone()[0], 999
        )
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 0)
        self.assertFalse(self.db.in_transaction)

    def test_audit_failure_rolls_back_the_allowance(self):
        self.db.execute(
            "CREATE TRIGGER refuse_audit BEFORE INSERT ON audit "
            "BEGIN SELECT RAISE(ABORT,'audit unavailable'); END"
        )
        with self.assertRaisesRegex(sqlite3.IntegrityError, "audit unavailable"):
            renewal.renew(self.db, "approved", apply=True)
        self.assertEqual(
            self.db.execute(renewal.SELECT, ("approved",)).fetchone(), self.before
        )
        self.assertEqual(
            self.db.execute("SELECT count,hash FROM audit_head").fetchone(),
            (0, ledger.GENESIS),
        )


if __name__ == "__main__":
    unittest.main()
