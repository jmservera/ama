import json
import os
import tempfile
import unittest
import urllib.error
from copy import deepcopy
from pathlib import Path
from unittest import mock

from dataset import change_metadata
from telemetry_support import capture_telemetry
from zava_forward.core import ai_registry, gap_check, rai_release
from zava_forward.core.ai import Ai, DecisionUnavailable
from zava_forward.core.store import Store

import test_mvp


def answers(**over):
    base = dict(EPC=0.05, Survey=0.93, Design=0.5, Consent=0.1)
    base.update(over)
    return dict(model="microsoft-decision-1.1", answers=base, tokens=40)


class GapCheckBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        p = Path(self.tmp.name) / "zavaforward.json"
        p.write_text(json.dumps(test_mvp.DATA))
        self.store = Store(
            str(p),
            os.path.join(self.tmp.name, "live.json"),
            os.path.join(self.tmp.name, "audit.jsonl"),
        )
        self.sam = test_mvp.DATA["staff"][0]
        self.calls = []
        self.reply = answers()

        def decision(state, questions, timeout=20):
            self.calls.append((state, questions))
            if isinstance(self.reply, Exception):
                raise self.reply
            return self.reply

        self.store.ai.decision = decision
        patcher = mock.patch.dict(
            os.environ,
            {"ZF_CHAT_DEMO_ACTIVATION": "approved-2026-11-03", "ZF_DEPLOYMENT_PROFILE": "demo"},
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.doc = self.add("survey.txt", b"Moisture survey for the property.")

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, name, data, derivative="synthetic_safe"):
        doc = self.store.add_document(
            self.sam, "ZF-1", name, "Survey", data, metadata=change_metadata(self.store, "ZF-1")
        )
        with self.store.lock:
            stored = next(d for d in self.store._case("ZF-1")["documents"] if d["id"] == doc["id"])
            stored["ai_derivative"] = derivative
        return doc


