"""Local ranking publication runner: schedule, publish and verify (Refs #79).

Synthetic fixtures only. The shipped ranking policy is an unsigned draft and stays one; the signed
copies below exist only inside tests and are patched into a temporary registry.
"""

import contextlib
import copy
import errno
import io
import json
import os
import tempfile
import unittest
from collections.abc import Iterator
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

from dataset import case
from test_ranking_publication import DEADLINE, gated
from zava_forward.core import ranking
from zava_forward.core import ranking_publication as rp
from zava_forward.core import ranking_publication_runner as runner
from zava_forward.core.store import Store

TODAY = "2026-11-05"
AS_OF = "2026-11-05"


def open_cases() -> list[dict[str, Any]]:
    a, b = case("ZF-A"), case("ZF-B")
    b["days_in_stage"] = 50
    return [a, b]


def signed_registry() -> dict[str, Any]:
    pol = copy.deepcopy(ranking.POLICY_V1)
    pol["owner"] = "Dana Example"
    pol["signoff"] = dict(
        signed_by="Dana Example",
        signed_on="2026-11-05",
        rule_order_hash=ranking.rule_order_hash(pol),
    )
    pol["content_hash"] = ranking.policy_hash(pol)
    return {pol["version"]: pol}


class RunnerBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archive = self.root / "archive"
        self.signed = signed_registry()

    def go(self, op: str, **kw: Any) -> dict[str, Any]:
        kw.setdefault("registry", self.signed)
        return runner.run(op, self.archive, kw.pop("today", TODAY), **kw)

    def codes(self, res: dict[str, Any]) -> list[str]:
        return [r["code"] for r in res["refusals"]]

    def cli(self, *args: str) -> tuple[int, dict[str, Any]]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = runner.main(list(args))
        return code, json.loads(out.getvalue())

    @contextlib.contextmanager
    def registry_patched(self) -> Iterator[None]:
        version = ranking.POLICY_V1["version"]
        pol = self.signed[version]
        with patch.dict(ranking.POLICIES, {version: pol}), patch.object(ranking, "CURRENT", pol):
            yield

    def cases_file(self) -> Path:
        path = self.root / "cases.json"
        path.write_text(json.dumps({"as_of": AS_OF, "cases": open_cases()}))
        return path


class PublishTests(RunnerBase):
    def test_signed_policy_publishes_once_and_repeat_is_idempotent(self) -> None:
        first = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((first["status"], first["written"]), ("published", True))
        again = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((again["status"], again["written"]), ("already_published", False))
        self.assertEqual((again["path"], again["run_key"]), (first["path"], first["run_key"]))
        self.assertEqual(len(list(self.archive.iterdir())), 1)
        self.assertEqual(self.go("verify")["status"], "ok")

    def test_same_inputs_give_the_same_run_key_and_snapshot_in_any_case_order(self) -> None:
        a = self.go("publish", cases=open_cases(), as_of=AS_OF, exercise=True)
        b = self.go("publish", cases=list(reversed(open_cases())), as_of=AS_OF, exercise=True)
        self.assertEqual((a["run_key"], a["snapshot_hash"]), (b["run_key"], b["snapshot_hash"]))
        later = self.go(
            "publish", cases=open_cases(), as_of=AS_OF, exercise=True, today="2026-11-06"
        )
        self.assertNotEqual(a["run_key"], later["run_key"])

    def test_draft_policy_fails_closed_with_approval_reason_and_writes_nothing(self) -> None:
        res = runner.run("publish", self.archive, TODAY, cases=open_cases(), as_of=AS_OF)
        self.assertEqual((res["status"], self.codes(res)), ("refused", ["approval_missing"]))
        self.assertEqual(res["refusals"][0]["message"], "No named policy owner.")
        self.assertFalse(res["policy"]["signed"])
        self.assertFalse(self.archive.exists())
        self.assertEqual(ranking.CURRENT["owner"], "to be named")
        self.assertFalse(ranking.is_signed(ranking.CURRENT))

    def test_owner_without_recorded_signoff_is_refused(self) -> None:
        reg = copy.deepcopy(self.signed)
        pol = reg[ranking.POLICY_V1["version"]]
        del pol["signoff"]
        pol["content_hash"] = ranking.policy_hash(pol)
        res = self.go("publish", cases=open_cases(), as_of=AS_OF, registry=reg)
        self.assertEqual(self.codes(res), ["approval_missing"])
        self.assertIn("No recorded sign-off", res["refusals"][0]["message"])

    def test_exercise_runs_unsigned_policy_but_never_writes_or_approves(self) -> None:
        res = runner.run(
            "publish", self.archive, TODAY, cases=open_cases(), as_of=AS_OF, exercise=True
        )
        self.assertEqual((res["status"], res["written"], res["refusals"]), ("exercise", False, []))
        self.assertFalse(res["policy"]["signed"])
        self.assertIn("proposed", res["schedule"]["status"])
        self.assertFalse(self.archive.exists())

    def test_missing_unusable_or_undated_source_fails_closed(self) -> None:
        self.assertEqual(self.codes(self.go("publish", as_of=AS_OF)), ["source_missing"])
        self.assertEqual(self.codes(self.go("publish", cases=open_cases())), ["source_missing"])
        broken = open_cases()
        del broken[0]["days_in_stage"]
        self.assertEqual(
            self.codes(self.go("publish", cases=broken, as_of=AS_OF)), ["source_invalid"]
        )
        self.assertFalse(self.archive.exists())

    def test_future_source_is_refused_and_stale_source_is_published_with_a_warning(self) -> None:
        future = self.go("publish", cases=open_cases(), as_of="2026-11-06")
        self.assertEqual(self.codes(future), ["source_future"])
        self.assertFalse(self.archive.exists())
        stale = self.go("publish", cases=open_cases(), as_of="2026-11-04")
        self.assertEqual((stale["status"], stale["source_current"]), ("published", False))
        self.assertEqual([w["code"] for w in stale["warnings"]], ["source_not_current"])
        self.assertEqual(self.go("publish", cases=open_cases(), as_of=AS_OF)["warnings"], [])

    def test_missing_capacity_fails_closed_without_partial_file(self) -> None:
        res = self.go("publish", cases=open_cases(), as_of=AS_OF, free_bytes=lambda _p: 10)
        self.assertEqual(self.codes(res), ["capacity_missing"])
        self.assertFalse(self.archive.exists())

    def test_damaged_archive_blocks_publish_and_is_not_overwritten(self) -> None:
        self.go("publish", cases=open_cases(), as_of=AS_OF)
        path = next(self.archive.iterdir())
        rec = json.loads(path.read_text())
        rec["snapshot"]["entries"].reverse()
        path.write_text(json.dumps(rec))
        damaged = path.read_text()
        res = self.go("publish", cases=open_cases(), as_of="2026-11-06", today="2026-11-06")
        self.assertEqual(self.codes(res), ["archive_unverified"])
        self.assertEqual(path.read_text(), damaged)
        self.assertEqual(self.go("verify")["status"], "problem")

    def test_bad_date_unknown_operation_and_unknown_policy_are_refused(self) -> None:
        self.assertEqual(self.codes(self.go("publish", today="05/11/2026")), ["bad_date"])
        self.assertEqual(self.codes(self.go("purge")), ["unknown_operation"])
        res = self.go("publish", cases=open_cases(), as_of=AS_OF, policy_version="9.9.9")
        self.assertEqual(self.codes(res), ["policy_unknown"])


