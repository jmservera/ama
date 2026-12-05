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

    def test_withheld_notice_gives_a_manual_route(self) -> None:
        for notice in (chat_isolation.REFUSAL, chat_panel.WITHHELD):
            self.assertIn("case card", notice)
            self.assertIn("data owner", notice)


if __name__ == "__main__":
    unittest.main()