class GapCheckTests(GapCheckBase):
    def test_one_noul_question_per_required_item(self):
        result = self.store.gap_check(self.sam, "ZF-1")
        state, questions = self.calls[0]
        self.assertEqual(list(questions), list(self.store.EVIDENCE))
        self.assertTrue(all(q["type"] == "noul" and q["instructions"] for q in questions.values()))
        self.assertIn("Moisture survey", state)
        self.assertEqual(result["model_calls"], 1)
        self.assertEqual(result["source"], "decision")

    def test_items_carry_probability_status_and_source_link(self):
        result = self.store.gap_check(self.sam, "ZF-1")
        by = {i["kind"]: i for i in result["items"]}
        self.assertEqual(by["Survey"]["status"], gap_check.STATUS_PRESENT)
        self.assertEqual(by["EPC"]["status"], gap_check.STATUS_MISSING)
        self.assertEqual(by["Design"]["status"], gap_check.STATUS_UNCERTAIN)
        self.assertEqual(by["Survey"]["source"]["url"], f"/api/docs/ZF-1/{self.doc['id']}")
        self.assertIsNone(by["EPC"]["source"])
        self.assertEqual(result["review_needed"], ["EPC", "Design", "Consent"])

    def test_two_documents_make_one_call_and_sources_follow_the_item_kind(self):
        epc = self.add("epc-certificate.txt", b"Energy Performance Certificate, rating D.")
        with self.store.lock:
            for d in self.store._case("ZF-1")["documents"]:
                if d["id"] == epc["id"]:
                    d["kind"] = "EPC"
        self.reply = answers(EPC=0.9, Survey=0.93, Design=0.05, Consent=0.01)
        result = self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual((result["model_calls"], len(self.calls)), (1, 1))
        state = self.calls[0][0]
        self.assertIn("Moisture survey", state)
        self.assertIn("Energy Performance Certificate", state)
        self.assertNotIn("epc-certificate.txt", state)
        by = {i["kind"]: i for i in result["items"]}
        self.assertEqual(by["EPC"]["source"]["id"], epc["id"])
        self.assertEqual(by["Survey"]["source"]["id"], self.doc["id"])
        for kind in ("Design", "Consent"):
            self.assertIsNone(by[kind]["source"])
            self.assertEqual(by[kind]["note"], f"No {kind} document on file.")
        self.assertEqual(result["review_needed"], ["Design", "Consent"])

    def test_chat_answer_labels_the_chance_present_and_cites_only_real_sources(self):
        self.reply = answers(EPC=0.01, Survey=0.93, Design=0.01, Consent=0.01)
        text, cites, _ = gap_check.chat_answer(self.store.gap_check(self.sam, "ZF-1"))
        self.assertIn("EPC: likely missing (chance present 1%), No EPC document on file.", text)
        self.assertNotIn("probability", text)
        self.assertEqual(cites, [f"documents/{self.doc['id']}"])

    def test_read_only(self):
        before = deepcopy(self.store._case("ZF-1"))
        self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual(self.store._case("ZF-1"), before)

    def test_workflow_trace_exists_for_called_and_pre_call_abstained_paths(self):
        with capture_telemetry() as captured:
            result = self.store.gap_check(self.sam, "ZF-1")
        spans = captured.spans.get_finished_spans()
        workflow = [
            s for s in spans if (s.attributes or {}).get("gen_ai.agent.name") == "gap-check"
        ]
        self.assertTrue(workflow)
        self.assertEqual(result["model_calls"], 1)
        with (
            capture_telemetry() as captured,
            mock.patch.dict(os.environ, {"ZF_CHAT_DEMO_ACTIVATION": ""}),
        ):
            result = self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual(result["model_calls"], 0)
        self.assertTrue(
            any(
                (s.attributes or {}).get("gen_ai.agent.name") == "gap-check"
                for s in captured.spans.get_finished_spans()
            )
        )

    def test_abstains_on_transport_failure_and_rate_limit(self):
        for reason in ("rate-limited", "unavailable", "malformed-response"):
            self.reply = DecisionUnavailable(reason)
            result = self.store.gap_check(self.sam, "ZF-1")
            self.assertEqual((result["outcome"], result["reason"]), ("abstained", reason))
            self.assertTrue(all(i["status"] == gap_check.STATUS_UNCHECKED for i in result["items"]))
            self.assertIn("checklist", result["manual_route"])

    def test_unanswered_call_abstains_instead_of_calling_items_missing(self):
        self.add("second.txt", b"Retrofit design and specification.")

        def decision(state, questions, timeout=20):
            raise DecisionUnavailable("rate-limited")

        self.store.ai.decision = decision
        result = self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual((result["outcome"], result["reason"]), ("abstained", "rate-limited"))
        self.assertEqual(result["model_calls"], 1)
        self.assertEqual({i["status"] for i in result["items"]}, {"not checked"})

    def test_complete_read_still_calls_items_missing(self):
        result = self.store.gap_check(self.sam, "ZF-1")
        self.assertFalse(result["incomplete"])
        self.assertEqual(result["items"][0]["status"], gap_check.STATUS_MISSING)

    def test_malformed_answers_abstain(self):
        self.reply = answers(EPC=1.5)
        self.assertEqual(self.store.gap_check(self.sam, "ZF-1")["outcome"], "abstained")
        self.reply = dict(model="m", answers={"EPC": 0.5}, tokens=1)
        self.assertEqual(self.store.gap_check(self.sam, "ZF-1")["outcome"], "abstained")

    def test_holds_send_nothing(self):
        self.add("intact.txt", b"private", derivative="")
        with self.store.lock:
            case = self.store._case("ZF-1")
            case["documents"] = [d for d in case["documents"] if d["name"] == "intact.txt"]
        result = self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual(self.calls, [])
        self.assertEqual(result["outcome"], "abstained")
        self.store._case("ZF-1").setdefault("resident", {})["ai_data_use_consent"] = "Refused"
        self.add("ok.txt", b"text")
        self.assertEqual(self.store.gap_check(self.sam, "ZF-1")["model_calls"], 0)

    def test_prohibited_content_is_not_sent(self):
        self.add("contact.txt", b"call 07700 900123 or a@b.example", derivative="synthetic_safe")
        with self.store.lock:
            case = self.store._case("ZF-1")
            case["documents"] = [d for d in case["documents"] if d["name"] == "contact.txt"]
        self.assertEqual(self.store.gap_check(self.sam, "ZF-1")["model_calls"], 0)
        self.assertEqual(self.calls, [])

    def test_release_bound_stops_calls(self):
        bound = gap_check.Bound(1, 1000)
        first = gap_check.run(self.store, self.sam, "ZF-1", bound=bound)
        self.assertEqual(first["model_calls"], 1)
        second = gap_check.run(self.store, self.sam, "ZF-1", bound=bound)
        self.assertEqual(
            (second["outcome"], second["reason"]), ("abstained", "release-bound-spent")
        )
        self.assertEqual(len(self.calls), 1)

    def test_not_dispatched_without_demo_switch(self):
        with mock.patch.dict(os.environ, {"ZF_CHAT_DEMO_ACTIVATION": ""}):
            result = self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual((result["reason"], self.calls), ("not-enabled", []))

    def test_role_without_access_is_refused(self):
        with self.assertRaises(PermissionError):
            self.store.gap_check(dict(self.sam, role="Contractor"), "ZF-1")

    def test_document_without_stored_bytes_is_skipped_not_a_missing_case(self):
        orphan = self.add("orphan.txt", b"Moisture survey.")
        self.store.docstore.delete("ZF-1", orphan["id"])
        result = self.store.gap_check(self.sam, "ZF-1")
        self.assertEqual([d["id"] for d in result["documents"]], [self.doc["id"]])

    def test_orphan_record_of_an_item_kind_is_never_called_missing(self):
        orphan = self.add("orphan.txt", b"Certificate.")
        self.store.docstore.delete("ZF-1", orphan["id"])
        self.reply = answers(Survey=0.05)
        result = self.store.gap_check(self.sam, "ZF-1")
        survey = next(i for i in result["items"] if i["kind"] == "Survey")
        self.assertTrue(result["incomplete"])
        self.assertEqual(survey["status"], gap_check.STATUS_UNCERTAIN)
        self.assertIn("no stored content", survey["note"])
        self.assertEqual(result["items"][0]["status"], gap_check.STATUS_MISSING)