class ConcurrentPublishTests(RunnerBase):
    def test_same_snapshot_on_two_dates_publishes_once_and_reports_the_retained_date(self) -> None:
        def publish(today: str) -> dict[str, Any]:
            return self.go("publish", today=today, cases=open_cases(), as_of=AS_OF)

        with gated("A", "B") as gate:
            gate.start("A", lambda: publish("2026-11-05"))
            self.assertTrue(gate.arrived["A"].wait(DEADLINE))
            gate.start("B", lambda: publish("2026-11-06"))
            self.assertTrue(gate.arrived["B"].wait(DEADLINE))
            gate.release("A")
            gate.release("B")
            gate.join()
        a, b = gate.results["A"], gate.results["B"]
        self.assertIsInstance(b, dict)
        self.assertEqual(
            (a["status"], a["written"], a["published_on"]), ("published", True, "2026-11-05")
        )
        self.assertEqual(
            (b["status"], b["written"], b["published_on"]),
            ("already_published", False, "2026-11-05"),
        )
        self.assertEqual(self.codes(b), [])
        (record,) = self.archive.iterdir()
        self.assertEqual(json.loads(record.read_text())["published_on"], "2026-11-05")
        self.assertEqual(rp.verify(self.archive, self.signed)["problems"], [])

    def test_filesystem_without_hard_links_is_a_refusal_and_writes_no_record(self) -> None:
        with patch.object(os, "link", side_effect=OSError(errno.EPERM, "hard links unsupported")):
            res = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(self.codes(res), ["publish_failed"])
        self.assertNotIn("written", res)
        self.assertEqual(list(self.archive.iterdir()), [])
        again = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((again["status"], again["written"]), ("published", True))

    def test_stage_cleanup_failure_after_commit_is_published_with_a_warning(self) -> None:
        real = os.unlink

        def unlink(path: Any, *args: Any, **kwargs: Any) -> None:
            if os.path.basename(path).startswith(".ranking-"):
                raise OSError(errno.EROFS, "read-only")
            real(path, *args, **kwargs)

        with patch.object(os, "unlink", side_effect=unlink):
            res = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((res["status"], res["written"], res["refusals"]), ("published", True, []))
        (record,) = [p for p in self.archive.iterdir() if p.name.startswith("ranking-")]
        self.assertEqual(res["path"], str(record))
        self.assertEqual(json.loads(record.read_text())["published_on"], TODAY)
        self.assertEqual([w["code"] for w in res["warnings"]], ["stage_not_removed"])
        self.assertIn(res["stage_retained"], [p.name for p in self.archive.iterdir()])
        self.assertEqual(self.go("verify")["problems"], [])

    def test_link_and_cleanup_failure_names_the_retained_stage_without_a_path(self) -> None:
        real = os.unlink

        def unlink(path: Any, *args: Any, **kwargs: Any) -> None:
            if os.path.basename(path).startswith(".ranking-"):
                raise OSError(errno.EROFS, "read-only")
            real(path, *args, **kwargs)

        foreign = self.archive / "operator-note.txt"
        self.archive.mkdir(parents=True, exist_ok=True)
        foreign.write_text("keep")
        with (
            patch.object(os, "link", side_effect=OSError(errno.EPERM, "no links")),
            patch.object(os, "unlink", side_effect=unlink),
        ):
            res = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(self.codes(res), ["publish_failed"])
        (stage,) = [p.name for p in self.archive.iterdir() if p.name.endswith(".tmp")]
        self.assertEqual(res["stage_retained"], stage)
        self.assertIn(stage, res["refusals"][0]["message"])
        self.assertNotIn(str(self.archive), json.dumps(res["refusals"]))
        self.assertEqual(foreign.read_text(), "keep")


class ScheduleAndVerifyTests(RunnerBase):
    def test_schedule_reports_window_due_and_next_window_without_writing(self) -> None:
        res = self.go("schedule")
        self.assertEqual(
            (res["status"], res["due"], res["window"]),
            ("due", True, {"start": TODAY, "end": "2026-11-06"}),
        )
        self.assertEqual(res["next_window_start"], TODAY)
        self.assertFalse(self.archive.exists())
        self.go("publish", cases=open_cases(), as_of=AS_OF)
        done = self.go("schedule")
        self.assertEqual(
            (done["status"], done["due"], done["next_window_start"]),
            ("current", False, "2026-11-06"),
        )
        self.assertTrue(self.go("schedule", today="2026-11-06")["due"])

    def test_schedule_with_draft_policy_is_blocked_and_proposed_not_approved(self) -> None:
        res = runner.run("schedule", self.archive, TODAY)
        self.assertEqual((res["status"], self.codes(res)), ("blocked", ["approval_missing"]))
        self.assertTrue(res["schedule"]["status"].startswith("proposed, not"))
        self.assertEqual(res["schedule"]["owner"], "to be named")
        self.assertIn("not set", res["schedule"]["retention"])
        self.assertIn("Legal", res["retention_note"])

    def test_verify_flags_missing_and_stale_publication_as_problem(self) -> None:
        self.assertEqual(self.go("verify")["status"], "problem")
        self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(self.go("verify")["status"], "ok")
        stale = self.go("verify", today="2026-11-07")
        self.assertEqual(
            (stale["status"], stale["overdue"], stale["problems"]), ("problem", True, [])
        )


