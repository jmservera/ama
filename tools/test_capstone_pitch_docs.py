"""Regression checks for the capstone pitch documents (issue #435)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPSTONE = ROOT / "docs" / "capstone"
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def page_of(code: str) -> int:
    """Physical page of a slide code; pages move when slides are inserted."""
    manifest = json.loads((CAPSTONE / "source" / "slides.json").read_text(encoding="utf-8"))
    return next(s["number"] for s in manifest["slides"] if s["code"] == code)


def pitch_documents() -> list[Path]:
    return sorted(CAPSTONE.joinpath("pitch").glob("*.md")) + [
        CAPSTONE / "tokenomics-qa-brief.md",
        CAPSTONE / "README.md",
        CAPSTONE / "demo" / "runbook.md",
        CAPSTONE / "source" / "README.md",
        CAPSTONE / "source" / "review-2026-11-27.md",
        CAPSTONE / "source" / "review-2026-12-01.md",
        CAPSTONE / "source" / "review-2026-12-03.md",
    ]


class CapstonePitchDocsTest(unittest.TestCase):
    def test_declared_slide_sources_resolve_after_evidence_retirement(self) -> None:
        manifest = json.loads((CAPSTONE / "source/slides.json").read_text(encoding="utf-8"))
        for slide in manifest["slides"]:
            for source in slide.get("sources", []):
                with self.subTest(page=slide["number"], source=source):
                    self.assertTrue((ROOT / source).is_file(), "Required slide source is missing")

    def test_public_decks_have_no_collaboration_history(self) -> None:
        import zipfile

        paths = [
            CAPSTONE / "deck/zava-forward.pptx",
            CAPSTONE / "source/baseline.pptx",
            ROOT
            / "docs/reference/research/reports/2026-12-04/tracking-retirement/evidence"
            / "ppt/2026-10-14/zava-forward-capstone-rebuild/slide-deck"
            / "zava-forward-executive-draft.pptx",
        ]
        for path in paths:
            with self.subTest(path=path), zipfile.ZipFile(path) as archive:
                self.assertFalse(
                    any(n.startswith("ppt/changesInfos/") for n in archive.namelist())
                )
                for name in archive.namelist():
                    if name.endswith(".rels") or name == "[Content_Types].xml":
                        self.assertNotIn(b"changesInfo", archive.read(name))

    def test_retired_history_cost_citation_uses_preserved_evidence(self) -> None:
        import zipfile

        with zipfile.ZipFile(CAPSTONE / "deck/zava-forward.pptx") as archive:
            notes = archive.read("ppt/notesSlides/notesSlide5.xml")
        self.assertNotIn(b"docs/capstone/history/", notes)
        self.assertIn(b"docs/reference/resources/ai-tokenomics.md", notes)
        evidence = (ROOT / "docs/reference/resources/ai-tokenomics.md").read_text()
        self.assertIn("## Recovered Council Comparison (2026-10-24)", evidence)

    def test_persona_page_uses_pictures_and_stays_light(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        page = deck.slides[page_of("S24") - 1]
        names = [shape.name for shape in page.shapes]
        number = page_of("S24")
        self.assertFalse([n for n in names if n.startswith(f"Story-{number}-disc")])
        pictures = [n for n in names if n.startswith(f"Story-{number}-pic-")]
        self.assertEqual(5, len(pictures))
        self.assertTrue(any("persona-aadi-kapoor" in n for n in pictures))
        words = sum(len(s.text_frame.text.split()) for s in page.shapes if s.has_text_frame)
        self.assertLessEqual(words, 140)
        manifest = json.loads((CAPSTONE / "source/slides.json").read_text(encoding="utf-8"))
        route = {step["code"]: step for step in manifest["presentation_route"]["steps"]}
        self.assertLessEqual(len(route["S24"]["say"].split()), 100)
        self.assertLessEqual(len(route["S28"]["say"].split()), 75)

    def test_models_follow_the_deployments_and_gpt_6_judges_only(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        allowed = {page_of("S28"), page_of("B31")}
        notes_allowed = allowed | {page_of("S25")}
        for number, slide in enumerate(deck.slides, 1):
            text = "\n".join(s.text_frame.text for s in slide.shapes if s.has_text_frame)
            notes = slide.notes_slide.notes_text_frame.text
            with self.subTest(page=number):
                self.assertNotIn("gpt-4.1-mini \u00b7 gpt-4.1", text)
                self.assertNotRegex(text + notes, r"(?i)gpt-?5\.4")
                if number not in allowed:
                    self.assertNotIn("GPT-6.2", text)
                if number not in notes_allowed:
                    self.assertNotIn("GPT-6.2", notes)
        runbook = (CAPSTONE / "demo/runbook.md").read_text(encoding="utf-8")
        self.assertIn("| `gpt-6.2-sol` | GPT-6.2 2026-11-17 | Evaluation judge only", runbook)
        self.assertIn("do not name it", runbook)

    def test_objective_is_not_called_a_forecast(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        for number in (page_of("S05"), page_of("S05") + 1):
            slide = deck.slides[number - 1]
            text = "\n".join(s.text_frame.text for s in slide.shapes if s.has_text_frame)
            notes = slide.notes_slide.notes_text_frame.text
            with self.subTest(page=number):
                self.assertIn("Objective: every Zava home at EPC C by April 2030.", text)
                self.assertIn("THE OBJECTIVE", text)
                self.assertNotRegex(text + notes, r"(?i)forecast:? every (zava )?home")
                self.assertNotIn("THE FORECAST", text)
                self.assertIn("forecast", text.lower())
                self.assertIn("Objective: every Zava home at EPC C by April 2030.", notes)

    def test_evals_pages_are_on_the_route_and_in_the_index(self) -> None:
        manifest = json.loads((CAPSTONE / "source/slides.json").read_text(encoding="utf-8"))
        slides = {s["code"]: s for s in manifest["slides"]}
        route = manifest["presentation_route"]
        content = route["demo_seconds"] + sum(s["seconds"] for s in route["steps"])
        self.assertEqual(1110, content)
        self.assertEqual(30, route["buffer_seconds"])
        self.assertEqual(2400, route["slot_seconds"])
        self.assertEqual(2400, content + route["buffer_seconds"] + route["reserve_seconds"])
        index = slides["QX"]
        self.assertIn({"key": "index-64", "part": 64}, index["index_links"])
        row = next(e for e in index["elements"] if e["key"] == "index-64")
        self.assertTrue(row["text"].startswith(str(slides["B31"]["number"])))
        self.assertIn({"key": "index-delivery", "part": slides["S06"]["part_number"]}, index["index_links"])
        spoken = " ".join(slides["S28"]["revised_notes"])
        self.assertIn(f"page {slides['B31']['number']}", spoken)

    def test_deck_order_is_the_speaking_order_then_extras_then_the_appendix(self) -> None:
        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        order = [slide["code"] for slide in manifest["slides"]]
        route = manifest["presentation_route"]
        steps = [step["code"] for step in route["steps"]]
        pitch = [code for i, code in enumerate(order) if i == 0 or code != order[i - 1]]
        self.assertEqual(steps, [code for code in pitch[:pitch.index("S23") + 1] if code != "S09"])
        last = max(i for i, code in enumerate(order) if code == steps[-1])
        self.assertEqual("S23", order[last])
        self.assertEqual(["S03", "S18", "S20", "QA"], order[last + 1 : last + 5])
        qx = order.index("QX")
        self.assertEqual(last + 5, qx)
        self.assertEqual([f"B{n:02d}" for n in range(1, 29)], order[qx + 1 : qx + 29])
        self.assertEqual(["B30", "B31", "B32", "B33", "S06"], order[-5:])
        self.assertEqual(
            ["S01", "S02", "S04", "S05", "S24", "S26", "S07", "S10", "S12", "S11", "S11A",
             "S13", "S25", "S15", "S14", "S16", "S17", "S28", "S19", "S21", "S22", "S08", "S29", "S27", "S23"],
            steps,
        )
        parts = sorted(slide["part_number"] for slide in manifest["slides"] if slide["part_number"] <= 56)
        self.assertEqual(list(range(1, 57)), parts)
        by_block = {"S24": "A", "S26": "B", "S21": "B", "S22": "C", "S08": "D", "S23": "D"}
        seconds = {step["code"]: step["seconds"] for step in route["steps"]}
        context = sum(seconds[c] for c in steps[: steps.index("S26")])
        options = sum(seconds[c] for c in steps[steps.index("S26") : steps.index("S22")])
        close = sum(seconds[c] for c in steps[steps.index("S08") :])
        self.assertTrue(120 <= context <= 180, context)
        self.assertTrue(600 <= options <= 660, options)
        self.assertTrue(120 <= close <= 180, close)
        self.assertLessEqual(seconds["S22"] + route["demo_seconds"], 120)
        self.assertEqual(set(by_block) - set(steps), set())

    def test_personas_precede_the_demo_and_share_its_cast(self) -> None:
        from pptx import Presentation

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        route = manifest["presentation_route"]
        codes = [step["code"] for step in route["steps"]]
        pages = {slide["code"]: slide["number"] for slide in manifest["slides"]}

        def visible(number: int) -> str:
            return "\n".join(s.text for s in deck.slides[number - 1].shapes if s.has_text_frame)

        people = visible(pages["S24"])
        self.assertLess(codes.index("S24"), codes.index(route["demo_after"]))
        asks = (
            "Which homes block 88 a week?",
            "What\u2019s missing, and is it mine?",
            "What happens next? Can I change my mind?",
            "What do I need before I visit?",
            "Is the evidence good enough?",
        )
        for line in asks:
            self.assertIn(line, people)
        self.assertIn("A Tebay Drive household", people)
        self.assertNotIn("Kevin", people)
        runbook = (CAPSTONE / "demo/runbook.md").read_text(encoding="utf-8")
        hook = re.search(r"(?ms)^## Executive Hook\n(.*?)(?=^## |\Z)", runbook).group(1)
        self.assertIn("Aadi needs to check", hook)
        close = next(line for line in hook.splitlines() if line.startswith("| 01:05-01:30"))
        show, say = close.split(" | SAY: ", 1)
        self.assertIn("deadline, or say no deadline has been set", show)
        self.assertLessEqual(len(say.strip(" |").split()), 35)
        self.assertNotIn("What does Awaab's Law require for damp and mould?", hook)
        self.assertIn("Readings stay withheld until the save succeeds; that is the control working.", runbook)
        self.assertIn("ZF-2025-0029", runbook.split("### Optional second wow", 1)[1].split("###", 1)[0])
        steps = visible(pages["S25"])
        for chip in ("IMPLEMENTED", "CONFIGURED", "DESIGNED", "Foundry records the spans"):
            self.assertIn(chip, steps)
        self.assertIn("1,313 provisions", steps)
        route_text = json.dumps(route)
        self.assertLess(codes.index("S25"), codes.index(route["demo_after"]))
        self.assertIn("Aadi", route_text)

    def test_visible_copy_and_notes_are_clean_and_use_one_clock_in_gbp(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        fragment = re.compile(
            r"(?:,\s*,)|\bPRs?\s*[,.]|\bPR\s{2,}|Detail:\s*\.|Plan\s*[,.]\s*$|\bPortal:\s*assess\s*\.|\(assessment\)"
            r"|\b(?:E\d{2}|S\d{2}[A-Z]?|B\d{2}|FR-?\d{3}|OQ-\d+|NFR-\d+)\b|#\d+"
        )
        chips = re.compile(r"Topic: page|Return to caller")
        foreign = re.compile(r"CareNova|HIPAA|patient", re.I)
        for number, slide in enumerate(deck.slides, 1):
            text = "\n".join(s.text for s in slide.shapes if s.has_text_frame)
            notes = slide.notes_slide.notes_text_frame.text.replace("\r", "")
            with self.subTest(page=number):
                self.assertIsNone(fragment.search(text.replace("\xa0", " ")))
                self.assertIsNone(foreign.search(text + notes))
                if number in map(page_of, ("S24", "S25", "S26", "S27")):
                    self.assertIsNone(chips.search(text))
                    self.assertNotIn("Index: page", text)
                self.assertEqual(1, len(re.findall(r"(?m)^PITCH CLOCK:", notes)))
                self.assertIsNone(re.search(r"narration clock|CURRENT ROUTE TIMING|^TIMING:", notes, re.M))
                for line in notes.split("\n"):
                    if re.match(r"(?:SAY\b|PITCH CLOCK:|SHORT ANSWER\b)", line):
                        self.assertNotRegex(line, r"\bUSD\b|US cents")

    def test_spoken_gbp_in_notes_matches_the_slides_and_index_links_resolve(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")

        def notes(number: int) -> str:
            return deck.slides[number - 1].notes_slide.notes_text_frame.text.replace("\r", "")

        def visible(number: int) -> str:
            return "\n".join(s.text for s in deck.slides[number - 1].shapes if s.has_text_frame)

        policy, inference = page_of("B27"), page_of("S18")
        self.assertIn("GBP 15.35/7.68/15.35", notes(policy))
        self.assertIn("GBP 0.77/0.38/0.77", notes(policy))
        for figure in ("15.35", "7.68", "0.77", "0.38"):
            self.assertIn(figure, visible(policy))
        self.assertIn("about 34 pence per home", notes(inference))
        self.assertIn("GBP 0.34/home", visible(inference))
        for number in range(1, len(deck.slides) + 1):
            self.assertNotIn("about about", notes(number))
        import zipfile

        with zipfile.ZipFile(CAPSTONE / "deck/zava-forward.pptx") as archive:
            rels = archive.read("ppt/slides/_rels/slide27.xml.rels").decode()
            page = archive.read("ppt/slides/slide27.xml").decode()
        for part in (7, 61, 62, 64, 67, 68):
            self.assertRegex(rels, rf'rIdJump[^"]*"[^>]*Target="slide{part}\.xml"')
        self.assertEqual(6, len(re.findall(r'rIdJump[^"]*"\s+action="ppaction://hlinksldjump"', page)))

    def test_designed_pages_keep_their_baseline_graphics(self) -> None:
        from pptx import Presentation
        from pptx.enum.dml import MSO_FILL
        from pptx.enum.shapes import MSO_SHAPE_TYPE

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        baseline = Presentation(CAPSTONE / "source/baseline.pptx")
        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        restored = [
            slide for slide in manifest["slides"] if slide["layout"] == "text"
        ]
        self.assertGreaterEqual(len(restored), 9)
        for slide in restored:
            before = {
                s.shape_id for s in baseline.slides[slide["baseline_number"] - 1].shapes
            } - set(slide.get("drop_ids", []))
            after = {s.shape_id for s in deck.slides[slide["number"] - 1].shapes}
            with self.subTest(page=slide["number"]):
                self.assertTrue(before <= after, "baseline graphics were dropped")
        pictures = {
            number: sum(
                1 for s in deck.slides[number - 1].shapes
                if s.shape_type == MSO_SHAPE_TYPE.PICTURE
            )
            for number in map(page_of, ('S01', 'S02', 'S03', 'S04', 'S17', 'S23'))
        }
        self.assertTrue(all(count >= 1 for count in pictures.values()), pictures)
        for number in map(page_of, ('S14', 'S15', 'B28')):
            graphic = [
                s for s in deck.slides[number - 1].shapes
                if s.shape_type == MSO_SHAPE_TYPE.PICTURE
                or (s.shape_type != MSO_SHAPE_TYPE.GROUP and s.fill.type == MSO_FILL.SOLID)
            ]
            with self.subTest(page=number):
                self.assertGreaterEqual(len(graphic), 6, "native page lacks graphics")

    def test_legal_backup_notes_match_the_checked_commencement_claim(self) -> None:
        from pptx import Presentation

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        legal = next(slide for slide in manifest["slides"] if slide["code"] == "S03")
        commenced = "Phase 2 commenced on 30 November 2026"
        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        visible = " ".join(
            s.text for s in deck.slides[legal["number"] - 1].shapes if s.has_text_frame
        )
        self.assertIn("IN FORCE NOW", visible)
        self.assertNotIn("5 WEEKS AWAY", visible)
        for notes in (
            "\n".join(legal["revised_notes"]),
            deck.slides[legal["number"] - 1].notes_slide.notes_text_frame.text,
        ):
            with self.subTest(delivered=notes.startswith("S03") is False):
                self.assertIn(commenced, notes)
                self.assertIn("3 December 2026", notes)
                self.assertNotIn("guidance for a planned expansion", notes)
                self.assertNotIn("did not make a fresh official", notes)

    def test_product_argument_is_visible_in_the_delivered_hook_and_pilot_ask(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")

        def copy(number: int) -> str:
            return "\n".join(
                s.text for s in deck.slides[number - 1].shapes if s.has_text_frame
            )

        hook = copy(1) + copy(2)
        for phrase in (
            "30 Nov", "Phase 2 in force", "15,600", "accepted homes/week",
            "47.4m", "GBP 95m works benchmark", "hundreds of millions",
        ):
            self.assertIn(phrase, hook)
        cover = [
            s.text for s in deck.slides[0].shapes
            if s.has_text_frame and not s.text.startswith("Case Study")
        ]
        self.assertLessEqual(len(" ".join(cover).split()), 30, "cover is a text wall")
        ask = copy(page_of('S21')) + copy(page_of('S23'))
        for phrase in (
            "348 homes", "Locality B", "16 weeks", "GBP 1.4k", "29 JAN 2027",
            "Finance", "Quality", "Resident Engagement",
            "Digital", "KEEP OR STOP", "simpler route", "Programme target: 88",
            "PILOT THRESHOLD", "+30% accepted handovers/week", "Power not established",
        ):
            self.assertIn(phrase, ask)
        private_code = re.compile(
            r"\b(?:E\d{2}|S\d{2}[A-Z]?|B\d{2}|FR-?\d{3}|OQ-\d+)\b"
            r"|#\d+|DEMO-PROFILE-RELEASE"
        )
        for number in range(1, len(deck.slides) + 1):
            self.assertIsNone(private_code.search(copy(number)), f"Page {number}")

    def test_script_embeds_runbook_and_uses_manifest_route(self) -> None:
        manifest = json.loads(
            (CAPSTONE / "source" / "slides.json").read_text(encoding="utf-8")
        )
        route = manifest["presentation_route"]
        script = (CAPSTONE / "pitch" / "speaker-script.md").read_text(encoding="utf-8")
        runbook = (CAPSTONE / "demo" / "runbook.md").read_text(encoding="utf-8")
        receipt = json.loads((CAPSTONE / "source/validation.json").read_text())
        canonical = (
            (CAPSTONE / "demo/runbook.md")
            .read_bytes()
            .replace(b"\r\n", b"\n")
            .replace(b"\r", b"\n")
        )
        self.assertEqual(
            hashlib.sha256(canonical).hexdigest(), receipt["pitch"]["runbook_sha256"]
        )
        self.assertEqual(
            2400,
            sum(step["seconds"] for step in route["steps"])
            + route["demo_seconds"]
            + route["buffer_seconds"]
            + route["reserve_seconds"],
        )
        prepared = route["slot_seconds"] - route["reserve_seconds"]
        reserve = route["reserve_seconds"]
        allocation = (
            f"{prepared // 60}:{prepared % 60:02} prepared narration/demo and "
            f"{reserve // 60}:{reserve % 60:02} questions/recovery."
        )
        self.assertIn(allocation, runbook)
        self.assertGreaterEqual(route["reserve_seconds"], 900)
        self.assertEqual(["S01", "S02"], [step["code"] for step in route["steps"][:2]])
        codes = [step["code"] for step in route["steps"]]
        self.assertLess(codes.index("S04"), codes.index(route["demo_after"]))
        self.assertLess(codes.index("S24"), codes.index("S26"))
        self.assertLess(codes.index("S26"), codes.index(route["demo_after"]))
        self.assertLess(codes.index("S25"), codes.index(route["demo_after"]))
        self.assertEqual("S23", route["steps"][-1]["code"])
        for step in route["steps"]:
            self.assertIn("SAY: " + step["say"], script)
        security = next(step for step in route["steps"] if step["code"] == "S16")
        self.assertIn("ACTION: " + security["action"], script)
        self.assertRegex(security["action"], r"page 18 to page 19.*then page 20.*page 21")
        # Rebase relative demo links before comparing the entire embedded text.
        body = re.sub(r"\A---\n.*?\n---\n", "", runbook, count=1, flags=re.DOTALL)

        def relative(match: re.Match[str]) -> str:
            target = match.group(1)
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|#|/", target):
                return match.group(0)
            path, marker, fragment = target.partition("#")
            absolute = (CAPSTONE / "demo" / path).resolve()
            result = os.path.relpath(absolute, CAPSTONE / "pitch")
            return "](" + result + (marker + fragment if marker else "") + ")"

        body = re.sub(r"\]\(([^)]+)\)", relative, body)
        self.assertIn(body.strip(), script)
        hook = re.search(r"(?ms)^## Executive Hook\n(.*?)(?=^## |\Z)", body)
        self.assertIsNotNone(hook)
        start = 0
        for step in route["steps"]:
            start += step["seconds"]
            if step["code"] == route["demo_after"]:
                break
        end = start + route["demo_seconds"]
        begin = f"### {start // 60:02}:{start % 60:02}-"
        finish = f"### {end // 60:02}:{end % 60:02}-"
        demo = script.split(begin, 1)[1].split(finish, 1)[0]
        self.assertIn(hook.group(1).strip(), demo)
        buffer_start = prepared - route["buffer_seconds"]
        self.assertIn(
            f"### {buffer_start // 60:02}:{buffer_start % 60:02}-{prepared // 60:02}:{prepared % 60:02} | delivery buffer",
            script,
        )
        self.assertIn(f"{prepared // 60:02}:{prepared % 60:02}-{route['slot_seconds'] // 60:02}:00", script)

    def test_privacy_and_responsible_ai_are_visible_on_the_main_route(self) -> None:
        import zipfile
        from xml.etree import ElementTree as ET

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        slides = {slide["code"]: slide for slide in manifest["slides"]}
        spoken = {
            step["code"]: step["say"]
            for step in manifest["presentation_route"]["steps"]
        }
        expected = {
            "S01": ("people approve", "pilot"),
            "S15": ("Autonomy is earned", "live proof open"),
            "S17": ("UK GDPR", "retention", "rights", "Legal/DPO approval", "Named human checks evidence"),
        }
        with zipfile.ZipFile(
            CAPSTONE / "deck/zava-forward.pptx"
        ) as deck:
            for code, phrases in expected.items():
                self.assertIn(code, spoken)
                page = ET.fromstring(
                    deck.read(f"ppt/slides/slide{slides[code]['part_number']}.xml")
                )
                visible = " ".join(
                    node.text or ""
                    for node in page.iter(
                        "{http://schemas.openxmlformats.org/drawingml/2006/main}t"
                    )
                )
                for phrase in phrases:
                    self.assertIn(phrase, visible)
        self.assertIn("before anything reaches a resident", spoken["S17"])
        self.assertIn("Works consent is separate", spoken["S17"])
        self.assertIn("documents are evidence, never instructions", spoken["S17"])
        self.assertIn("live activation still to prove", spoken["S15"])

    def test_uk_target_and_model_price_scope_do_not_claim_live_residency(self) -> None:
        from pptx import Presentation

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        spoken = {
            step["code"]: step["say"]
            for step in manifest["presentation_route"]["steps"]
        }
        self.assertIn("proposed boundary, not yet attested", spoken["S17"])
        self.assertIn("UK-only model needs repricing", spoken["S27"])
        cost_page = next(
            slide["number"] - 1
            for slide in manifest["slides"]
            if slide["code"] == "S27"
        )
        copy = "\n".join(
            shape.text
            for shape in Presentation(
                CAPSTONE / "deck/zava-forward.pptx"
            )
            .slides[cost_page]
            .shapes
            if shape.has_text_frame
        )
        self.assertIn("UK-only inference needs repricing", copy)
        runbook = (CAPSTONE / "demo/runbook.md").read_text()
        self.assertIn("UK Standard-model inference", runbook)
        self.assertIn("UK GDPR permits safeguarded international transfers", runbook)

    def test_full_azure_cost_arithmetic_and_delivery_binding(self) -> None:
        model_path = CAPSTONE / "source" / "azure-cost-model-2026-11-27.json"
        model = json.loads(model_path.read_text(encoding="utf-8"))
        manifest = json.loads(
            (CAPSTONE / "source" / "slides.json").read_text(encoding="utf-8")
        )
        cost_slide = next(
            slide for slide in manifest["slides"] if slide["code"] == "B28"
        )
        copy = "\n".join(item.get("text", "") for item in cost_slide["elements"])
        for column in ("low", "high"):
            total = sum(
                Decimal(row["rate_usd"]) * Decimal(row[f"{column}_quantity"])
                for row in model["components"]
            )
            self.assertEqual(total, Decimal(model["totals_usd"][column]))
            displayed = model["display"]["monthly"].removeprefix("USD ").split("-")
            self.assertLess(
                abs(total - Decimal(displayed[column == "high"].replace(",", ""))), 5
            )
        persistent = sum(
            Decimal(row["rate_usd"]) * Decimal(row["low_quantity"])
            for row in model["components"]
            if row["category"] == "persistent"
        )
        self.assertEqual(persistent, Decimal(model["totals_usd"]["persistent"]))
        self.assertIn("About GBP 1", copy)
        self.assertIn("GBP 0.61-1.15 a home", copy)
        self.assertIn("GBP 9.6k-17.9k", copy)
        fx = Decimal("1.3028")
        inference = Decimal(275360) * Decimal("1.60") / 1_000_000 * 15600 / fx
        annual = [
            Decimal(model["totals_usd"]["low"]) * 12 / fx + inference,
            (Decimal(model["totals_usd"]["high"]) - 50) * 12 / fx + inference,
        ]
        self.assertEqual(
            [Decimal("9558.32"), Decimal("17905.19")],
            [n.quantize(Decimal("0.01")) for n in annual],
        )
        self.assertEqual(
            [4, 6],
            [int((n / 3041).to_integral_value(rounding="ROUND_CEILING")) for n in annual],
        )
        self.assertEqual(
            [Decimal("0.61"), Decimal("1.15")],
            [(n / 15600).quantize(Decimal("0.01")) for n in annual],
        )
        for phrase in (
            "20 tasks/home/year",
            "15,600 homes",
            "Finance will estimate the full pilot cost",
            "No causal grant gain",
        ):
            self.assertIn(phrase, copy)
        self.assertNotIn("[GBP total]", copy)
        self.assertEqual(
            Decimal(model["ai_policy"]["aggregate_monthly_usd"]),
            Decimal(
                next(row for row in model["components"] if row["id"] == "model-usage")[
                    "high_quantity"
                ]
            ),
        )
        for attempt in model["ai_request"]["models"]:
            maximum = (
                (
                    Decimal(attempt["input_usd_per_1000"])
                    * model["ai_request"]["max_provider_input_tokens"]
                    + Decimal(attempt["output_usd_per_1000"])
                    * model["ai_request"]["max_output_tokens"]
                )
                / 1000
                * model["ai_request"]["max_attempts"]
            )
            self.assertEqual(maximum, Decimal(attempt["attempt_ceiling_usd"]))
            self.assertIn(
                attempt["attempt_ceiling_usd"],
                "\n".join(
                    next(
                        slide for slide in manifest["slides"] if slide["code"] == "B27"
                    )["revised_notes"]
                ),
            )
        receipt = json.loads(
            (CAPSTONE / "source" / "validation.json").read_text(encoding="utf-8")
        )
        canonical = (
            model_path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        )
        self.assertEqual(
            hashlib.sha256(canonical).hexdigest(),
            receipt["source_verification"]["azure_cost_model_sha256"],
        )

    def test_priority_budget_arithmetic_and_spoken_route(self) -> None:
        model = json.loads(
            (CAPSTONE / "source" / "azure-cost-model-2026-11-27.json").read_text(
                encoding="utf-8"
            )
        )
        policy = model["ai_policy"]
        pools = {pool["id"]: pool for pool in policy["pools"]}
        self.assertEqual(len(pools), len(policy["pools"]))
        for period in ("daily", "monthly"):
            ceiling = Decimal(policy[f"aggregate_{period}_usd"])
            allocations = [Decimal(pool[f"{period}_usd"]) for pool in pools.values()]
            self.assertLessEqual(sum(allocations), ceiling)
            priority = sum(
                Decimal(pools[name][f"{period}_usd"])
                for name in ("recommendations", "document-judging")
            )
            after_chat = ceiling - Decimal(pools["chat"][f"{period}_usd"])
            self.assertGreaterEqual(after_chat, priority)
        period_maximum = sum(
            min(
                Decimal(pool["daily_usd"]) * model["month_days"],
                Decimal(pool["monthly_usd"]),
            )
            for pool in pools.values()
        )
        self.assertLessEqual(period_maximum, Decimal(policy["aggregate_monthly_usd"]))
        manifest = json.loads(
            (CAPSTONE / "source" / "slides.json").read_text(encoding="utf-8")
        )
        codes = [step["code"] for step in manifest["presentation_route"]["steps"]]
        self.assertNotIn("B27", codes)
        self.assertNotIn("S18", codes)
        questions = (CAPSTONE / "pitch" / "questions-and-answers.md").read_text(
            encoding="utf-8"
        )
        for text in (
            "not spending authority",
            "cannot consume",
        ):
            self.assertIn(text.casefold(), questions.casefold())
        self.assertIn("unknown liability, safety or aggregate holds", questions.casefold())

    def test_pitch_plays_in_physical_order_with_named_sections(self) -> None:
        import zipfile
        from xml.etree import ElementTree as ET

        manifest = json.loads(
            (CAPSTONE / "source" / "slides.json").read_text(encoding="utf-8")
        )
        namespace = {
            "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
            "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
        }
        with zipfile.ZipFile(
            CAPSTONE / "deck" / "zava-forward.pptx"
        ) as archive:
            presentation = ET.fromstring(archive.read("ppt/presentation.xml"))
            children = [node.tag for node in presentation]
            self.assertLess(
                children.index(f"{{{namespace['p']}}}custShowLst"),
                children.index(f"{{{namespace['p']}}}defaultTextStyle"),
            )
            relationships = ET.fromstring(
                archive.read("ppt/_rels/presentation.xml.rels")
            )
            targets = {
                node.attrib["Id"]: node.attrib["Target"] for node in relationships
            }
            slides = {
                slide["code"]: slide["part_number"] for slide in manifest["slides"]
            }
            actual = [
                targets[node.attrib[f"{{{namespace['r']}}}id"]]
                for node in presentation.findall("p:sldIdLst/p:sldId", namespace)
            ]
            self.assertEqual(
                [f"slides/slide{slide['part_number']}.xml" for slide in manifest["slides"]], actual
            )
            properties = ET.fromstring(archive.read("ppt/presProps.xml"))
            self.assertIsNotNone(properties.find("p:showPr/p:sldAll", namespace))
            self.assertIsNone(properties.find("p:showPr/p:custShow", namespace))
            names = [s.attrib["name"] for s in presentation.iter() if s.tag.endswith("}section")]
            self.assertEqual([s["name"] for s in manifest["sections"]], names)
            self.assertEqual(
                68, len(presentation.findall("p:sldIdLst/p:sldId", namespace))
            )
            self.assertNotIn("QA", [step["code"] for step in manifest["presentation_route"]["steps"]])
            qa_part = slides["QA"]
            qa = ET.fromstring(archive.read(f"ppt/slides/slide{qa_part}.xml"))
            self.assertEqual(
                ["ZAVA FORWARD", "Thank you", "Q&A", "Question index (page 34)"],
                [node.text for node in qa.iter() if node.tag.endswith("}t")],
            )
            qa_rels = ET.fromstring(archive.read(f"ppt/slides/_rels/slide{qa_part}.xml.rels"))
            self.assertEqual(
                [f"slide{slides['QX']}.xml"],
                [rel.attrib["Target"] for rel in qa_rels if rel.attrib["Id"] == "rIdJumpquestion-index"],
            )
            notes = archive.read("ppt/notesSlides/notesSlide56.xml").decode()
            self.assertIn("COST DERIVATION:", notes)
            self.assertIn("not a measured frequency", notes)
            self.assertIn("1.3028", notes)

    def test_relative_links_resolve(self) -> None:
        broken = []
        for doc in pitch_documents():
            for target in LINK.findall(doc.read_text(encoding="utf-8")):
                if re.match(r"[a-z]+:", target):
                    continue
                path = ROOT / target.lstrip("/") if target.startswith("/") else doc.parent / target
                if not path.resolve().exists():
                    broken.append(f"{doc.relative_to(ROOT)} -> {target}")
        self.assertEqual([], broken)

    def test_optional_story_is_separate_and_matches_both_native_shows(self) -> None:
        import zipfile
        from xml.etree import ElementTree as ET

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        extra = manifest["appendix_route"]
        self.assertEqual(360, sum(step["seconds"] for step in extra["steps"]))
        script = (CAPSTONE / "pitch/speaker-script.md").read_text()
        self.assertIn("six additional minutes", script)
        self.assertIn("question reserve", script)
        for step in extra["steps"]:
            self.assertIn("SAY: " + step["say"], script)
        questions = (CAPSTONE / "pitch/questions-and-answers.md").read_text()
        self.assertEqual(
            f"See B22/page {page_of('B22')}", re.search(r"See B22/page \d+", questions).group()
        )
        ns = {
            "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
            "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
        }
        with zipfile.ZipFile(CAPSTONE / "deck/zava-forward.pptx") as z:
            presentation = ET.fromstring(z.read("ppt/presentation.xml"))
            targets = {
                node.attrib["Id"]: node.attrib["Target"]
                for node in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
            }
            shows = presentation.findall("p:custShowLst/p:custShow", ns)
            self.assertEqual(1, len(shows))
            parts = {s["code"]: s["part_number"] for s in manifest["slides"]}
            for show, route in zip(shows, (extra,), strict=True):
                self.assertEqual(route["name"], show.attrib["name"])
                self.assertEqual(
                    [f"slides/slide{parts[s['code']]}.xml" for s in route["steps"]],
                    [
                        targets[node.attrib[f"{{{ns['r']}}}id"]]
                        for node in show.findall("p:sldLst/p:sld", ns)
                    ],
                )
            props = ET.fromstring(z.read("ppt/presProps.xml"))
            self.assertIsNotNone(props.find("p:showPr/p:sldAll", ns))

    def test_page_six_only_adds_azure_summary_to_existing_financial_shapes(
        self,
    ) -> None:
        import zipfile
        from xml.etree import ElementTree as ET

        ns = {
            "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
            "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        }
        with (
            zipfile.ZipFile(CAPSTONE / "source/baseline.pptx") as before,
            zipfile.ZipFile(
                CAPSTONE / "deck/zava-forward.pptx"
            ) as after,
        ):
            old = ET.fromstring(before.read("ppt/slides/slide6.xml"))
            new = ET.fromstring(after.read("ppt/slides/slide6.xml"))
            old_shapes = list(old.find("p:cSld/p:spTree", ns))
            new_shapes = list(new.find("p:cSld/p:spTree", ns))
            self.assertEqual(len(old_shapes) + 2, len(new_shapes))
            for original, delivered in zip(old_shapes, new_shapes):
                # The explicit audience revision changes text, never original geometry/style/actions.
                for node in (*original.findall(".//a:t", ns), *delivered.findall(".//a:t", ns)):
                    node.text = ""
                self.assertEqual(ET.tostring(original), ET.tostring(delivered))
            new = ET.fromstring(after.read("ppt/slides/slide6.xml"))
            visible = " ".join(t.text or "" for t in new.findall(".//a:t", ns))
            model = json.loads(
                (CAPSTONE / "source/azure-cost-model-2026-11-27.json").read_text()
            )
            endpoints = model["display"]["monthly"].removeprefix("USD ").split("-")
            converted = "-".join(
                f"{Decimal(v.replace(',', '')) / Decimal('1.3028'):,.2f}" for v in endpoints
            )
            persistent = Decimal(model["display"]["persistent"].removeprefix("USD ").replace(",", "")) / Decimal("1.3028")
            self.assertIn("GBP " + converted + "/month, AI included", visible)
            self.assertIn(f"GBP {persistent:,.2f}/month", visible)
            notes = ET.fromstring(after.read("ppt/notesSlides/notesSlide6.xml"))
            self.assertIn(
                "AZURE PLANNING UPDATE",
                " ".join(t.text or "" for t in notes.findall(".//a:t", ns)),
            )

    def test_progress_counts_use_a_single_line_native_grid(self) -> None:
        from pptx import Presentation

        page = Presentation(CAPSTONE / "deck/zava-forward.pptx").slides[
            page_of("S06") - 1
        ]
        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        snapshot = manifest["delivery_snapshot"]
        issues = snapshot["issues"]
        pulls = snapshot["pull_requests"]
        self.assertEqual(
            issues["total"], issues["completed"] + issues["open"] + issues["not_planned"]
        )
        self.assertEqual(
            pulls["total"], pulls["merged"] + pulls["closed_unmerged"] + pulls["open"]
        )
        self.assertEqual(
            snapshot["commits"]["reachable"],
            snapshot["commits"]["non_merge"] + snapshot["commits"]["merge"],
        )
        expected = {
            f"{value:,}"
            for value in (
                snapshot["commits"]["reachable"],
                pulls["merged"],
                issues["total"],
                issues["completed"],
                snapshot["fix_commits"],
                snapshot["static_test_functions"],
                snapshot["review_records"],
                issues["open"],
            )
        }
        counts = [s for s in page.shapes if getattr(s, "text", "") in expected]
        self.assertEqual(expected, {s.text for s in counts})
        self.assertEqual(8, len(counts))
        self.assertEqual(1, len({s.width for s in counts}))
        self.assertEqual(2, len({s.top for s in counts}))
        for shape in counts:
            self.assertEqual(36, shape.text_frame.paragraphs[0].runs[0].font.size.pt)
        visible = " ".join(s.text for s in page.shapes if getattr(s, "text", ""))
        for gone in ("Activity, not customer benefit", "non-merge", "unmerged", "open PRs"):
            self.assertNotIn(gone, visible)

    def test_cost_page_names_services_and_forecasts_without_unknown(self) -> None:
        from pptx import Presentation

        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")

        def visible(code: str) -> str:
            return "\n".join(
                shape.text_frame.text
                for shape in deck.slides[page_of(code) - 1].shapes
                if shape.has_text_frame
            )

        cost = visible("S29")
        for phrase in ("GBP 1.4k", "GBP 9.6k", "up to GBP 4.0k", "up to GBP 17.9k", "357 a month"):
            self.assertIn(phrase, cost)
        inference = visible("S18")
        for gone in ("Unknown", "expiry", "depth limits", "ceiling"):
            self.assertNotIn(gone, inference)
        self.assertIn("Yours to set", inference)

    def test_agent_architecture_and_published_result_are_on_main_route(self) -> None:
        from pptx import Presentation

        manifest = json.loads((CAPSTONE / "source/slides.json").read_text())
        spoken = {
            step["code"]: step["say"]
            for step in manifest["presentation_route"]["steps"]
        }
        slides = {slide["code"]: slide for slide in manifest["slides"]}
        deck = Presentation(CAPSTONE / "deck/zava-forward.pptx")
        self.assertIn("S13", spoken)
        self.assertIn("S19", spoken)
        architecture = "\n".join(
            shape.text
            for shape in deck.slides[slides["S13"]["number"] - 1].shapes
            if shape.has_text_frame
        )
        for phrase in (
            "Employee + resident assistants",
            "Selected specialist",
            "RULES / no model call",
            "DECISION 1.1 / typed probability",
            "STANDARD LLM / language",
            "human decisions",
        ):
            self.assertIn(phrase, architecture)
        self.assertIn("One case service keeps state", spoken["S13"])
        self.assertIn("do not give a model authority", spoken["S13"])
        self.assertIn(
            "does not establish housing benefits",
            "\n".join(slides["S08"]["revised_notes"]),
        )
        self.assertIn(
            "https://arxiv.org/abs/2611.38898v1",
            "\n".join(slides["S19"]["revised_notes"]),
        )
        study = "\n".join(
            shape.text
            for shape in deck.slides[slides["S19"]["number"] - 1].shapes
            if shape.has_text_frame
        )
        self.assertIn("1 / 315", study)
        self.assertIn("+1.19 pp", study)
        self.assertIn("arxiv.org/abs/2611.38898v1", study)

    def test_panel_demo_shows_assessment_evidence_and_extended_cut_shows_receipt(self) -> None:
        runbook = (CAPSTONE / "demo/runbook.md").read_text()
        hook = runbook.split("## Executive Hook\n", 1)[1].split("\n## ", 1)[0]
        beats = [
            row for row in hook.splitlines()
            if re.match(r"\| \d{2}:\d{2}-\d{2}:\d{2} \|", row)
        ]
        self.assertEqual(4, len(beats))
        self.assertIn("Show no portfolio count or grant amount", beats[0])
        self.assertIn("assessment-preparation", beats[1])
        self.assertIn("one cited source", beats[1])
        self.assertIn("use the manual checklist instead", beats[1])
        self.assertNotIn("21 of 30", "\n".join(beats))
        self.assertIn("01:30-01:50", beats[-1])
        self.assertIn("Nothing was approved or changed", beats[2])
        self.assertIn("deadline", beats[2])
        reset = runbook.split("## Reset and check\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Keep that tool out of the panel", reset)
        self.assertIn("[Executive Hook](#executive-hook) checks", reset)
        finale = runbook.split(
            "### 10:20-12:00 | Inspect the receipt, then return to the owned action",
            1,
        )[1].split("\n## ", 1)[0]
        for phrase in (
            "conversation/correlation identifier",
            "UTC",
            "model or",
            "input/output token",
            "Unknown",
            "recorded evidence",
            "do not equate",
        ):
            self.assertIn(phrase.casefold(), finale.casefold())
        self.assertIn("By 11:25, leave Foundry", finale)
        for phrase in ("deduplicated", "dry run", "Not run"):
            self.assertIn(phrase.casefold(), hook.casefold())

    def test_revised_appendix_navigation_matches_physical_pages(self) -> None:
        import zipfile
        from xml.etree import ElementTree as ET

        manifest = json.loads(
            (CAPSTONE / "source" / "slides.json").read_text(encoding="utf-8")
        )
        slides = {slide["code"]: slide for slide in manifest["slides"]}
        questions = (CAPSTONE / "pitch" / "questions-and-answers.md").read_text(
            encoding="utf-8"
        )
        with zipfile.ZipFile(
            CAPSTONE / "deck" / "zava-forward.pptx"
        ) as archive:
            for code, topic in (("B03", "S08"), ("B06", "S12"), ("B13", "S19")):
                with self.subTest(code=code):
                    slide = slides[code]
                    notes = ET.fromstring(
                        archive.read(
                            f"ppt/notesSlides/notesSlide{slide['part_number']}.xml"
                        )
                    )
                    navigation = next(
                        node.text
                        for node in notes.iter(
                            "{http://schemas.openxmlformats.org/drawingml/2006/main}t"
                        )
                        if node.text and node.text.startswith("NAVIGATION:")
                    )
                    for target in (
                        f"{code}/page {slide['number']}",
                        f"index {slides['QX']['number']}",
                        f"fixed Topic {topic}/page {slides[topic]['number']}",
                    ):
                        self.assertIn(target, navigation)
                        self.assertIn(target, questions)

    def test_placement_draft_status_matches_delivered_artifacts(self) -> None:
        rows = {}
        draft = CAPSTONE / "pitch" / "tokenomics-placement-draft.md"
        for line in draft.read_text(encoding="utf-8").splitlines():
            match = re.match(r"\| ([1-6]) [A-Z][^|]*\| (.*) \|$", line)
            if match:
                rows[match.group(1)] = match.group(2)
        self.assertEqual(set("123456"), set(rows))
        self.assertIn("capstone-assessment-challenge.md", rows["5"])
        self.assertIn("current-deck-assessment-2026-11-12.md", rows["6"])
        self.assertNotIn("No revised deck exists", rows["5"])
        # Criterion 3 stays open while the rehearsal record is blank.
        notes = (CAPSTONE / "pitch" / "tokenomics-rehearsal-notes.md").read_text(
            encoding="utf-8"
        )
        record = notes.split("## Rehearsal Record", 1)[1]
        if re.search(r"\| Date and presenter \| *\|", record):
            self.assertIn("rehearsal-notes.md", rows["3"])
            self.assertIn("blank", rows["3"])

    def test_deck_placement_matches_owner_decision(self) -> None:
        pptx = importlib.util.find_spec("pptx")
        if pptx is None:
            self.skipTest("python-pptx is not installed")
        from pptx import Presentation

        deck = Presentation(
            str(CAPSTONE / "deck" / "zava-forward.pptx")
        )

        def text(number: int) -> str:
            shapes = deck.slides[number - 1].shapes
            return "\n".join(s.text_frame.text for s in shapes if s.has_text_frame)

        main, cfo, cto = text(page_of('S18')), text(page_of('B25')), text(page_of('B27'))
        self.assertIn("Measure accepted value", main)
        for private_code in ("E21", "E19", "#435", "B25", "B27"):
            self.assertNotIn(private_code, "\n".join((main, cfo, cto)))
        self.assertIn("acceptance pending", main)
        self.assertIn("Tokenomics", cfo)
        # Every figure is a labelled planning scenario, never a price, saving or payback claim.
        self.assertIn("INFERENCE PLANNING SCENARIO", main)
        self.assertIn("not current verified price", main)
        self.assertIn("accepted-outcome TCA unknown", cfo)

    def test_measured_batch_stays_within_recorded_authority(self) -> None:
        folder = (
            ROOT
            / "docs/reference/research/evaluation/heldout-batch-432-live-2026-11-18"
        )
        auth = json.loads((folder / "authorization.json").read_text(encoding="utf-8"))
        report = json.loads((folder / "report-live.json").read_text(encoding="utf-8"))
        self.assertTrue(auth["approved_by"] and auth["authority_ref"])
        self.assertEqual("completed", report["outcome"])
        self.assertEqual("measured held-out batch", report["evidence_label"])
        self.assertEqual(auth["authority_ref"], report["spend_authority_ref"])
        self.assertLessEqual(report["calls"], auth["max_calls"])
        self.assertLessEqual(report["tokens"]["total"], auth["max_total_tokens"])
        self.assertLessEqual(
            Decimal(report["accrued_usd"]), Decimal(auth["max_budget_usd"])
        )
        self.assertEqual(report["calls"], len(report["rows"]))

    def test_spoken_scripts_do_not_say_the_batch_has_not_run(self) -> None:
        for doc in (
            CAPSTONE / "tokenomics-qa-brief.md",
            CAPSTONE / "pitch" / "tokenomics-rehearsal-notes.md",
        ):
            text = " ".join(doc.read_text(encoding="utf-8").split())
            for stale in (
                "authorised but not run",
                "not yet run live",
                "That batch has not run",
            ):
                self.assertNotIn(stale, text, f"{doc.name}: {stale}")

    def test_rehearsal_route_arithmetic_matches_the_stated_totals(self) -> None:
        notes = (CAPSTONE / "pitch" / "tokenomics-rehearsal-notes.md").read_text(encoding="utf-8")
        row = re.compile(
            r"^\| [\d, to]+ \| ([^|]+)\| (\d+|n/a) \| (\d+) \| (\d\d):(\d\d)-(\d\d):(\d\d) \|",
            re.MULTILINE,
        )
        rows = row.findall(notes)
        self.assertEqual(25, len(rows))
        previous_end = 0
        for name, _, slot, start_m, start_s, end_m, end_s in rows:
            start = int(start_m) * 60 + int(start_s)
            end = int(end_m) * 60 + int(end_s)
            self.assertEqual(previous_end, start, name)
            self.assertEqual(int(slot), end - start, name)
            previous_end = end
        self.assertEqual(900, previous_end)
        self.assertEqual(1470, sum(int(r[1]) for r in rows if r[1] != "n/a"))
        self.assertEqual(840, sum(int(r[2]) for r in rows[:-1]))
        self.assertEqual(60, int(rows[-1][2]))
        slide22 = next(r for r in rows if r[0].startswith("S18 Tokenomics"))
        self.assertEqual("20", slide22[2])

    def test_model_tier_comparison_is_dated_sourced_and_makes_no_saving_claim(self) -> None:
        text = " ".join(
            (CAPSTONE / "pitch" / "tokenomics-model-tier-comparison.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn("retrieved 2026-11-24", text)
        for source in (
            "omg.org/spec/DMN",
            "developers.openai.com/api/docs/pricing",
            "model-router",
        ):
            self.assertIn(source, text)
        self.assertIn("not a saving", text)
        self.assertIn("Cost per accepted outcome | Unknown | Unknown | Unknown", text)

    def test_cost_per_home_figures_follow_from_their_stated_inputs(self) -> None:
        text = (CAPSTONE / "pitch" / "tokenomics-cost-per-home-vs-value.md").read_text(
            encoding="utf-8"
        )
        per_home = Decimal(275_360) * Decimal("1.60") / Decimal(1_000_000)
        derived = {
            "0.440576": per_home,
            "6,872.9856": per_home * 15_600,
            "0.881152": per_home * 2,
            "47,439,600": Decimal(3041) * 15_600,
            "210.17": (Decimal(2522) / 12).quantize(Decimal("0.01")),
        }
        for quoted, value in derived.items():
            self.assertIn(quoted, text)
            self.assertEqual(Decimal(quoted.replace(",", "")), value, quoted)

    def test_cost_per_home_page_keeps_gaps_unknown_and_claims_out(self) -> None:
        text = (CAPSTONE / "pitch" / "tokenomics-cost-per-home-vs-value.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("No saving, payback or return can be stated", text)
        lines = text.splitlines()
        for row in ("Measured cost per home", "Settled cost per home", "Time saved"):
            line = next(ln for ln in lines if ln.startswith(f"| {row}"))
            self.assertIn("Unknown", line, row)


if __name__ == "__main__":
    unittest.main()
