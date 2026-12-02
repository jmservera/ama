"""Law store: versioning, immutability, completeness, gaps, rebuildable index, read-only viewer."""
import json
import os
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import test_mvp
from zava_forward.core import lawstore, rulecards
from zava_forward.core.projection import STAFF_ROLES
from zava_forward.api.server import App, make_handler
from zava_forward.core.sqlstore import SqlStore

REG = Path(__file__).resolve().parents[3] / "docs" / "reference" / "regulatory"


class LawBase(unittest.TestCase):
    def make(self):
        return lawstore.LawStore(str(Path(self.tmp.name) / "law.sqlite"), Path(self.tmp.name) / "blobs")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.reg = Path(self.tmp.name) / "reg"
        shutil.copytree(REG, self.reg)
        self.law = self.make()
        self.report = self.law.seed(self.reg, today="2026-10-15")

    def tearDown(self):
        self.law.close()
        self.tmp.cleanup()


class FakeContainer:
    """Stands in for an azure.storage.blob ContainerClient; only the calls AzureBlobSnapshots makes."""

    def __init__(self):
        self.items = {}

    def upload_blob(self, name, data, overwrite=False):
        from azure.core.exceptions import ResourceExistsError
        if name in self.items and not overwrite:
            raise ResourceExistsError("exists")
        self.items[name] = data

    def download_blob(self, name):
        data = self.items[name]
        return type("D", (), {"readall": lambda self: data})()


class FakeBlobs:
    def __init__(self, items):
        self.items = items

    def get(self, rel):
        return self.items[rel]


class BlobInterfaceTests(unittest.TestCase):
    def check(self, store):
        store.put("a/v1.md", b"one")
        store.put("a/v1.md", b"one")
        with self.assertRaises(FileExistsError):
            store.put("a/v1.md", b"two")
        self.assertEqual(store.get("a/v1.md"), b"one")

    def test_local_snapshots_are_write_once(self):
        with tempfile.TemporaryDirectory() as d:
            self.check(lawstore.LocalSnapshots(d))

    def test_azure_snapshots_never_overwrite(self):
        try:
            import azure.core.exceptions  # noqa: F401
        except ImportError:
            self.skipTest("azure-core not installed")
        container = FakeContainer()
        self.check(lawstore.AzureBlobSnapshots(container))
        self.assertEqual(container.items, {"a/v1.md": b"one"})

    def test_store_seeds_through_the_azure_interface(self):
        try:
            import azure.core.exceptions  # noqa: F401
        except ImportError:
            self.skipTest("azure-core not installed")
        with tempfile.TemporaryDirectory() as d:
            law = lawstore.LawStore(str(Path(d) / "l.sqlite"), blobs=lawstore.AzureBlobSnapshots(FakeContainer()))
            law.seed(REG, today="2026-10-15")
            s = law.sources()["sources"][0]
            self.assertTrue(law.verify_snapshot(s["id"], s["version"]))
            law.close()


