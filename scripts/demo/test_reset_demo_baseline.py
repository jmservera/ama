from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import reset_demo_baseline as reset

DEMO = {"ZF_DEPLOYMENT_PROFILE": "demo"}
COOKIE = "AppServiceAuthSession=SECRET-COOKIE-VALUE"


def revisions(active: int = 1, traffic: int = 100, health: str = "Healthy") -> str:
    rows = [
        {
            "name": f"ca-cutover-test-demo-api--rev{i}",
            "properties": {
                "active": True,
                "trafficWeight": traffic // active,
                "healthState": health,
                "runningState": "Running",
            },
        }
        for i in range(active)
    ]
    return json.dumps(rows)


class FakeApi:
    """Stands in for the staff API; records every write."""

    def __init__(self) -> None:
        self.writes: list[tuple[str, int, str]] = []
        self.doc_removals: list[tuple[str, tuple[str, ...]]] = []
        self.conflict_once: set[str] = set()
        self.ready = {
            reset.MAIN_CASE: [("p1", 3), ("p2", 1)],
            reset.RESIDENT_CASE: [("p3", 2)],
            "ZF-2025-0030": [("p4", 1)],
            "ZF-2025-0355": [],
        }
        self.survey_docs: list[dict[str, Any]] = [
            {"id": "D1", "kind": "EPC", "at": "2026-08-21", "generated": True, "name": "EPC.pdf"},
            {"id": "D2", "kind": "Survey", "at": "2026-09-09", "generated": True, "name": "S.pdf"},
        ]
        self.good = True

    def case(self, case_id: str) -> dict[str, Any]:
        if case_id == reset.SURVEY_CASE:
            return {"stage": "Assessment", "documents": list(self.survey_docs)}
        main = case_id == reset.MAIN_CASE
        return {
            "stage": "Waiting for block programme",
            "owner": "Aadi Kapoor",
            "waiting_on": "Aadi Kapoor" if self.good else "Helen Marsden",
            "checklist": [
                {"kind": "EPC", "present": True},
                {"kind": "Survey", "present": True},
                {"kind": "Design", "present": not main or not self.good},
                {"kind": "Consent", "present": not main or not self.good},
            ],
            "handoff": {
                "state": "Offered",
                "to_name": "Miguel Garcia",
                "confirmed_receiver": None,
                "due_at": "2026-10-16T08:00+00:00",
            },
        }

    def remove_docs(self, case_id: str, doc_ids: tuple[str, ...]) -> list[str]:
        self.doc_removals.append((case_id, doc_ids))
        removed = [d["id"] for d in self.survey_docs if d["id"] in doc_ids]
        self.survey_docs = [d for d in self.survey_docs if d["id"] not in doc_ids]
        return removed

    def sensors(self, case_id: str) -> dict[str, Any]:
        granted = case_id != reset.RESIDENT_CASE or not self.good
        return {"state": "ok" if granted else "consent-withheld", "freshness": "fresh"}

    def proposals(self, case_id: str) -> list[dict[str, Any]]:
        rows = [
            {"id": i, "revision": r, "state": "ready", "review": None}
            for i, r in self.ready[case_id]
        ]
        rows.append({"id": f"old-{case_id}", "revision": 1, "state": "failed", "review": None})
        return rows

    def reject(self, proposal_id: str, revision: int, note: str) -> None:
        if proposal_id in self.conflict_once:
            self.conflict_once.discard(proposal_id)
            raise reset.ApiError(409)
        self.writes.append((proposal_id, revision, note))
        for case_id, rows in self.ready.items():
            self.ready[case_id] = [(i, r) for i, r in rows if i != proposal_id]

    def refresh_read_model(self) -> str:
        return "absent"


def run(
    argv: list[str], api: FakeApi, env: dict[str, str] | None = None, az: str | None = None
) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = reset.main(
            ["--resource-group", "ama", *argv],
            api=api,
            runner=lambda _argv: az if az is not None else revisions(),
            doc_remover=api.remove_docs,
            env=DEMO if env is None else env,
        )
    return code, out.getvalue(), err.getvalue()