class MalformedArchivedDateTests(RunnerBase):
    def damage(self, value: Any) -> Path:
        self.go("publish", cases=open_cases(), as_of=AS_OF)
        (path,) = self.archive.iterdir()
        rec = json.loads(path.read_text())
        rec["published_on"] = value
        path.write_text(json.dumps(rec))
        return path

    def test_impossible_calendar_date_is_reported_by_all_operations_without_crashing(self) -> None:
        path = self.damage("2026-11-31")
        before = path.read_bytes()
        problem = f"{path.name}: publication date is not a valid calendar date."
        ver = self.go("verify")
        self.assertEqual(
            (ver["status"], ver["latest"], ver["problems"]), ("problem", None, [problem])
        )
        sched = self.go("schedule")
        self.assertEqual(
            (sched["due"], sched["latest"], sched["next_window_start"], sched["problems"]),
            (True, None, TODAY, [problem]),
        )
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((pub["status"], self.codes(pub)), ("refused", ["archive_unverified"]))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(len(list(self.archive.iterdir())), 1)

    def test_malformed_metadata_types_never_look_current_or_crash(self) -> None:
        self.damage("2026-11-05")
        odd = ("2026-11-05\n", "\u0662\u0660\u0662\u0666-\u0661\u0661-\u0660\u0665")
        for value in (None, 20261105, ["2026-11-05"], "20261105", "", *odd):
            with self.subTest(value=value):
                (path,) = self.archive.iterdir()
                rec = json.loads(path.read_text())
                rec["published_on"] = value
                path.write_text(json.dumps(rec))
                for op in ("verify", "schedule"):
                    res = self.go(op)
                    self.assertEqual(len(res["problems"]), 1)
                    self.assertIsNone(res["latest"])
                self.assertEqual(self.go("verify")["status"], "problem")

    def test_valid_archived_date_still_schedules_next_window(self) -> None:
        self.go("publish", cases=open_cases(), as_of=AS_OF)
        done = self.go("schedule")
        self.assertEqual((done["status"], done["next_window_start"]), ("current", "2026-11-06"))


class CliAndStoreTests(RunnerBase):
    def test_cli_exit_codes_and_explicit_inputs(self) -> None:
        arch = ["--archive", str(self.archive), "--today", TODAY]
        code, res = self.cli("publish", *arch, "--cases", str(self.cases_file()))
        self.assertEqual(
            (code, res["status"], res["refusals"][0]["code"]), (2, "refused", "approval_missing")
        )
        code, res = self.cli("publish", *arch, "--cases", str(self.cases_file()), "--exercise")
        self.assertEqual((code, res["status"]), (0, "exercise"))
        code, res = self.cli(
            "publish", *arch, "--cases", str(self.root / "absent.json"), "--exercise"
        )
        self.assertEqual((code, res["refusals"][0]["code"]), (2, "source_missing"))
        self.assertFalse(self.archive.exists())

    def test_cli_publish_verify_round_trip_with_signed_policy(self) -> None:
        arch = ["--archive", str(self.archive), "--today", TODAY]
        with self.registry_patched():
            self.assertEqual(self.cli("verify", *arch)[0], 1)
            code, res = self.cli("publish", *arch, "--cases", str(self.cases_file()))
            self.assertEqual((code, res["status"], res["as_of"]), (0, "published", AS_OF))
            self.assertEqual(
                self.cli("publish", *arch, "--cases", str(self.cases_file()))[1]["status"],
                "already_published",
            )
            self.assertEqual(self.cli("verify", *arch)[0], 0)

    def test_publishes_from_persisted_store_and_store_status_reads_it_back(self) -> None:
        data = Path(self.tmp.name) / "zavaforward.json"
        data.write_text(json.dumps({"as_of": AS_OF, "staff": [], "cases": open_cases()}))
        store = Store(str(data))
        store.save()
        cases, as_of = runner.load_cases(store.live_path)
        self.assertEqual((len(cases), as_of), (2, AS_OF))
        manager = {"email": "pam@example.test", "role": "Retrofit Programme Manager"}
        with self.registry_patched():
            res = runner.run("publish", store._ranking_archive(), TODAY, cases=cases, as_of=as_of)
            self.assertEqual(res["status"], "published")
            status = store.ranking_publication_status(manager)
            self.assertEqual((status["count"], status["problems"]), (1, []))
            self.assertEqual(store.publish_ranking_snapshot(manager)["written"], False)
        self.assertEqual(rp.verify(store._ranking_archive(), self.signed)["count"], 1)

    def test_runner_has_no_clock_environment_default_data_or_delete(self) -> None:
        src = Path(runner.__file__).read_text()
        for word in (
            "datetime.now",
            "date.today",
            "import time",
            "os.environ",
            "ZF_DATA",
            "os.remove",
            "unlink",
            "rmtree",
            "Store(",
            "import random",
        ):
            self.assertNotIn(word, src)


