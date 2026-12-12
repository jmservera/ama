"""Awaab's Law requirements answer states three timescales from stored provisions (issue 2828)."""

from __future__ import annotations

import json
import tempfile
import unittest
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

from regulatory_fixture import Fixture
from zava_forward.core import chat_panel, gap_check, projection, telemetry
from zava_forward.core.chat_panel import ChatPanel, ModelUnavailable
from zava_forward.core.law_answer import law_rules_answer
from zava_forward.core.reference_grounding import (
    ReferenceGrounding,
    excerpt_window,
    law_requirements_question,
    law_timescale_request,
    timescale_markers,
)

QUESTION = "What does Awaab's Law require for damp and mould?"
REGULATORY = Path(__file__).parents[3] / "docs/reference/regulatory"
NOW = datetime(2026, 12, 1, tzinfo=UTC)


class LawFixture(Fixture):
    def __init__(self, root: str) -> None:
        super().__init__(root, sql=True)
        self.law.seed(REGULATORY, today="2026-12-01")
        self.references = ReferenceGrounding(self.law, clock=lambda: NOW)


def held(*_: str) -> str:
    raise ModelUnavailable("spend-held", reason="meter-evidence-invalid")


class AwaabsLawAnswerTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.f = LawFixture(tmp.name)
        self.addCleanup(self.f.law.close)
        self.addCleanup(self.f.store.db.close)

    def ask(self, model: Callable[..., Any], case_id: str | None) -> dict[str, Any]:
        tid = self.f.store.chat_create_thread(self.f.user, case_id=case_id)["id"]
        panel = ChatPanel(self.f.iso, model, references=self.f.references)
        return panel.ask(self.f.user, tid, QUESTION, skill="general")

    def test_intent_matches_the_demo_question_only(self) -> None:
        self.assertTrue(law_requirements_question(QUESTION))
        for question in (
            "How does Awaab's law apply to this case?",
            "Is Awaab's law applicable here?",
            "Explain the applicability of Awaab's law.",
        ):
            with self.subTest(question=question):
                self.assertTrue(law_requirements_question(question))
                bundle = self.f.references("general", question)
                self.assertTrue(bundle["sources"])
                self.assertTrue(
                    all(s["source_id"].startswith("awaabs-law") for s in bundle["sources"])
                )
        self.assertFalse(law_requirements_question("Which case is blocked?"))
        self.assertFalse(law_requirements_question("Is there damp in the kitchen?"))

    def test_retrieval_carries_all_three_timescales_in_one_bundle(self) -> None:
        bundle = self.f.references("quality-evidence", QUESTION)
        found: set[str] = set()
        for source in bundle["sources"]:
            found |= set(timescale_markers(source["text"]))
        self.assertGreaterEqual(len(found), 3, found)

    def test_applicability_question_keeps_law_excerpts_with_large_case_context(self) -> None:
        question = "How does Awaab's law apply to this case?"
        captured: list[tuple[str, str]] = []
        bundle = self.f.references("general", question)
        cites = [f"reference/{source['id']}" for source in bundle["sources"]]
        draft = dict(
            answer=(
                "Emergency hazards need investigation and safety work within 24 hours. "
                "Significant hazards need investigation within 10 working days, then "
                "safety work within 5 working days."
            ),
            citations=cites,
            basis="reference",
            record_scope="workflow/visibility",
            reference_scope="reference/status",
            handoff=dict(
                text="Ask a named legal, compliance or professional owner to review it.",
                citations=["reference/status"],
            ),
        )

        def model(system: str, prompt: str) -> str:
            captured.append((system, prompt))
            return json.dumps(draft)

        facts = {"ZF-1/stage": "Synthetic record."}
        facts.update({f"ZF-1/evidence.{i}": "Synthetic case evidence. " * 12 for i in range(50)})
        tid = self.f.store.chat_create_thread(self.f.user, case_id="ZF-1")["id"]
        with patch.object(chat_panel, "permitted_sources", return_value=facts):
            reply = ChatPanel(self.f.iso, model, references=self.f.references).ask(
                self.f.user, tid, question, skill="general"
            )
        self.assertEqual(reply["kind"], "answer", reply)
        self.assertEqual(reply["answer_origin"], "generative_model", reply)
        self.assertEqual(len(captured), 1)
        self.assertGreater(sum(map(len, captured[0])), 16000)
        self.assertLessEqual(sum(map(len, captured[0])), 32000)
        self.assertTrue(all(cite in captured[0][1] for cite in cites))
        self.assertNotIn(chat_panel.REFERENCE_LIMIT_NOTE, reply["reply"])

    def test_windowed_excerpt_keeps_a_late_timescale(self) -> None:
        text = "x " * 900 + "\n" + "Landlords must act within 5 working days. " + "y " * 50
        self.assertIn("5 working days", excerpt_window(text, 400))

    def test_applicability_answer_combines_visible_hazard_and_reference_evidence(self) -> None:
        question = "Does Awaab's Law apply to this case, and what is the deadline?"
        bundle = self.f.references("general", question)
        reference_ids = [f"reference/{source['id']}" for source in bundle["sources"]]
        for deadline, skill in (
            ("2026-10-29T10:00:00Z", "general"),
            (None, "general"),
            ("2026-10-29T10:00:00Z", "quality-evidence"),
        ):
            with self.subTest(deadline=deadline, skill=skill):
                with self.f.store.lock:
                    case = self.f.store._case("ZF-1")
                    case["hazards"][0].update(
                        category="Electrical",
                        priority="Routine",
                        classification="Unverified report",
                        response_due_at=deadline,
                    )
                    self.f.store.save()
                captured: list[dict[str, str]] = []

                def model(
                    _system: str,
                    prompt: str,
                    *,
                    deadline: str | None = deadline,
                    captured: list[dict[str, str]] = captured,
                ) -> str:
                    sources = json.loads(
                        prompt.split("<<UNTRUSTED sources\n", 1)[1].split("\nUNTRUSTED>>", 1)[0]
                    )
                    captured.append(sources)
                    category = sources["ZF-1/hazards.0.category"]
                    classification = sources["ZF-1/hazards.0.classification"]
                    label = sources["ZF-1/hazards.0.clock_label"]
                    ids = [
                        *reference_ids,
                        "ZF-1/hazards.0.category",
                        "ZF-1/hazards.0.classification",
                        "ZF-1/hazards.0.clock_label",
                    ]
                    answer = (
                        f"The case records {category}: {classification}. "
                        "Applicability needs the service's hazard classification. "
                        f"The recorded clock is {label}, not a statutory deadline. "
                    )
                    if deadline:
                        recorded = sources["ZF-1/hazards.0.response_due_at"]
                        answer += f"The recorded service response is due {recorded}. "
                        ids.append("ZF-1/hazards.0.response_due_at")
                    else:
                        answer += "No service response deadline is supplied. "
                    answer += (
                        "If it is an emergency hazard, the guidance gives 24 hours; "
                        "for a significant hazard, investigation within 10 working days "
                        "and safety work within 5 working days after investigation."
                    )
                    return json.dumps(
                        dict(
                            answer=answer,
                            citations=ids,
                            basis="case",
                            record_scope="workflow/visibility",
                            reference_scope="reference/status",
                            handoff=dict(
                                text="Ask the hazard owner for the service classification.",
                                citations=["ZF-1/hazards.0.owner"],
                            ),
                        )
                    )

                tid = self.f.store.chat_create_thread(self.f.user, case_id="ZF-1")["id"]
                reply = ChatPanel(self.f.iso, model, references=self.f.references).ask(
                    self.f.user, tid, question, skill=skill
                )
                self.assertEqual(reply["kind"], "answer", reply)
                self.assertEqual(reply["answer_origin"], "generative_model", reply)
                self.assertEqual(len(captured), 1)
                self.assertIn("Electrical", reply["reply"])
                self.assertIn("not a statutory deadline", reply["reply"])
                self.assertNotIn("PRIVATE-REPORT-CANARY", json.dumps(captured))
                if deadline:
                    self.assertIn(deadline, reply["reply"])
                else:
                    self.assertIn("No service response deadline", reply["reply"])

    def test_projected_hazard_classification_does_not_collide_with_another_grant_state(
        self,
    ) -> None:
        with self.f.store.lock:
            self.f.store._case("ZF-2")["grants"] = [{"state": "Not recorded"}]
            self.f.store.save()

        def model(_system: str, prompt: str) -> str:
            sources = json.loads(
                prompt.split("<<UNTRUSTED sources\n", 1)[1].split("\nUNTRUSTED>>", 1)[0]
            )
            cite = "ZF-1/hazards.0.classification"
            self.assertIn("not recorded", sources[cite].casefold())
            reference = next(
                key
                for key in sources
                if key.startswith("reference/awaabs-law-phase-1-guidance-2025")
            )
            return json.dumps(
                dict(
                    answer=(
                        f"The recorded hazard classification is: {sources[cite]}. "
                        "If it is an emergency hazard, the guidance gives 24 hours; "
                        "for a significant hazard, investigation within 10 working days "
                        "and safety work within 5 working days after investigation."
                    ),
                    citations=[cite, reference],
                    basis="case",
                    record_scope="workflow/visibility",
                    reference_scope="reference/status",
                    handoff=dict(
                        text="Ask the hazard owner to confirm the service classification.",
                        citations=["ZF-1/hazards.0.owner"],
                    ),
                )
            )

        tid = self.f.store.chat_create_thread(self.f.user, case_id="ZF-1")["id"]
        reply = ChatPanel(self.f.iso, model, references=self.f.references).ask(
            self.f.user,
            tid,
            "Does Awaab's Law apply to this case, and what is the deadline?",
            skill="general",
        )
        self.assertEqual(reply["kind"], "answer", reply)
        self.assertEqual(reply["answer_origin"], "generative_model", reply)

    @patch.dict("os.environ", {"ZF_REASON_ROLES": "Building Safety Liaison"})
    def test_no_reason_role_chat_never_sends_safeguarding_clock_labels(self) -> None:
        self.assertFalse(projection.can_see_reason(self.f.user))
        for category, kind_key, priority in (
            ("Safeguarding", None, "Routine"),
            ("Safeguarding", None, "Emergency"),
            ("Safety concern", "kind", "Routine"),
            ("Safety concern", "item_kind", "Routine"),
        ):
            with self.subTest(priority=priority, kind_key=kind_key):
                with self.f.store.lock:
                    case = self.f.store._case("ZF-1")
                    hazard = case["hazards"][0]
                    hazard.pop("kind", None)
                    hazard.pop("item_kind", None)
                    hazard.update(category=category, priority=priority)
                    if kind_key:
                        hazard[kind_key] = "safeguarding"
                    self.f.store.save()
                captured: list[dict[str, str]] = []

                def model(
                    _system: str,
                    prompt: str,
                    *,
                    captured: list[dict[str, str]] = captured,
                ) -> str:
                    sources = json.loads(
                        prompt.split("<<UNTRUSTED sources\n", 1)[1].split("\nUNTRUSTED>>", 1)[0]
                    )
                    captured.append(sources)
                    return json.dumps(
                        dict(
                            answer="The recorded category is Safety review.",
                            citations=["ZF-1/hazards.0.category"],
                        )
                    )

                tid = self.f.store.chat_create_thread(self.f.user, case_id="ZF-1")["id"]
                reply = ChatPanel(self.f.iso, model).ask(
                    self.f.user, tid, "What is the recorded hazard category?", skill="general"
                )
                self.assertEqual(reply["answer_origin"], "generative_model", reply)
                self.assertEqual(len(captured), 1)
                self.assertEqual(captured[0]["ZF-1/hazards.0.category"], "Safety review")
                self.assertEqual(captured[0]["ZF-1/hazards.0.clock_label"], "Safety review clock")
                hazard_values = [v for k, v in captured[0].items() if "/hazards." in k]
                self.assertNotIn("safeguard", json.dumps(hazard_values).lower())
                owner_context = self.f.store.detail("ZF-1", self.f.owner)
                self.assertIn("Safeguarding", owner_context["hazards"][0]["clock_label"])

    @patch.dict("os.environ", {"ZF_REASON_ROLES": "Building Safety Liaison"})
    def test_unassigned_safeguarding_owner_is_neutral_in_restricted_chat(self) -> None:
        with self.f.store.lock:
            self.f.store._case("ZF-1")["hazards"][0].update(category="Safeguarding", owner="")
            self.f.store.save()
        captured: list[str] = []

        def model(_system: str, prompt: str) -> str:
            captured.append(prompt)
            return json.dumps(dict(answer="Check the case.", citations=["workflow/boundaries"]))

        with patch("zava_forward.core.taskqueues._resolve_person", return_value=None):
            context = self.f.store.detail("ZF-1", self.f.owner)
            self.assertEqual(context["hazards"][0]["owner"], "Safeguarding duty lead")
            tid = self.f.store.chat_create_thread(self.f.user, case_id="ZF-1")["id"]
            ChatPanel(self.f.iso, model).ask(
                self.f.user, tid, "Who owns the response?", skill="general"
            )
        self.assertEqual(len(captured), 1)
        self.assertNotIn("Safeguarding duty lead", captured[0])
        self.assertIn("Building Safety Liaison duty lead", captured[0])

    def test_rules_answer_quotes_the_timescales_with_citations(self) -> None:
        bundle = self.f.references("quality-evidence", QUESTION)
        result = law_rules_answer(bundle)
        assert result is not None
        text, cites = result
        for phrase in ("24 hours", "10 working days", "5 working days"):
            self.assertIn(phrase, text)
        self.assertTrue(cites and all(c.startswith("reference/awaabs-law") for c in cites))

    def test_held_meter_answers_from_provisions_not_case_card_text(self) -> None:
        for case_id in ("ZF-1", None):
            with self.subTest(case_id=case_id):
                reply = self.ask(held, case_id)
                self.assertEqual(reply["kind"], "answer", reply)
                for phrase in ("24 hours", "10 working days", "5 working days"):
                    self.assertIn(phrase, reply["reply"])
                self.assertNotIn("No missing item is recorded", reply["reply"])
                self.assertEqual(reply["consumption"]["model_calls"], 0)
                self.assertTrue(any("awaabs-law" in c["id"] for c in reply["citations"]))

    def test_rejected_draft_falls_back_to_the_provisions(self) -> None:
        def ungrounded(*_: str) -> str:
            return (
                '{"answer":"Landlords must fix damp within 99 working days.",'
                '"citations":["reference/status"],"basis":"reference-status",'
                '"record_scope":"workflow/visibility","reference_scope":"reference/status",'
                '"handoff":{"text":"Ask a named legal owner.","citations":["reference/status"]}}'
            )

        reply = self.ask(ungrounded, "ZF-1")
        self.assertNotIn("99 working days", reply["reply"])
        self.assertIn("10 working days", reply["reply"])

    def test_model_draft_stating_the_timescales_passes_the_source_check(self) -> None:
        bundle = self.f.references("quality-evidence", QUESTION)
        cites = [f"reference/{s['id']}" for s in bundle["sources"]]
        draft = {
            "answer": "Emergency hazards need investigation and safety work within 24 hours. "
            "Significant hazards need investigation within 10 working days, then safety work "
            "within 5 working days.",
            "citations": cites,
            "basis": "reference",
            "record_scope": "workflow/visibility",
            "reference_scope": "reference/status",
            "handoff": {
                "text": "Ask a named legal, compliance or professional owner to review it.",
                "citations": ["reference/status"],
            },
        }
        reply = self.ask(lambda *_: json.dumps(draft), None)
        self.assertEqual(reply["kind"], "answer", reply)
        self.assertEqual(reply["consumption"]["model_calls"], 1)
        self.assertEqual(reply["answer_origin"], "generative_model")
        self.assertTrue(reply["consumption"]["thread_id"].startswith("CT-"))

    def test_passing_draft_that_omits_a_stated_timescale_is_replaced(self) -> None:
        bundle = self.f.references("quality-evidence", QUESTION)
        cites = [f"reference/{s['id']}" for s in bundle["sources"]]
        draft = {
            "answer": "Significant hazards need investigation within 10 working days, then "
            "safety work within 5 working days.",
            "citations": cites,
            "basis": "reference",
            "record_scope": "workflow/visibility",
            "reference_scope": "reference/status",
            "handoff": {
                "text": "Ask a named legal, compliance or professional owner to review it.",
                "citations": ["reference/status"],
            },
        }
        for case_id in ("ZF-1", None):
            with self.subTest(case_id=case_id):
                reply = self.ask(lambda *_: json.dumps(draft), case_id)
                self.assertEqual(reply["kind"], "answer", reply)
                for phrase in ("24 hours", "10 working days", "5 working days"):
                    self.assertIn(phrase, reply["reply"])
                self.assertEqual(reply["answer_origin"], "decision_rule")

    def test_prompt_names_the_stated_timescales(self) -> None:
        bundle = self.f.references("quality-evidence", QUESTION)
        hint = chat_panel.law_instruction(bundle)
        self.assertIn("24 hours, 10 working days, 5 working days", hint)
        self.assertEqual(chat_panel.law_instruction(None), chat_panel.LAW_INSTRUCTION)

    def test_user_turn_request_keeps_a_generative_answer_with_all_timescales(self) -> None:
        # The live small model ignored the system-prompt hint and omitted 24 hours (revision 338);
        # it states the emergency timescale only when the user turn asks for it.
        seen: list[str] = []

        def obedient(system: str, user: str, *_: Any) -> str:
            seen.append(user)
            bundle = self.f.references("quality-evidence", QUESTION)
            cites = [f"reference/{s['id']}" for s in bundle["sources"]]
            answer = "Significant hazards need investigation within 10 working days."
            if "24 hours (emergency hazards)" in user:
                answer = (
                    "Emergency hazards need investigation and safety work within 24 hours. "
                    "Significant hazards need investigation within 10 working days, then "
                    "safety work within 5 working days."
                )
            return json.dumps(
                {
                    "answer": answer,
                    "citations": cites,
                    "basis": "reference",
                    "record_scope": "workflow/visibility",
                    "reference_scope": "reference/status",
                    "handoff": {
                        "text": "Ask a named legal, compliance or professional owner.",
                        "citations": ["reference/status"],
                    },
                }
            )

        for case_id in ("ZF-1", None):
            with self.subTest(case_id=case_id):
                tid = self.f.store.chat_create_thread(self.f.user, case_id=case_id)["id"]
                panel = ChatPanel(self.f.iso, obedient, references=self.f.references)
                reply = panel.ask(self.f.user, tid, QUESTION, skill="quality-evidence")
                self.assertEqual(reply["kind"], "answer", reply)
                self.assertEqual(reply["answer_origin"], "generative_model")
                self.assertEqual(reply["consumption"]["model_calls"], 1)
                for phrase in ("24 hours", "10 working days", "5 working days"):
                    self.assertIn(phrase, reply["reply"])
                self.assertTrue(seen[-1].rstrip().endswith("in the answer string."))

    def test_timescale_request_lists_only_stated_timescales(self) -> None:
        self.assertEqual(law_timescale_request({"sources": []}), "")
        bundle = {"sources": [{"source_id": "awaabs-law-x", "text": "Act within 10 working days."}]}
        request = law_timescale_request(bundle)
        self.assertIn("10 working days (significant hazards, investigation)", request)
        self.assertNotIn("24 hours", request)

    def test_rules_answer_covers_required_timescales_before_filling(self) -> None:
        filler = "\n".join(
            f"* Filler duty {n} must be done within {n + 20} working days." for n in range(8)
        )
        bundle = {
            "sources": [
                {
                    "id": "awaabs-law-x@v1#0001",
                    "source_id": "awaabs-law-x",
                    "title": "T",
                    "provision": "P",
                    "text": filler
                    + "\n* Emergency work must be done within 24 hours of becoming aware."
                    + "\n* Investigate within 10 working days of becoming aware of it."
                    + "\n* Undertake safety work within 5 working days of the investigation.",
                }
            ]
        }
        result = law_rules_answer(bundle)
        assert result is not None
        for phrase in ("24 hours", "10 working days", "5 working days"):
            self.assertIn(phrase, result[0])

    def test_gap_questions_address_the_document_set(self) -> None:
        for kind, question in gap_check.ITEMS.items():
            with self.subTest(kind=kind):
                self.assertNotIn("this document", question.lower())
                self.assertIn("any", question.lower())
        self.assertEqual((gap_check.PRESENT_AT, gap_check.MISSING_AT), (0.8, 0.2))

    def test_reference_rules_origin_counts_as_a_rule_answer(self) -> None:
        self.assertIn("reference-rules", telemetry._DECISION_RULE)
        self.assertIn("reference-rules", chat_panel.ANSWER_ORIGINS)

    def test_grounding_reads_provisions_once_per_bundle(self) -> None:
        reads: list[str] = []
        real = telemetry.operation

        def counting(name: str, *args: Any, **kwargs: Any) -> Any:
            reads.append(name)
            return real(name, *args, **kwargs)  # type: ignore[arg-type]

        telemetry.operation = counting
        self.addCleanup(setattr, telemetry, "operation", real)
        bundle = self.f.references("quality-evidence", QUESTION)
        self.assertGreaterEqual(len(bundle["sources"]), 2)
        self.assertEqual(reads.count("reference.read"), 3, reads)

    def test_out_of_scope_screening_is_shared_within_a_phase_only(self) -> None:
        from zava_forward.core import projection

        calls = 0
        real = projection._out_of_scope_values

        def counting(store: Any, user: Any) -> Any:
            nonlocal calls
            calls += 1
            return real(store, user)

        projection._out_of_scope_values = counting
        self.addCleanup(setattr, projection, "_out_of_scope_values", real)
        user = dict(self.f.user)
        other = dict(user, email="other@example.test")
        projection.out_of_scope_values(self.f.store, user)
        projection.out_of_scope_values(self.f.store, user)
        self.assertEqual(calls, 2, "no memo outside a request")
        calls = 0
        with projection.out_of_scope_memo():
            projection.out_of_scope_values(self.f.store, user)
            projection.out_of_scope_values(self.f.store, user)
            projection.out_of_scope_values(self.f.store, other)
            self.assertEqual(calls, 2, "one scan per user")
            projection.reset_out_of_scope_memo()
            projection.out_of_scope_values(self.f.store, user)
            self.assertEqual(calls, 3, "a reset reads current data")

    def test_one_turn_screens_all_cases_twice(self) -> None:
        from zava_forward.core import projection

        calls = 0
        real = projection._out_of_scope_values

        def counting(store: Any, user: Any) -> Any:
            nonlocal calls
            calls += 1
            return real(store, user)

        projection._out_of_scope_values = counting
        self.addCleanup(setattr, projection, "_out_of_scope_values", real)
        reply = self.ask(held, "ZF-1")
        self.assertEqual(reply["kind"], "answer")
        self.assertLessEqual(calls, 2, calls)

    def test_provision_reads_are_batched(self) -> None:
        count = 0
        real = self.f.law.sql.all

        def counting(sql: str, params: tuple[Any, ...] = ()) -> Any:
            nonlocal count
            count += 1
            return real(sql, params)

        self.f.law.sql.all = counting
        self.f.law.search("damp mould awaab", limit=30)
        self.assertLessEqual(count, 4)


if __name__ == "__main__":
    unittest.main()