class Guards(unittest.TestCase):
    def test_refuses_without_target_profile_group_or_with_a_rollout(self) -> None:
        api = FakeApi()
        self.assertEqual(2, run([], api)[0])
        self.assertEqual(2, run(["--target", "demo"], api, env={})[0])
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            self.assertEqual(
                2, reset.main(["--target", "demo", "--resource-group", "other"], api=api, env=DEMO)
            )
        self.assertIn("resource group", out.getvalue())
        for text in (
            revisions(active=2),
            revisions(traffic=50),
            revisions(health="Unhealthy"),
            "[]",
        ):
            code, _, err = run(["--target", "demo", "--apply"], api, az=text)
            self.assertEqual(2, code, err)
        self.assertEqual([], api.writes)

    def test_an_idle_scaled_to_zero_revision_is_not_a_rollout(self) -> None:
        idle = revisions().replace('"Running"', '"ScaledToZero"')
        self.assertIsNone(reset.rollout_in_progress(lambda argv: idle))
        busy = revisions().replace('"Running"', '"Activating"')
        self.assertEqual(
            "revision Healthy/Activating", reset.rollout_in_progress(lambda argv: busy)
        )

    def test_a_slow_api_stops_cleanly_instead_of_a_traceback(self) -> None:
        api = FakeApi()

        def slow(case_id: str) -> dict[str, Any]:
            raise reset.Refused("request failed (TimeoutError); no further writes")

        api.case = slow  # type: ignore[method-assign]
        code, _, err = run(["--target", "demo", "--apply"], api)
        self.assertEqual(2, code)
        self.assertIn("refused: request failed", err)
        self.assertEqual([], api.writes)

    def test_apply_cannot_skip_the_rollout_check(self) -> None:
        self.assertEqual(
            2, run(["--target", "demo", "--apply", "--skip-rollout-check"], FakeApi())[0]
        )

    def test_allowlist_is_enforced_at_the_write_seam(self) -> None:
        api = FakeApi()
        guarded = reset.GuardedApi(api, {"x": "ZF-2025-0999"})
        with self.assertRaises(reset.Refused):
            guarded.reject("x", 1, reset.REASON)
        self.assertEqual([], api.writes)

    def test_document_removal_enforces_case_allowlist_and_protected_ids(self) -> None:
        api = FakeApi()
        with self.assertRaises(reset.Refused):
            reset.execute(
                api,
                [reset.Action(reset.MAIN_CASE, "remove-documents", doc_ids=("abc123",))],
                doc_remover=api.remove_docs,
            )
        for protected in ("D1", "D2", ""):
            with self.assertRaises(reset.Refused):
                reset.execute(
                    api,
                    [reset.Action(reset.SURVEY_CASE, "remove-documents", doc_ids=(protected,))],
                    doc_remover=api.remove_docs,
                )
        self.assertEqual([], api.doc_removals)
        self.assertEqual(
            "ca-cutover-test-demo-api--rev0", reset.active_revision(lambda _: revisions())
        )
        with self.assertRaises(reset.Refused):
            reset.active_revision(lambda _: revisions(active=2))

    def test_container_exec_encoding_and_result_parsing_reject_remote_errors(self) -> None:
        script = reset._container_remove_script(
            reset.SURVEY_CASE, ("up12",), reset.SURVEY_DOC_CUTOFF
        )
        command = reset._container_exec_command(script).decode("ascii")
        self.assertNotIn("REMOTE_RUN_OK", command)
        self.assertNotIn("DEMO_DOC_CLEANUP_RESULT", command)
        with self.assertRaises(reset.Refused):
            reset._parse_container_cleanup(
                ">>> exec('REMOTE_RUN_OK')\nREMOTE_RUN_ERROR AssertionError: legal hold active\n"
            )
        with self.assertRaises(reset.Refused):
            reset._parse_container_cleanup(
                'DEMO_DOC_CLEANUP_RESULT {"case_id": "ZF-2026-0973", "removed_ids": ["up12"]}\n'
            )
        self.assertEqual(
            ["up12"],
            reset._parse_container_cleanup(
                'DEMO_DOC_CLEANUP_RESULT {"case_id": "ZF-2026-0973", "removed_ids": ["up12"]}\n'
                "REMOTE_RUN_OK\n"
            ),
        )
        with self.assertRaises(reset.Refused):
            reset.remove_documents_in_container(
                reset.SURVEY_CASE,
                ("up12",),
                runner=lambda _: (_ for _ in ()).throw(RuntimeError("az exit 1")),
            )