class StoreTests(LawBase):
    def test_ingestion_records_reviews_without_modifying_cards(self):
        rules = self.law.rules
        cid = "hazard-awareness-clock"
        fields = dict(rulecards.SEED_CARDS[0])
        fields.pop("card_id")
        fields["provisions"] = ["awaabs-law-phase-1-guidance-2025"]
        fields["approver"] = "owner@example.test"
        rules.propose(cid, "author@example.test", rulecards.AUTHOR, **fields)
        rules.approve(cid, 2, "owner@example.test", rulecards.OWNER)
        rules.activate(cid, 2, "owner@example.test", rulecards.OWNER)
        before = rules.history(cid)
        self.assertEqual(rules.reviews(), [])
        f = self.reg / "social-housing-regulation" / "awaabs-law-phase-1-guidance-2025.md"
        f.write_text(f.read_text() + "\n\nSynthetic changed source.\n")
        self.law.seed(self.reg)
        self.assertEqual(rules.history(cid), before)
        reviews = rules.reviews(cid)
        self.assertEqual(len(reviews), 1)
        self.assertEqual((reviews[0]["prior_version"], reviews[0]["source_version"]), (1, 2))
        self.law.seed(self.reg)
        self.assertEqual(rules.reviews(cid), reviews)

    def test_failed_source_review_rolls_back_source_and_recovers(self):
        sid = "awaabs-law-regulations-2025"
        source = self.law.source(sid)
        path = self.reg / next(s["file"] for s in json.loads(lawstore.REGISTER.read_text())["sources"] if s["id"] == sid)
        path.write_text(path.read_text() + "\n\nSynthetic change.\n")
        before = self.law.rules.history("hazard-awareness-clock")
        original = self.law.rules._source_changed

        def fail(*args, **kw):
            original(*args, **kw)
            raise RuntimeError("injected review failure")

        with patch.object(self.law.rules, "_source_changed", side_effect=fail), self.assertRaises(RuntimeError):
            self.law.seed(self.reg)
        self.assertEqual(self.law.source(sid), source)
        self.assertEqual(self.law.rules.reviews(), [])
        self.assertEqual(self.law.rules.history("hazard-awareness-clock"), before)
        self.law.seed(self.reg)
        self.assertEqual(len(self.law.source(sid)["versions"]), 2)
        self.assertEqual(len(self.law.rules.reviews()), 1)

    def test_derived_index_failure_is_repaired_on_unchanged_retry(self):
        sid = "awaabs-law-regulations-2025"
        path = self.reg / next(s["file"] for s in json.loads(lawstore.REGISTER.read_text())["sources"] if s["id"] == sid)
        path.write_text(path.read_text() + "\n\nSynthetic source change before index failure.\n")
        with patch.object(self.law.sql, "many", side_effect=RuntimeError("injected index failure")), self.assertRaises(RuntimeError):
            self.law.seed(self.reg)
        self.assertEqual(len(self.law.source(sid)["versions"]), 2)
        self.assertEqual(len(self.law.rules.reviews()), 1)
        self.assertEqual(self.law.seed(self.reg)["added"], [])
        self.assertTrue(self.law.search("hazard")["results"])

    def test_failed_provision_insert_preserves_source_and_rules(self):
        sid = "awaabs-law-regulations-2025"
        before = self.law.source(sid)
        path = self.reg / next(s["file"] for s in json.loads(lawstore.REGISTER.read_text())["sources"] if s["id"] == sid)
        path.write_text(path.read_text() + "\n\n## Synthetic addition\n\nChanged provision.\n")
        original = self.law.sql.run

        def fail(sql, args=()):
            if sql.startswith("INSERT INTO reg_provision"):
                raise RuntimeError("injected provision failure")
            return original(sql, args)

        with patch.object(self.law.sql, "run", side_effect=fail), self.assertRaises(RuntimeError):
            self.law.seed(self.reg)
        self.assertEqual(self.law.source(sid), before)
        self.assertEqual(self.law.rules.reviews(), [])
        self.law.seed(self.reg)
        self.assertEqual(len(self.law.rules.reviews()), 1)

    def test_every_snapshot_is_loaded_with_full_records(self):
        register = json.loads(lawstore.REGISTER.read_text())
        self.assertEqual(self.report["missing_files"], [])
        self.assertEqual(len(self.report["added"]), len(register["sources"]))
        for s in self.law.sources()["sources"]:
            self.assertTrue(s["official_url"].startswith("https://"), s["id"])
            self.assertIn(s["status"], lawstore.STATUSES)
            self.assertIn(s["completeness"], lawstore.COMPLETENESS)
            self.assertEqual(len(s["content_hash"]), 64)
            self.assertTrue(s["retrieved"] and s["authority_type"] and s["owner"])
            self.assertIn("reviewed", s)
            self.assertTrue(self.law.verify_snapshot(s["id"], s["version"]))

    def test_reseed_is_idempotent_and_newer_retrieval_is_a_new_version(self):
        again = self.law.seed(self.reg)
        self.assertEqual(again["added"], [])
        f = self.reg / "social-housing-regulation" / "awaabs-law-phase-1-guidance-2025.md"
        old = self.law.source("awaabs-law-phase-1-guidance-2025")["versions"][0]
        f.write_text(f.read_text() + "\n\n## Later addition\n\nNew text.\n")
        self.assertEqual(self.law.seed(self.reg)["added"], ["awaabs-law-phase-1-guidance-2025@v2"])
        d = self.law.source("awaabs-law-phase-1-guidance-2025")
        self.assertEqual([v["version"] for v in d["versions"]], [2, 1])
        self.assertEqual(d["versions"][1]["content_hash"], old["content_hash"])
        self.assertTrue(self.law.verify_snapshot("awaabs-law-phase-1-guidance-2025", 1))
        self.assertTrue(self.law.provision("awaabs-law-phase-1-guidance-2025@v1#0001"))

    def test_existing_rows_cannot_be_changed_or_deleted(self):
        for sql in ("UPDATE reg_version SET status='in_force'", "DELETE FROM reg_version", "UPDATE reg_provision SET text='x'",
                    "DELETE FROM reg_source", "UPDATE reg_gap SET reason='x'"):
            with self.assertRaises(self.law.sql.dberror, msg=sql):
                try:
                    self.law.sql.run(sql)
                finally:
                    self.law.sql.rollback()

    def test_snapshot_files_are_never_overwritten(self):
        v = self.law.source("pas-2035-bsi-overview")["versions"][0]
        with self.assertRaises(FileExistsError):
            self.law._write_blob("pas-2035-bsi-overview", 1, v["content_hash"], b"x")

    def test_partial_sources_say_so(self):
        for sid in ("pas-2035-bsi-overview", "awaabs-law-phase-2-hazards-guidance-2026"):
            v = self.law.source(sid)["versions"][0]
            self.assertEqual(v["completeness"], "partial")
            self.assertTrue(any("in part" in c for c in v["caveats"]))
        hit = self.law.search("PAS 2035 retrofit")
        self.assertTrue(any(lawstore.PARTIAL in c for c in hit["caveats"]))

    def test_missing_sources_are_gaps_returned_as_no_source_held(self):
        topics = {g["id"] for g in self.law.gaps()}
        self.assertEqual(topics, {"gap-leasehold", "gap-complaints-handling", "gap-trustmark", "gap-pas-2035-licensed"})
        for q, gap in (("leasehold service charge", "gap-leasehold"), ("complaint handling", "gap-complaints-handling"),
                       ("TrustMark registration", "gap-trustmark"), ("licensed PAS 2035", "gap-pas-2035-licensed")):
            r = self.law.search(q)
            self.assertIn(gap, [g["id"] for g in r["no_source_held"]])
            self.assertEqual(r["no_source_held"][0]["answer"], lawstore.NO_SOURCE)
        self.assertEqual(self.law.search("zzzqqq")["answer"], lawstore.NO_SOURCE)

    def test_unreviewed_and_historical_are_labelled(self):
        h = self.law.source("uk-gdpr-adopted-text")["versions"][0]
        self.assertTrue(any("Historical" in c for c in h["caveats"]))
        self.assertTrue(any(lawstore.NOT_REVIEWED == c for c in h["caveats"]))

    def test_snapshot_tampering_is_detected(self):
        v = self.law.source("pas-2035-bsi-overview")["versions"][0]
        self.assertTrue(self.law.verify_snapshot("pas-2035-bsi-overview", 1))
        self.law.blobs = FakeBlobs({v["blob_path"]: b"changed"})
        self.assertFalse(self.law.verify_snapshot("pas-2035-bsi-overview", 1))

    def test_index_rebuilds_from_sql_alone(self):
        before = self.law.search("hazard timeframe")["results"]
        self.assertTrue(before)
        self.law.sql.run("DELETE FROM reg_index")
        self.law.sql.commit()
        self.assertEqual(self.law.search("hazard timeframe")["results"], [])
        self.assertGreater(self.law.rebuild_index(), 0)
        self.assertEqual([r["id"] for r in self.law.search("hazard timeframe")["results"]], [r["id"] for r in before])

    def test_ledger_ddl_maps_every_append_only_table(self):
        for t in lawstore.APPEND_ONLY:
            self.assertTrue(any(d.startswith(f"CREATE TABLE {t} ") for d in lawstore.MSSQL_DDL), t)

    def test_split_provisions_keeps_heading_path(self):
        out = lawstore.split_provisions("---\ntitle: x\n---\n\n## A\n\ntext a\n\n### B\n\ntext b\n")
        self.assertEqual(out, [("A", "text a"), ("A > B", "text b")])


