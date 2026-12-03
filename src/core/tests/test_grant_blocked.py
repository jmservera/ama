"""Portfolio figure: indicative grant held up by missing Design or Consent evidence (issue 2785)."""

import unittest
from typing import Any

from zava_forward.core import insights


def case(
    cid: str,
    kinds: list[str],
    measures: Any,
    status: str = "Not started",
    closed: bool = False,
) -> dict[str, Any]:
    return dict(
        id=cid,
        closed=closed,
        funding=dict(status=status),
        measures=measures,
        documents=[dict(kind=k, generated=True) for k in kinds],
    )


class GrantBlockedTests(unittest.TestCase):
    def test_counts_only_open_unconfirmed_homes_missing_design_or_consent(self) -> None:
        cases = [
            case("A", ["EPC", "Survey"], "loft insulation; dMEV ventilation"),
            case("B", ["EPC", "Survey", "Design"], ["Air source heat pump"]),
            case("C", ["Design", "Consent"], "loft insulation"),
            case("D", [], "loft insulation", status="Confirmed"),
            case("E", [], "loft insulation", closed=True),
            case("F", [], "unknown measure; Boiler replacement"),
        ]
        r = insights.grant_blocked(cases)
        self.assertEqual((r["homes"], r["design"], r["consent"]), (3, 2, 3))
        self.assertEqual(r["amount_gbp"], 600 + 350 + 7500)
        self.assertEqual(r["unpriced"], 1)
        self.assertIn("Synthetic", r["label"])
        self.assertEqual(r, insights.grant_blocked(list(reversed(cases))))


if __name__ == "__main__":
    unittest.main()