class AssessmentFindingTests(RunnerBase):
    def damaged_extra(self, archive: Path) -> None:
        archive.mkdir(exist_ok=True)
        (archive / "ranking-garbage.json").write_text("not json")

    def test_malformed_closed_flags_refuse_the_whole_source(self) -> None:
        path = self.root / "bad.json"
        bad_values: list[Any] = ["false", None, 1, 0, "", []]
        for bad in bad_values:
            with self.subTest(closed=bad):
                cases = open_cases()
                cases[0]["closed"] = bad
                path.write_text(json.dumps({"as_of": AS_OF, "cases": cases}))
                with self.assertRaises(TypeError):
                    runner.load_cases(path)
                arch = ["--archive", str(self.archive), "--today", TODAY, "--cases", str(path)]
                with self.registry_patched():
                    code, res = self.cli("publish", *arch)
                self.assertEqual((code, self.codes(res)), (2, ["source_missing"]))
                self.assertFalse(self.archive.exists())
        path.write_text(json.dumps({"as_of": AS_OF, "cases": ["x"]}))
        with self.assertRaises(TypeError):
            runner.load_cases(path)
        mixed = open_cases() + [dict(open_cases()[0], closed=True)]
        path.write_text(json.dumps({"as_of": AS_OF, "cases": mixed}))
        self.assertEqual(len(runner.load_cases(path)[0]), 2)

    def test_schedule_is_a_problem_when_the_archive_does_not_verify(self) -> None:
        self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.damaged_extra(self.archive)
        mixed = self.go("schedule")
        self.assertEqual(
            (mixed["status"], mixed["due"], mixed["latest"], len(mixed["problems"])),
            ("problem", False, TODAY, 1),
        )
        arch = ["--archive", str(self.archive), "--today", TODAY]
        with self.registry_patched():
            self.assertEqual(self.cli("schedule", *arch)[0], 1)
        only_bad = self.root / "only-bad"
        self.damaged_extra(only_bad)
        res = runner.run("schedule", only_bad, TODAY, registry=self.signed)
        self.assertEqual((res["status"], res["due"], res["latest"]), ("problem", True, None))
        draft = runner.run("schedule", self.archive, TODAY)
        self.assertEqual((draft["status"], self.codes(draft)), ("problem", ["approval_missing"]))

    def test_verified_identical_retry_needs_no_new_capacity(self) -> None:
        first = self.go("publish", cases=open_cases(), as_of=AS_OF)
        path = Path(first["path"])
        before = path.read_bytes()
        again = self.go(
            "publish", cases=open_cases(), as_of=AS_OF, today="2026-11-06", free_bytes=lambda _p: 0
        )
        self.assertEqual((again["status"], again["written"]), ("already_published", False))
        self.assertEqual((again["published_on"], path.read_bytes()), (TODAY, before))
        fresh = self.go("publish", cases=open_cases()[:1], as_of=AS_OF, free_bytes=lambda _p: 0)
        self.assertEqual(self.codes(fresh), ["capacity_missing"])
        self.assertEqual(len(list(self.archive.iterdir())), 1)

    def test_latest_representable_date_is_refused_without_a_traceback(self) -> None:
        for op in ("schedule", "publish", "verify"):
            with self.subTest(op=op):
                res = self.go(op, today="9999-12-31", cases=open_cases(), as_of="9999-12-31")
                self.assertEqual((res["status"], self.codes(res)), ("refused", ["bad_date"]))
        code, res = self.cli("schedule", "--archive", str(self.archive), "--today", "9999-12-31")
        self.assertEqual((code, self.codes(res)), (2, ["bad_date"]))
        self.assertFalse(self.archive.exists())

    def test_archived_latest_without_a_next_day_is_a_problem_not_a_crash(self) -> None:
        first = self.go("publish", cases=open_cases(), as_of=AS_OF)
        path = Path(first["path"])
        rec = json.loads(path.read_text())
        rec["published_on"] = "9999-12-31"
        path.write_text(json.dumps(rec))
        before = path.read_bytes()
        sched = self.go("schedule")
        self.assertEqual(
            (sched["status"], sched["latest"], sched["next_window_start"]),
            ("problem", "9999-12-31", None),
        )
        self.assertEqual(len(sched["problems"]), 1)
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((pub["status"], self.codes(pub)), ("refused", ["archive_unverified"]))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(len(list(self.archive.iterdir())), 1)
        self.assertEqual(self.go("verify")["latest"], "9999-12-31")