class GapCheckRouteReferenceTests(GapCheckBase):
    def setUp(self):
        super().setUp()
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer

        from zava_forward.core import lawstore

        from zava_forward.api.server import App, make_handler

        law = lawstore.LawStore(
            os.path.join(self.tmp.name, "law.sqlite"), os.path.join(self.tmp.name, "blobs")
        )
        law.seed(Path(__file__).parents[3] / "docs/reference/regulatory", today="2026-12-01")
        self.addCleanup(law.close)
        self.httpd = ThreadingHTTPServer(
            ("127.0.0.1", 0), make_handler(App(self.store, "zf-test", law=law))
        )
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.addCleanup(self.httpd.server_close)
        self.addCleanup(self.httpd.shutdown)
        base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        login = urllib.request.Request(
            base + "/api/login",
            json.dumps(dict(email=self.sam["email"], password="zf-test")).encode(),
        )
        cookie = urllib.request.urlopen(login).headers["Set-Cookie"].split(";")[0]

        def call(path, body):
            req = urllib.request.Request(
                base + path, json.dumps(body).encode(), headers={"Cookie": cookie}
            )
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read())

        self.call = call

    def test_gap_rows_and_document_reads_carry_official_reference_ids(self):
        checked = self.call("/api/cases/ZF-1/gap-check", {})
        by_kind = {i["kind"]: i["references"] for i in checked["items"]}
        self.assertEqual(set(by_kind), {"EPC", "Survey", "Design", "Consent"})
        for kind, refs in by_kind.items():
            with self.subTest(kind=kind):
                self.assertTrue(refs["sources"])
                self.assertTrue(refs["sources"][0]["citation"].startswith("reference/"))
        self.assertIn("pas-2035", by_kind["Survey"]["sources"][0]["id"])
        read = self.call("/api/cases/ZF-1/read-doc", {"id": self.doc["id"]})
        self.assertEqual(read["references"]["kind"], "Survey")
        self.assertTrue(read["references"]["sources"])


class RegistryAndClientTests(unittest.TestCase):
    def test_registered_with_valid_bounded_constructed_release(self):
        self.assertTrue(ai_registry.is_registered("gap_check"))
        record = gap_check.release_record()
        self.assertEqual(rai_release.missing_contract(record, ai_registry.get("gap_check")), [])
        self.assertEqual(record["evidence_class"], "constructed-fixture")
        self.assertEqual(gap_check.release_problems(), [])
        self.assertIn("release expired", gap_check.release_problems(now=record["expires"] + 1))

    def test_client_request_shape_audience_and_429(self):
        ai = Ai()
        ai.endpoint = "https://acct.openai.azure.com"
        ai._decision_cache = ("tok", 9e12)
        seen = {}

        class Resp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self, n):
                return json.dumps(
                    {
                        "model": "microsoft-decision-1.1",
                        "usage": {"input_tokens": 3, "output_tokens": 1},
                        "answers": {"EPC": {"type": "noul", "noul": 0.25}},
                    }
                ).encode()

        def opener(req, timeout=0):
            seen["url"], seen["body"] = req.full_url, json.loads(req.data)
            return Resp()

        with mock.patch("urllib.request.urlopen", opener):
            got = ai.decision("text", {"EPC": {"type": "noul", "instructions": "q"}})
        self.assertEqual(
            seen["url"], "https://acct.cognitiveservices.azure.com/providers/microsoft/v1/systemone"
        )
        self.assertEqual(seen["body"]["model"], "decision")
        self.assertEqual((got["answers"], got["tokens"]), ({"EPC": 0.25}, 4))

        def limited(req, timeout=0):
            raise urllib.error.HTTPError(req.full_url, 429, "x", {}, None)

        with (
            mock.patch("urllib.request.urlopen", limited),
            self.assertRaises(DecisionUnavailable) as ctx,
        ):
            ai.decision("text", {})
        self.assertEqual(ctx.exception.reason, "rate-limited")

    def test_chat_intent_matches_gap_questions_only(self):
        self.assertTrue(gap_check.asks_for_gaps("Run a gap check on the documents"))
        self.assertTrue(gap_check.asks_for_gaps("Are there gaps in the evidence?"))
        self.assertFalse(gap_check.asks_for_gaps("What is the stage?"))


if __name__ == "__main__":
    unittest.main()