ON = os.environ.get("ZF_TEST_MSSQL") == "1"
TABLES = tuple(reversed(rulecards.APPEND_ONLY)) + ("reg_index", "reg_gap", "reg_provision", "reg_version", "reg_source")


def wipe_mssql():
    from zava_forward.core.mssqlstore import _Conn, connection_string
    c = _Conn(connection_string())
    for t in TABLES:
        c.execute(f"IF OBJECT_ID(N'{t}_append_only', N'TR') IS NOT NULL DROP TRIGGER {t}_append_only")
        c.execute(f"IF OBJECT_ID(N'{t}', N'U') IS NOT NULL DROP TABLE {t}")


@unittest.skipUnless(ON, "needs a SQL Server (ZF_TEST_MSSQL=1)")
class MssqlStoreTests(StoreTests):
    """The same behaviour suite against SQL Server or Azure SQL, snapshots in the local test double."""

    def make(self):
        wipe_mssql()
        return lawstore.LawStore(db=lawstore.MssqlDb(), blobs=lawstore.LocalSnapshots(Path(self.tmp.name) / "blobs"))

    test_ledger_ddl_maps_every_append_only_table = None


class DocumentTests(LawBase):
    def provision_of(self, source_id, version=1, ordinal=2):
        return f"{source_id}@v{version}#{ordinal:04d}"

    def test_split_with_lines_matches_the_stored_provisions(self):
        text = "---\ntitle: x\n---\nintro\n# A\nbody a\n\n## B\nbody b\n"
        self.assertEqual(lawstore.split_provisions(text), [("Introduction", "intro"), ("A", "body a"), ("A > B", "body b")])
        spans = [(p, a, b) for p, _, a, b in lawstore._split(text)]
        self.assertEqual(spans, [("Introduction", 3, 3), ("A", 4, 6), ("A > B", 7, 9)])

    def test_document_returns_whole_verified_copy_with_exact_cited_range(self):
        pid = self.provision_of("pas-2035-bsi-overview")
        doc = self.law.document(pid)
        raw = (self.reg / "retrofit-standards-and-funding" / "pas-2035-2023-bsi-overview.md").read_text()
        self.assertEqual(doc["text"], raw)
        self.assertEqual((doc["version"], doc["latest_version"]), (1, 1))
        cited = doc["cited"]
        lines = doc["text"].split("\n")
        self.assertEqual("\n".join(lines[cited["start_line"]:cited["end_line"] + 1]).strip().endswith(self.law.provision(pid)["text"]), True)
        self.assertEqual(doc["cited_reason"], "")

    def test_document_is_version_specific_after_a_newer_version(self):
        sid = "pas-2035-bsi-overview"
        path = self.reg / "retrofit-standards-and-funding" / "pas-2035-2023-bsi-overview.md"
        old = path.read_text()
        path.write_text(old + "\n\n## Added later\n\nNewer text.\n")
        self.law.seed(self.reg, today="2026-10-16")
        first = self.law.document(self.provision_of(sid, 1))
        self.assertEqual((first["version"], first["latest_version"], first["text"]), (1, 2, old))
        second = self.law.document(self.provision_of(sid, 2, 1))
        self.assertIn("Newer text.", second["text"])

    def test_tampered_copy_is_refused(self):
        blob = next((Path(self.tmp.name) / "blobs" / "pas-2035-bsi-overview").glob("v1-*.md"))
        blob.chmod(0o644)
        blob.write_bytes(blob.read_bytes() + b"x")
        with self.assertRaises(lawstore.SnapshotIntegrityError):
            self.law.document(self.provision_of("pas-2035-bsi-overview"))

    def test_unmatched_provision_gets_no_location(self):
        with patch.object(lawstore, "_split", return_value=[("Other heading", "Other text", 0, 1)] * 50):
            doc = self.law.document(self.provision_of("pas-2035-bsi-overview"))
        self.assertIsNone(doc["cited"])
        self.assertIn("could not be matched", doc["cited_reason"])

    def test_unknown_id_is_a_key_error(self):
        with self.assertRaises(KeyError):
            self.law.document("pas-2035-bsi-overview@v9#0001")