class StorageAndDuplicateFindingTests(RunnerBase):
    def unreadable(self) -> Any:
        self.archive.mkdir()
        return patch("os.listdir", side_effect=PermissionError(13, "Permission denied"))

    def test_unreadable_archive_is_a_problem_never_empty_or_healthy(self) -> None:
        with self.unreadable():
            ver = self.go("verify")
            sched = self.go("schedule")
            pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((ver["status"], ver["latest"], len(ver["problems"])), ("problem", None, 1))
        self.assertIn("PermissionError", ver["problems"][0])
        self.assertEqual(
            (sched["status"], sched["due"], sched["next_window_start"]), ("problem", None, None)
        )
        self.assertEqual((pub["status"], self.codes(pub)), ("refused", ["archive_unreadable"]))
        self.assertEqual(list(self.archive.iterdir()), [])

    def test_unreadable_archive_exits_nonzero_through_main(self) -> None:
        cases = self.cases_file()
        base = ("--archive", str(self.archive), "--today", TODAY)
        with self.registry_patched(), self.unreadable():
            self.assertEqual(self.cli("verify", *base)[0], 1)
            self.assertEqual(self.cli("schedule", *base)[0], 1)
            code, res = self.cli("publish", *base, "--cases", str(cases))
        self.assertEqual((code, self.codes(res)), (2, ["archive_unreadable"]))
        self.assertEqual(list(self.archive.iterdir()), [])

    def test_unconfirmed_directory_sync_is_not_reported_as_a_refused_publish(self) -> None:
        import os
        import stat

        real = os.fsync

        def failing(fd: int) -> None:
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError(5, "sync failed")
            real(fd)

        cases = self.cases_file()
        with self.registry_patched(), patch.object(os, "fsync", failing):
            code, res = self.cli(
                "publish", "--archive", str(self.archive), "--today", TODAY, "--cases", str(cases)
            )
        self.assertEqual((code, res["status"]), (2, "committed_unconfirmed"))
        self.assertEqual(self.codes(res), [])
        self.assertEqual(res["uncertainty"]["code"], "committed_unconfirmed")
        self.assertIn("rerun", res["uncertainty"]["next_action"])
        self.assertNotIn("/", res["uncertainty"]["message"])
        self.assertEqual((res["written"], res["published_on"]), (True, TODAY))
        self.assertTrue(res["path"].endswith(".json"))
        self.assertEqual(len(list(self.archive.iterdir())), 1)
        self.assertEqual(rp.verify(self.archive, self.signed)["problems"], [])

    def test_parent_folder_sync_failure_is_unconfirmed_and_path_free(self) -> None:
        import os
        import stat

        real = os.fsync
        nested = self.archive / "x" / "y"
        parent = nested.parent

        def failing(fd: int) -> None:
            if stat.S_ISDIR(os.fstat(fd).st_mode) and os.path.samestat(
                os.fstat(fd), os.stat(parent.parent)
            ):
                raise OSError(5, "sync failed")
            real(fd)

        cases = self.cases_file()
        with self.registry_patched(), patch.object(os, "fsync", failing):
            code, res = self.cli(
                "publish", "--archive", str(nested), "--today", TODAY, "--cases", str(cases)
            )
        self.assertEqual((code, res["status"]), (2, "committed_unconfirmed"))
        self.assertIn("parent folder", res["uncertainty"]["message"])
        self.assertNotIn("/", res["uncertainty"]["message"])
        self.assertEqual(len(list(nested.iterdir())), 1)

    def test_unconfirmed_retry_of_an_existing_record_is_not_reported_as_created(self) -> None:
        import os
        import stat

        first = self.go("publish", cases=open_cases(), as_of=AS_OF)
        real = os.fsync

        def failing(fd: int) -> None:
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError(5, "sync failed")
            real(fd)

        with patch.object(os, "fsync", failing):
            again = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(again["status"], "committed_unconfirmed")
        self.assertIs(again["written"], False)
        self.assertEqual(again["path"], first["path"])

    def test_capacity_probe_failure_is_a_refusal_not_a_traceback(self) -> None:
        def broken(_p: Any) -> int:
            raise OSError(5, "Input/output error")

        res = self.go("publish", cases=open_cases(), as_of=AS_OF, free_bytes=broken)
        self.assertEqual((res["status"], self.codes(res)), ("refused", ["capacity_missing"]))
        self.assertIn("OSError", res["refusals"][0]["message"])
        cases = self.cases_file()
        self.archive.mkdir(exist_ok=True)
        with self.registry_patched(), patch("shutil.disk_usage", side_effect=OSError(5, "I/O")):
            code, out = self.cli(
                "publish", "--archive", str(self.archive), "--today", TODAY, "--cases", str(cases)
            )
        self.assertEqual((code, self.codes(out)), (2, ["capacity_missing"]))
        self.assertEqual(list(self.archive.iterdir()), [])

    def test_duplicate_case_identity_is_source_invalid_before_ranking(self) -> None:
        dup = open_cases() + open_cases()[:1]
        res = self.go("publish", cases=dup, as_of=AS_OF)
        self.assertEqual((res["status"], self.codes(res)), ("refused", ["source_invalid"]))
        path = self.root / "dup.json"
        path.write_text(json.dumps({"as_of": AS_OF, "cases": dup}))
        with self.registry_patched():
            code, out = self.cli(
                "publish", "--archive", str(self.archive), "--today", TODAY, "--cases", str(path)
            )
        self.assertEqual((code, self.codes(out)), (2, ["source_invalid"]))
        self.assertFalse(self.archive.exists())


class AssessmentCycle1Tests(RunnerBase):
    """Findings of the independent 357e842d assessment."""

    def stale_hash_registry(self) -> dict[str, Any]:
        reg = copy.deepcopy(self.signed)
        next(iter(reg.values()))["effective_date"] = "2031-01-01"
        return reg

    def test_policy_whose_content_hash_does_not_match_is_refused_before_signoff(self) -> None:
        reg = self.stale_hash_registry()
        for op, kw, status in (
            ("schedule", {}, "blocked"),
            ("publish", {"cases": open_cases(), "as_of": AS_OF}, "refused"),
        ):
            res = self.go(op, registry=reg, **kw)
            self.assertEqual((res["status"], self.codes(res)), (status, ["policy_invalid"]))
        ex = self.go("publish", registry=reg, cases=open_cases(), as_of=AS_OF, exercise=True)
        self.assertEqual(self.codes(ex), ["policy_invalid"])
        self.assertFalse(self.archive.exists())

    def test_registry_key_must_equal_the_policy_version(self) -> None:
        (pol,) = self.signed.values()
        res = self.go("schedule", registry={"9.9": pol}, policy_version="9.9")
        self.assertEqual(self.codes(res), ["policy_invalid"])

    def test_future_archived_date_is_an_invalid_schedule_state(self) -> None:
        self.go("publish", cases=open_cases(), as_of="2026-11-04", today="2026-11-04")
        (older,) = self.archive.iterdir()
        newer = copy.deepcopy(open_cases())
        newer[0]["days_in_stage"] = 99
        self.go("publish", cases=newer, as_of="2026-11-05", today="2026-11-05")
        (future,) = [p for p in self.archive.iterdir() if p != older]
        rec = json.loads(future.read_text())
        rec["published_on"] = "2026-11-09"
        future.write_text(json.dumps(rec))
        before = {p.name: p.read_bytes() for p in self.archive.iterdir()}
        ver = self.go("verify", today="2026-11-05")
        self.assertEqual(
            (ver["status"], ver["latest"], ver["overdue"]), ("problem", "2026-11-09", None)
        )
        self.assertEqual(len(ver["problems"]), 1)
        sched = self.go("schedule", today="2026-11-05")
        self.assertEqual(
            (sched["status"], sched["due"], sched["next_window_start"]), ("problem", None, None)
        )
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF, today="2026-11-05")
        self.assertEqual((pub["status"], self.codes(pub)), ("refused", ["archive_unverified"]))
        ex = self.go("publish", cases=open_cases(), as_of=AS_OF, today="2026-11-05", exercise=True)
        self.assertEqual((ex["status"], ex["written"]), ("exercise", False))
        self.assertEqual({p.name: p.read_bytes() for p in self.archive.iterdir()}, before)
        ok = self.go("verify", today="2026-11-09")
        self.assertEqual((ok["status"], ok["overdue"]), ("ok", False))

    def test_blocked_schedule_exits_nonzero_and_keeps_the_refusal_json(self) -> None:
        base = ("--archive", str(self.archive), "--today", TODAY)
        code, res = self.cli("schedule", *base)
        self.assertEqual(
            (code, res["status"], self.codes(res)), (2, "blocked", ["approval_missing"])
        )
        code, res = self.cli("schedule", *base, "--policy", "9.9")
        self.assertEqual((code, res["status"], self.codes(res)), (2, "blocked", ["policy_unknown"]))
        with self.registry_patched():
            self.assertEqual(self.cli("schedule", *base)[0], 0)


