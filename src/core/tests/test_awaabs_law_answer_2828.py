"""Awaab's Law requirements answer states three timescales from stored provisions (issue 2828)."""

from __future__ import annotations

import json
import tempfile
import unittest
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from regulatory_fixture import Fixture
from zava_forward.core import chat_panel, telemetry
from zava_forward.core.chat_panel import ChatPanel, ModelUnavailable
from zava_forward.core.law_answer import law_rules_answer
from zava_forward.core.reference_grounding import (
    ReferenceGrounding,
    excerpt_window,
    law_requirements_question,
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
        self.assertFalse(law_requirements_question("Which case is blocked?"))
        self.assertFalse(law_requirements_question("Is there damp in the kitchen?"))

    def test_retrieval_carries_all_three_timescales_in_one_bundle(self) -> None:
        bundle = self.f.references("quality-evidence", QUESTION)
        found: set[str] = set()
        for source in bundle["sources"]:
            found |= set(timescale_markers(source["text"]))
        self.assertGreaterEqual(len(found), 3, found)

    def test_windowed_excerpt_keeps_a_late_timescale(self) -> None:
        text = "x " * 900 + "\n" + "Landlords must act within 5 working days. " + "y " * 50
        self.assertIn("5 working days", excerpt_window(text, 400))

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

    def test_reference_rules_origin_counts_as_a_rule_answer(self) -> None:
        self.assertIn("reference-rules", telemetry._DECISION_RULE)
        self.assertIn("reference-rules", chat_panel.ANSWER_ORIGINS)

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
