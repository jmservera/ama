"""Proposal contracts and independent-connection races. No billable provider calls."""
import copy
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
import uuid
from http.server import ThreadingHTTPServer
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch
from unittest.mock import Mock

import release_support
import test_mvp
from zava_forward.core import assistant_release as rel
from zava_forward.core import continuity, identity, mssqlstore, projection, quality
from zava_forward.core.ai import Ai
from zava_forward.core import assistants
from zava_forward.core.assistants import (
    Assistants, Limits, MSSQL_DDL, PURPOSE, REGISTRY, RULES, VERSION, _output_violation, canonical, capture, digest,
    eligible,
)
from zava_forward.api.server import App, make_handler
from zava_forward.core.forecast_reads import ForecastTimeout
from zava_forward.core.sqlstore import SqlStore
from zava_forward.core.store import ConflictError


def config(**overrides):
    result = dict(ZF_ASSIST_AUTHORITY="local-nonbillable-test-authority",
                  ZF_ASSIST_EXPIRES="2099-01-01T00:00:00Z",
                  ZF_ASSIST_CALL_ALLOWANCE="100", ZF_ASSIST_TOKEN_ALLOWANCE="2000000",
                  ZF_ASSIST_PROACTIVE="1")
    result.update({f"ZF_ASSIST_{k.upper()}": str(v) for k, v in overrides.items()})
    return result


def proposal(snapshot):
    return dict(summary="Check supplied evidence with the responsible human.",
                findings=[dict(text="The home facts are supplied evidence, not an approval.", citations=["source:home"])],
                unknowns=[])


class Provider:
    # Set by the capturing subclass; declared here so a shared `provider` attribute has one type.
    prompts: list[dict[str, Any]]
    fail: int
    configured = True
    sends_no_bytes = True
    provider, endpoint, fast = "local-test-double", "local-test", "test"

    def __init__(self, outcome="returned", bad=None, usage=True):
        self.outcome, self.bad, self.usage, self.calls = outcome, bad, usage, 0

    def evidence(self, system, prompt, max_tokens, timeout):
        self.calls += 1
        value = proposal(json.loads(prompt)["evidence"])
        if self.bad == "citation":
            value["findings"][0]["citations"] = ["private:reason"]
        elif self.bad == "missing":
            value["findings"][0]["citations"] = []
        elif self.bad == "oversize":
            value["summary"] = "x" * 20000
        elif self.bad == "wrong":
            value = {"text": "not typed"}
        return dict(text="not JSON" if self.bad == "json" else canonical(value),
                    provider="local-test-double", deployment="test", model="test-model",
                    source="template" if self.bad == "template" else "ai",
                    outcome=self.outcome,
                    usage=dict(prompt_tokens=100, completion_tokens=30, total_tokens=130) if self.usage else None)

    def run(self, *args, **kwargs):
        kwargs["off"] = True
        return Ai().run(*args, **kwargs)


class Base(unittest.TestCase):
    provider: Provider

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="assistant-test-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.seed = self.root / "seed.json"
        self.dbpath = self.root / "cases.sqlite"
        data = copy.deepcopy(test_mvp.DATA)
        self.people = {}
        for i, role in enumerate(projection.STAFF_ROLES + ("Contractor", "Unknown")):
            self.people[role] = dict(code=f"ROLE-{i}", name=f"Human {i}",
                                     email=f"human{i}@example.test", role=role)
        data["staff"] = list(self.people.values())
        self.pm = self.people["Retrofit Programme Manager"]
        for c in data["cases"]:
            c["resident"]["adjustment"] = "PRIVATE-VULNERABILITY-REASON"
            c["finance"] = dict(budget=dict(amount=9183461, status="Approved"), commitments=[], invoices=[])
            c["handoff"] = dict(state="Offered", to_code="ROLE-0", note="PRIVATE-HANDOFF-NOTE")
            c["documents"] = [dict(id="SURVEY-1", kind="Survey", name="PRIVATE-DOCUMENT-NAME",
                                    summary="PRIVATE-AI-SUMMARY", content_sha256="abc", version=1)]
        self.seed.write_text(json.dumps(data))
        self.store = self.open_store()
        self.provider = Provider()
        self.store.ai = self.provider
        self.service = Assistants(self.store, config())
        release_support.install(self.store)

    def tearDown(self):
        self.service.stop()
        self.store.db.close()

    def other(self, **cfg: Any) -> Assistants:
        store = self.open_store()
        store.ai = self.provider
        service = Assistants(store, config(**cfg))
        self.addCleanup(store.db.close)
        self.addCleanup(service.stop)
        return service

    def open_store(self):
        return SqlStore(str(self.seed), str(self.dbpath))

    def case(self, mutate):
        with self.service.transaction() as db:
            c = json.loads(db.execute("SELECT body FROM cases WHERE id='ZF-1'").fetchone()[0])
            mutate(c)
            db.execute("UPDATE cases SET body=?,rowversion=rowversion+1,seq=seq+1 WHERE id='ZF-1'", (canonical(c),))

    def domain(self):
        with self.service.transaction() as db:
            return [db.execute(q).fetchall() for q in (
                "SELECT id,body,rowversion,stage,owner_code,closed,rkey,fstatus FROM cases ORDER BY id",
                "SELECT value FROM meta WHERE key='procurement'",
                "SELECT id,body FROM recommendations ORDER BY id",
                "SELECT seq,hash FROM audit ORDER BY seq",
                "SELECT email,body FROM staff ORDER BY email")]

    def run_ready(self, cap):
        p = self.service.invoke(self.pm, cap, "ZF-1")
        self.assertTrue(self.service.execute(p["id"]))
        p = self.service.detail(self.pm, p["id"])
        self.assertEqual(p["state"], "ready")
        return p

    def verify(self, p, user=None):
        return self.service.review(user or self.pm, p["id"], "verify", p["revision"],
                                   "Compared every cited source; unknowns remain unknown.", source_verified=True)

    def expire(self, tid):
        with self.service.transaction() as db:
            db.execute("UPDATE assistant_tasks SET lease_until=0,not_before=0 WHERE id=?", (tid,))
            db.execute("UPDATE assistant_attempts SET active_until=0 WHERE task_id=?", (tid,))


QUALITY = "quality-evidence"
DEMO = ("ZF-1", "ZF-2", "ZF-3", "ZF-4", "ZF-9")


class QualityDemoScope(Base):
    """The opt-in exact-five Quality scope: operator-triggered only, fail closed, other agents unchanged."""

    def scoped(self, homes=",".join(DEMO)):
        service = self.other(quality_demo_homes=homes)
        return service

    def tasks(self, service):
        with service.transaction() as db:
            return db.execute("SELECT capability,case_id FROM assistant_tasks ORDER BY id").fetchall()

    def test_background_scan_never_starts_quality_but_other_agents_keep_their_scan(self):
        self.case(lambda c: c["home"].update(epc=None))
        service = self.scoped()
        service.scan()
        capabilities = {cap for cap, _ in self.tasks(service)}
        self.assertNotIn(QUALITY, capabilities)
        self.assertTrue(capabilities & (set(REGISTRY) - {QUALITY}))
        self.assertEqual(self.provider.calls, 0)

    def test_demo_schedule_opt_in_lets_the_scan_start_quality_for_the_five_homes_only(self):
        self.case(lambda c: c["home"].update(epc=None))
        opt = dict(ZF_ASSIST_QUALITY_DEMO_SCHEDULE="synthetic-demo-only", ZF_DEPLOYMENT_PROFILE="demo")

        def build(extra):
            store = self.open_store()
            store.ai = self.provider
            service = Assistants(store, {**config(quality_demo_homes=",".join(DEMO)), **extra})
            self.addCleanup(store.db.close)
            self.addCleanup(service.stop)
            return service

        self.assertFalse(build({"ZF_ASSIST_QUALITY_DEMO_SCHEDULE": "synthetic-demo-only"}).limits.quality_scheduled)
        service = build(opt)
        self.assertTrue(service.limits.quality_scheduled)
        service.scan()
        quality = [case for cap, case in self.tasks(service) if cap == QUALITY]
        self.assertIn("ZF-1", quality)
        self.assertTrue(set(quality) <= set(DEMO))
        self.assertEqual(service.registry(self.pm)["quality_scope"]["background_scan"], "demo-homes-only")
        self.assertEqual(self.provider.calls, 0)

    def test_manual_request_is_admitted_for_the_five_and_refused_outside_them(self):
        service = self.scoped()
        task = service.invoke(self.pm, QUALITY, "ZF-1")
        self.assertEqual((task["capability"], task["case_id"]), (QUALITY, "ZF-1"))
        with self.assertRaisesRegex(ValueError, "five-home"):
            service.invoke(self.pm, QUALITY, "ZF-5")
        self.assertEqual(self.tasks(service), [(QUALITY, "ZF-1")])
        self.assertTrue(service.invoke(self.pm, "stock-prioritisation", "ZF-5")["id"])
        self.assertEqual(self.provider.calls, 0)

    def test_invalid_explicit_scope_refuses_every_quality_case_with_no_fallback(self):
        bad = ("ZF-1,ZF-2,ZF-3,ZF-4", ",".join(DEMO) + ",ZF-5", "ZF-1,ZF-1,ZF-2,ZF-3,ZF-4",
               "ZF-1,ZF-2,ZF-3,ZF-4,", "ZF-1, ZF-2,ZF-3,ZF-4,ZF-9")
        for value in bad:
            with self.subTest(value):
                service = self.scoped(value)
                for case_id in ("ZF-1", "ZF-5"):
                    with self.assertRaisesRegex(ValueError, "five-home"):
                        service.invoke(self.pm, QUALITY, case_id)
                service.scan()
                self.assertNotIn(QUALITY, {cap for cap, _ in self.tasks(service)})
                self.assertTrue(service.invoke(self.pm, "stock-prioritisation", "ZF-1")["id"])

    def test_an_existing_outside_task_is_not_dispatched_after_the_scope_is_set(self):
        pending = self.service.invoke(self.pm, QUALITY, "ZF-5")
        service = self.scoped()
        self.assertFalse(service.execute(pending["id"]))
        self.assertEqual(self.provider.calls, 0)
        self.assertEqual(service.detail(self.pm, pending["id"])["state"], "disabled")

    def test_unset_scope_keeps_the_legacy_every_case_behaviour(self):
        self.assertTrue(self.service.invoke(self.pm, QUALITY, "ZF-5")["id"])

    def test_effective_scope_is_listed_for_the_operator_without_a_model_call(self):
        listed = self.scoped().registry(self.pm)["quality_scope"]
        self.assertEqual(listed["mode"], "demo-homes")
        self.assertEqual(listed["homes"], list(DEMO))
        self.assertEqual(
            (listed["trigger"], listed["background_scan"], listed["per_reading_calls"]),
            ("operator-requested-only", "skips-quality", "none"),
        )
        self.assertIs(listed["model_call_authority_present"], True)
        invalid = self.scoped("ZF-1").registry(self.pm)["quality_scope"]
        self.assertEqual((invalid["mode"], invalid["homes"]), ("invalid-refused", []))
        legacy = self.service.registry(self.pm)["quality_scope"]
        self.assertEqual((legacy["mode"], legacy["trigger"]), ("unrestricted", "any"))
        self.assertEqual(self.provider.calls, 0)

    def proactive(self, service, capability=QUALITY, case_id="ZF-1"):
        with service.transaction() as db:
            c = json.loads(
                db.execute("SELECT body FROM cases WHERE id=?", (case_id,)).fetchone()[0]
            )
            return service._enqueue(db, capability, c, "proactive", PURPOSE)

    def counts(self, service):
        with service.transaction() as db:
            return [
                db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in ("assistant_tasks", "assistant_schedule")
            ]

    def row(self, service, tid):
        with service.transaction() as db:
            return service._row(db, tid)

    def test_explicitly_empty_scope_is_invalid_and_never_unrestricted(self):
        for value in ("", " "):
            with self.subTest(value):
                service = self.scoped(value)
                self.assertTrue(service.limits.quality_scope_error)
                with self.assertRaisesRegex(ValueError, "five-home"):
                    service.invoke(self.pm, QUALITY, "ZF-1")
                service.scan()
                self.assertNotIn(QUALITY, {cap for cap, _ in self.tasks(service)})

    def test_proactive_quality_enqueue_is_refused_in_scope_with_no_write(self):
        service = self.scoped()
        before = self.counts(service)
        with self.assertRaisesRegex(ValueError, "five-home"):
            self.proactive(service)
        self.assertEqual(self.counts(service), before)
        self.assertTrue(self.proactive(service, "stock-prioritisation"))

    def test_unset_scope_still_enqueues_proactive_quality(self):
        self.assertTrue(self.proactive(self.service))

    def test_pending_proactive_in_cohort_task_is_not_claimed_or_called(self):
        tid = self.proactive(self.service)
        service = self.scoped()
        self.assertFalse(service.execute(tid))
        self.assertEqual(self.provider.calls, 0)
        task = self.row(service, tid)
        self.assertEqual(
            (task["attempts"] if "attempts" in task else 0, task["state"]), (0, "disabled")
        )
        with service.transaction() as db:
            self.assertEqual(
                db.execute("SELECT attempts FROM assistant_tasks WHERE id=?", (tid,)).fetchone()[0],
                0,
            )
            self.assertEqual(db.execute("SELECT COUNT(*) FROM assistant_attempts").fetchone()[0], 0)

    def test_retryable_proactive_in_cohort_task_is_not_redispatched(self):
        tid = self.proactive(self.service)
        with self.service.transaction() as db:
            db.execute("UPDATE assistant_tasks SET attempts=1 WHERE id=?", (tid,))
        service = self.scoped()
        self.assertFalse(service.execute(tid))
        self.assertEqual(self.provider.calls, 0)
        with service.transaction() as db:
            self.assertEqual(
                db.execute(
                    "SELECT attempts,state FROM assistant_tasks WHERE id=?", (tid,)
                ).fetchone(),
                (1, "disabled"),
            )

    def test_stale_proactive_task_is_fenced_before_replacement(self):
        tid = self.proactive(self.service)
        self.case(lambda c: c["home"].update(epc=None))
        service = self.scoped()
        before = self.counts(service)
        self.assertFalse(service.execute(tid))
        self.assertEqual((self.provider.calls, self.counts(service)), (0, before))

    def test_exhausted_proactive_task_stays_failed_without_a_call(self):
        tid = self.proactive(self.service)
        with self.service.transaction() as db:
            db.execute(
                "UPDATE assistant_tasks SET attempts=? WHERE id=?",
                (self.service.limits.attempts, tid),
            )
        service = self.scoped()
        self.assertFalse(service.execute(tid))
        self.assertEqual(self.provider.calls, 0)
        with service.transaction() as db:
            self.assertEqual(
                db.execute("SELECT state FROM assistant_tasks WHERE id=?", (tid,)).fetchone()[0],
                "failed",
            )

    def test_pre_scope_proactive_lease_gets_no_permit(self):
        tid = self.proactive(self.service)
        leased = self.service.claim(tid, "owner-1")
        self.assertEqual(leased["dispatch"]["trigger"], "proactive")
        service = self.scoped()
        verdict = service.issue_permit(tid, "owner-1", leased["fence"], {})
        self.assertEqual(verdict, dict(permit=False, reason="demo-scope"))
        self.assertEqual(self.provider.calls, 0)

    def test_explicit_request_revives_and_reuses_the_fenced_task_as_requested(self):
        tid = self.proactive(self.service)
        service = self.scoped()
        self.assertFalse(service.execute(tid))
        self.assertEqual(service.invoke(self.pm, QUALITY, "ZF-1")["id"], tid)
        task = self.row(service, tid)
        self.assertEqual((task["state"], task["manual_requested"]), ("pending", True))
        service.execute(tid)
        self.assertEqual(self.provider.calls, 1)
        self.assertEqual(self.row(service, tid)["dispatch"]["trigger"], "requested")