class UnusableArchivePathTests(RunnerBase):
    """An existing archive path that is not a usable folder is unknown, never empty (Refs #1259)."""

    def regular_file(self) -> Path:
        self.archive.write_text("not a folder")
        return self.archive

    def dangling_link(self) -> Path:
        os.symlink(self.root / "missing", self.archive)
        return self.archive

    def dangling_ancestor(self) -> Path:
        os.symlink(self.root / "missing", self.root / "link")
        self.archive = self.root / "link" / "archive"
        return self.root / "link"

    def stat_failure(self) -> Path:
        self.archive.mkdir()
        real = os.stat
        archive = os.fspath(self.archive)

        def failing(path: Any, *a: Any, **kw: Any) -> Any:
            if os.fspath(path) == archive:
                raise PermissionError(13, "Permission denied")
            return real(path, *a, **kw)

        self.enterContext(patch("os.stat", failing))
        return self.archive

    def ancestor_regular_file(self) -> Path:
        (self.root / "file").write_text("not a folder")
        self.archive = self.root / "file" / "archive"
        return self.root / "file"

    def symlink_loop(self) -> Path:
        os.symlink(self.root / "loop_b", self.root / "loop_a")
        os.symlink(self.root / "loop_a", self.root / "loop_b")
        self.archive = self.root / "loop_a"
        return self.archive

    def symlink_loop_ancestor(self) -> Path:
        self.symlink_loop()
        self.archive = self.root / "loop_a" / "archive"
        return self.root / "loop_a"

    def unsearchable_parent(self) -> Path:
        if os.geteuid() == 0:
            self.skipTest("root bypasses directory permissions")
        locked = self.root / "locked"
        locked.mkdir()
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o700)
        self.archive = locked / "archive"
        return locked

    def unlistable_directory(self) -> Path:
        if os.geteuid() == 0:
            self.skipTest("root bypasses directory permissions")
        self.archive.mkdir()
        self.archive.chmod(0)
        self.addCleanup(self.archive.chmod, 0o700)
        return self.archive

    def empty_path(self) -> Path:
        # A str: Path("") would normalise to the current folder, which is a valid archive.
        self.archive = cast(Path, "")
        previous = os.getcwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(self.root)
        return self.root

    def nul_path(self) -> Path:
        self.archive = cast(Path, "archive\0folder")
        return self.root

    def scenarios(self) -> list[Any]:
        return [
            self.regular_file,
            self.dangling_link,
            self.dangling_ancestor,
            self.stat_failure,
            self.ancestor_regular_file,
            self.symlink_loop,
            self.symlink_loop_ancestor,
            self.unsearchable_parent,
            self.unlistable_directory,
            self.empty_path,
            self.nul_path,
        ]

    def check_unknown(self, make: Any) -> None:
        sentinel = make()
        before = os.path.lexists(sentinel), os.path.islink(sentinel)
        ver = self.go("verify")
        sched = self.go("schedule")
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        exe = self.go("publish", cases=open_cases(), as_of=AS_OF, exercise=True)
        label = make.__name__
        self.assertEqual(
            (ver["status"], ver["latest"], ver["overdue"]), ("problem", None, None), label
        )
        self.assertEqual(len(ver["problems"]), 1, label)
        self.assertEqual(
            (sched["status"], sched["due"], sched["next_window_start"]),
            ("problem", None, None),
            label,
        )
        self.assertEqual(
            (pub["status"], self.codes(pub)), ("refused", ["archive_unreadable"]), label
        )
        self.assertEqual((pub["due"], pub["next_window_start"]), (None, None), label)
        self.assertEqual(
            (exe["status"], exe["written"], exe["due"]), ("exercise", False, None), label
        )
        self.assertTrue(exe["problems"], label)
        for res in (ver, sched, pub, exe):
            self.assertNotIn(str(self.root), json.dumps(res), label)
        self.assertEqual((os.path.lexists(sentinel), os.path.islink(sentinel)), before, label)

    def test_unusable_archive_is_unknown_for_every_operation_and_writes_nothing(self) -> None:
        for make in self.scenarios():
            with self.subTest(make.__name__):
                self.setUp()
                self.check_unknown(make)

    def verify_with_race(self, replace: Any) -> dict[str, Any]:
        real = os.stat
        archive = os.fspath(self.archive)
        fired: list[bool] = []

        def racing(path: Any, *a: Any, **kw: Any) -> Any:
            if os.fspath(path) == archive and not fired:
                fired.append(True)
                replace()
                raise FileNotFoundError(2, "No such file or directory")
            return real(path, *a, **kw)

        with patch("os.stat", racing):
            return self.go("verify")

    def test_path_replaced_after_the_first_stat_is_unknown_not_empty(self) -> None:
        for name, replace in (
            ("regular_file", lambda: self.archive.write_text("not a folder")),
            ("dangling_link", lambda: os.symlink(self.root / "missing", self.archive)),
        ):
            with self.subTest(name):
                self.setUp()
                ver = self.verify_with_race(replace)
                self.assertEqual(
                    (ver["status"], ver["latest"], ver["overdue"], len(ver["problems"])),
                    ("problem", None, None, 1),
                )
                self.assertNotIn(str(self.root), json.dumps(ver))

    def test_regular_file_archive_exits_nonzero_through_main(self) -> None:
        self.regular_file()
        cases = self.cases_file()
        base = ("--archive", str(self.archive), "--today", TODAY)
        with self.registry_patched():
            self.assertEqual(self.cli("verify", *base)[0], 1)
            self.assertEqual(self.cli("schedule", *base)[0], 1)
            code, res = self.cli("publish", *base, "--cases", str(cases))
        self.assertEqual((code, self.codes(res)), (2, ["archive_unreadable"]))
        self.assertEqual(self.archive.read_text(), "not a folder")

    def test_empty_archive_argument_exits_nonzero_and_writes_nothing(self) -> None:
        self.empty_path()
        cases = self.cases_file()
        before = sorted(os.listdir(self.root))
        base = ("--archive", "", "--today", TODAY)
        with self.registry_patched():
            self.assertEqual(self.cli("verify", *base)[0], 1)
            self.assertEqual(self.cli("schedule", *base)[0], 1)
            code, res = self.cli("publish", *base, "--cases", str(cases))
        self.assertEqual((code, self.codes(res)), (2, ["archive_unreadable"]))
        self.assertEqual(sorted(os.listdir(self.root)), before)

    def test_unusable_shapes_exit_nonzero_through_main(self) -> None:
        shapes = (
            self.dangling_link,
            self.dangling_ancestor,
            self.symlink_loop,
            self.ancestor_regular_file,
        )
        for make in shapes:
            with self.subTest(make.__name__):
                self.setUp()
                sentinel = make()
                before = os.path.lexists(sentinel), os.path.islink(sentinel)
                cases = self.cases_file()
                base = ("--archive", str(self.archive), "--today", TODAY)
                with self.registry_patched():
                    code_v, res_v = self.cli("verify", *base)
                    code_s, res_s = self.cli("schedule", *base)
                    code_p, res_p = self.cli("publish", *base, "--cases", str(cases))
                self.assertEqual((code_v, code_s, code_p), (1, 1, 2))
                self.assertEqual(self.codes(res_p), ["archive_unreadable"])
                for res in (res_v, res_s, res_p):
                    self.assertNotIn(str(self.root), json.dumps(res))
                self.assertEqual((os.path.lexists(sentinel), os.path.islink(sentinel)), before)

    @unittest.skipIf(os.geteuid() == 0, "root bypasses directory permissions")
    def test_real_permission_denied_parent_is_unknown_not_creatable(self) -> None:
        locked = self.root / "locked"
        locked.mkdir()
        self.archive = locked / "archive"
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o700)
        ver = self.go("verify")
        sched = self.go("schedule")
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((ver["status"], ver["latest"]), ("problem", None))
        self.assertEqual((sched["status"], sched["due"]), ("problem", None))
        self.assertEqual((pub["status"], self.codes(pub)), ("refused", ["archive_unreadable"]))
        for res in (ver, sched, pub):
            self.assertNotIn(str(self.root), json.dumps(res))

    def test_oserror_without_a_reason_is_reported_without_the_path(self) -> None:
        self.archive.mkdir()
        with patch.object(rp, "verify", side_effect=OSError(str(self.archive))):
            ver = self.go("verify")
        self.assertEqual(ver["status"], "problem")
        self.assertNotIn(str(self.root), json.dumps(ver))

    def test_absent_directory_stays_creatable_for_first_run(self) -> None:
        ver = self.go("verify")
        sched = self.go("schedule")
        self.assertEqual((ver["count"], ver["problems"], ver["overdue"]), (0, [], True))
        self.assertEqual(
            (sched["status"], sched["due"], sched["next_window_start"]), ("due", True, TODAY)
        )
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(pub["status"], "published")
        self.assertEqual(len(list(self.archive.iterdir())), 1)

    def test_absent_folder_below_a_link_to_a_real_folder_is_creatable(self) -> None:
        real = self.root / "real"
        real.mkdir()
        os.symlink(real, self.root / "link")
        self.archive = self.root / "link" / "archive"
        sched = self.go("schedule")
        self.assertEqual((sched["status"], sched["due"]), ("due", True))
        self.assertEqual(self.go("publish", cases=open_cases(), as_of=AS_OF)["status"], "published")

    def test_store_status_is_a_problem_for_a_regular_file_archive(self) -> None:
        data = self.root / "zavaforward.json"
        data.write_text(json.dumps({"as_of": AS_OF, "staff": [], "cases": open_cases()}))
        store = Store(str(data))
        store.save()
        Path(store._ranking_archive()).write_text("not a folder")
        manager = {"email": "pam@example.test", "role": "Retrofit Programme Manager"}
        status = store.ranking_publication_status(manager)
        self.assertTrue(status["problems"])


