"""Source-attributed draft output; synthetic evidence only, no provider calls."""

import hashlib
import unittest
from pathlib import Path

from zava_forward.core.assessment_report import (
    AssessmentSource,
    parse_prefill,
    parse_readiness_check,
    render_assessment,
)

DEMO = Path(__file__).resolve().parents[3] / "docs/demo/zf-2026-0973"


class AssessmentReportTests(unittest.TestCase):
    def test_supplied_sources_preserve_gaps_estimates_and_provenance(self) -> None:
        sources = []
        for kind, filename in (
            ("EPC", "epc-43-twyford-close.txt"),
            ("Survey", "retrofit-survey-43-twyford-close.txt"),
        ):
            raw = (DEMO / filename).read_bytes()
            sources.append(
                AssessmentSource(
                    filename,
                    filename,
                    kind,
                    "1",
                    hashlib.sha256(raw).hexdigest(),
                    raw.decode("utf-8"),
                    "Explicit synthetic input",
                )
            )
        html = render_assessment(
            "ZF-2026-0973", "43 Twyford Close", sources, created_at="2026-12-09"
        )
        for exact in (
            "E (score 44)",
            "C (score 73)",
            "1,860 GBP",
            "100 mm loft insulation",
            "Existing insulation depth: not recorded. The surveyor did not take a measurement.",
            "Assessor accreditation number: (left blank on this copy)",
            "Hallway radiator valve is seized.",
            "No evidence of roof leaks seen from the landing.",
            "Template draft, not approved",
            "No AI notes supplied and no model call made",
            "Not completed",
            "source-2-L28",
            sources[0].sha256,
        ):
            self.assertIn(exact, html)
        self.assertNotIn("Assessment Done", html)

    def test_all_dynamic_fields_are_inert_including_ai_notes(self) -> None:
        attack = '<script>alert("x")</script><img src="https://invalid.test/x">'
        source = AssessmentSource(
            attack,
            attack,
            attack,
            attack,
            attack,
            "Address: " + attack + "\nPrevent unnecessary delays.\nEvents recorded."
            "\nVentilation: Extractor working.",
        )
        html = render_assessment(
            attack, attack, [source], created_at=attack, proposal_id=attack, ai_notes=[attack]
        )
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("AI suggestion, not approved", html)
        self.assertIn("default-src", html)
        self.assertIn("not the full text reproduced here", html)
        ventilation = html.split("<h2>5.", 1)[1].split("</section>", 1)[0]
        self.assertIn("Ventilation: Extractor working.", ventilation)
        self.assertNotIn("Prevent unnecessary delays.", ventilation)
        self.assertNotIn("Events recorded.", ventilation)

    def test_unavailable_evidence_is_incomplete_not_a_clean_assessment(self) -> None:
        source = AssessmentSource("S1", "survey.pdf", "Survey", "1", "abc", note="Withheld")
        html = render_assessment("ZF-1", "Synthetic home", [source], created_at="2026-12-09")
        self.assertIn("0 of 1 listed sources", html)
        self.assertIn("S1: Withheld", html)
        self.assertIn("Text unavailable: incomplete evidence", html)
        self.assertIn("No readable source statement", html)
        self.assertIn("Not recorded", html)
        self.assertIn("Report preparation gaps (template annotations)", html)
        source_gaps = html.split("<h3>Source-stated gaps (verbatim excerpts)</h3>", 1)[1].split(
            "</ul>", 1
        )[0]
        self.assertNotIn("Withheld", source_gaps)

    def test_hybrid_readiness_and_prefill_verify_anchors_and_withhold_hallucinations(
        self,
    ) -> None:
        import json

        sources = [
            AssessmentSource(
                f,
                f,
                k,
                "1",
                "abc",
                (DEMO / f).read_text(encoding="utf-8"),
                "Synthetic",
            )
            for k, f in (
                ("EPC", "epc-43-twyford-close.txt"),
                ("Survey", "retrofit-survey-43-twyford-close.txt"),
            )
        ]
        readiness = parse_readiness_check(
            {
                "boiler_site_check": 0.92,
                "resident_access_needs": 0.95,
                "measured_loft_depth": 0.04,
                "whole_house_ventilation": 0.08,
                "assessor_accreditation": 0.02,
                "pas2035_design_plan": 0.05,
            },
            model="microsoft-decision-1.1",
            tokens=118,
        )
        self.assertEqual(readiness.source, "decision")
        valid_json = (
            "```json\n"
            + json.dumps(
                {
                    "candidates": [
                        {
                            "field_id": "property_archetype",
                            "status": "cited",
                            "proposed_value": "Mid terrace house, built ~1957",
                            "source": 1,
                            "line": 9,
                        },
                        {
                            "field_id": "property_archetype",
                            "status": "cited",
                            "proposed_value": "Total floor area 71 square metres.",
                            "source": 1,
                            "line": 11,
                        },
                        {
                            "field_id": "loft_insulation_evidence",
                            "status": "cited",
                            "proposed_value": "500x500 mm hatch; depth not measured on site.",
                            "source": 2,
                            "line": 28,
                        },
                        {
                            "field_id": "emitter_defects",
                            "status": "cited",
                            "proposed_value": "Six radiators accessible; hallway valve seized.",
                            "source": 2,
                            "line": 23,
                        },
                    ],
                    "discrepancies": [
                        {
                            "summary": "EPC lists 100 mm loft insulation while survey did not "
                            "measure existing loft depth.",
                            "refs": [{"source": 1, "line": 19}, {"source": 2, "line": 28}],
                            "owner_role": "Retrofit Assessor",
                        }
                    ],
                    "follow_up_questions": [
                        "Measure existing loft insulation depth before specifying top-up."
                    ],
                }
            )
            + "\n```"
        )
        prefill = parse_prefill(valid_json, sources, model="gpt-6.1-terra", tokens=340)
        self.assertEqual(prefill.source, "ai")
        html = render_assessment(
            "ZF-2026-0973",
            "43 Twyford Close",
            sources,
            created_at="2026-12-09",
            readiness=readiness,
            prefill=prefill,
        )
        for expected in (
            "11. PAS 2035 readiness check (Microsoft Decision 1.1)",
            "12. Cited PAS 2035 field candidates and cross-document conflicts (Generative AI)",
            "92%",
            "4%",
            "[S1, line 9]",
            "[S1, line 11]",
            "[S2, line 28]",
            "[S1, line 19]",
            "Human-only boundary",
        ):
            self.assertIn(expected, html)
        bad_line = parse_prefill(
            valid_json.replace('"line": 28', '"line": 999'),
            sources,
            model="gpt-6.1-terra",
            tokens=340,
        )
        self.assertEqual((bad_line.source, bad_line.outcome), ("template", "withheld"))
        bad_prob = parse_readiness_check({"boiler_site_check": 1.5}, model="m", tokens=10)
        self.assertEqual((bad_prob.source, bad_prob.outcome), ("template", "abstained"))