class ViewerTests(LawBase):
    def setUp(self):
        super().setUp()
        self.user = {"email": "pm@example.org", "name": "PM", "role": "Retrofit Programme Manager", "code": "PM"}
        test = self
        tmp = tempfile.TemporaryDirectory()
        self.tmp2 = tmp
        data = Path(tmp.name) / "zavaforward.json"
        data.write_text(json.dumps(test_mvp.DATA))

        class Identity:
            name = "password"

            def authenticate(self, headers):
                return test.user
        self.app = App(SqlStore(str(data), str(Path(tmp.name) / "pw.sqlite")), provider=Identity(), law=self.law)
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.app))
        self.thread = threading.Thread(target=self.http.serve_forever)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.http.server_port}"

    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join()
        self.tmp2.cleanup()
        super().tearDown()

    def get(self, path):
        try:
            with urllib.request.urlopen(self.url + path) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    def test_viewer_api_works_without_ai(self):
        self.assertIn(self.user["role"], STAFF_ROLES)
        status, body = self.get("/api/law/sources")
        self.assertEqual(status, 200)
        self.assertEqual(len(body["gaps"]), 4)
        sid = body["sources"][0]["id"]
        status, src = self.get(f"/api/law/sources/{sid}")
        self.assertEqual(status, 200)
        status, p = self.get(f"/api/law/provisions/{src['provisions'][0]['id'].replace('#', '%23')}")
        self.assertEqual(status, 200)
        self.assertIn("caveats", p)
        self.assertEqual(self.get("/api/law/search?q=leasehold")[1]["no_source_held"][0]["id"], "gap-leasehold")
        self.assertEqual(self.get("/api/law/sources/nope")[0], 404)

    def test_document_route_is_role_gated_and_verified(self):
        pid = "pas-2035-bsi-overview@v1%230002"
        status, doc = self.get(f"/api/law/documents/{pid}")
        self.assertEqual(status, 200)
        self.assertEqual((doc["version"], doc["source_id"]), (1, "pas-2035-bsi-overview"))
        self.assertTrue(doc["text"].startswith("---") or doc["text"])
        self.assertIsNotNone(doc["cited"])
        self.assertIn("current legal applicability is not verified", doc["notice"])
        self.assertTrue(doc["official_url"].startswith("https://"))
        for source in ("mees-consultation-2025", "awaabs-law-phase-2-guidance-2026"):
            status, other = self.get(f"/api/law/documents/{source}@v1%230001")
            self.assertEqual((status, other["source_id"]), (200, source))
        self.assertEqual(self.get("/api/law/documents/pas-2035-bsi-overview@v9%230001")[0], 404)
        blob = next((Path(self.tmp.name) / "blobs" / "pas-2035-bsi-overview").glob("v1-*.md"))
        blob.chmod(0o644)
        blob.write_bytes(blob.read_bytes() + b"x")
        status, body = self.get(f"/api/law/documents/{pid}")
        self.assertEqual(status, 409)
        self.assertNotIn("text", body)
        self.user = dict(self.user, role="Contractor")
        self.assertEqual(self.get(f"/api/law/documents/{pid}")[0], 403)

    def test_viewer_is_read_only_and_role_gated(self):
        req = urllib.request.Request(self.url + "/api/law/sources", data=b"{}", method="POST", headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(req)
        self.user = dict(self.user, role="Contractor")
        self.assertEqual(self.get("/api/law/sources")[0], 403)
        self.user = self.user and dict(self.user, role="Retrofit Programme Manager")
        self.app.law = None
        self.assertEqual(self.get("/api/law/sources")[0], 503)


if __name__ == "__main__":
    unittest.main()