class BlobArchiveRunnerTests(RunnerBase):
    """The runner against the Blob archive on a mock REST transport (Refs #1258)."""

    def setUp(self) -> None:
        super().setUp()
        from ranking_blob_fixture import SAS, URL, FakeBlobContainer
        from zava_forward.core import ranking_archive_blob as rab

        self.fake = FakeBlobContainer(page_size=1)
        self.archive = rab.BlobRankingArchive(
            URL, "ranking-archive", sas=SAS, transport=self.fake, env={}
        )  # type: ignore[assignment]

    def test_publish_repeat_and_verify_without_a_capacity_or_file_probe(self) -> None:
        def no_probe(_: Any) -> int:
            raise AssertionError("capacity probe used for Blob")

        first = self.go("publish", cases=open_cases(), as_of=AS_OF, free_bytes=no_probe)
        self.assertEqual((first["status"], first["written"]), ("published", True))
        self.assertEqual(first["path"], next(iter(self.fake.blobs)))
        again = self.go("publish", cases=open_cases(), as_of=AS_OF, free_bytes=no_probe)
        self.assertEqual((again["status"], again["written"]), ("already_published", False))
        self.assertEqual(len(self.fake.blobs), 1)
        ver = self.go("verify")
        self.assertEqual((ver["status"], ver["count"], ver["problems"]), ("ok", 1, []))
        self.assertEqual(self.go("schedule")["status"], "current")

    def test_uncertain_write_is_committed_unconfirmed_with_no_rollback_or_secret(self) -> None:
        self.fake.put_faults = ["lost"]
        res = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(
            (res["status"], res["uncertainty"]["code"], res["written"]),
            ("committed_unconfirmed", "committed_unconfirmed", None),
        )
        self.assertEqual(len(self.fake.blobs), 1)
        text = json.dumps(res)
        for secret in ("SENTINEL", "acct.blob.core.windows.net", "ranking-archive/", "was written"):
            self.assertNotIn(secret, text)
        retry = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((retry["status"], retry["written"]), ("already_published", False))

    def test_definite_refusal_and_unreadable_listing_are_refusals_never_empty(self) -> None:
        self.fake.put_faults = [403]
        res = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((res["status"], self.codes(res)), ("refused", ["publish_failed"]))
        self.assertNotIn("SENTINEL", json.dumps(res))
        self.fake.list_status = 500
        ver = self.go("verify")
        self.assertEqual((ver["status"], ver["overdue"], ver["count"]), ("problem", None, 0))
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual(self.codes(pub), ["archive_unreadable"])
        self.assertEqual(self.fake.blobs, {})

    def test_structurally_invalid_200_listing_is_unreadable_and_sends_no_put(self) -> None:
        for body in (b"<Error><Code>InternalError</Code></Error>", b"<EnumerationResults/>"):
            self.fake.list_body = body
            ver = self.go("verify")
            self.assertEqual((ver["status"], ver["overdue"], ver["count"]), ("problem", None, 0))
            pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
            self.assertEqual(self.codes(pub), ["archive_unreadable"])
            self.assertEqual(self.fake.blobs, {})
            self.assertEqual(self.fake.requests("PUT"), [])
        self.fake.list_body = b"<EnumerationResults><Blobs/></EnumerationResults>"
        empty = self.go("verify")
        self.assertEqual((empty["overdue"], empty["count"], empty["problems"]), (True, 0, []))

    def test_cli_blob_selection_requires_configuration_and_excludes_a_folder(self) -> None:
        base = ["--today", TODAY]
        with patch.dict(os.environ, {}, clear=True):
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                code = runner.main(["verify", "--blob", *base])
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err.getvalue())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            runner.main(["verify", "--blob", "--archive", str(self.root), *base])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            runner.main(["verify", *base])
        env = {
            "ZF_RANKING_ARCHIVE": "azure-blob",
            "ZF_BLOB_ACCOUNT_URL": "https://acct.blob.core.windows.net",
            "ZF_RANKING_BLOB_CONTAINER": "ranking-archive",
            "ZF_BLOB_SAS": "sig=SENTINEL",
        }
        with (
            patch.dict(os.environ, env),
            patch("zava_forward.core.documents.urllib_transport", self.fake),
        ):
            code, res = self.cli("verify", "--blob", *base)
        self.assertEqual(code, 1)
        self.assertEqual(res["count"], 0)


