"""Issue 2736: a short free-text value must not withhold harmless reference replies."""

from __future__ import annotations

import unittest
from copy import deepcopy
from typing import Any

from zava_forward.core import chat_isolation, chat_panel, projection

RC = {"email": "rc@example.test", "role": "Retrofit Coordinator"}
QUESTION_REPLY = (
    "The stock-prioritisation agent takes its energy efficient background from the cited "
    "reference documents."
)


def case(adjustment: str) -> dict[str, Any]:
    return {"id": "ZF-1", "resident": {"name": "Pat Example", "adjustment": adjustment}}


def withheld(adjustment: str) -> tuple[str, ...]:
    raw = case(adjustment)
    return projection.withheld_case_values(raw, projection.redact_staff_detail(RC, deepcopy(raw)))  # type: ignore[no-untyped-call]


class WithheldOverfireTests(unittest.TestCase):
    def test_generic_reference_phrase_is_not_a_withheld_value(self) -> None:
        values = withheld("Energy efficient")
        self.assertEqual(len("energy efficient"), 16)
        self.assertNotIn("energy efficient", values)
        self.assertFalse(projection.contains_withheld_value(QUESTION_REPLY, values))

    def test_whole_word_matching_for_longer_values(self) -> None:
        for reply in ("Largeprinting service", "A large printed form"):
            self.assertFalse(projection.contains_withheld_value(reply, ["large print"]))
        self.assertTrue(projection.contains_withheld_value("Uses large print.", ["large print"]))

    def test_identifying_adjustment_still_withheld(self) -> None:
        values = withheld("Large print only")
        self.assertIn("large print only", values)
        self.assertTrue(projection.contains_withheld_value("They need Large print only.", values))
        self.assertTrue(
            projection.contains_withheld_value("A Wheelchair user", withheld("Wheelchair user"))
        )

    def test_document_source_label_is_not_withheld_but_free_text_is(self) -> None:
        raw = {
            "id": "ZF-9",
            "documents": [{"source": "Installer"}],
            "document_history": [{"source": "Pat Example's solicitor"}],
        }
        values = projection.withheld_case_values(raw, {})
        self.assertNotIn("installer", values)
        self.assertIn("pat example's solicitor", values)
        reply = "The installer uploads the evidence."
        self.assertFalse(projection.contains_withheld_value(reply, values))
        store = type("S", (), {"cases": {"ZF-9": raw}})()
        self.assertNotIn("installer", projection.out_of_scope_values(store, RC)["ZF-9"])

    def test_one_word_document_source_is_not_withheld(self) -> None:
        raw = {
            "id": "ZF-9",
            "documents": [{"source": "Inspector"}],
            "document_history": [{"source": "Pat Example's solicitor"}],
        }
        store = type("S", (), {"cases": {"ZF-9": raw}})()
        scoped = projection.out_of_scope_values(store, RC)["ZF-9"]
        self.assertNotIn("inspector", scoped)
        self.assertIn("pat example's solicitor", scoped)

    def test_blocked_gate_is_named_in_the_notice(self) -> None:
        self.assertIn("isolation check", chat_panel.ISOLATION_WITHHELD)
        self.assertIn("action", chat_panel.ACTION_WITHHELD)
        for notice in (chat_panel.ISOLATION_WITHHELD, chat_panel.ACTION_WITHHELD):
            self.assertNotEqual(notice, chat_panel.WITHHELD)
            self.assertIn("case card", notice)

    def test_prompt_separates_reference_from_case_and_proposal_from_rule(self) -> None:
        self.assertIn("not evidence about the case", chat_panel.SYSTEM)
        self.assertIn("proposal document is not a current rule", chat_panel.SYSTEM)

    def test_withheld_notice_gives_a_manual_route(self) -> None:
        for notice in (chat_isolation.REFUSAL, chat_panel.WITHHELD):
            self.assertIn("case card", notice)
            self.assertIn("data owner", notice)


if __name__ == "__main__":
    unittest.main()