class Planner(unittest.TestCase):
    def test_dry_run_writes_nothing_and_reports_drift(self) -> None:
        api = FakeApi()
        api.good = False
        code, out, _ = run(["--target", "demo"], api)
        self.assertEqual(1, code)
        self.assertEqual([], api.writes)
        self.assertIn("would reject one proposal", out)
        self.assertIn("python3 -m zava_forward.core.demo_document_seed revert", out)

    def test_only_ready_unreviewed_proposals_on_the_two_demo_cases_are_rejected(self) -> None:
        api = FakeApi()
        with tempfile.TemporaryDirectory() as tmp:
            code, _, _ = run(["--target", "demo", "--apply", "--out", tmp], api)
            self.assertEqual(3, code)
            self.assertEqual({"p1", "p2", "p3"}, {w[0] for w in api.writes})
            self.assertEqual({reset.REASON}, {w[2] for w in api.writes})
            self.assertEqual(
                {"before.json", "after.json", "report.md"}, {p.name for p in Path(tmp).iterdir()}
            )

    def test_second_apply_is_idempotent(self) -> None:
        api = FakeApi()
        with tempfile.TemporaryDirectory() as tmp:
            run(["--target", "demo", "--apply", "--out", tmp], api)
            first = len(api.writes)
            run(["--target", "demo", "--apply", "--out", tmp], api)
        self.assertEqual(first, len(api.writes))

    def test_revision_race_is_retried_once_from_a_fresh_read(self) -> None:
        api = FakeApi()
        api.conflict_once = {"p1"}
        with tempfile.TemporaryDirectory() as tmp:
            run(["--target", "demo", "--apply", "--out", tmp], api)
        self.assertIn("p1", {w[0] for w in api.writes})

    def test_baseline_met_exits_zero(self) -> None:
        api = FakeApi()
        api.good = True
        api.ready = {k: [] for k in api.ready}
        snapshot = reset.collect(api)
        result = reset.plan(snapshot, date(2026, 12, 14), date(2026, 12, 21))
        manual = {(f.case, f.field) for f in result.manual()}
        self.assertEqual({("sensor cohort", "consent mix")}, manual)
        self.assertEqual([], result.actions)

    def test_handoff_due_after_the_demo_date_is_not_overdue(self) -> None:
        snapshot = reset.collect(FakeApi())
        snapshot["cases"][reset.MAIN_CASE]["handoff"]["due_at"] = "2026-12-20T08:00+00:00"
        result = reset.plan(snapshot, date(2026, 12, 14))
        self.assertIn("handoff", {f.field for f in result.manual()})

    def test_cohort_mix_is_read_through_the_api(self) -> None:
        api = FakeApi()
        homes = [f"ZF-2025-{n:04d}" for n in range(40, 60)]
        snapshot = reset.collect(api, homes)
        self.assertEqual(20, len(snapshot["cohort"]))
        snapshot["cohort"] = {
            h: ("stale" if i < 9 else "no-readings" if i == 9 else "consent-withheld")
            for i, h in enumerate(homes)
        }
        found = {
            f.field: f.status
            for f in reset.plan(snapshot, date(2026, 12, 14)).findings
            if f.case == "sensor cohort"
        }
        self.assertEqual("ok", found["consent mix"])

    def test_survey_case_cleanup_removes_only_non_generated_uploads_from_cutoff(self) -> None:
        api = FakeApi()
        api.survey_docs.extend(
            [
                {
                    "id": "old08",
                    "kind": "EPC",
                    "at": "2026-12-08",
                    "generated": False,
                    "name": "before-cutoff.txt",
                },
                {
                    "id": "gen12",
                    "kind": "Survey",
                    "at": "2026-12-12",
                    "generated": True,
                    "name": "generated.pdf",
                },
                {
                    "id": "up09",
                    "kind": "Design",
                    "at": "2026-12-09",
                    "generated": False,
                    "name": "Kevin-secret-design.txt",
                },
                {
                    "id": "up12",
                    "kind": "EPC",
                    "at": "2026-12-12T10:00:00Z",
                    "generated": False,
                    "name": "epc-43-twyford-close.txt",
                },
            ]
        )
        code, out, _ = run(["--target", "demo"], api)
        self.assertEqual(1, code)
        self.assertEqual([], api.doc_removals)
        self.assertIn("ZF-2026-0973: would remove 2 uploaded document(s)", out)
        self.assertNotIn("Kevin-secret-design.txt", out)

        with tempfile.TemporaryDirectory() as tmp:
            run(["--target", "demo", "--apply", "--out", tmp], api)
            self.assertEqual([(reset.SURVEY_CASE, ("up09", "up12"))], api.doc_removals)
            self.assertEqual(["D1", "D2", "old08", "gen12"], [d["id"] for d in api.survey_docs])
            text = "".join(p.read_text() for p in Path(tmp).iterdir())
            self.assertNotIn("Kevin-secret-design.txt", text)
            self.assertNotIn("epc-43-twyford-close.txt", text)
            # Second apply is idempotent
            run(["--target", "demo", "--apply", "--out", tmp], api)
            self.assertEqual(1, len(api.doc_removals))

    def test_cohort_defaults_to_the_spec_list(self) -> None:
        homes = reset.spec_cohort()
        self.assertEqual(20, len(homes))
        self.assertEqual(
            {"ZF-2025-0029", "ZF-2025-0153", "ZF-2025-0031"}, {homes[0], homes[-1], homes[2]}
        )
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual([], reset.spec_cohort(Path(tmp) / "missing.md"))


class Hygiene(unittest.TestCase):
    def test_report_and_snapshots_carry_no_cookie_or_names(self) -> None:
        api = FakeApi()
        with tempfile.TemporaryDirectory() as tmp:
            cookie = Path(tmp) / "cookie"
            cookie.write_text(COOKIE)
            run(["--target", "demo", "--apply", "--out", tmp, "--cookie-file", str(cookie)], api)
            text = "".join(p.read_text() for p in Path(tmp).iterdir() if p.name != "cookie")
        self.assertNotIn("SECRET-COOKIE-VALUE", text)
        self.assertNotIn("Kevin", text)

    def test_prune_retry_events_never_deletes(self) -> None:
        api = FakeApi()
        _, out, _ = run(["--target", "demo", "--prune-retry-events"], api)
        self.assertIn("never deleted", out)
        self.assertEqual([], api.writes)


if __name__ == "__main__":
    unittest.main()
