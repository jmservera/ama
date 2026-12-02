"""Law store and grounding reads leave redaction-safe `reference.read` spans (issue 2713)."""

import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import test_lawstore
import test_mvp
from telemetry_support import capture_telemetry
from zava_forward.api.server import App, make_handler
from zava_forward.core import lawstore
from zava_forward.core.reference_grounding import ReferenceGrounding
from zava_forward.core.sqlstore import SqlStore

PID = "pas-2035-bsi-overview@v1#0002"
CANARY = "leasehold-canary-phrase"


def reads(captured):
    return [s for s in captured.spans.get_finished_spans() if s.name == "reference.read"]


def forbidden_text(span):
    return json.dumps({k: v for k, v in span.attributes.items()}, default=str)


class ReferenceReadTests(test_lawstore.LawBase):
    def test_each_read_kind_is_recorded_by_identifier_and_size_only(self):
        with capture_telemetry() as captured:
            self.law.sources()
            prov = self.law.provision(PID)
            doc = self.law.document(PID)
            found = self.law.search(CANARY + " retrofit")
        spans = {s.attributes["zf.reference.kind"]: s for s in reads(captured)}
        self.assertEqual(set(spans), {"sources", "provision", "document", "search"})
        document = spans["document"].attributes
        self.assertEqual(document["zf.reference.source_id"], "pas-2035-bsi-overview")
        self.assertEqual(
            (document["zf.reference.version"], document["zf.reference.ordinal"]), (1, 2)
        )
        self.assertEqual(document["zf.reference.bytes"], len(doc["text"].encode()))
        search = spans["search"].attributes
        self.assertEqual(search["zf.reference.results"], len(found["results"]))
        self.assertEqual(search["zf.reference.query_chars"], len(CANARY + " retrofit"))
        self.assertRegex(search["zf.reference.query.sha256"], r"[0-9a-f]{64}")
        dump = " ".join(forbidden_text(s) for s in reads(captured))
        for secret in (CANARY, prov["text"][:40], prov["heading_path"], prov["official_url"], PID):
            self.assertNotIn(secret, dump)

    def test_missing_and_tampered_reads_are_marked(self):
        blob = next((Path(self.tmp.name) / "blobs" / "pas-2035-bsi-overview").glob("v1-*.md"))
        blob.chmod(0o644)
        blob.write_bytes(blob.read_bytes() + b"x")
        with capture_telemetry() as captured:
            with self.assertRaises(lawstore.SnapshotIntegrityError):
                self.law.document(PID)
            with self.assertRaises(KeyError):
                self.law.provision("pas-2035-bsi-overview@v9#0001")
        tampered, missing = reads(captured)
        self.assertEqual(tampered.attributes["zf.outcome"], "integrity_failed")
        self.assertEqual(tampered.attributes["error.type"], "error")
        self.assertEqual(missing.attributes["error.type"], "rejected")

    def test_grounding_adds_one_summary_span_without_the_question(self):
        grounding = ReferenceGrounding(self.law)
        with capture_telemetry() as captured:
            bundle = grounding("stock-prioritisation", CANARY)
        summary = [s for s in reads(captured) if s.attributes["zf.reference.kind"] == "grounding"]
        self.assertEqual(len(summary), 1)
        self.assertEqual(summary[0].attributes["zf.reference.results"], len(bundle["sources"]))
        self.assertNotIn(CANARY, " ".join(forbidden_text(s) for s in reads(captured)))


class DocumentRouteTests(test_lawstore.LawBase):
    def setUp(self):
        super().setUp()
        user = {
            "email": "pm@example.org",
            "name": "PM",
            "role": "Retrofit Programme Manager",
            "code": "PM",
        }

        class Identity:
            name = "password"

            def authenticate(self, headers):
                return user

        self.data = Path(self.tmp.name) / "zavaforward.json"
        self.data.write_text(json.dumps(test_mvp.DATA))
        app = App(
            SqlStore(str(self.data), str(Path(self.tmp.name) / "pw.sqlite")),
            provider=Identity(),
            law=self.law,
        )
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(app))
        self.thread = threading.Thread(target=self.http.serve_forever)
        self.thread.start()

    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join()
        super().tearDown()

    def get(self, path):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.http.server_port}{path}") as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_popup_reads_and_refusals_are_recorded_under_the_request(self):
        with capture_telemetry() as captured:
            self.assertEqual(self.get("/api/law/documents/pas-2035-bsi-overview@v1%230002"), 200)
            self.assertEqual(self.get("/api/law/documents/mees-consultation-2025@v1%230001"), 403)
        by_outcome = [
            (s.attributes["zf.reference.kind"], s.attributes.get("zf.outcome"))
            for s in reads(captured)
        ]
        self.assertIn(("document", None), by_outcome)
        self.assertIn(("document", "refused"), by_outcome)
        parented = [s for s in reads(captured) if s.parent is not None]
        self.assertTrue(parented)


if __name__ == "__main__":
    unittest.main()