class BlobArchivePathHealthTests(RunnerBase):
    """An unknown or unreadable Blob listing is never a healthy empty archive (Refs #1259)."""

    def setUp(self) -> None:
        super().setUp()
        from ranking_blob_fixture import SAS, URL, FakeBlobContainer
        from zava_forward.core import ranking_archive_blob as rab

        self.fake = FakeBlobContainer(page_size=1)
        self.listing: Any = None

        def transport(method: str, url: str, headers: Any, body: Any, timeout: int = 20) -> Any:
            if self.listing is not None and "comp=list" in url:
                return self.listing(url)
            return self.fake(method, url, headers, body, timeout)

        self.archive = rab.BlobRankingArchive(
            URL, "ranking-archive", sas=SAS, transport=transport, env={}
        )  # type: ignore[assignment]

    def unreachable(self, url: str) -> Any:
        from zava_forward.core.documents import DocumentStoreError

        raise DocumentStoreError(f"storage unreachable: {url}")

    def second_page_fails(self, url: str) -> Any:
        if "marker=" in url:
            return 500, {}, b""
        name = "ranking-1.0.0-2026-11-05-aaaaaaaaaaaa.json"
        page = f"<EnumerationResults><Blobs><Blob><Name>{name}</Name></Blob></Blobs>"
        return 200, {}, (page + "<NextMarker>next</NextMarker></EnumerationResults>").encode()

    def endless(self, url: str) -> Any:
        return (
            200,
            {},
            b"<EnumerationResults><Blobs/><NextMarker>again</NextMarker></EnumerationResults>",
        )

    def scenarios(self) -> list[tuple[str, str]]:
        def status(code: int) -> Any:
            def apply() -> None:
                self.fake.list_status = code

            return apply

        def body(text: bytes) -> Any:
            def apply() -> None:
                self.fake.list_body = text

            return apply

        def hook(fn: Any) -> Any:
            def apply() -> None:
                self.listing = fn

            return apply

        self.setups = {
            "403": (status(403), "listing refused (HTTP 403)"),
            "404 missing container": (status(404), "listing refused (HTTP 404)"),
            "500": (status(500), "listing refused (HTTP 500)"),
            "transport failure": (hook(self.unreachable), "listing failed: storage unreachable"),
            "malformed body": (body(b"<Error/>"), "listing was unreadable"),
            "later page fails": (hook(self.second_page_fails), "listing refused (HTTP 500)"),
            "endless pagination": (hook(self.endless), "listing did not finish"),
        }
        return [(label, text) for label, (_, text) in self.setups.items()]

    def test_unreadable_listing_is_unknown_for_schedule_verify_and_publish_with_no_put(
        self,
    ) -> None:
        for label, text in self.scenarios():
            with self.subTest(label):
                self.fake.list_status, self.fake.list_body, self.listing = 200, None, None
                self.setups[label][0]()
                ver = self.go("verify")
                sched = self.go("schedule")
                pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
                self.assertEqual(
                    (ver["status"], ver["count"], ver["latest"], ver["overdue"]),
                    ("problem", 0, None, None),
                )
                self.assertEqual(
                    (sched["status"], sched["due"], sched["next_window_start"]),
                    ("problem", None, None),
                )
                self.assertEqual(
                    (pub["status"], self.codes(pub)), ("refused", ["archive_unreadable"])
                )
                self.assertIn(text, ver["problems"][0])
                self.assertEqual(self.fake.requests("PUT"), [])
                self.assertEqual(self.fake.blobs, {})
                shown = json.dumps([ver, sched, pub])
                for secret in (
                    "SENTINEL",
                    "acct.blob.core.windows.net",
                    "ranking-archive",
                    "sv=2022",
                ):
                    self.assertNotIn(secret, shown)

    def test_valid_empty_listing_is_a_first_run_and_publish_proceeds(self) -> None:
        self.fake.list_body = b"<EnumerationResults><Blobs/></EnumerationResults>"
        ver = self.go("verify")
        self.assertEqual((ver["count"], ver["problems"], ver["overdue"]), (0, [], True))
        self.fake.list_body = None
        pub = self.go("publish", cases=open_cases(), as_of=AS_OF)
        self.assertEqual((pub["status"], pub["written"]), ("published", True))
        self.assertEqual(self.go("verify")["count"], 1)


if __name__ == "__main__":
    unittest.main()
