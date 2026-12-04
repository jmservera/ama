"""Tests for the read-only demo baseline check (issue 2784)."""

from __future__ import annotations

import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_demo_baseline as cdb

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=UTC)


def good_case() -> dict:
    return {
        "checklist": [
            {"kind": "EPC", "present": True},
            {"kind": "Survey", "present": True},
            {"kind": "Design", "present": False},
            {"kind": "Consent", "present": False},
        ],
        "owner": "Aadi Kapoor",
        "stock_epc": {"survey_status": "Not surveyed"},
        "funding_ok": False,
        "decision": {"status": "Not yet asked"},
        "days_in_stage": 212,
        "handoff": {
            "accountable_owner": "Aadi Kapoor",
            "proposed_receiver": "Miguel Garcia",
            "confirmed_receiver": None,
            "overdue": True,
            "due_at": "2026-10-16T08:00+00:00",
            "status": "Sent",
        },
    }


def statuses(checks: list[cdb.Check]) -> list[str]:
    return [c.status for c in checks]


class FlagshipTests(unittest.TestCase):
    def test_baseline_case_passes(self) -> None:
        self.assertEqual(set(statuses(cdb.check_flagship(good_case(), []))), {cdb.PASS})

    def test_uploaded_design_and_ai_proposal_fail(self) -> None:
        case = good_case()
        case["checklist"][2]["present"] = True
        checks = cdb.check_flagship(
            case,
            [
                {"case_id": "ZF-2025-0031", "state": "ready"},
                {"case_id": "ZF-2025-0031", "state": "disabled"},
                {"case_id": "ZF-2025-0031", "state": "rejected", "review": {"action": "reject"}},
            ],
        )
        failed = [c.name for c in checks if c.status == cdb.FAIL]
        self.assertEqual(
            failed, ["EPC and Survey present, Design and Consent absent", "0 AI suggestions"]
        )
        self.assertIn("1 unreviewed", checks[-1].detail)

    def test_unseeded_readable_file_fails_gap_check_row(self) -> None:
        case = good_case()
        case["documents"] = [
            {"id": "D1", "ai_derivative": None},
            {"id": "s1", "ai_derivative": "synthetic_safe", "demo_document_seed": {"gap": None}},
            {"id": "x9", "ai_derivative": "synthetic_safe"},
        ]
        failed = [c for c in cdb.check_flagship(case, []) if c.status == cdb.FAIL]
        self.assertEqual(
            [c.name for c in failed], ["gap check reads only the seeded EPC and Survey files"]
        )
        self.assertIn("x9", failed[0].detail)
        self.assertNotIn("s1", failed[0].detail)

    def test_ledger_history_rows_are_not_suggestions(self) -> None:
        rows = [
            {"case_id": "ZF-2025-0031", "state": "disabled"},
            {"case_id": "ZF-2025-0031", "state": "failed"},
            {"case_id": "ZF-2025-0031", "state": "rejected", "review": {"action": "reject"}},
        ]
        self.assertEqual(set(statuses(cdb.check_flagship(good_case(), rows))), {cdb.PASS})

    def test_confirmed_handoff_fails(self) -> None:
        case = good_case()
        case["handoff"]["confirmed_receiver"] = "Miguel Garcia"
        self.assertIn(cdb.FAIL, statuses(cdb.check_flagship(case, [])))


class SensorTests(unittest.TestCase):
    def items(self, granted: int, declined: int) -> list[dict]:
        home = iter(cdb.COHORT_HOMES)
        rows = [{"id": next(home), "sensor": {"state": "fresh"}} for _ in range(granted)]
        rows += [
            {"id": next(home), "sensor": {"state": "consent-withheld"}} for _ in range(declined)
        ]
        # homes outside the cohort never count, whatever their state
        rows += [{"id": f"ZF-2025-9{n:03d}", "sensor": {"state": "fresh"}} for n in range(70)]
        return rows

    def test_ten_ten_mix(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1], "latest": {}}
        checks = cdb.check_sensors(self.items(10, 10), ok, ok)
        self.assertEqual(checks[0].status, cdb.PASS)
        self.assertEqual(checks[1].status, cdb.BLOCKED)

    def test_old_readings_still_count_as_granted(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1], "latest": {}}
        rows = self.items(10, 10)
        for state in ("offline", "future-dated"):
            rows[0]["sensor"]["state"] = state
            self.assertEqual(cdb.check_sensors(rows, ok, ok)[0].status, cdb.PASS)

    def test_wrong_mix_fails(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1]}
        self.assertEqual(cdb.check_sensors(self.items(11, 9), ok, ok)[0].status, cdb.FAIL)


class OutcomeTests(unittest.TestCase):
    def test_exit_code_ignores_optional_blocked_only(self) -> None:
        optional = cdb.Check("AI", "model call", cdb.NOT_RUN, "", required=False)
        self.assertEqual(cdb.exit_code([cdb.Check("a", "b", cdb.PASS, ""), optional]), 0)
        self.assertEqual(cdb.exit_code([cdb.Check("a", "b", cdb.BLOCKED, "")]), 1)
        self.assertEqual(cdb.exit_code([cdb.Check("a", "b", cdb.FAIL, "")]), 1)

    def test_unreadable_source_is_blocked_not_pass(self) -> None:
        def get(path: str) -> dict:
            raise RuntimeError("HTTP 503")

        checks = cdb.collect(get, NOW)
        self.assertTrue(checks)
        self.assertEqual(set(statuses(checks)), {cdb.BLOCKED})

    def test_release_expiry_bound_and_warning(self) -> None:
        tasks = {"registered_tasks": [{"release": {"version": "demo-2600-2026-11-30"}}]}
        count, bound = cdb.release_expiry_bound(tasks)
        self.assertEqual((count, bound.date().isoformat()), (1, "2026-12-14"))
        out = cdb.check_ai({"sources": []}, 0, tasks, False)
        self.assertEqual(out[2].status, cdb.BLOCKED)
        self.assertNotIn("WARN", out[2].detail)
        self.assertIn("not the stored expiry", out[2].detail)

    def test_wow_requires_flagship(self) -> None:
        row = {"case_id": "ZF-2025-0031", "needs_escalation": True, "chase_owner_code": "A"}
        self.assertEqual(cdb.check_wow([row], "A")[0].status, cdb.PASS)
        self.assertEqual(cdb.check_wow([row], "B")[0].status, cdb.FAIL)


class ReadOnlyTests(unittest.TestCase):
    def test_only_get_reaches_the_network(self) -> None:
        class Ctx:
            def __init__(self) -> None:
                self.calls: list[str] = []

            def get(self, url: str) -> None:
                self.calls.append(url)

        ctx = Ctx()
        reader = cdb.StaffReader(ctx, "https://x.example")
        for verb in ("POST", "PUT", "PATCH", "DELETE"):
            with self.assertRaises(cdb.ReadOnlyViolation):
                reader.request(verb, "/api/cases/ZF-2025-0031")
        reader.request("get", "/api/me")
        self.assertEqual(ctx.calls, ["https://x.example/api/me"])


if __name__ == "__main__":
    unittest.main()
