import base64
import json
import os
import threading
import time
import unittest
import urllib.error
import urllib.request
from concurrent.futures import Executor, Future
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from dataset import change_metadata
from zava_forward.core import lawstore
from zava_forward.core.doc_analysis import FAILED_TEXT, DocAnalysis

from test_gap_check import GapCheckBase


class HeldExecutor(Executor):
    """Holds submitted jobs so a test can look at the state between upload and result."""

    def __init__(self):
        self.jobs = []

    def submit(self, fn, *args, **kwargs):
        future = Future()
        self.jobs.append((future, fn, args, kwargs))
        return future

    def run_all(self):
        for future, fn, args, kwargs in self.jobs:
            fn(*args, **kwargs)
            future.set_result(None)
        self.jobs = []


class DocAnalysisTests(GapCheckBase):
    def setUp(self):
        super().setUp()
        self.executor = HeldExecutor()
        self.service = DocAnalysis(self.store, executor=self.executor)

    def analysis(self, doc_id=None):
        doc_id = doc_id or self.doc["id"]
        return next(d for d in self.store._case("ZF-1")["documents"] if d["id"] == doc_id).get(
            "analysis"
        )

    def test_schedule_returns_before_any_model_call(self):
        self.assertTrue(self.service.schedule(self.sam, "ZF-1", self.doc["id"]))
        self.assertEqual(self.analysis()["state"], "queued")
        self.assertEqual(self.calls, [])
        rows = self.service.view(self.sam, "ZF-1")
        self.assertEqual([r["state"] for r in rows], ["queued"])

    def test_job_stores_summary_and_gap_items(self):
        self.service.schedule(self.sam, "ZF-1", self.doc["id"])
        self.executor.run_all()
        row = self.service.view(self.sam, "ZF-1")[0]
        self.assertEqual(row["state"], "done")
        self.assertTrue(row["summary"])
        self.assertEqual(row["gap"]["outcome"], "proposed")
        by = {i["kind"]: i["status"] for i in row["gap"]["items"]}
        self.assertEqual(by["Survey"], "likely present")
        self.assertEqual(len(self.calls), 1)
        self.assertNotIn("source", row["gap"]["items"][0])

    def test_failure_records_fixed_text_not_the_exception(self):
        with (
            mock.patch.object(
                self.store, "read_document", side_effect=RuntimeError("secret detail")
            ),
            mock.patch("zava_forward.core.gap_check.run", side_effect=RuntimeError("other secret")),
        ):
            self.service.schedule(self.sam, "ZF-1", self.doc["id"])
            self.executor.run_all()
        row = self.service.view(self.sam, "ZF-1")[0]
        self.assertEqual((row["state"], row["message"]), ("failed", FAILED_TEXT))
        self.assertNotIn("secret", json.dumps(row))

    def test_pending_job_on_another_replica_stays_pending(self):
        self.service.schedule(self.sam, "ZF-1", self.doc["id"])
        self.service.active.clear()
        row = self.service.view(self.sam, "ZF-1")[0]
        self.assertEqual(row["state"], "queued")

    def test_old_abandoned_job_is_reported_interrupted(self):
        self.service.schedule(self.sam, "ZF-1", self.doc["id"])
        self.service.active.clear()
        self.analysis()["queued_at"] = "2026-01-01T00:00:00+00:00"
        row = self.service.view(self.sam, "ZF-1")[0]
        self.assertEqual(row["state"], "interrupted")

    def test_finished_jobs_are_not_kept(self):
        self.service.schedule(self.sam, "ZF-1", self.doc["id"])
        self.executor.run_all()
        self.service.schedule(self.sam, "ZF-1", self.doc["id"])
        self.assertEqual(len(self.service.futures), 1)

    def test_refused_submit_records_failure_and_frees_the_slot(self):
        class Refusing(HeldExecutor):
            def submit(self, fn, *args, **kwargs):
                raise RuntimeError("cannot schedule new futures after shutdown")

        service = DocAnalysis(self.store, executor=Refusing())
        self.assertFalse(service.schedule(self.sam, "ZF-1", self.doc["id"]))
        self.assertEqual(self.analysis()["state"], "failed")
        self.assertEqual(self.analysis()["message"], FAILED_TEXT)
        self.assertEqual(service.active, set())
        self.assertEqual(service.view(self.sam, "ZF-1")[0]["state"], "failed")

    def test_switch_turns_it_off_and_unknown_document_is_ignored(self):
        with mock.patch.dict(os.environ, {"ZF_AUTO_DOC_ANALYSIS": "0"}):
            self.assertFalse(self.service.schedule(self.sam, "ZF-1", self.doc["id"]))
        self.assertIsNone(self.analysis())
        self.assertFalse(self.service.schedule(self.sam, "ZF-1", "nope"))

    def test_other_role_without_case_access_gets_nothing(self):
        self.assertIsNone(self.service.view(dict(self.sam, role="Contractor"), "ZF-1"))


class UploadRouteTests(GapCheckBase):
    def setUp(self):
        super().setUp()
        from zava_forward.api.server import App, make_handler

        law = lawstore.LawStore(
            os.path.join(self.tmp.name, "law.sqlite"), os.path.join(self.tmp.name, "blobs")
        )
        law.seed(Path(__file__).parents[3] / "docs/reference/regulatory", today="2026-12-01")
        self.addCleanup(law.close)
        self.app = App(self.store, "zf-test", law=law)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.app))
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        login = urllib.request.Request(
            self.base + "/api/login",
            json.dumps(dict(email=self.sam["email"], password="zf-test")).encode(),
        )
        self.cookie = urllib.request.urlopen(login).headers["Set-Cookie"].split(";")[0]

    def request(self, path, body=None):
        req = urllib.request.Request(
            self.base + path,
            None if body is None else json.dumps(body).encode(),
            headers={"Cookie": self.cookie, "X-ZF-CSRF": "1"},
        )
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())

    def test_upload_is_analysed_in_the_background_and_polled(self):
        release = threading.Event()
        real = self.store.read_document

        def slow(*args, **kwargs):
            release.wait(10)
            return real(*args, **kwargs)

        body = dict(
            change_metadata(self.store),
            name="design.txt",
            kind="Design",
            data=base64.b64encode(
                b"Retrofit design and specification, measures schedule."
            ).decode(),
            ai_derivative="synthetic_safe",
        )
        with mock.patch.object(self.store, "read_document", slow):
            started = time.monotonic()
            self.request("/api/cases/ZF-1/upload", body)
            self.assertLess(time.monotonic() - started, 5)
            rows = self.request("/api/cases/ZF-1/doc-analysis")["documents"]
            pending = [r for r in rows if r["name"] == "design.txt"]
            self.assertIn(pending[0]["state"], ("queued", "running"))
            release.set()
            self.app.doc_analysis.wait()
        done = [
            r
            for r in self.request("/api/cases/ZF-1/doc-analysis")["documents"]
            if r["name"] == "design.txt"
        ][0]
        self.assertEqual(done["state"], "done")
        self.assertEqual(done["gap"]["outcome"], "proposed")

    def test_route_refuses_extra_query_and_unknown_case(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.request("/api/cases/ZF-NOPE/doc-analysis")
        self.assertEqual(caught.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