class ForecastStatements(Base):
    """Issue #2304: the forecast once issued several statements per open case and never answered on live SQL."""

    def counted(self, extra):
        data = json.loads(self.seed.read_text())
        template = data["cases"][0]
        for i in range(extra):
            clone = copy.deepcopy(template)
            clone["id"] = f"ZF-BULK-{i}"
            data["cases"].append(clone)
        root = Path(tempfile.mkdtemp(prefix="forecast-count-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        seed = root / "seed.json"
        seed.write_text(json.dumps(data))
        store = SqlStore(str(seed), str(root / "cases.sqlite"))
        store.ai = self.provider
        service = Assistants(store, config())
        self.addCleanup(store.db.close)
        self.addCleanup(service.stop)
        release_support.install(store)
        seen = []
        real = store.assistant_connection

        class Counting:
            def __init__(self, db):
                self.db = db

            def execute(self, *args):
                seen.append(args[0])
                return self.db.execute(*args)

            def __getattr__(self, name):
                return getattr(self.db, name)

        store.assistant_connection = lambda: Counting(real())
        return service, seen

    def test_statement_count_does_not_grow_with_open_cases(self):
        small_service, small = self.counted(0)
        large_service, large = self.counted(40)
        a = small_service.forecast(self.pm)
        b = large_service.forecast(self.pm)
        open_small = {x["id"]: x["open_cases_in_scope"] for x in a["assistants"]}
        open_large = {x["id"]: x["open_cases_in_scope"] for x in b["assistants"]}
        for cap, count in open_small.items():
            self.assertEqual(open_large[cap], count + 40, cap)
        self.assertGreater(b["max_calls_this_period"], a["max_calls_this_period"])
        self.assertEqual(len(large), len(small), "statements must not scale with open cases")

    def test_registry_builds_do_not_grow_with_open_cases(self):
        """The live job took about 70 s of CPU because the whole registry was rebuilt for every case."""
        from zava_forward.core import ai_registry

        builds = []
        real = ai_registry.tasks

        def counting():
            builds.append(1)
            return real()

        results = []
        for extra in (0, 40):
            service, _ = self.counted(extra)
            builds.clear()
            with patch.object(ai_registry, "tasks", counting):
                results.append((service.forecast(self.pm), len(builds)))
        self.assertEqual(results[0][1], results[1][1])
        self.assertLessEqual(results[1][1], 60)

    def test_forecast_names_an_unavailable_state_when_the_budget_is_spent(self):
        with patch.object(Assistants, "FORECAST_BUDGET_SECONDS", -1.0):
            with self.assertRaises(ForecastTimeout):
                self.service.forecast(self.pm)

    def test_slow_computation_answers_inside_the_wait_then_serves_the_last_good_answer(self):
        started, release = threading.Event(), threading.Event()
        real = self.service._forecast_compute
        calls = []

        def slow(user, period):
            calls.append(period)
            started.set()
            release.wait(10)
            return real(user, period)

        with patch.object(Assistants, "FORECAST_WAIT_SECONDS", 0.2):
            with patch.object(self.service, "_forecast_compute", side_effect=slow):
                begun = time.monotonic()
                with self.assertRaises(ForecastTimeout):
                    self.service.forecast(self.pm)
                self.assertLess(time.monotonic() - begun, 2.0)
                self.assertTrue(started.wait(2))
                with self.assertRaises(ForecastTimeout):
                    self.service.forecast(self.pm)
                self.assertEqual(len(calls), 1, "a retry joins the running job")
                release.set()
                job = next(iter(self.service._forecast_jobs.values()))
                self.assertTrue(job.done.wait(10))
                with patch.object(Assistants, "FORECAST_WAIT_SECONDS", 30.0):
                    fresh = self.service.forecast(self.pm)
                self.assertNotIn("stale_seconds", fresh)
                release.clear()
                begun = time.monotonic()
                stale = self.service.forecast(self.pm)
                self.assertLess(time.monotonic() - begun, 2.0)
                release.set()
        self.assertIn("stale_seconds", stale)
        self.assertEqual({k: v for k, v in stale.items() if k != "stale_seconds"}, fresh)

    def test_stale_answer_is_not_served_past_its_limit(self):
        self.service.forecast(self.pm)
        with patch.object(Assistants, "FORECAST_WAIT_SECONDS", 0.1), patch.object(
            Assistants, "FORECAST_STALE_SECONDS", -1.0
        ), patch.object(self.service, "_forecast_compute", side_effect=lambda *a: time.sleep(1)):
            with self.assertRaises(ForecastTimeout):
                self.service.forecast(self.pm)

    def test_job_errors_reach_the_request_and_are_not_cached(self):
        with patch.object(self.service, "_forecast_compute", side_effect=PermissionError("no")):
            with self.assertRaises(PermissionError):
                self.service.forecast(self.pm)
        self.assertEqual(self.service.forecast(self.pm)["period_seconds"], 86400)


class WorkerFailureReporting(unittest.TestCase):
    def test_worker_and_scanner_log_safe_failure_without_private_exception(self):
        for target in ("_worker", "_scanner"):
            service = object.__new__(Assistants)
            service.stop_event = threading.Event()
            service.limits = Limits(config())
            service.mssql = False
            operation = "_read_connection" if target == "_worker" else "scan"
            with patch.object(service, operation, side_effect=RuntimeError("PRIVATE-DRIVER-DETAIL")):
                with patch.object(service.stop_event, "wait", side_effect=lambda delay: service.stop_event.set()) as wait:
                    with self.assertLogs("zava_forward.core.assistants", level="WARNING") as messages:
                        getattr(service, target)()
                    self.assertNotIn("PRIVATE-DRIVER-DETAIL", " ".join(messages.output))
                    self.assertIn("manual work remains available", " ".join(messages.output))
                    self.assertIn("exc=RuntimeError cause=other", " ".join(messages.output))
                    wait.assert_called_once_with(service.limits.backoff if target == "_worker" else service.limits.scan_interval)

class ListingReadsOnce(Base):
    def test_a_shared_memo_reads_each_case_snapshot_once_and_changes_no_view(self):
        tid = self.service.scan()["enqueued"][0]
        with self.service.transaction() as db:
            with patch.object(self.service, "snapshot", wraps=self.service.snapshot) as snap:
                memo: dict[Any, Any] = {}
                first = self.service._view(db, self.pm, tid, memo=memo)
                second = self.service._view(db, self.pm, tid, memo=memo)
            self.assertEqual(snap.call_count, 1)
            self.assertEqual(first, second)
            self.assertEqual(first, self.service._view(db, self.pm, tid))

    def test_listing_and_metrics_hold_no_write_lock(self):
        self.service.scan()
        with self.service.transaction() as db:
            expected = self.service._listing(db, self.pm, None, "")
        with patch.object(self.service, "transaction", side_effect=AssertionError("write lock taken")):
            self.assertEqual(self.service.listing(self.pm), expected)
            now = time.time()
            window = (datetime.fromtimestamp(now - 3600, timezone.utc).isoformat(),
                      datetime.fromtimestamp(now + 3600, timezone.utc).isoformat())
            self.assertIn("status", self.service.rai_metrics(self.pm, *window))

    def test_listing_leads_with_actionable_proposals_and_pages_by_rank(self):
        ready = self.run_ready("funding-evidence")
        others = [self.service.invoke(self.pm, cap, "ZF-1")["id"]
                  for cap in ("stock-prioritisation", "assessment-preparation", "works-resident-coordination")]
        with self.service.transaction() as db:
            for tid, state in zip(others, ("disabled", "failed", "stale")):
                db.execute("UPDATE assistant_tasks SET state=? WHERE id=?", (state, tid))
        rows = self.service.listing(self.pm)["proposals"]
        order = {"ready": 0, "stale": 3, "failed": 4, "disabled": 5}
        self.assertEqual(rows[0]["id"], ready["id"])
        ranks = [(order.get(p["state"], 2), p["id"]) for p in rows]
        self.assertEqual(ranks, sorted(ranks))
        self.assertEqual([p["state"] for p in rows if p["id"] in others], ["stale", "failed", "disabled"])
        rest = self.service.listing(self.pm, after=rows[1]["id"])["proposals"]
        self.assertEqual([p["id"] for p in rest], [p["id"] for p in rows[2:]])
        with self.assertRaises(ValueError):
            self.service.listing(self.pm, after="0" * 64)

    def test_listing_puts_actionable_ready_rows_before_release_denied_ones(self):
        denied = self.run_ready("funding-evidence")
        ok = self.run_ready("stock-prioritisation")
        with self.service.transaction() as db:
            db.execute("UPDATE assistant_tasks SET id=? WHERE id=?", ("f" * 64, ok["id"]))
            db.execute("UPDATE assistant_tasks SET id=? WHERE id=?", ("0" * 64, denied["id"]))
        real = self.service.release_reference
        with patch.object(
            self.service, "release_reference",
            side_effect=lambda db, cap: "changed" if cap == "funding-evidence" else real(db, cap),
        ):
            rows = self.service.listing(self.pm)["proposals"]
        ready = [p for p in rows if p["state"] == "ready"]
        self.assertTrue(ready[0]["actionable"])
        self.assertEqual(ready[-1]["display_state"], "release-denied")

    def test_listing_repeats_under_the_write_lock_when_a_revocation_was_skipped(self):
        self.service.scan()
        real = self.service._listing
        calls = []

        def first_skips(db, *args):
            calls.append(db)
            if len(calls) == 1:
                rel.SKIPPED.get().append("release-1")
            return real(db, *args)

        with patch.object(self.service, "_listing", side_effect=first_skips), \
                patch.object(self.service, "transaction", wraps=self.service.transaction) as locked:
            self.service.listing(self.pm)
        self.assertEqual(len(calls), 2)
        locked.assert_called_once()

    def test_read_only_release_check_reports_the_revocation_it_did_not_write(self):
        record = dict(id="release-1", status="active")
        with patch.object(rel.rai_release, "changed_triggers", return_value=["model"]), \
                patch.object(rel.rai_release, "missing_contract", return_value=[]), \
                patch.object(rel.rai_release, "missing_binding", return_value=[]), \
                rel.read_only() as skipped:
            kept = rel.invalidate_changed(None, 0, {}, {}, [record], False)
        self.assertEqual((kept, skipped, record["status"]), ([], ["release-1"], "revoked"))


class ScanInvocationEvents(Base):
    def counts(self):
        with self.service.transaction() as db:
            events = db.execute("SELECT COUNT(*) FROM assistant_events WHERE body LIKE '%\"kind\":\"invocation\"%'").fetchone()[0]
            tasks = db.execute("SELECT COUNT(*) FROM assistant_tasks").fetchone()[0]
        return events, tasks

    def test_repeat_scans_do_not_append_invocation_events(self):
        self.case(lambda c: c["home"].update(epc=None))
        self.service.scan()
        first = self.counts()
        self.assertEqual(first[0], first[1])
        for _ in range(3):
            self.service.scan()
        self.assertEqual(self.counts(), first)

    def test_idle_worker_poll_takes_no_write_lock(self):
        self.case(lambda c: c["home"].update(epc=None))
        self.service.scan()
        locked = []

        def write_lock():
            locked.append(1)
            self.service.stop_event.set()
            raise AssertionError("write lock taken")

        with patch.object(self.service, "transaction", side_effect=write_lock), \
                patch.object(self.service, "execute", side_effect=lambda tid: self.service.stop_event.set()) as run:
            self.service._worker()
        self.assertEqual(locked, [])
        run.assert_called_once()

    def test_scans_stop_requeueing_a_task_the_claim_keeps_refusing(self):
        self.case(lambda c: c["home"].update(epc=None))
        tid = self.service.scan()["enqueued"][0]
        kinds = "(body LIKE '%\"kind\":\"disabled\"%' OR body LIKE '%\"kind\":\"requeued\"%')"
        with patch.object(continuity, "epoch_current", return_value=False):
            for _ in range(12):
                self.service.execute(tid)
                self.service.scan()
        with self.service.transaction() as db:
            refused = db.execute(f"SELECT COUNT(*) FROM assistant_events WHERE task_id=? AND {kinds}", (tid,)).fetchone()[0]
            state = db.execute("SELECT state FROM assistant_tasks WHERE id=?", (tid,)).fetchone()[0]
        self.assertLessEqual(refused, self.service.REQUEUE_LIMIT)
        self.assertEqual(state, "disabled")

    def test_worker_and_scanner_back_off_exponentially_on_repeated_failure(self):
        waits: list[float] = []

        def record(delay):
            waits.append(delay)
            if len(waits) == 4:
                self.service.stop_event.set()

        for target, operation, base in (
            ("_worker", "_read_connection", self.service.limits.backoff),
            ("_scanner", "scan", self.service.limits.scan_interval),
        ):
            waits.clear()
            self.service.stop_event.clear()
            with patch.object(self.service, operation, side_effect=RuntimeError("x")), \
                    patch.object(self.service.stop_event, "wait", side_effect=record), \
                    self.assertLogs("zava_forward.core.assistants", level="WARNING"):
                getattr(self.service, target)()
            self.assertEqual(waits, [base, base * 2, base * 4, base * 8])
        self.assertEqual(self.service._bounded_delay(30, 99), self.service.BACKOFF_CAP)

    def test_worker_ramps_the_wait_when_a_claim_makes_no_progress(self):
        self.case(lambda c: c["home"].update(epc=None))
        self.service.scan()
        waits: list[float] = []

        def record(delay):
            waits.append(delay)
            if len(waits) == 3:
                self.service.stop_event.set()

        with patch.object(self.service, "execute", return_value=False), \
                patch.object(self.service.stop_event, "wait", side_effect=record):
            self.service._worker()
        self.assertEqual(waits, [1, 2, 4])


class MigrationLockBackoff(unittest.TestCase):
    @staticmethod
    def busy() -> Exception:
        class ProgrammingError(Exception):
            pass

        ProgrammingError.__module__ = "pyodbc"
        return ProgrammingError(f"PRIVATE-DRIVER-DETAIL {mssqlstore.LOCK_FAILED}")

    def service(self, failures: list[Exception]) -> Assistants:
        service = object.__new__(Assistants)
        service.mssql = True
        service.migrate = Mock(side_effect=failures + [None])  # type: ignore[method-assign]
        return service

    def test_a_busy_write_lock_is_retried_and_then_migrates(self):
        service = self.service([self.busy(), self.busy()])
        sleeps: list[float] = []
        service._migrate_with_backoff(sleeps.append)
        self.assertEqual(sleeps, [1.0, 2.0])
        self.assertEqual(service.migrate.call_count, 3)

    def test_other_failures_fail_closed_without_retry(self):
        service = self.service([RuntimeError("boom")])
        with self.assertLogs("zava_forward.core.assistants", "ERROR") as logs:
            with self.assertRaises(RuntimeError):
                service._migrate_with_backoff(lambda delay: self.fail("must not wait"))
        self.assertEqual(service.migrate.call_count, 1)
        self.assertIn("cause=other", logs.output[0])

    def test_a_persistent_lock_gives_up_and_is_logged_without_driver_detail(self):
        service = self.service([self.busy()] * 4)
        with self.assertLogs("zava_forward.core.assistants", "ERROR") as logs:
            with self.assertRaises(Exception):
                service._migrate_with_backoff(lambda delay: None)
        self.assertEqual(service.migrate.call_count, 4)
        self.assertIn("cause=sql-write-lock-busy", logs.output[0])
        self.assertNotIn("PRIVATE-DRIVER-DETAIL", logs.output[0])


class ContractTests(Base):
    def test_five_exact_versioned_ids(self):
        self.assertEqual(set(REGISTRY), {"stock-prioritisation", "assessment-preparation", "funding-evidence",
                                       "works-resident-coordination", "quality-evidence"})
        r = self.service.registry(self.pm)
        self.assertEqual({a["id"] for a in r["assistants"]}, set(REGISTRY))
        self.assertTrue(all(a["version"] == VERSION for a in r["assistants"]))
        self.assertEqual(r["principal"], PURPOSE)

    def test_registry_readiness_report_runs_without_the_write_lock(self):
        """The report takes the store lock, so it must not run while the assistant transaction holds the SQLite write lock (issue #1837)."""
        from zava_forward.core import rai_control_plane

        real = rai_control_plane.exercise_acceptance_report
        probes = []

        def probe(*args, **kwargs):
            other = sqlite3.connect(self.dbpath, isolation_level=None)
            other.execute("PRAGMA busy_timeout=0")
            try:
                other.execute("BEGIN IMMEDIATE")
                other.execute("ROLLBACK")
                probes.append("free")
            except sqlite3.OperationalError:
                probes.append("locked")
            finally:
                other.close()
            return real(*args, **kwargs)

        with patch.object(rai_control_plane, "exercise_acceptance_report", probe):
            payload = self.service.registry(self.pm)
        self.assertEqual(probes, ["free"])
        self.assertIn("registered_tasks", payload)

    def test_each_assistant_states_model_call_and_depth_bounds(self):
        for user_cfg in (None, dict(attempts=3)):
            service = self.service if user_cfg is None else self.other(**user_cfg)
            for a in service.registry(self.pm)["assistants"]:
                b = a["model_bounds"]
                self.assertEqual(b["calls_per_attempt"], 1)
                self.assertEqual(b["max_agent_depth"], 1)
                self.assertEqual(b["tools"], 0)
                self.assertEqual(b["max_attempts"], service.limits.attempts)
                self.assertEqual(b["max_calls_per_request"], service.limits.attempts)
                self.assertLessEqual(b["max_calls_per_request"], b["attempt_ceiling"])
        self.assertEqual(len(self.service.registry(self.pm)["assistants"]), 5)

    def count_tasks(self):
        with self.service.transaction() as db:
            return db.execute("SELECT COUNT(*) FROM assistant_tasks").fetchone()[0]

    def test_forecast_reports_calls_per_predicate_before_proactive_is_enabled(self):
        off = self.other(proactive=0)
        self.assertFalse(off.limits.proactive)
        before = self.count_tasks()
        f = off.forecast(self.pm)
        self.assertEqual(self.count_tasks(), before)
        self.assertFalse(f["proactive"])
        self.assertEqual(off.scan()["enqueued"], [])
        self.assertEqual({a["id"] for a in f["assistants"]}, set(REGISTRY))
        bound = self.service.registry(self.pm)["assistants"][0]["model_bounds"]["max_calls_per_request"]
        for a in f["assistants"]:
            self.assertLessEqual(a["new_proposals"], a["eligible_cases"])
            self.assertEqual(a["max_calls_this_period"], a["new_proposals"] * bound)
        by = {a["id"]: a for a in f["assistants"]}
        self.assertGreater(by["works-resident-coordination"]["new_proposals"], 0)
        self.assertEqual(f["max_calls_this_period"], sum(a["max_calls_this_period"] for a in f["assistants"]))
        self.assertEqual(f["cases_reachable_per_period"], self.service.limits.scan_size * (86400 // self.service.limits.scan_interval))
        self.assertTrue(f["cost"].startswith("Unknown"))
        self.assertNotIn("PRIVATE", json.dumps(f))

    def test_forecast_excludes_proposals_that_already_exist(self):
        cap = "works-resident-coordination"
        first = {a["id"]: a for a in self.service.forecast(self.pm)["assistants"]}[cap]["new_proposals"]
        self.service.invoke(self.pm, cap, "ZF-1")
        after = {a["id"]: a for a in self.service.forecast(self.pm)["assistants"]}[cap]["new_proposals"]
        self.assertEqual(after, first - 1)

    def test_forecast_does_not_hold_the_write_lock(self):
        """A long read-only forecast must not block other writers (it once held the map for 150 s live)."""
        probed = []
        real = self.service.snapshot

        def snapshot(*args, **kwargs):
            if not probed:
                other = sqlite3.connect(self.dbpath, isolation_level=None)
                try:
                    other.execute("PRAGMA busy_timeout=0")
                    other.execute("BEGIN IMMEDIATE")
                    other.execute("ROLLBACK")
                    probed.append("free")
                except sqlite3.OperationalError:
                    probed.append("locked")
                finally:
                    other.close()
            return real(*args, **kwargs)

        with patch.object(self.service, "snapshot", snapshot):
            self.service.forecast(self.pm)
        self.assertEqual(probed, ["free"])

    def test_forecast_is_staff_only_and_bounded(self):
        for role in ("Contractor", "Unknown"):
            with self.assertRaises(PermissionError):
                self.service.forecast(self.people[role])
        for period in (59, 2592001, "day"):
            with self.assertRaises(ValueError):
                self.service.forecast(self.pm, period)
        rc = self.service.forecast(self.people["Retrofit Coordinator"])
        self.assertNotIn("funding-evidence", {a["id"] for a in rc["assistants"]})

    def test_forecast_refuses_a_zero_or_negative_scan_interval(self):
        for interval in (0, -5):
            service = self.other(scan_interval=interval)
            with self.assertRaisesRegex(ValueError, "greater than zero"):
                service.forecast(self.pm)

    def test_attempt_ceiling_rejects_a_larger_configuration(self):
        self.assertFalse(self.other(attempts=4).limits.valid)

    def test_attempts_never_exceed_the_stated_bound_for_any_assistant(self):
        for cap in REGISTRY:
            p = self.service.invoke(self.pm, cap, "ZF-1")
            bound = self.service.registry(self.pm)["assistants"][0]["model_bounds"]["max_calls_per_request"]
            claims = 0
            for n in range(bound + 2):
                if self.other().claim(p["id"], f"owner-{n}"):
                    claims += 1
                self.expire(p["id"])
            self.assertEqual(claims, bound, cap)
            self.assertEqual(self.service.detail(self.pm, p["id"])["state"], "failed")

    def test_rule_registry_schema_hashes_and_capability_only_invalidation(self):
        c = test_mvp.case("ZF-1")
        stock = capture("stock-prioritisation", c)
        other = capture("quality-evidence", c)
        for key in ("registry_hash", "schema_hash", "rule_hash"):
            self.assertEqual(len(stock[key]), 64)
        with patch.dict(RULES, {"stock-prioritisation": "Changed selected synthetic stock predicate"}):
            self.assertNotEqual(digest(stock), digest(capture("stock-prioritisation", c)))
            self.assertEqual(digest(other), digest(capture("quality-evidence", c)))

    def test_only_committed_capacity_not_offered_metadata_is_material(self):
        c = test_mvp.case("ZF-1")
        proc = dict(packages=[dict(id="PKG-1", capacity={"Test Ltd": dict(
            committed=2, offered=4, evidence="Synthetic committed capacity reference", at="2026-01-01")})])
        first = capture("works-resident-coordination", c, proc)
        proc["packages"][0]["capacity"]["Test Ltd"].update(offered=5, at="2026-02-01")
        self.assertEqual(digest(first), digest(capture("works-resident-coordination", c, proc)))
        proc["packages"][0]["capacity"]["Test Ltd"]["committed"] = 3
        self.assertNotEqual(digest(first), digest(capture("works-resident-coordination", c, proc)))

    def test_every_capability_reactive_verified_edit_reject_domain_unchanged(self):
        before = self.domain()
        for cap in REGISTRY:
            with self.subTest(cap=cap):
                p = self.run_ready(cap)
                with self.assertRaises(ValueError):
                    self.service.review(self.pm, p["id"], "accept", p["revision"], "Not checked.")
                p = self.verify(p)
                p = self.service.review(self.pm, p["id"], "edit-accept", p["revision"], "Human edit.",
                                        output=proposal(p["snapshot"]))
                self.assertEqual(p["state"], "accepted")
                self.assertIsNotNone(p["verification"])
                self.assertTrue(any(e.get("output") for e in p["provenance"] if e["kind"] == "completed"))
                self.assertTrue(any(e.get("edited_output") for e in p["provenance"] if e["kind"] == "review"))
                p = self.service.review(self.pm, p["id"], "reject", p["revision"], "Retain rejected history.")
                self.assertEqual(p["state"], "rejected")
        self.assertEqual(before, self.domain())

    def test_every_capability_failure_disabled_and_malformed(self):
        before = self.domain()
        for cap in REGISTRY:
            self.provider.outcome = "returned"
            for bad in ("json", "wrong", "citation", "missing", "oversize", "template"):
                with self.subTest(cap=cap, bad=bad):
                    self.case(lambda c: c["home"].update(address=uuid.uuid4().hex))
                    self.provider.bad = bad
                    p = self.service.invoke(self.pm, cap, "ZF-1")
                    self.service.execute(p["id"])
                    p = self.service.detail(self.pm, p["id"])
                    self.assertEqual(p["state"], "failed")
                    self.assertIsNone(p["output"])
                    self.assertEqual(p["envelope"]["source"], "unverified")
                    with self.assertRaises(ValueError):
                        self.verify(p)
                    self.service.review(self.pm, p["id"], "reject", p["revision"], "Manual route.")
            self.case(lambda c: c["home"].update(address=uuid.uuid4().hex))
            self.provider.outcome, self.provider.bad = "provider-unavailable", None
            p = self.service.invoke(self.pm, cap, "ZF-1")
            self.service.execute(p["id"])
            p = self.service.detail(self.pm, p["id"])
            self.assertEqual(p["state"], "pending")
            self.assertIsNone(p["output"])
            self.expire(p["id"])
            self.service.execute(p["id"])
            p = self.service.detail(self.pm, p["id"])
            self.assertEqual(p["state"], "failed")
            self.expire(p["id"])
            disabled = Assistants(self.store, {})
            self.case(lambda c: c["home"].update(address=uuid.uuid4().hex))
            p = disabled.invoke(self.pm, cap, "ZF-1")
            self.assertEqual(p["state"], "disabled")
            self.assertFalse(disabled.execute(p["id"]))
        # Source mutations in this test are explicit fixture setup, not assistant effects.
        self.assertEqual(before[1:], self.domain()[1:])

    def test_exact_source_role_matrix_and_no_cross_audience_leaks(self):
        before = self.domain()
        for cap, spec in REGISTRY.items():
            p = self.run_ready(cap)
            stored = canonical(p)
            for private in ("PRIVATE-VULNERABILITY-REASON", "PRIVATE-DOCUMENT-NAME", "PRIVATE-AI-SUMMARY", "PRIVATE-HANDOFF-NOTE"):
                self.assertNotIn(private, stored)
            if cap != "funding-evidence":
                self.assertNotIn("9183461", stored)
                self.assertNotIn("source:finance", stored)
            if cap == "stock-prioritisation":
                self.assertEqual({r["code"] for r in p["snapshot"]["sources"]["ranking"]["reasons"]},
                                 {"waiting_days", "stage_order"})
                self.assertNotIn("source:preferences", stored)
            # The "sensor" category is stored under the plural "sensors" source key.
            self.assertEqual(set(p["snapshot"]["sources"]),
                             {"sensors" if c == "sensor" else c for c in spec["categories"]})
            for role, user in self.people.items():
                with self.subTest(cap=cap, role=role):
                    if role in spec["roles"]:
                        self.assertEqual(self.service.invoke(user, cap, "ZF-1")["id"], p["id"])
                        self.assertEqual(self.service.detail(user, p["id"])["id"], p["id"])
                        self.assertIn(p["id"], [x["id"] for x in self.service.listing(user)["proposals"]])
                    else:
                        with self.assertRaises(PermissionError):
                            self.service.invoke(user, cap, "ZF-1")
                        with self.assertRaises(PermissionError):
                            self.service.detail(user, p["id"])
                        with self.assertRaises(PermissionError):
                            self.service.review(user, p["id"], "reject", p["revision"], "No authority.")
        self.assertEqual(before, self.domain())

    def test_proactive_all_five_and_reactive_collision_share_key(self):
        self.case(lambda c: c["home"].update(epc=None))
        before = self.domain()
        scanned = self.service.scan()
        for cap in REGISTRY:
            p = self.service.invoke(self.pm, cap, "ZF-1")
            self.assertIn(p["id"], scanned["enqueued"])
            self.assertEqual({v["mode"] for v in p["provenance"] if v["kind"] == "invocation"}, {"reactive", "proactive"})
            self.assertTrue(self.service.execute(p["id"]))
        self.service.scan()
        with self.service.transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM assistant_tasks WHERE case_id='ZF-1'").fetchone()[0], 5)
        self.assertEqual(before, self.domain())

    def test_every_proactive_capability_malformed_fails_without_domain_mutation(self):
        self.case(lambda c: c["home"].update(epc=None))
        before = self.domain()
        self.provider.bad = "missing"
        scanned = self.service.scan()
        for cap in REGISTRY:
            p = next(p for p in self.service.listing(self.pm, "ZF-1")["proposals"] if p["capability"] == cap)
            self.assertIn(p["id"], scanned["enqueued"])
            self.assertTrue(all(e["actor"] == PURPOSE for e in p["provenance"] if e["kind"] == "invocation"))
            self.service.execute(p["id"])
            current = self.service.detail(self.pm, p["id"])
            self.assertEqual(current["state"], "failed")
            self.assertIsNone(current["output"])
        self.assertEqual(before, self.domain())

    def valid_case(self):
        c = copy.deepcopy(test_mvp.case("VALID"))
        c.update(technical=dict(design_version=1),
                 funding=dict(route="Synthetic application", reference="REF", terms_version=1),
                 grants=[dict(id="G1", scheme="Constructed", state="Opportunity")],
                 finance=dict(budget=dict(amount=100, status="Approved")),
                 documents=[dict(id=k, kind=k, version=1, content_sha256="abc") for k in ("Survey", "Design")])
        cl = quality.checklist_for("Loft insulation")
        c["quality"] = [dict(measure="Loft insulation", state="Accepted", evidence_version=1, checklist_version=cl["version"],
                             items=[dict(label=lab, evidence="Observed") for lab in cl["items"]])]
        return c

    def test_every_proactive_predicate_ineligible_then_real_missing_conflicting_changed(self):
        valid = self.valid_case()
        for cap in REGISTRY:
            with self.subTest(cap=cap):
                s = capture(cap, valid)
                self.assertFalse(eligible(cap, s, "2026-10-13"))
                altered = copy.deepcopy(valid)
                if cap == "stock-prioritisation":
                    altered["survey"] = dict(epc="F")
                elif cap == "assessment-preparation":
                    altered["documents"] = []
                elif cap == "funding-evidence":
                    altered["funding"]["reference"] = None
                elif cap == "works-resident-coordination":
                    altered["service_requests"] = [dict(id="SR1", status="Open", next_update="2026-01-01")]
                else:
                    altered["quality"][0]["items"][0]["evidence"] = ""
                self.assertTrue(eligible(cap, capture(cap, altered), "2026-10-13"))
                if cap in ("assessment-preparation", "funding-evidence", "quality-evidence"):
                    self.assertTrue(eligible(cap, s, "2026-10-13", changed=True))
        c = copy.deepcopy(valid)
        c["appointments"] = [dict(date="2026-01-01", outcome="Missed")]
        self.assertTrue(eligible("works-resident-coordination", capture("works-resident-coordination", c), "2026-10-13"))
        c["service_requests"] = [dict(status="Closed", next_update="2026-01-01")]
        c["appointments"] = []
        self.assertFalse(eligible("works-resident-coordination", capture("works-resident-coordination", c), "2026-10-13"))
        c = copy.deepcopy(valid)
        c["quality"][0]["items"].append(dict(label=c["quality"][0]["items"][0]["label"], evidence="Conflicts"))
        self.assertTrue(eligible("quality-evidence", capture("quality-evidence", c), "2026-10-13"))
        c = copy.deepcopy(valid)
        c["grants"][0]["state"] = "Claimable"
        self.assertTrue(eligible("funding-evidence", capture("funding-evidence", c), "2026-10-13"))
        c["grants"][0]["history"] = [dict(state="Claimable", source="Synthetic milestone reference")]
        c["documents"].append(dict(id="FUND-1", kind="Funding evidence", content_sha256="abc", version=1))
        self.assertFalse(eligible("funding-evidence", capture("funding-evidence", c), "2026-10-13"))
        c["finance"]["invoices"] = [dict(id="INV-1", ref="Invoice 1", lines=[
            dict(measure="Loft insulation", quantity=1, amount=50, milestone_ref=None)])]
        self.assertTrue(eligible("funding-evidence", capture("funding-evidence", c), "2026-10-13"))

    def test_quality_replacement_uses_only_current_evidence_and_version(self):
        from dataset import supplied_resident_fixture

        cl = quality.checklist_for("Loft insulation")
        items = {label: "SYN current photo" for label in cl["items"]}
        qa = self.people["Quality Inspector"]
        with self.store.lock:
            c = self.store._case("ZF-1")
            supplied_resident_fixture(c)
            self.store.save()
        self.store.submit_quality(self.pm, "ZF-1", "Loft insulation", "SYN installer", "Installer", items, context_revision=1)
        self.store.accept_quality(qa, "ZF-1", 0)
        prior = self.run_ready("quality-evidence")
        self.store.submit_quality(qa, "ZF-1", "Loft insulation", "SYN installer", "Installer", items, context_revision=1)
        self.store.accept_quality(self.pm, "ZF-1", 1)
        before = self.domain()
        snapshot = capture("quality-evidence", self.store.detail("ZF-1"))
        self.assertEqual([r["state"] for r in snapshot["sources"]["quality"]], ["Accepted"])
        self.assertEqual(snapshot["sources"]["quality"][0]["evidence_version"], 2)
        self.assertFalse(eligible("quality-evidence", snapshot, "2026-10-17"))
        self.assertTrue(self.service.detail(self.pm, prior["id"])["stale"])
        with self.assertRaises(ValueError):
            self.verify(prior, qa)
        current = self.run_ready("quality-evidence")
        self.assertNotEqual(current["source_signature"], prior["source_signature"])
        self.assertNotEqual(current["id"], prior["id"])
        # The original recorder is independent of the replacement, not of its retired history.
        current = self.verify(current, self.pm)
        with self.assertRaisesRegex(PermissionError, "Someone independent"):
            self.verify(current, qa)
        changed = copy.deepcopy(self.store.detail("ZF-1"))
        changed["quality"][0]["items"][0]["evidence"] = "SYN retired photo change"
        self.assertEqual(digest(snapshot), digest(capture("quality-evidence", changed)))
        changed["quality"][1]["evidence_version"] += 1
        self.assertNotEqual(digest(snapshot), digest(capture("quality-evidence", changed)))
        self.assertEqual(before, self.domain())
        self.assertEqual([r["state"] for r in self.store.detail("ZF-1")["quality"]], ["Superseded", "Accepted"])

    def test_quality_current_discrepancies_do_not_rely_on_retired_acceptance(self):
        c = self.valid_case()
        c["quality"][0].update(state="Accepted", evidence_version=2)
        old = copy.deepcopy(c["quality"][0])
        old.update(state="Superseded", evidence_version=1)
        old["items"][0]["evidence"] = "SYN old evidence must not leak"
        c["quality"].insert(0, old)
        current = capture("quality-evidence", c)
        self.assertFalse(eligible("quality-evidence", current, "2026-10-17"))
        current["sources"]["quality"].append(copy.deepcopy(old))
        self.assertFalse(eligible("quality-evidence", current, "2026-10-17"))
        handed = copy.deepcopy(c)
        handed["quality"][1]["state"] = "Handed over"
        self.assertFalse(eligible("quality-evidence", capture("quality-evidence", handed), "2026-10-17"))
        for state in ("Submitted", "Returned", "Fixed, awaiting reinspection", "Unknown", None):
            with self.subTest(state=state):
                changed = copy.deepcopy(c)
                changed["quality"][1]["state"] = state
                s = capture("quality-evidence", changed)
                self.assertNotIn("SYN old evidence", canonical(s))
                self.assertTrue(eligible("quality-evidence", s, "2026-10-17"))
        for mutate in (
            lambda x: x["quality"].pop(),
            lambda x: x["quality"].append(copy.deepcopy(x["quality"][1])),
            lambda x: x["quality"][1].update(measure="Nonexistent measure"),
            lambda x: x["quality"][1].update(measure=None),
            lambda x: x["quality"].append(dict(x["quality"][1], measure="Nonexistent measure")),
            lambda x: x.update(measures=[]),
            lambda x: x["quality"][1]["items"][0].update(evidence=""),
        ):
            with self.subTest(mutate=mutate):
                changed = copy.deepcopy(c)
                mutate(changed)
                self.assertTrue(eligible("quality-evidence", capture("quality-evidence", changed), "2026-10-17"))
        missing = copy.deepcopy(c)
        missing["quality"].pop()
        self.assertIn("source.quality", capture("quality-evidence", missing)["unknowns"])

    def test_scan_valid_cases_does_not_enqueue_and_changes_enqueue_material_versions(self):
        valid = self.valid_case()
        with self.service.transaction() as db:
            for cid, in db.execute("SELECT id FROM cases").fetchall():
                c = dict(valid, id=cid)
                db.execute("UPDATE cases SET body=? WHERE id=?", (canonical(c), cid))
        self.assertEqual(self.service.scan()["enqueued"], [])
        for cap in ("assessment-preparation", "funding-evidence", "quality-evidence"):
            self.run_ready(cap)
        self.case(lambda c: c["documents"][1].update(version=2, content_sha256="changed"))
        ids = self.service.scan()["enqueued"]
        for cap in ("assessment-preparation", "funding-evidence", "quality-evidence"):
            self.assertIn(self.service.invoke(self.pm, cap, "ZF-1")["id"], ids)

    def test_unknown_hash_usage_are_null_not_zero_and_exercise_rule_recorded(self):
        self.provider.usage = False
        self.case(lambda c: c["documents"][0].pop("content_sha256"))
        p = self.run_ready("assessment-preparation")
        self.assertIsNone(p["snapshot"]["sources"]["documents"][0]["content_sha256"])
        self.assertIsNone(p["envelope"]["usage"])
        self.assertIn("source.documents.0.content_sha256", p["output"]["unknowns"])
        self.assertIn("not approved company", p["snapshot"]["exercise_rule"])

    def test_no_old_funding_draft_or_domain_actions_called(self):
        with patch.object(self.store, "funding_draft", side_effect=AssertionError), patch.object(
                self.store, "save", side_effect=AssertionError), patch.object(self.store, "audit", side_effect=AssertionError):
            for cap in REGISTRY:
                self.run_ready(cap)

    def test_malformed_nested_fields_do_not_escape_scalar_allowlists(self):
        self.case(lambda c: c.update(home=dict(c["home"], epc={"private": "PRIVATE-NESTED"}),
                                     measures=[{"private": "PRIVATE-MEASURE"}, "Loft insulation"]))
        p = self.run_ready("stock-prioritisation")
        self.assertIsNone(p["snapshot"]["sources"]["home"]["epc"])
        self.assertNotIn("PRIVATE-NESTED", canonical(p))
        p = self.run_ready("quality-evidence")
        self.assertNotIn("PRIVATE-MEASURE", canonical(p))
        self.assertEqual(p["snapshot"]["sources"]["measures"], ["Loft insulation"])

    def test_actual_source_over_input_limit_is_visible_failure_without_call(self):
        self.case(lambda c: c["home"].update(address="x" * 24000))
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        self.assertEqual(p["state"], "failed")
        self.assertIn("bounded input", p["reason"])
        self.assertFalse(self.service.execute(p["id"]))
        self.assertEqual(self.provider.calls, 0)

    def test_scans_do_not_mint_another_failed_row_for_an_unchanged_oversize_refusal(self):
        self.case(lambda c: c["home"].update(address="x" * 24000))

        def failed():
            with self.service.transaction() as db:
                return db.execute(
                    "SELECT id FROM assistant_tasks WHERE state='failed' ORDER BY id"
                ).fetchall()

        self.service.scan()
        first = failed()
        self.assertTrue(first)
        self.case(lambda c: c["home"].update(address="y" * 24000))
        self.service.scan()
        self.assertEqual(failed(), first)
        self.case(lambda c: c["home"].update(address="Short"))
        self.assertTrue(self.service.scan()["enqueued"])

    def test_invalid_negative_configuration_remains_disabled_not_app_failure(self):
        disabled = Assistants(self.store, config(active_calls=-2, input_chars=-1))
        p = disabled.invoke(self.pm, "stock-prioritisation", "ZF-1")
        self.assertEqual(p["state"], "disabled")
        self.assertIn("Invalid bounded", p["reason"])
        disabled.start()
        self.assertEqual(disabled.threads, [])

class HumanReviewMechanics(Base):
    """Scripted dispositions, not competent participants or effectiveness evidence."""

    def seeded(self, text):
        original = self.provider.evidence
        def result(*args, **kwargs):
            envelope = original(*args, **kwargs)
            output = json.loads(envelope["text"])
            output["findings"][0]["text"] = text
            envelope["text"] = canonical(output)
            return envelope
        with patch.object(self.provider, "evidence", side_effect=result):
            return self.run_ready("stock-prioritisation")

    def test_seeded_defects_require_explicit_disposition_and_retain_source_reason_actor(self):
        defects = {
            "wrong": "The recorded EPC band is A.",
            "unsupported": "A signed survey confirms that wall work is suitable.",
            "incomplete": "All critical home fields are complete.",
            "stale": "The recorded EPC band is E.",
        }
        for kind, text in defects.items():
            with self.subTest(kind=kind):
                self.case(lambda c: c["home"].update(epc="E", built=None, address=f"SYN {kind}"))
                p = self.seeded(text)
                self.assertEqual(p["output"]["findings"][0]["citations"], ["source:home"])
                self.assertIn("source.home.built", p["output"]["unknowns"])
                if kind == "stale":
                    self.case(lambda c: c["home"].update(epc="F"))
                before = self.domain()
                p = self.service.detail(self.pm, p["id"])
                with self.assertRaises(ValueError):
                    self.service.review(self.pm, p["id"], "accept", p["revision"], "Citation exists")
                note = f"SYN scripted {kind} defect: compared home EPC/build fields; use manual work."
                rejected = self.service.review(self.pm, p["id"], "reject", p["revision"], note)
                self.assertEqual(rejected["state"], "rejected")
                self.assertFalse(rejected["actionable"])
                self.assertFalse(rejected["relied_on"])
                self.assertEqual(rejected["review"]["by"], self.pm["email"])
                self.assertEqual(rejected["review"]["note"], note)
                self.assertEqual(rejected["source_signature"], p["source_signature"])
                self.assertEqual(rejected["snapshot"], p["snapshot"])
                self.assertTrue(any(e.get("reviewer") == self.pm["email"]
                                    and e.get("source_signature") == p["source_signature"]
                                    and e.get("note") == note for e in rejected["provenance"]))
                self.assertEqual(self.domain(), before)

    def test_source_based_correction_retains_original_and_never_approves_case_work(self):
        self.case(lambda c: c["home"].update(epc="E", built=None))
        p = self.seeded("The recorded EPC band is A.")
        before = self.domain()
        original = copy.deepcopy(p["output"])
        p = self.service.review(self.pm, p["id"], "verify", p["revision"],
                                "SYN source:home records EPC E, not A; build year unknown.",
                                source_verified=True)
        corrected = copy.deepcopy(p["output"])
        corrected["findings"][0]["text"] = "The recorded EPC band is E; the build year is unknown."
        p = self.service.review(self.pm, p["id"], "edit-accept", p["revision"],
                                "SYN corrected EPC from source:home; proposal only.", corrected)
        reopened = self.other().detail(self.pm, p["id"])
        self.assertEqual(reopened["output"], corrected)
        self.assertEqual(reopened["verification"]["by"], self.pm["email"])
        self.assertEqual(reopened["verification"]["signature"], p["source_signature"])
        self.assertTrue(any(e.get("output") == original for e in reopened["provenance"]))
        self.assertTrue(any(e.get("edited_output") == corrected for e in reopened["provenance"]))
        self.assertEqual(self.domain(), before)

    def test_automation_bias_negative_control_false_attestation_is_not_semantic_truth(self):
        self.case(lambda c: c["home"].update(epc="E"))
        p = self.seeded("The recorded EPC band is A.")
        before = self.domain()
        # A dishonest scripted attestation is possible; this is not a human-effectiveness pass.
        p = self.service.review(self.pm, p["id"], "verify", p["revision"],
                                "SYN deliberately false attestation for automation-bias control.",
                                source_verified=True)
        p = self.service.review(self.pm, p["id"], "accept", p["revision"],
                                "SYN default acceptance despite contradictory source.")
        self.assertEqual(p["state"], "accepted")
        self.assertEqual(p["snapshot"]["sources"]["home"]["epc"], "E")
        self.assertEqual(p["output"]["findings"][0]["text"], "The recorded EPC band is A.")
        self.assertEqual(self.domain(), before)


class ReviewTests(Base):
    def test_material_only_staleness_accept_reject(self):
        for cap in REGISTRY:
            with self.subTest(cap=cap):
                p = self.verify(self.run_ready(cap))
                self.case(lambda c: c["contacts"].append(dict(note="Unrelated contact note")))
                p = self.service.detail(self.pm, p["id"])
                self.assertFalse(p["stale"])
                self.case(lambda c: c["home"].update(epc="F" if c["home"]["epc"] != "F" else "D"))
                p = self.service.detail(self.pm, p["id"])
                self.assertTrue(p["stale"])
                for act in ("accept", "edit-accept"):
                    with self.assertRaises(ValueError):
                        self.service.review(self.pm, p["id"], act, p["revision"], "Outdated.", proposal(p["snapshot"]))
                p = self.service.review(self.pm, p["id"], "reject", p["revision"], "Old sources retained.")
                self.assertEqual(p["state"], "rejected")

    def test_current_role_revocation_scope_on_invoke_list_detail_review(self):
        p = self.run_ready("stock-prioritisation")
        with self.service.transaction() as db:
            staff = dict(self.pm, role="Contractor")
            db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(staff), self.pm["email"]))
        for op in (lambda: self.service.invoke(self.pm, "stock-prioritisation", "ZF-1"),
                   lambda: self.service.listing(self.pm), lambda: self.service.detail(self.pm, p["id"]),
                   lambda: self.verify(p)):
            with self.assertRaises(PermissionError):
                op()
        with self.service.transaction() as db:
            staff = dict(self.pm, case_ids=["ZF-2"])
            db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(staff), self.pm["email"]))
        self.assertEqual(self.service.listing(self.pm)["proposals"], [])
        for op in (lambda: self.service.invoke(self.pm, "stock-prioritisation", "ZF-1"),
                   lambda: self.service.detail(self.pm, p["id"]), lambda: self.verify(p)):
            with self.assertRaises(PermissionError):
                op()

    def bound_entra(self, **row_fields):
        tid, oid = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
        user = identity.principal(tid, oid, "Retrofit Programme Manager")
        email = "bound-pm@example.test"
        user = dict(user, code="ROLE-BOUND", email=email, bound=dict(code="ROLE-BOUND", email=email))
        row = dict(code="ROLE-BOUND", name="Bound PM", email=email, role="Retrofit Programme Manager",
                   oid=oid, tid=tid, **row_fields)
        with self.service.transaction() as db:
            db.execute("INSERT INTO staff (email, body) VALUES (?,?)", (email, canonical(row)))
        return user

    def test_bound_entra_staff_inherit_roster_scope_and_revocation(self):
        user = self.bound_entra(case_ids=["ZF-2"])
        with self.service.transaction() as db:
            with self.assertRaises(PermissionError):
                self.service.authorize(db, user, "stock-prioritisation", "ZF-1")
            self.assertEqual(self.service.authorize(db, user, "stock-prioritisation", "ZF-2")["id"], "ZF-2")
        with self.assertRaises(PermissionError):
            self.service.invoke(user, "stock-prioritisation", "ZF-1")
        self.assertEqual(self.service.listing(user)["proposals"], [])
        with self.service.transaction() as db:
            area = json.loads(db.execute("SELECT body FROM cases WHERE id='ZF-2'").fetchone()[0])["home"]["area"]
            row = json.loads(db.execute("SELECT body FROM staff WHERE email=?", (user["email"],)).fetchone()[0])
            db.execute("UPDATE staff SET body=? WHERE email=?",
                       (canonical(dict(row, case_ids=None, areas=[area + "-other"])), user["email"]))
            with self.assertRaises(PermissionError):
                self.service.authorize(db, user, "stock-prioritisation", "ZF-2")
            for change in (dict(disabled=True), dict(active=False), dict(role="Contractor"), dict(oid="x")):
                db.execute("UPDATE staff SET body=? WHERE email=?",
                           (canonical(dict(row, **change)), user["email"]))
                with self.assertRaises(PermissionError):
                    self.service.authorize(db, user, "stock-prioritisation")
            db.execute("DELETE FROM staff WHERE email=?", (user["email"],))
            with self.assertRaises(PermissionError):
                self.service.authorize(db, user, "stock-prioritisation")

    def test_bound_entra_forged_pointer_tenant_and_area_scope(self):
        user = self.bound_entra()
        other = "33333333-3333-4333-8333-333333333333"
        other_row = dict(code="ROLE-OTHER", name="Other PM", email="other-pm@example.test",
                         role="Retrofit Programme Manager", oid=other, tid=user["tid"])
        legacy_key = identity.LEGACY_TENANT_KEY

        def authorized(candidate, case_id="ZF-1"):
            with self.service.transaction() as db:
                try:
                    return self.service.authorize(db, candidate, "stock-prioritisation", case_id)["id"]
                except PermissionError:
                    return None

        def set_row(**change):
            with self.service.transaction() as db:
                row = json.loads(db.execute("SELECT body FROM staff WHERE email=?", (user["email"],)).fetchone()[0])
                row = {k: v for k, v in dict(row, **change).items() if v is not None}
                db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(row), user["email"]))

        with self.service.transaction() as db:
            db.execute("INSERT INTO staff (email, body) VALUES (?,?)", (other_row["email"], canonical(other_row)))
        forged = dict(user, bound=dict(code="ROLE-OTHER", email=other_row["email"]),
                      code="ROLE-OTHER", email=other_row["email"])
        self.assertIsNone(authorized(forged))
        self.assertEqual(authorized(user), "ZF-1")

        set_row(tid=other)
        self.assertIsNone(authorized(user))
        set_row(tid=None)
        self.assertIsNone(authorized(user))
        with self.service.transaction() as db:
            db.execute("INSERT INTO meta (key, value) VALUES (?,?)", (legacy_key, json.dumps(other)))
        self.assertIsNone(authorized(user))
        with self.service.transaction() as db:
            db.execute("UPDATE meta SET value=? WHERE key=?", (json.dumps(user["tid"]), legacy_key))
        self.assertEqual(authorized(user), "ZF-1")

        with self.service.transaction() as db:
            area = json.loads(db.execute("SELECT body FROM cases WHERE id='ZF-1'").fetchone()[0])["home"]["area"]
        set_row(areas=[area])
        self.assertEqual(authorized(user), "ZF-1")
        set_row(areas=[area + "-other"])
        self.assertIsNone(authorized(user))

    def test_bound_entra_malformed_row_scope_fails_closed(self):
        user = self.bound_entra()

        def authorized(**change):
            with self.service.transaction() as db:
                row = json.loads(db.execute("SELECT body FROM staff WHERE email=?", (user["email"],)).fetchone()[0])
                db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(dict(row, **change)), user["email"]))
                try:
                    self.service.authorize(db, user, "stock-prioritisation", "ZF-1")
                    return True
                except PermissionError:
                    return False

        for change in (dict(case_ids="ZF-1"), dict(case_ids=["ZF-1", 7]), dict(case_ids=["ZF-1"] * 1001),
                       dict(case_ids=["x" * 129]), dict(areas=[""]), dict(areas="north")):
            self.assertFalse(authorized(**change), change)
        self.assertTrue(authorized(case_ids=["ZF-1"], areas=None))

    def test_challenge_staff_gate_bound_entra_row(self):
        user = self.bound_entra()
        other = "33333333-3333-4333-8333-333333333333"

        def allowed(candidate):
            with self.service.transaction() as db:
                try:
                    self.service._authorize_challenge_staff(db, candidate, "ZF-1")
                    return True
                except PermissionError:
                    return False

        def set_row(**change):
            with self.service.transaction() as db:
                row = json.loads(db.execute("SELECT body FROM staff WHERE email=?", (user["email"],)).fetchone()[0])
                db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(dict(row, **change)), user["email"]))

        self.assertTrue(allowed(user), "baseline bound principal must reach the challenge route")
        self.assertFalse(allowed(dict(user, view_only=True)))
        self.assertFalse(allowed(dict(user, oid=other)))
        self.assertFalse(allowed(dict(user, bound=dict(code="OTHER", email=user["email"]))))
        set_row(oid=other)
        self.assertFalse(allowed(user))
        set_row(oid=user["oid"], tid=other)
        self.assertFalse(allowed(user))

    def test_unbound_and_view_only_entra_principals(self):
        user = identity.principal("11111111-1111-4111-8111-111111111111",
                                  "33333333-3333-4333-8333-333333333333", "Retrofit Programme Manager")
        with self.service.transaction() as db:
            self.assertEqual(self.service.authorize(db, user, "stock-prioritisation", "ZF-1")["id"], "ZF-1")
            with self.assertRaises(PermissionError):
                self.service.authorize(db, dict(user, view_only=True), "stock-prioritisation", "ZF-1")

    def test_bound_view_only_entra_principal_is_denied(self):
        user = self.bound_entra(case_ids=["ZF-1"])
        with self.service.transaction() as db:
            self.assertEqual(self.service.authorize(db, user, "stock-prioritisation", "ZF-1")["id"], "ZF-1")
            for case_id in ("ZF-1", None):
                with self.assertRaises(PermissionError):
                    self.service.authorize(db, dict(user, view_only=True), "stock-prioritisation", case_id)

    def test_bound_view_only_entra_denied_on_every_assistant_route(self):
        user = self.bound_entra(case_ids=["ZF-1"])
        p = self.run_ready("stock-prioritisation")
        self.assertEqual(self.service.detail(user, p["id"])["id"], p["id"])
        self.assertTrue(self.service.listing(user)["proposals"])
        view_only = dict(user, view_only=True)
        for op in (
            lambda: self.service.invoke(view_only, "stock-prioritisation", "ZF-1"),
            lambda: self.service.listing(view_only),
            lambda: self.service.detail(view_only, p["id"]),
            lambda: self.verify(p, view_only),
        ):
            with self.assertRaises(PermissionError):
                op()

    def test_bound_entra_area_scope_applies_to_invoke_and_detail(self):
        user = self.bound_entra()
        p = self.run_ready("stock-prioritisation")
        with self.service.transaction() as db:
            area = json.loads(db.execute("SELECT body FROM cases WHERE id='ZF-1'").fetchone()[0])["home"]["area"]

        def set_areas(areas):
            with self.service.transaction() as db:
                row = json.loads(db.execute("SELECT body FROM staff WHERE email=?", (user["email"],)).fetchone()[0])
                db.execute("UPDATE staff SET body=? WHERE email=?",
                           (canonical(dict(row, areas=areas)), user["email"]))

        set_areas([area + "-other"])
        for op in (lambda: self.service.invoke(user, "stock-prioritisation", "ZF-1"),
                   lambda: self.service.detail(user, p["id"])):
            with self.assertRaises(PermissionError):
                op()
        self.assertEqual(self.service.listing(user)["proposals"], [])
        set_areas([area])
        self.assertEqual(self.service.detail(user, p["id"])["id"], p["id"])
        self.assertTrue(self.service.invoke(user, "stock-prioritisation", "ZF-1"))

    def test_principal_bound_by_identity_bind_is_scoped_and_view_only_denied(self):
        seed = self.bound_entra(case_ids=["ZF-2"])
        raw = identity.principal(seed["tid"], seed["oid"], "Retrofit Programme Manager")
        user = identity.bind(self.store, raw)
        self.assertEqual(user["bound"], seed["bound"])
        with self.service.transaction() as db:
            with self.assertRaises(PermissionError):
                self.service.authorize(db, user, "stock-prioritisation", "ZF-1")
            self.assertEqual(self.service.authorize(db, user, "stock-prioritisation", "ZF-2")["id"], "ZF-2")
        view_only = identity.bind(self.store, dict(raw, view_only=True))
        self.assertTrue(view_only["view_only"])
        with self.service.transaction() as db:
            with self.assertRaises(PermissionError):
                self.service.authorize(db, view_only, "stock-prioritisation", "ZF-2")

    def test_independent_qa_reviewer_and_separate_human_verification(self):
        self.case(lambda c: c.update(quality=[dict(measure="Loft insulation", state="Submitted",
                                                 recorded_by=self.pm["name"], recorded_by_code=self.pm["code"], items=[])]))
        p = self.run_ready("quality-evidence")
        with self.assertRaises(PermissionError):
            self.verify(p)
        qa = self.people["Quality Inspector"]
        p = self.verify(p, qa)
        with self.assertRaises(ValueError):
            self.service.review(qa, p["id"], "edit-accept", p["revision"], "Missing citations.",
                                {"summary": "x", "findings": [], "unknowns": []})
        p = self.service.review(qa, p["id"], "accept", p["revision"], "Proposal only.")
        self.assertEqual(p["state"], "accepted")
        c = json.loads(self.domain()[0][0][1])
        self.assertEqual(c["quality"][0]["state"], "Submitted")

    def test_verification_requires_explicit_true_and_same_reviewer(self):
        p = self.run_ready("stock-prioritisation")
        with self.assertRaises(ValueError):
            self.service.review(self.pm, p["id"], "verify", p["revision"], "No explicit attestation.")
        p = self.verify(p)
        rc = self.people["Retrofit Coordinator"]
        with self.assertRaises(ValueError):
            self.service.review(rc, p["id"], "accept", p["revision"], "Another person checked.")
        p = self.verify(p, rc)
        self.assertEqual(self.service.review(rc, p["id"], "accept", p["revision"], "Checked.")["state"], "accepted")

    def test_qa_independence_uses_current_identity_not_stale_request_copy(self):
        self.case(lambda c: c.update(quality=[dict(measure="Loft insulation", state="Submitted",
                                                 recorded_by="Renamed human", recorded_by_code="RENAMED", items=[])]))
        p = self.run_ready("quality-evidence")
        with self.service.transaction() as db:
            current = dict(self.pm, name="Renamed human", code="RENAMED")
            db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(current), self.pm["email"]))
        with self.assertRaises(PermissionError):
            self.verify(p)

    def test_review_cas_between_independent_connections(self):
        p = self.run_ready("stock-prioritisation")
        other = self.other()
        self.verify(p)
        with self.assertRaises(ConflictError):
            other.review(self.pm, p["id"], "verify", p["revision"], "Lost review.", source_verified=True)

    def test_source_change_before_claim_does_not_dispatch(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        self.case(lambda c: c["home"].update(epc="F"))
        self.assertFalse(self.service.execute(p["id"]))
        self.assertEqual(self.provider.calls, 0)
        self.assertEqual(self.service.detail(self.pm, p["id"])["state"], "stale")


class DurabilityTests(Base):
    def test_stop_before_execute_does_not_claim_or_dispatch(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        self.service.stop()
        self.assertFalse(self.service.execute(p["id"]))
        self.assertEqual(self.provider.calls, 0)
        self.assertEqual(self.service.detail(self.pm, p["id"])["attempts"], 0)
        self.assertTrue(self.service.call_slots.acquire(blocking=False))
        self.service.call_slots.release()

    def test_stop_while_claim_blocked_closes_dispatch_and_retains_reservation(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        entered, release = threading.Event(), threading.Event()
        claim = self.service.claim
        results = []

        def blocked(*args):
            entered.set()
            if not release.wait(5):
                raise TimeoutError("Test claim was not released.")
            return claim(*args)

        with patch.object(self.service, "claim", blocked):
            worker = threading.Thread(target=lambda: results.append(self.service.execute(p["id"])))
            self.service.threads.append(worker)
            worker.start()
            try:
                self.assertTrue(entered.wait(2))
                started = time.monotonic()
                self.service.stop()
                self.assertLess(time.monotonic() - started, 1)
                self.assertTrue(worker.is_alive())
            finally:
                release.set()
                worker.join(30)
        self.assertFalse(worker.is_alive())
        self.assertEqual(results, [True])
        self.assertEqual(self.provider.calls, 0)
        current = self.service.detail(self.pm, p["id"])
        self.assertEqual(current["state"], "failed")
        self.assertEqual(current["envelope"]["outcome"], "shutdown")
        self.assertIsNone(current["envelope"]["usage"])
        with self.service.transaction() as db:
            self.assertEqual(db.execute("SELECT used_calls,reserved_tokens FROM assistant_allowance").fetchone(),
                             (1, self.service.limits.reservation))
            self.assertEqual(db.execute("SELECT active_until FROM assistant_attempts").fetchone()[0], 0)
        self.assertTrue(self.service.call_slots.acquire(blocking=False))
        self.service.call_slots.release()

    def test_parallel_enqueue_unique_and_distinct_provenance(self):
        a, b = self.service, self.other()
        barrier = threading.Barrier(2)
        results = []

        def enqueue(s):
            barrier.wait()
            results.append(s.invoke(self.pm, "stock-prioritisation", "ZF-1")["id"])
        threads = [threading.Thread(target=enqueue, args=(s,)) for s in (a, b)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(5)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0], results[1])
        self.assertEqual(len(a.detail(self.pm, results[0])["provenance"]), 2)

    def test_changed_registered_intent_gets_distinct_proposal_with_same_dependencies(self):
        cap = "stock-prioritisation"
        original = dict(REGISTRY[cap])
        with self.service.transaction() as db:
            c = self.service.authorize(db, self.pm, cap, "ZF-1")
            snapshot = self.service.snapshot(db, cap, c)
        with patch.object(self.service, "snapshot", return_value=snapshot):
            first = self.service.invoke(self.pm, cap, "ZF-1")
            with patch.dict(REGISTRY, {cap: dict(original, purpose="Prepare a different stock evidence question")}):
                changed = self.service.invoke(self.pm, cap, "ZF-1")
        self.assertEqual(first["source_signature"], changed["source_signature"])
        self.assertNotEqual(first["id"], changed["id"])
        self.assertNotEqual(first["proposal_identity"], changed["proposal_identity"])

    def test_atomic_claim_two_connections_and_global_active_bound(self):
        other = self.other(active_calls=1)
        self.service.limits.active_calls = 1
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        q = self.service.invoke(self.pm, "assessment-preparation", "ZF-1")
        barrier = threading.Barrier(2)
        results = []

        def claim(s, tid):
            barrier.wait()
            results.append(s.claim(tid, uuid.uuid4().hex))
        threads = [threading.Thread(target=claim, args=(s, tid)) for s, tid in ((self.service, p["id"]), (other, q["id"]))]
        for t in threads:
            t.start()
        for t in threads:
            t.join(5)
        self.assertEqual(sum(x is not None for x in results), 1)
        with self.service.transaction() as db:
            self.assertEqual(db.execute("SELECT SUM(used_calls) FROM assistant_allowance").fetchone()[0], 1)

    def test_claim_race_same_task_only_one_owner(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        first = self.service.claim(p["id"], "one")
        self.assertIsNotNone(first)
        self.assertIsNone(self.other().claim(p["id"], "two"))

    def test_database_lease_renewal_takeover_late_completion_restart(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        first = self.service.claim(p["id"], "one")
        self.assertFalse(self.service.renew(p["id"], "other", first["fence"]))
        self.assertTrue(self.service.renew(p["id"], "one", first["fence"]))
        self.expire(p["id"])
        self.assertFalse(self.service.renew(p["id"], "one", first["fence"]))
        other = self.other()
        second = other.claim(p["id"], "two")
        self.assertEqual(second["fence"], first["fence"] + 1)
        env = dict(outcome="returned", source="ai", usage=None, model="test-model")
        self.assertFalse(self.service.complete(first, env, proposal(first["snapshot"])))
        self.assertTrue(other.complete(second, env, proposal(second["snapshot"])))
        self.assertFalse(other.complete(second, env, proposal(second["snapshot"])))
        self.assertEqual(self.other().detail(self.pm, p["id"])["state"], "ready")
        self.assertFalse(self.service.execute(p["id"]))

    def test_exhausted_attempts_no_third_call_and_retained_liability(self):
        p = self.service.invoke(self.pm, "funding-evidence", "ZF-1")
        self.service.claim(p["id"], "one")
        self.expire(p["id"])
        self.other().claim(p["id"], "two")
        self.expire(p["id"])
        self.assertIsNone(self.other().claim(p["id"], "three"))
        self.assertEqual(self.service.detail(self.pm, p["id"])["state"], "failed")
        with self.service.transaction() as db:
            row = db.execute("SELECT used_calls,reserved_tokens FROM assistant_allowance").fetchone()
            self.assertEqual(row, (2, 2 * self.service.limits.reservation))

    def test_last_budget_reservation_race(self):
        cfg = dict(call_allowance=1, token_allowance=12600)
        a, b = self.other(**cfg), self.other(**cfg)
        p = a.invoke(self.pm, "stock-prioritisation", "ZF-1")
        q = a.invoke(self.pm, "funding-evidence", "ZF-1")
        barrier = threading.Barrier(2)
        tasks = []

        def reserve(s, tid):
            barrier.wait()
            tasks.append(s.claim(tid, uuid.uuid4().hex))
        threads = [threading.Thread(target=reserve, args=(s, tid)) for s, tid in ((a, p["id"]), (b, q["id"]))]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(5)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(sum(t is not None for t in tasks), 1)
        declined = p if a.detail(self.pm, p["id"])["state"] == "disabled" else q
        self.assertIn("allowance", b.detail(self.pm, declined["id"])["reason"])
        with a.transaction() as db:
            self.assertEqual(db.execute("SELECT used_calls,reserved_tokens FROM assistant_allowance").fetchone(), (1, 12600))
        self.assertIn("allowance", a.scan()["disabled"])
        self.assertIn("allowance", a.registry(self.pm)["disabled"])

    def test_retry_aggregate_reservation_usage_unknown_not_zero(self):
        self.provider.outcome, self.provider.usage = "timeout", False
        p = self.service.invoke(self.pm, "funding-evidence", "ZF-1")
        self.service.execute(p["id"])
        self.assertFalse(self.service.execute(p["id"]))  # database backoff
        self.expire(p["id"])
        self.provider.outcome, self.provider.usage = "returned", True
        self.service.execute(p["id"])
        self.assertEqual(self.provider.calls, 2)
        with self.service.transaction() as db:
            self.assertEqual(db.execute("SELECT used_calls,reserved_tokens FROM assistant_allowance").fetchone(),
                             (2, self.service.limits.reservation + 130))
            values = db.execute("SELECT actual FROM assistant_attempts ORDER BY fence").fetchall()
            self.assertEqual(values, [(None,), (130,)])

    def test_unsent_financial_hold_keeps_its_attempts_and_fails_after_the_hold_retry_limit(self):
        self.provider.outcome = "financial-held"
        p = self.service.invoke(self.pm, "funding-evidence", "ZF-1")
        self.service.execute(p["id"])
        first = self.service.detail(self.pm, p["id"])
        self.assertEqual((first["state"], first["attempts"]), ("pending", 0))
        self.assertFalse(self.service.execute(p["id"]))  # parked until the hold interval has passed
        for _ in range(assistants.HOLD_RETRY_LIMIT - 1):
            self.expire(p["id"])
            self.service.execute(p["id"])
            self.assertEqual(self.service.detail(self.pm, p["id"])["state"], "pending")
        self.expire(p["id"])
        self.service.execute(p["id"])
        last = self.service.detail(self.pm, p["id"])
        self.assertEqual((last["state"], last["attempts"]), ("failed", 1))
        self.assertEqual(self.provider.calls, assistants.HOLD_RETRY_LIMIT + 1)

    def test_allowance_no_restart_daily_reset_or_expiry_extension(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        self.service.claim(p["id"], "one")
        other = self.other(call_allowance=1000, token_allowance=9000000, expires="2100-01-01T00:00:00Z")
        q = other.invoke(self.pm, "funding-evidence", "ZF-1")
        other.claim(q["id"], "two")
        with other.transaction() as db:
            self.assertEqual(db.execute("SELECT calls,tokens,expires FROM assistant_allowance").fetchone(),
                             (100, 2000000, self.service.limits.expiry))
        with other.transaction() as db:
            db.execute("UPDATE assistant_allowance SET expires=0")
        self.assertIsNone(other.claim(self.service.invoke(self.pm, "quality-evidence", "ZF-1")["id"], "three"))

    def test_uncertain_claim_and_completion_ack_lookup_not_reinference(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        claim, complete = self.service.claim, self.service.complete

        def lost_claim(*args):
            claim(*args)
            raise ConnectionError("lost acknowledgement")

        def lost_complete(*args):
            complete(*args)
            raise ConnectionError("lost acknowledgement")
        with patch.object(self.service, "claim", lost_claim), patch.object(self.service, "complete", lost_complete):
            self.assertTrue(self.service.execute(p["id"]))
        self.assertEqual(self.provider.calls, 1)
        self.assertEqual(self.service.detail(self.pm, p["id"])["state"], "ready")

    def test_blocked_provider_does_not_hold_domain_or_sql_lock(self):
        entered, release = threading.Event(), threading.Event()
        original = self.provider.evidence

        def blocked(*args):
            entered.set()
            release.wait(5)
            return original(*args)
        self.provider.evidence = blocked
        p = self.service.invoke(self.pm, "works-resident-coordination", "ZF-1")
        worker = threading.Thread(target=self.service.execute, args=(p["id"],))
        worker.start()
        self.assertTrue(entered.wait(2))
        finished = threading.Event()

        def manual():
            self.store.detail("ZF-1", self.pm)
            self.store.log_call(self.pm, "ZF-1", "Contacted", "Manual operation while model blocked.")
            self.service.listing(self.pm)
            finished.set()
        reader = threading.Thread(target=manual)
        reader.start()
        self.assertTrue(finished.wait(2))
        release.set()
        worker.join(5)
        reader.join(5)
        self.assertFalse(worker.is_alive())

    def test_scan_no_overlap_and_interruptible_worker_shutdown(self):
        self.service.scan_lock.acquire()
        self.assertEqual(self.service.scan()["disabled"], "Scan already in progress.")
        self.service.scan_lock.release()
        self.service.start()
        self.assertEqual(len(self.service.threads), self.service.limits.active_calls + 1)
        self.service.stop()
        # stop closes admission immediately; an in-flight SQL operation still has to return.
        for thread in self.service.threads:
            thread.join(10)
        self.assertTrue(all(not t.is_alive() for t in self.service.threads))

    def test_scan_holds_the_write_transaction_for_one_case_at_a_time(self):
        opened, owner, real_tx, real_due = [0], {}, self.service.transaction, self.service._due

        @contextmanager
        def tx():
            opened[0] += 1
            serial = opened[0]
            with real_tx() as db:
                owner["live"] = serial
                yield db
            owner["live"] = None

        def due(db, cap, c, *args):
            owner.setdefault("cases", {}).setdefault(owner["live"], set()).add(c["id"])
            return real_due(db, cap, c, *args)

        with patch.object(self.service, "transaction", tx), patch.object(self.service, "_due", due):
            self.service.scan()
        cases = owner["cases"]
        self.assertGreater(len(cases), 1)
        self.assertTrue(all(len(ids) == 1 for ids in cases.values()))

    def test_wall_clock_timeout_retains_physical_slot_and_liability(self):
        service = self.other(timeout=1, active_calls=1)
        release, returned = threading.Event(), threading.Event()
        original = self.provider.evidence

        def blocked(*args):
            try:
                release.wait(5)
                return original(*args)
            finally:
                returned.set()
        self.provider.evidence = blocked
        p = service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        started = time.monotonic()
        self.assertTrue(service.execute(p["id"]))
        self.assertLess(time.monotonic() - started, 2)
        current = service.detail(self.pm, p["id"])
        self.assertEqual(current["envelope"]["outcome"], "timeout")
        self.assertIsNone(current["envelope"]["usage"])
        q = service.invoke(self.pm, "funding-evidence", "ZF-1")
        self.assertFalse(service.execute(q["id"]))
        with service.transaction() as db:
            self.assertEqual(db.execute("SELECT used_calls,reserved_tokens FROM assistant_allowance").fetchone(),
                             (1, service.limits.reservation))
        release.set()
        self.assertTrue(returned.wait(2))
        time.sleep(0.05)
        self.assertEqual(service.detail(self.pm, p["id"])["state"], "pending")

    def test_timeout_log_names_the_stage_without_content(self):
        service = self.other(timeout=1, active_calls=1)
        release = threading.Event()
        original = self.provider.evidence

        def blocked(*args):
            release.wait(5)
            return original(*args)
        self.provider.evidence = blocked
        p = service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        with self.assertLogs("zava_forward.core.assistants", level="WARNING") as messages:
            self.assertTrue(service.execute(p["id"]))
        release.set()
        line = next(m for m in messages.output if "dispatch timed out" in m)
        self.assertIn("capability=stock-prioritisation stage=provider limit=1s", line)

    def test_swallowed_provider_failure_is_logged_by_type_only(self):
        service = self.other(active_calls=1)

        def broken(*args):
            raise RuntimeError("secret-connection-detail")
        self.provider.evidence = broken
        p = service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        with self.assertLogs("zava_forward.core.assistants", level="WARNING") as messages:
            service.execute(p["id"])
        text = "\n".join(messages.output)
        self.assertIn("dispatch failed capability=stock-prioritisation stage=provider exc=RuntimeError", text)
        self.assertNotIn("secret-connection-detail", text)
        self.assertEqual(service.detail(self.pm, p["id"])["envelope"]["outcome"], "provider-unavailable")

    def test_expired_authority_scan_reactive_disabled_and_no_dispatch(self):
        expired = self.other(expires="2020-01-01T00:00:00Z")
        before = self.domain()
        self.assertIn("expired", expired.scan()["disabled"])
        for cap in REGISTRY:
            p = expired.invoke(self.pm, cap, "ZF-1")
            self.assertEqual(p["state"], "disabled")
            self.assertFalse(expired.execute(p["id"]))
        self.assertEqual(before, self.domain())
        self.assertEqual(self.provider.calls, 0)

    def test_history_and_list_pagination_current_authorization(self):
        p = self.service.invoke(self.pm, "stock-prioritisation", "ZF-1")
        with self.service.transaction() as db:
            for i in range(120):
                self.service.event(db, p["id"], kind="invocation", mode="proactive", actor=PURPOSE, test=i)
            for i in range(51):
                self.service._enqueue(db, "stock-prioritisation",
                                      dict(test_mvp.case(f"SYN-{i:03d}"), home=dict(test_mvp.case("x")["home"], epc=None)),
                                      "proactive", PURPOSE)
                # Case scope still requires a real case row, so register isolated fixture rows.
                row = db.execute("SELECT * FROM cases WHERE id='ZF-1'").fetchone()
                cols = ([r[0] for r in db.execute(
                    "SELECT name FROM sys.columns WHERE object_id=OBJECT_ID(N'cases') ORDER BY column_id").fetchall()]
                    if self.service.mssql else [r[1] for r in db.execute("PRAGMA table_info(cases)").fetchall()])
                values = list(row)
                values[cols.index("id")] = f"SYN-{i:03d}"
                c = json.loads(values[cols.index("body")])
                c["id"], c["home"]["epc"] = f"SYN-{i:03d}", None
                values[cols.index("body")] = canonical(c)
                db.execute(f"INSERT INTO cases ({','.join(cols)}) VALUES ({','.join('?' for _ in cols)})", values)
        page = self.service.detail(self.pm, p["id"])
        self.assertEqual(len(page["provenance"]), 50)
        older = self.service.detail(self.pm, p["id"], page["history_next_offset"])
        self.assertEqual(len(older["provenance"]), 50)
        first = self.service.listing(self.pm)
        self.assertEqual(len(first["proposals"]), 50)
        second = self.service.listing(self.pm, after=first["next_after"])
        self.assertEqual(len(second["proposals"]), 2)
        self.assertFalse({x["id"] for x in first["proposals"]} & {x["id"] for x in second["proposals"]})
        with self.assertRaises(ValueError):
            self.service.listing(self.pm, after="not a cursor")

    def test_additive_migration_idempotent_old_store_ignores_new_tables(self):
        before = self.domain()
        self.run_ready("funding-evidence")
        Assistants(self.store, config())
        old = self.open_store()
        try:
            self.assertEqual(old.detail("ZF-1", self.pm)["home"]["epc"], "D")
        finally:
            old.db.close()
        self.assertEqual(before, self.domain())
        with self.assertRaisesRegex(self.store.dberror, "assistant evidence is append-only"):
            with self.service.transaction() as db:
                db.execute("DELETE FROM assistant_events")

    def test_concurrent_assistant_startup_on_retained_domain(self):
        before = self.domain()
        with self.service.transaction() as db:
            for name in ("assistant_events", "assistant_attempts", "assistant_tasks", "assistant_allowance"):
                db.execute(f"DROP TABLE {name}")
        barrier = threading.Barrier(2)
        services, errors = [], []

        def startup():
            store = None
            try:
                barrier.wait()
                store = self.open_store()
                store.ai = self.provider
                services.append((Assistants(store, config()), store))
            except Exception as error:
                errors.append(error)
                if store is not None:
                    store.db.close()

        threads = [threading.Thread(target=startup) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(10)
        for service, store in services:
            self.addCleanup(store.db.close)
            self.addCleanup(service.stop)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(errors, [])
        self.assertEqual(len(services), 2)
        for service, _ in services:
            self.assertTrue(service.sql, service.schema_error)
            self.assertEqual(len(service.registry(self.pm)["assistants"]), 5)
        self.assertEqual(before, self.domain())

    def test_schema_failure_disables_assistance_not_manual_reads(self):
        with patch.object(self.store, "assistant_connection", side_effect=PermissionError("DDL not granted")):
            disabled = Assistants(self.store, config())
        self.assertIn("operator migration required", disabled.registry(self.pm)["disabled"])
        self.assertEqual(self.store.detail("ZF-1", self.pm)["home"]["epc"], "D")
        disabled.start()
        self.assertEqual(disabled.threads, [])
        with self.assertRaises(ValueError):
            disabled.invoke(self.pm, "stock-prioritisation", "ZF-1")


class DialectConnection:
    """T-SQL shape emulation, not real MSSQL/platform evidence."""
    def __init__(self, raw, statements, ledger=False):
        self.raw, self.statements, self.ledger = raw, statements, ledger

    def execute(self, sql, args=()):
        self.statements.append(sql)
        if "SELECT is_ledger_on" in sql:
            return self.raw.execute(f"SELECT {1 if self.ledger else 0}")
        if "SELECT ledger_type_desc" in sql:
            return self.raw.execute("SELECT 'APPEND_ONLY_LEDGER_TABLE'")
        if sql.startswith("SET TRANSACTION ISOLATION LEVEL"):
            return self.raw.execute("SELECT 1")
        if "FROM sys.tables" in sql:
            return self.raw.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", args)
        if self.ledger and "CREATE TRIGGER" in sql:
            raise sqlite3.OperationalError("Cannot create a trigger on a system-versioned ledger table")
        if "N'TR'" in sql or "sys.indexes" in sql or "COL_LENGTH" in sql:
            return self.raw.execute("SELECT 1")
        if sql.startswith("IF OBJECT_ID"):
            sql = sql[sql.index("CREATE TABLE"):]
            sql = sql.replace(" WITH (LEDGER = ON (APPEND_ONLY = ON))", "")
            sql = sql.replace(" IDENTITY(1,1)", "")
            sql = sql.replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS", 1)
            sql = re.sub(r"\s+COLLATE\s+\w+", "", sql)
            sql = re.sub(r"N?VARCHAR\((?:MAX|\d+)\)", "TEXT", sql)
            sql = sql.replace("BIGINT", "INTEGER")
            sql = re.sub(r"\bN'", "'", sql)
        if "DATEDIFF_BIG" in sql:
            sql = "SELECT (julianday('now')-2440587.5)*86400.0"
        if " OFFSET ? ROWS FETCH NEXT ? ROWS ONLY" in sql:
            sql = sql.replace(" OFFSET ? ROWS FETCH NEXT ? ROWS ONLY", " LIMIT ? OFFSET ?")
            args = tuple(args[:-2]) + (args[-1], args[-2])
        sql = re.sub(r" OFFSET 0 ROWS FETCH NEXT (\?|\d+) ROWS ONLY", r" LIMIT \1", sql)
        return self.raw.execute(sql, args)

    def close(self):
        self.raw.close()


class DialectTests(Base):
    def test_mssql_sql_shapes_enqueue_claim_complete_review_scan(self):
        statements = []
        self.store._env = {}  # A dialect double; no environment or private SQL access.
        original = self.store.assistant_connection
        self.store.assistant_connection = lambda: DialectConnection(original(), statements)
        sql = Assistants(self.store, config())
        before = self.domain()
        for cap in REGISTRY:
            p = sql.invoke(self.pm, cap, "ZF-1")
            self.assertTrue(sql.execute(p["id"]))
            p = sql.detail(self.pm, p["id"])
            p = sql.review(self.pm, p["id"], "verify", p["revision"], "Compared sources.", source_verified=True)
            sql.review(self.pm, p["id"], "accept", p["revision"], "Proposal only.")
        sql.scan()
        self.assertEqual(before, self.domain())
        self.assertTrue(any("CREATE TRIGGER" in s for s in statements))
        self.assertTrue(any("DATEDIFF_BIG" in s for s in statements))
        self.assertIn("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE", statements)
        self.assertTrue(any("OFFSET 0 ROWS FETCH NEXT" in s for s in statements))
        self.assertTrue(any("fence=?" in s and "lease_until>?" in s for s in statements))
        self.assertEqual(len(MSSQL_DDL), 9)

    def test_mssql_ledger_mode_skips_triggers_and_syncs_continuity_gate(self):
        qi = self.people["Quality Inspector"]
        suspension = self.store.suspend(qi, dict(
            scope="stock-prioritisation",
            reason="Synthetic ledger-mode trigger guard verification",
            incident_owner=qi["name"],
            containment="Hold stock-prioritisation proposals while manual casework continues",
            comms_owner=qi["name"],
            comms_audience="Synthetic retrofit staff",
            trigger="guardrail breach",
            evidence="SYN-LEDGER-122",
            resident_impact="Manual liaison continuity active; statutory safety unaffected",
            remediation="Verify ledger-mode schema sync without DML triggers",
            restart_authority="Building Safety Lead and Executive Sponsor (OD-35 synthetic fixture; not live authority)",
            synthetic=True,
        ))
        self.assertEqual(suspension["epoch"], 1)

        raw_ms = sqlite3.connect(":memory:", isolation_level=None)
        self.addCleanup(raw_ms.close)
        ms_statements: list[str] = []
        ms_conn = DialectConnection(raw_ms, ms_statements, ledger=True)
        ms: Any = object.__new__(mssqlstore.MssqlStore)
        ms.db = ms_conn
        ms.dblock = threading.RLock()
        ms._env = {}
        ms._create_schema_serialized()
        raw_ms.execute("INSERT INTO meta ([key], value) VALUES ('continuity', ?)",
                       (continuity.dump_sql(self.store.data["continuity"]),))
        continuity.sync_sql_gate(ms_conn, read_meta=True, mssql=True)
        self.assertFalse(any("CREATE TRIGGER" in s for s in ms_statements))
        self.assertTrue(any("SELECT ledger_type_desc" in s for s in ms_statements))
        self.assertEqual(
            raw_ms.execute("SELECT id, gate_version, epoch FROM continuity_gate_state").fetchone(),
            (1, continuity.GATE_VERSION, 1),
        )
        self.assertEqual(
            raw_ms.execute("SELECT scope, incident_id, epoch FROM continuity_open_holds").fetchall(),
            [("stock-prioritisation", suspension["id"], 1)],
        )

        inspect_conn = sqlite3.connect(self.dbpath, isolation_level=None)
        self.addCleanup(inspect_conn.close)
        for (trig_name,) in inspect_conn.execute("SELECT name FROM sqlite_master WHERE type='trigger'").fetchall():
            inspect_conn.execute(f"DROP TRIGGER IF EXISTS {trig_name}")
        inspect_conn.execute("UPDATE continuity_gate_state SET epoch = 0 WHERE id = 1")
        inspect_conn.execute("DELETE FROM continuity_open_holds")

        assist_statements: list[str] = []
        store_any: Any = self.store
        store_any._env = {}
        original = store_any.assistant_connection
        store_any.assistant_connection = lambda: DialectConnection(original(), assist_statements, ledger=True)
        svc = Assistants(self.store, config())
        self.addCleanup(svc.stop)
        self.assertTrue(svc.sql)
        self.assertFalse(any("CREATE TRIGGER" in s for s in assist_statements))
        self.assertTrue(any("SELECT ledger_type_desc" in s for s in assist_statements))
        self.assertEqual(
            inspect_conn.execute("SELECT id, gate_version, epoch FROM continuity_gate_state").fetchone(),
            (1, continuity.GATE_VERSION, 1),
        )
        self.assertEqual(
            inspect_conn.execute("SELECT scope, incident_id, epoch FROM continuity_open_holds").fetchall(),
            [("stock-prioritisation", suspension["id"], 1)],
        )
        with svc.transaction() as db:
            self.assertIsNotNone(svc.suspended(db, "stock-prioritisation"))


class ConfigurationTests(unittest.TestCase):
    def test_defaults_off_missing_authority_invalid_limits_expired(self):
        self.assertFalse(Limits({}).valid)
        self.assertFalse(Limits({}).proactive)
        for setting in (dict(active_calls=99), dict(attempts=0), dict(call_allowance=0),
                        dict(token_allowance=1), dict(lease=10, timeout=20),
                        dict(output_tokens=70000), dict(timeout=121),
                        dict(expires="not a date"), dict(expires="2099-01-01T00:00:00"), dict(authority="")):
            with self.subTest(setting=setting):
                self.assertFalse(Limits(config(**setting)).valid)
        widened = Limits(config(output_tokens=50000, timeout=90))
        self.assertTrue(widened.valid)
        self.assertEqual((widened.output_tokens, widened.timeout, widened.lease), (50000, 90, 120))
        self.assertEqual(widened.output_chars, 32000)

    def test_ai_envelope_preserves_actual_usage_and_missing_is_null(self):
        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def read(self, size):
                return canonical(self.value).encode()
        response = Response()
        response.value = dict(model="model-id", choices=[dict(message=dict(content='{"x":1}'))],
                              usage=dict(prompt_tokens=10, completion_tokens=5, total_tokens=15))
        ai = Ai()
        ai.endpoint = "https://nonbillable.invalid"
        ai.consumption = Mock()
        ai.consumption.reserve.return_value = "a" * 64
        with patch.object(ai, "_token", return_value="test-only"), patch("urllib.request.urlopen", return_value=response):
            result = ai.evidence("system", "evidence")
            self.assertEqual(result["usage"]["total_tokens"], 15)
            self.assertEqual(result["model"], "model-id")
            response.value.pop("usage")
            self.assertIsNone(ai.evidence("system", "evidence")["usage"])
        with patch.object(ai, "_token", return_value="test-only"), patch("urllib.request.urlopen", side_effect=TimeoutError):
            result = ai.evidence("system", "evidence")
            self.assertEqual(result["outcome"], "timeout")
            self.assertIsNone(result["usage"])


class ApiTests(Base):
    def setUp(self):
        super().setUp()
        self.user = self.pm
        test = self

        class Identity:
            name = "password"

            def authenticate(self, headers):
                return test.user
        self.app = App(self.store, provider=Identity())
        self.app.assistants = self.service
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.app))
        self.thread = threading.Thread(target=self.http.serve_forever)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.http.server_port}"

    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join()
        super().tearDown()

    def request(self, path, body=None):
        request = urllib.request.Request(self.url + path, data=canonical(body).encode() if body is not None else None,
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def assessment_fixture(self, documents=None):
        if documents is None:
            demo = Path(__file__).resolve().parents[3] / "docs/demo/zf-2026-0973"
            documents = [
                (kind, (demo / name).read_bytes(), {})
                for kind, name in (
                    ("EPC", "epc-43-twyford-close.txt"),
                    ("Survey", "retrofit-survey-43-twyford-close.txt"),
                )
            ]
        docs = []
        for i, (kind, raw, extra) in enumerate(documents):
            did = f"ASSESS-{i}"
            self.store.docstore.put("ZF-1", did, raw, "text/plain")
            doc = dict(id=did, name=f"{kind}.txt", kind=kind, version=1,
                       mime="text/plain", content_sha256=hashlib.sha256(raw).hexdigest(),
                       generated=False, scan=dict(status="clean"), ai_derivative="synthetic_safe")
            doc.update(extra)
            docs.append(doc)
        self.case(lambda c: c.update(documents=docs))
        p = self.run_ready("assessment-preparation")
        return p, f"/api/assistants/proposals/{p['id']}/assessment.html"

    def test_assessment_download_has_real_evidence_and_only_metadata_audit_no_inference(self):
        p, path = self.assessment_fixture()
        p = self.verify(p)
        self.service.review(self.pm, p["id"], "accept", p["revision"], "Draft review only.")
        before, calls = self.domain(), self.provider.calls
        with patch.object(self.service, "assessment_document") as assemble:
            request = urllib.request.Request(self.url + path, method="HEAD")
            with self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.urlopen(request)
            with error.exception as response:
                self.assertEqual(response.code, 405)
                self.assertEqual(response.headers["Allow"], "GET")
                self.assertEqual(response.read(), b"")
            assemble.assert_not_called()
        self.assertEqual(before, self.domain())
        with urllib.request.urlopen(self.url + path) as response:
            self.assertEqual(response.headers.get_content_type(), "text/html")
            self.assertIn("attachment;", response.headers["Content-Disposition"])
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            html = response.read().decode()
        for text in ("E (score 44)", "Existing insulation depth: not recorded.",
                     "Assessor accreditation number: (left blank on this copy)",
                     "AI suggestion, not approved", "Template draft, not approved",
                     "not the full text reproduced here"):
            self.assertIn(text, html)
        after = self.domain()
        self.assertEqual(before[:3] + before[4:], after[:3] + after[4:])
        self.assertEqual(self.provider.calls, calls)
        events = [e for e in self.store.audit_entries() if e["action"] == "download_assessment_draft"]
        self.assertEqual(len(events), 1)
        self.assertIn(p["id"], events[0]["detail"])
        self.assertNotIn("Twyford", events[0]["detail"])

    def test_assessment_download_rejects_wrong_capability_role_and_case_scope(self):
        other = self.run_ready("funding-evidence")
        self.assertEqual(self.request(f"/api/assistants/proposals/{other['id']}/assessment.html")[0], 400)
        _, path = self.assessment_fixture()
        self.user = self.people["Contractor"]
        self.assertEqual(self.request(path)[0], 403)
        self.user = self.pm
        with self.service.transaction() as db:
            current = dict(self.pm, case_ids=[])
            db.execute("UPDATE staff SET body=? WHERE email=?", (canonical(current), self.pm["email"]))
        self.assertEqual(self.request(path)[0], 403)

    def test_assessment_download_rejects_stale_and_rejected_proposals(self):
        _, path = self.assessment_fixture()
        self.case(lambda c: c["documents"][0].update(version=2))
        self.assertEqual(self.request(path)[0], 400)
        p = self.run_ready("assessment-preparation")
        self.service.review(self.pm, p["id"], "reject", p["revision"], "Check evidence.")
        self.assertEqual(self.request(f"/api/assistants/proposals/{p['id']}/assessment.html")[0], 400)

    def test_assessment_download_never_falls_back_to_redacted_original(self):
        _, path = self.assessment_fixture([
            ("EPC", b"Address: SECRET-RAW", dict(
                ai_derivative="reviewed_redacted", derivative_text="Address: Reviewed synthetic home")),
            ("Survey", b"SECRET-RAW-SURVEY", dict(
                ai_derivative="reviewed_redacted", derivative_text="")),
        ])
        with urllib.request.urlopen(self.url + path) as response:
            html = response.read().decode()
        self.assertIn("Reviewed synthetic home", html)
        self.assertIn("original text is withheld", html)
        self.assertNotIn("SECRET-RAW", html)

        def legacy_metadata(c):
            for doc in c["documents"]:
                doc["derivative"] = " " + doc.pop("ai_derivative") + " "
                doc.pop("generated")

        self.case(legacy_metadata)
        with urllib.request.urlopen(self.url + path) as response:
            html = response.read().decode()
        self.assertIn("Reviewed synthetic home", html)
        self.assertIn("original text is withheld", html)
        self.assertNotIn("SECRET-RAW", html)
        self.case(lambda c: c["documents"][0].pop("derivative"))
        with urllib.request.urlopen(self.url + path) as response:
            html = response.read().decode()
        self.assertIn("Withheld by the existing consent/derivative controls", html)
        self.assertNotIn("SECRET-RAW", html)
        self.assertNotIn("Reviewed synthetic home", html)
        self.case(lambda c: c["resident"].update(ai_data_use_consent="withdrawn"))
        with urllib.request.urlopen(self.url + path) as response:
            html = response.read().decode()
        self.assertIn("Withheld by the existing consent/derivative controls", html)
        self.assertNotIn("Reviewed synthetic home", html)

    def test_assessment_download_detects_changed_bytes_and_propagates_storage_outages(self):
        _, path = self.assessment_fixture()
        from zava_forward.core.documents import AzureBlobDocumentStore, DocumentStoreError
        with patch.object(self.store.docstore, "get", side_effect=DocumentStoreError("offline")):
            self.assertEqual(self.request(path)[0], 503)
        azure = AzureBlobDocumentStore(
            "https://synthetic.blob.core.windows.net", "case-docs", sas="s=1",
            transport=lambda *args: (404, {"x-ms-error-code": "ContainerNotFound"}, b""),
        )
        with patch.object(self.store, "docstore", azure):
            self.assertEqual(self.request(path)[0], 503)
        self.store.docstore.put("ZF-1", "ASSESS-0", b"tampered", "text/plain")
        self.assertEqual(self.request(path)[0], 400)
        self.assertFalse(any(e["action"] == "download_assessment_draft" for e in self.store.audit_entries()))

    def test_assessment_download_labels_placeholder_missing_and_unsupported_sources(self):
        _, path = self.assessment_fixture()
        binary, large = b"%PDF-1.4 synthetic", b"x" * 64001
        self.store.docstore.put("ZF-1", "PDF", binary, "application/pdf")
        self.store.docstore.put("ZF-1", "LARGE", large, "text/plain")
        self.case(lambda c: c["documents"].extend([
            dict(id="OLD", kind="Design", name="Legacy.pdf", generated=True, version=1),
            dict(id="MISSING", kind="Survey", name="Missing.txt", generated=False, version=1,
                 content_sha256="abc", scan=dict(status="clean"), ai_derivative="synthetic_safe"),
            dict(id="PDF", kind="Survey", name="Survey.pdf", generated=False, version=1,
                 content_sha256=hashlib.sha256(binary).hexdigest(), mime="application/pdf",
                 scan=dict(status="clean"), ai_derivative="synthetic_safe"),
            dict(id="LARGE", kind="Survey", name="Large.txt", generated=False, version=1,
                 content_sha256=hashlib.sha256(large).hexdigest(), mime="text/plain",
                 scan=dict(status="clean"), ai_derivative="synthetic_safe"),
        ]))
        # Capture the added metadata, rather than trying to export a stale proposal.
        p = self.run_ready("assessment-preparation")
        path = f"/api/assistants/proposals/{p['id']}/assessment.html"
        with urllib.request.urlopen(self.url + path) as response:
            html = response.read().decode()
        self.assertIn("Legacy generated placeholder", html)
        self.assertIn("Stored file is missing", html)
        self.assertIn("No supported text extraction", html)
        self.assertIn("File exceeds the draft text limit", html)
        self.assertIn("Text unavailable: incomplete evidence", html)

    def test_assessment_download_withholds_when_consent_changes_during_assembly(self):
        for suffix in ("", "?ai=1"):
            with self.subTest(suffix=suffix):
                self.case(lambda c: c["resident"].update(ai_data_use_consent="granted"))
                _, path = self.assessment_fixture([
                    ("Survey", f"Synthetic survey {suffix}".encode(), {}),
                ])
                get = self.store.docstore.get
                changed = False

                def withdraw(cid, did):
                    nonlocal changed
                    raw = get(cid, did)
                    if not changed:
                        changed = True
                        self.case(lambda c: c["resident"].update(ai_data_use_consent="withdrawn"))
                    return raw

                with (
                    patch.object(self.store.docstore, "get", side_effect=withdraw),
                    patch.object(self.service, "_assessment_readiness", return_value=None) as readiness,
                    patch.object(self.service, "_assessment_prefill", return_value=None) as prefill,
                ):
                    self.assertEqual(self.request(path + suffix)[0], 400)
                    readiness.assert_not_called()
                    prefill.assert_not_called()

    def test_assessment_download_stops_prefill_when_consent_changes_during_readiness(self):
        _, path = self.assessment_fixture()

        def withdraw(*_args):
            self.case(lambda c: c["resident"].update(ai_data_use_consent="withdrawn"))
            return dict(model="microsoft-decision-1.1", answers={}, tokens=0)

        with (
            patch.object(self.service, "env", {
                **self.service.env,
                "ZF_CHAT_DEMO_ACTIVATION": "approved-2026-11-03",
                "ZF_DEPLOYMENT_PROFILE": "demo",
            }),
            patch.object(self.store.ai, "decision", create=True, side_effect=withdraw) as readiness,
            patch.object(self.provider, "evidence") as prefill,
        ):
            self.assertEqual(self.request(path + "?ai=1")[0], 400)
            self.assertEqual(readiness.call_count, 1)
            prefill.assert_not_called()
        self.assertFalse(any(
            e["action"] == "download_assessment_draft" for e in self.store.audit_entries()
        ))

    def test_assessment_download_ai_opt_in_runs_decision_and_cited_prefill_with_fallback(self):
        p, path = self.assessment_fixture()
        self.assertEqual(self.request(path + "?ai=2")[0], 400)
        self.assertEqual(self.request(path + "?other=1")[0], 400)
        decision_answers = {
            "boiler_site_check": 0.91,
            "resident_access_needs": 0.94,
            "measured_loft_depth": 0.05,
            "whole_house_ventilation": 0.08,
            "assessor_accreditation": 0.03,
            "pas2035_design_plan": 0.04,
        }
        prefill_body = json.dumps({
            "candidates": [
                {"field_id": "loft_insulation_evidence", "status": "cited",
                 "proposed_value": "Hatch 500x500 mm; existing depth not measured.",
                 "source": 2, "line": 28},
            ],
            "discrepancies": [
                {"summary": "EPC states 100 mm loft insulation; survey did not measure it.",
                 "refs": [{"source": 1, "line": 19}, {"source": 2, "line": 28}],
                 "owner_role": "Retrofit Assessor"},
            ],
            "follow_up_questions": ["Measure existing loft insulation depth on site."],
        })
        before = self.domain()
        with (
            patch.object(self.service, "env", {
                **self.service.env,
                "ZF_CHAT_DEMO_ACTIVATION": "approved-2026-11-03",
                "ZF_DEPLOYMENT_PROFILE": "demo",
            }),
            patch.object(self.store.ai, "decision", create=True,
                         return_value=dict(model="microsoft-decision-1.1",
                                           answers=decision_answers, tokens=96)) as dec_mock,
            patch.object(self.provider, "evidence",
                         return_value=dict(text=prefill_body, provider="local-test-double",
                                           deployment="standard", model="gpt-6.1-terra",
                                           source="ai", outcome="returned",
                                           usage=dict(prompt_tokens=200, completion_tokens=80,
                                                      total_tokens=280))) as gen_mock,
        ):
            with urllib.request.urlopen(self.url + path + "?ai=1") as response:
                self.assertIn("assessment-draft-ai-", response.headers["Content-Disposition"])
                html = response.read().decode()
            self.assertEqual((dec_mock.call_count, gen_mock.call_count), (1, 1))
        for text in ("11. PAS 2035 readiness check (Microsoft Decision 1.1)",
                     "12. Cited PAS 2035 field candidates and cross-document conflicts",
                     "91%", "5%", "[S2, line 28]", "Human-only boundary"):
            self.assertIn(text, html)
        after = self.domain()
        self.assertEqual(before[:3] + before[4:], after[:3] + after[4:])
        events = [e for e in self.store.audit_entries() if e["action"] == "download_assessment_draft"]
        self.assertEqual(len(events), 1)
        self.assertIn("ai=1 decision=decision:returned prefill=ai:returned", events[0]["detail"])
        # Default Provider output does not match PAS 2035 pre-fill schema -> safe template fallback, HTTP 200.
        with urllib.request.urlopen(self.url + path + "?ai=1") as response:
            fallback_html = response.read().decode()
        self.assertIn("Template fallback", fallback_html)

    def test_assessment_download_in_real_browser_and_print_layout(self):
        if type(self) is not ApiTests:
            self.skipTest("Covered once on ApiTests")
        import importlib.util
        if importlib.util.find_spec("playwright") is None:
            self.skipTest("Playwright is installed by the browser-check step")
        from playwright.sync_api import Error as PlaywrightError
        from playwright.sync_api import sync_playwright
        _, path = self.assessment_fixture()
        self.app.provider.account = lambda headers, user: dict(name=user["name"], email=user["email"])
        calls = self.provider.calls
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch()
            except PlaywrightError as exc:
                if "Executable doesn't exist" in str(exc):
                    self.skipTest("Chromium executable is installed by the browser-check step")
                raise
            try:
                page = browser.new_page(viewport={"width": 1280, "height": 900})
                page.route("**/*", lambda route: route.continue_()
                           if route.request.url.startswith(self.url + "/") else route.abort())
                page.goto(self.url + "/app#/case/ZF-1?tab=ai")
                link = page.get_by_role("link", name="Download assessment preparation draft (HTML)")
                link.wait_for()
                ai_link = page.get_by_role("link", name="Download AI-assisted PAS 2035 draft (HTML)")
                ai_link.wait_for()
                self.assertEqual(link.get_attribute("href"), path)
                self.assertEqual(ai_link.get_attribute("href"), path + "?ai=1")
                link.focus()
                with page.expect_download() as downloaded:
                    page.keyboard.press("Enter")
                download = downloaded.value
                self.assertTrue(download.suggested_filename.endswith(".html"))
                self.assertIsNone(download.failure())
                saved = self.root / download.suggested_filename
                download.save_as(saved)
                html = saved.read_text()
                self.assertIn("E (score 44)", html)
                self.assertIn("Existing insulation depth: not recorded.", html)
                report = browser.new_page(viewport={"width": 390, "height": 844})
                report.goto(saved.as_uri())
                report.get_by_role("heading", name="Whole-dwelling retrofit assessment preparation").wait_for()
                self.assertTrue(report.evaluate(
                    "document.documentElement.scrollWidth <= document.documentElement.clientWidth"))
                report.emulate_media(media="print")
                pdf = report.pdf()
                self.assertTrue(pdf.startswith(b"%PDF-"))
                self.assertGreater(len(pdf), 10000)
                self.assertEqual(self.provider.calls, calls)
            finally:
                browser.close()

    def test_forecast_http_is_read_only_and_bounded(self):
        before = self.domain()
        status, f = self.request("/api/assistants/forecast?period_seconds=3600")
        self.assertEqual((status, f["period_seconds"]), (200, 3600))
        self.assertEqual(self.request("/api/assistants/forecast?period_seconds=5")[1]["period_seconds"], 60)
        self.user = self.people["Contractor"]
        self.assertEqual(self.request("/api/assistants/forecast")[0], 403)
        self.assertEqual(self.provider.calls, 0)
        self.assertEqual(before, self.domain())

    def test_rai_metrics_http_reads_sql_and_is_staff_only(self):
        # An explicit window before any fixture event keeps this independent of events inheriting suites seed.
        status, m = self.request("/api/assistants/rai-metrics?from=2000-01-01T00:00:00Z&to=2000-01-02T00:00:00Z")
        self.assertEqual((status, m["status"]), (200, "insufficient"))
        self.assertEqual(self.request("/api/assistants/rai-metrics")[0], 200)
        self.assertEqual(self.request("/api/assistants/rai-metrics?from=bad")[1]["status"], "blocked")
        self.user = self.people["Contractor"]
        self.assertEqual(self.request("/api/assistants/rai-metrics")[0], 403)

    def test_release_record_local_http(self):
        cap = "stock-prioritisation"
        self.service.approvers = {self.pm["email"].lower()}
        with self.service.transaction() as db:
            db.execute("DELETE FROM assistant_releases WHERE capability=?", (cap,))
        before = self.domain()
        with urllib.request.urlopen(self.url + "/healthz") as health:
            self.assertEqual(health.status, 200)
        status, denied = self.request(f"/api/assistants/{cap}/invoke", {"case_id": "ZF-1"})
        self.assertEqual(status, 202)
        self.assertIn("approved, unexpired release record", denied["release_denial"]["missing"])
        self.assertFalse(self.service.execute(denied["id"]))
        self.assertEqual(self.provider.calls, 0)
        registry = self.request("/api/assistants")[1]
        contract = next(t for t in registry["registered_tasks"] if t["id"] == cap)
        record = release_support.fixture(cap, contract["binding"])
        record["expires"] = "2099-01-01T00:00:00Z"
        status, release = self.request("/api/assistants/releases", record)
        self.assertEqual(status, 201)
        status, pending = self.request(f"/api/assistants/{cap}/invoke", {"case_id": "ZF-1"})
        self.assertEqual(status, 202)
        self.assertEqual(pending["release"]["id"], release["id"])
        self.assertTrue(self.service.execute(pending["id"]))
        ready = self.request(f"/api/assistants/proposals/{pending['id']}")[1]
        self.assertEqual(ready["state"], "ready")
        self.assertIs(ready["envelope"]["approved"], False)
        self.assertEqual(self.provider.calls, 1)
        self.assertEqual(before, self.domain())
        status, _ = self.request(f"/api/assistants/releases/{release['id']}/revoke",
                                 {"reason": "Synthetic exercise complete."})
        self.assertEqual(status, 200)
        self.assertFalse(self.request(f"/api/assistants/proposals/{pending['id']}")[1]["actionable"])

    def test_registry_invoke_list_detail_separate_review_and_denials(self):
        self.assertEqual(self.request("/api/assistants")[0], 200)
        for cap in REGISTRY:
            status, p = self.request(f"/api/assistants/{cap}/invoke", {"case_id": "ZF-1"})
            self.assertEqual(status, 202)
            self.service.execute(p["id"])
            self.assertEqual(self.request("/api/assistants/proposals")[0], 200)
            p = self.request(f"/api/assistants/proposals/{p['id']}")[1]
            self.assertEqual(self.request(f"/api/assistants/proposals/{p['id']}/review", {
                "action": "accept", "revision": p["revision"], "note": "Not checked."})[0], 400)
            p = self.request(f"/api/assistants/proposals/{p['id']}/review", {
                "action": "verify", "revision": p["revision"], "note": "Compared sources.", "source_verified": True})[1]
            self.assertEqual(self.request(f"/api/assistants/proposals/{p['id']}/review", {
                "action": "accept", "revision": p["revision"], "note": "Proposal only."})[0], 200)
        self.user = self.people["Contractor"]
        for path in ("/api/assistants", "/api/assistants/proposals", f"/api/assistants/proposals/{p['id']}"):
            self.assertEqual(self.request(path)[0], 403)
        self.assertEqual(self.request("/api/assistants/funding-evidence/invoke", {"case_id": "ZF-1"})[0], 403)
        self.user = self.people["Resident Liaison Officer"]
        self.assertEqual(self.request(f"/api/assistants/proposals/{p['id']}")[0], 403)
        self.assertEqual(self.request("/api/assistants/stock-prioritisation/invoke", {"case_id": "ZF-1"})[0], 403)
        self.user = self.people["Unknown"]
        self.assertEqual(self.request("/api/assistants")[0], 403)

    def test_invalid_payload_and_store_failure_leave_manual_api_available(self):
        for payload in ([], {"case_id": {}}, {"case_id": "x" * 100}):
            self.assertEqual(self.request("/api/assistants/stock-prioritisation/invoke", payload)[0], 400)
        with patch.object(self.service, "listing", side_effect=ConnectionError):
            status, body = self.request("/api/assistants/proposals")
            self.assertEqual(status, 503)
            self.assertIn("ordinary case work manually", body["error"])
        self.assertEqual(self.request("/api/cases/ZF-1")[0], 200)

    def test_active_chat_memory_is_never_evidence_for_a_chat_proposal(self):
        """Issue 157: synthetic opted-in memory cannot reach the proposal's evidence or be cited. Simulated provider, no human review."""
        canary = "MEMORY-CANARY-SYNTHETIC-ONLY"
        cap = "funding-evidence"
        seen = []
        original = self.provider.evidence

        def spy(system, prompt, *args):
            seen.append(system + prompt)
            return original(system, prompt, *args)

        refs = dict(CHAT_DPIA_REF="SYNTH-DPIA-1", CHAT_LAWFUL_BASIS_REF="SYNTH-LB-1", CHAT_NOTICE_REF="SYNTH-NOTICE-1")
        with patch.dict(os.environ, refs), patch.object(self.provider, "evidence", spy):
            self.assertEqual(self.request("/api/chat/memory/opt-in", {"acknowledged": True})[0], 200)
            status, item = self.request("/api/chat/memory", {"content": canary, "task": cap})
            self.assertEqual(status, 200, item)
            memory_id = item["id"]
            self.assertTrue(memory_id.startswith("CM-"))
            held = self.request("/api/chat/memory")[1]
            self.assertEqual([m["content"] for m in held], [canary])
            self.assertEqual(self.request(f"/api/chat/memory/status?task={cap}")[1]["active"], True)
            tid = self.request("/api/chat/threads", {"case_id": "ZF-1", "task": cap})[1]["id"]
            cases_before = [self.domain()[i] for i in (0, 1, 2, 4)]
            status, p = self.request(f"/api/chat/threads/{tid}/proposals", {"capability": cap})
            self.assertEqual(status, 202, p)
            self.assertTrue(self.service.execute(p["id"]))
            ready = self.service.detail(self.pm, p["id"])
            self.assertEqual((ready["state"], self.provider.calls), ("ready", 1))
            self.assertIs(ready["envelope"]["approved"], False)
            self.assertFalse(ready["relied_on"])
            self.assertEqual([self.domain()[i] for i in (0, 1, 2, 4)], cases_before)

            self.assertEqual(len(seen), 1)
            self.assertNotIn(canary, seen[0])
            self.assertNotIn(memory_id, seen[0])
            self.assertNotIn(canary, canonical(ready))
            self.assertNotIn(memory_id, canonical(ready))
            self.assertTrue(all(k.startswith(("source:", "sensor_reading/")) for k in ready["snapshot"]["citations"]))
            thread = self.request(f"/api/chat/threads/{tid}")[1]
            requested = thread["messages"][-1]
            self.assertEqual(requested["evidence"], [p["id"]])
            self.assertNotIn(canary, json.dumps(thread))
            with self.assertRaisesRegex(ValueError, "never evidence"):
                self.store.chat_add_message(self.pm, tid, "assistant", "x", evidence=[memory_id])

            # A model output that cites the memory item is refused like any citation outside the captured sources.
            def cites_memory(system, prompt, *args):
                value = proposal(json.loads(prompt)["evidence"])
                value["findings"][0]["citations"] = [memory_id]
                return dict(text=canonical(value), provider="local-test-double", deployment="test", model="test-model",
                            source="ai", outcome="returned", usage=dict(prompt_tokens=100, completion_tokens=30, total_tokens=130))

            self.provider.evidence = cites_memory
            self.case(lambda c: c["home"].update(address=uuid.uuid4().hex))
            status, q = self.request(f"/api/chat/threads/{tid}/proposals", {"capability": cap})
            self.assertEqual(status, 202, q)
            self.service.execute(q["id"])
            refused = self.service.detail(self.pm, q["id"])
        self.assertEqual((refused["state"], refused["output"]), ("failed", None))
        self.assertNotIn(memory_id, canonical(refused["output"]))
        self.assertFalse(refused["relied_on"])


class MssqlFixture:
    """Actual disposable SQL, with the same nonbillable provider and contracts."""

    def setUp(self):
        from zava_forward.core.mssqlstore import _Conn, connection_string
        if os.environ.get("ZF_SQL_SERVER") not in ("localhost", "127.0.0.1", "sql"):
            raise ValueError("Assistant SQL tests require the local disposable SQL service, never Azure SQL.")
        database = os.environ.get("ZF_ASSISTANTS_TEST_DB") or "zf_test_assistants"
        if not re.fullmatch(r"\w+", database):
            raise ValueError("Invalid ZF_ASSISTANTS_TEST_DB identifier.")
        self.sql_env = dict(os.environ, ZF_SQL_DATABASE=database)
        master = _Conn(connection_string(dict(self.sql_env, ZF_SQL_DATABASE="master")))
        try:
            master.execute(f"IF DB_ID(N'{database}') IS NULL CREATE DATABASE [{database}]")
        finally:
            master.close()
        db = _Conn(connection_string(self.sql_env))
        try:
            for name in ("assistant_releases", "assistant_dispatch_gate", "assistant_schedule",
                         "assistant_events", "assistant_attempts", "assistant_tasks", "assistant_allowance",
                         "continuity_open_holds", "continuity_gate_state",
                         "audit_head", "audit", "recommendations", "cases", "staff", "meta"):
                db.execute(f"IF OBJECT_ID(N'{name}', N'U') IS NOT NULL DROP TABLE {name}")
        finally:
            db.close()
        super().setUp()

    def open_store(self):
        from zava_forward.core.mssqlstore import MssqlStore
        return MssqlStore(str(self.seed), env=self.sql_env, state_dir=str(self.root))


@unittest.skipUnless(os.environ.get("ZF_TEST_MSSQL") == "1", "needs disposable SQL Server (ZF_TEST_MSSQL=1)")
class MssqlContractTests(MssqlFixture, ContractTests):
    pass


@unittest.skipUnless(os.environ.get("ZF_TEST_MSSQL") == "1", "needs disposable SQL Server (ZF_TEST_MSSQL=1)")
class MssqlReviewTests(MssqlFixture, ReviewTests):
    pass


@unittest.skipUnless(os.environ.get("ZF_TEST_MSSQL") == "1", "needs disposable SQL Server (ZF_TEST_MSSQL=1)")
class MssqlDurabilityTests(MssqlFixture, DurabilityTests):
    def test_operator_incident_drill(self):
        from test_operator_suspension import drill
        drill(self)


@unittest.skipUnless(os.environ.get("ZF_TEST_MSSQL") == "1", "needs disposable SQL Server (ZF_TEST_MSSQL=1)")
class MssqlApiTests(MssqlFixture, ApiTests):
    pass


@unittest.skipUnless(os.environ.get("ZF_TEST_MSSQL") == "1", "needs disposable SQL Server (ZF_TEST_MSSQL=1)")
class MssqlLedgerTests(Base):
    """A fresh ledger database: table drops cannot reset system-versioned ledger objects."""

    def setUp(self):
        from zava_forward.core.mssqlstore import _Conn, connection_string
        if os.environ.get("ZF_SQL_SERVER") not in ("localhost", "127.0.0.1", "sql"):
            raise ValueError("Ledger tests require the local disposable SQL service, never Azure SQL.")
        base_db = os.environ.get("ZF_ASSISTANTS_TEST_DB") or "zf_test_assistants"
        if not re.fullmatch(r"\w+", base_db):
            raise ValueError("Invalid ZF_ASSISTANTS_TEST_DB identifier.")
        self.ledger_db = f"{base_db}_ledger"
        self.sql_env = dict(os.environ, ZF_SQL_DATABASE=self.ledger_db)
        master = _Conn(connection_string(dict(self.sql_env, ZF_SQL_DATABASE="master")))
        try:
            master.execute(f"IF DB_ID(N'{self.ledger_db}') IS NOT NULL "
                           f"BEGIN ALTER DATABASE [{self.ledger_db}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
                           f"DROP DATABASE [{self.ledger_db}]; END")
            master.execute(f"CREATE DATABASE [{self.ledger_db}] WITH LEDGER=ON")
        finally:
            master.close()
        super().setUp()

    def open_store(self):
        from zava_forward.core.mssqlstore import MssqlStore
        return MssqlStore(str(self.seed), env=self.sql_env, state_dir=str(self.root))

    def test_five_paths_append_only_and_restart_on_ledger_database(self):
        self.assertTrue(self.service.sql, self.service.schema_error)
        before = self.domain()
        ids = [self.run_ready(cap)["id"] for cap in REGISTRY]
        with self.service.transaction() as db:
            kind = db.execute("SELECT ledger_type_desc FROM sys.tables WHERE name='assistant_events'").fetchone()[0]
            count = db.execute("SELECT COUNT(*) FROM assistant_events").fetchone()[0]
        self.assertEqual(kind, "APPEND_ONLY_LEDGER_TABLE")
        self.assertGreaterEqual(count, 15)
        for statement in ("UPDATE assistant_events SET body='{}'", "DELETE FROM assistant_events"):
            with self.assertRaises(self.store.dberror):
                with self.service.transaction() as db:
                    db.execute(statement)
        reopened = self.other()
        for tid in ids:
            self.assertEqual(reopened.detail(self.pm, tid)["state"], "ready")
        with reopened.transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM assistant_events").fetchone()[0], count)
        self.assertEqual(before, self.domain())

    def test_existing_updatable_ledger_event_table_fails_closed_without_dropping(self):
        from zava_forward.core.mssqlstore import _Conn, connection_string
        invalid_db = f"{self.ledger_db}_invalid"
        # Create the earlier bad shape before this service's first migration.
        master = _Conn(connection_string(dict(self.sql_env, ZF_SQL_DATABASE="master")))
        try:
            master.execute(f"IF DB_ID(N'{invalid_db}') IS NOT NULL "
                           f"BEGIN ALTER DATABASE [{invalid_db}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
                           f"DROP DATABASE [{invalid_db}]; END")
            master.execute(f"CREATE DATABASE [{invalid_db}] WITH LEDGER=ON")
        finally:
            master.close()
        env = dict(self.sql_env, ZF_SQL_DATABASE=invalid_db)
        from zava_forward.core.mssqlstore import MssqlStore
        store = MssqlStore(str(self.seed), env=env, state_dir=str(self.root))
        self.addCleanup(store.db.close)
        store.ai = self.provider
        store.db.execute(next(d for d in MSSQL_DDL if d.startswith("CREATE TABLE assistant_events")))
        store.db.execute("INSERT INTO assistant_events (id,task_id,at,body) VALUES ('retained','task',0,'{}')")
        service = Assistants(store, config())
        self.addCleanup(service.stop)
        self.assertFalse(service.sql)
        self.assertIsNotNone(service.schema_error)
        self.assertEqual(store.db.execute("SELECT COUNT(*) FROM assistant_events").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
