"""WCAG 2.2 baseline (#151): static checks on the workbench pages, tokens and the audit record."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "src" / "api" / "src" / "zava_forward" / "api" / "web"
CSS = (WEB / "style.css").read_text()
APP = (WEB / "app.js").read_text()
DOC = (ROOT / "docs" / "reference" / "research" / "ux" / "wcag-conformance-baseline.md").read_text()


def token(name: str) -> str:
    values = dict(re.findall(r"(--[\w-]+):([^;}\n]+)", CSS))
    value = values["--" + name]
    seen = set()
    while value.startswith("var("):
        alias = value[4:-1]
        if alias in seen:
            raise ValueError(f"Circular token alias: {alias}")
        seen.add(alias)
        value = values[alias]
    if not re.fullmatch(r"#[0-9a-fA-F]{3,6}", value):
        raise ValueError(f"Expected colour token, got {value!r}")
    return "#" + "".join(c * 2 for c in value[1:]) if len(value) == 4 else value


def lum(hex_colour: str) -> float:
    channels = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


class Wcag22Baseline(unittest.TestCase):
    def test_pages_declare_language_and_allow_zoom(self):
        for page in ("index.html", "welcome.html", "law.html"):
            html = (WEB / page).read_text()
            self.assertIn('lang="en-GB"', html, page)
            self.assertIn("width=device-width", html, page)
            self.assertNotIn("user-scalable=no", html, page)
            self.assertNotIn("maximum-scale", html, page)

    def test_text_contrast_meets_aa(self):
        pairs = [
            ("ink", "bg"),
            ("ink", "surface"),
            ("muted", "surface"),
            ("muted", "bg"),
            ("surface", "brand"),
            ("surface", "brand-d"),
            ("brand", "surface"),
            ("brand", "soft"),
            ("warn", "warn-bg"),
            ("ok", "ok-bg"),
        ]
        for fg, bg in pairs:
            self.assertGreaterEqual(ratio(token(fg), token(bg)), 4.5, "%s on %s" % (fg, bg))

    def test_non_text_contrast_meets_aa(self):
        self.assertGreaterEqual(ratio(token("field-line"), token("surface")), 3.0)
        self.assertGreaterEqual(ratio(token("focus-ink"), token("surface")), 3.0)
        for outline in ("brand", "warn"):
            self.assertGreaterEqual(ratio(token(outline), token("surface")), 3.0)

    def test_focus_indicator_is_two_tone_and_never_removed(self):
        self.assertRegex(CSS, r":focus-visible\{outline:var\(--focus-w\) solid var\(--focus-ink\)")
        self.assertIn("box-shadow:0 0 0 var(--focus-off) var(--focus)", CSS)
        self.assertNotRegex(CSS, r"outline:\s*(none|0)\b")

    def test_charts_and_map_have_accessible_equivalents(self):
        self.assertIn('role: "img"', APP)
        self.assertIn("Show this chart as a table", APP)
        self.assertIn('scope: "col"', APP)
        self.assertIn("Show the map areas as a list", APP)

    def test_pointer_targets_have_a_24px_minimum_height(self):
        # WCAG 2.5.8: rule-level static check; rendered measurement is a manual or browser check.
        rem = 16
        selectors = (
            r"button,\.btn",
            r"details>summary",
            r"\.chart-data summary",
            r"input\[type=checkbox\],input\[type=radio\]",
            r"\.leafmap \.leaflet-bar a,\.leafmap\.leaflet-touch \.leaflet-bar a",
            r"\.linkbtn",
            r"\.maplist summary",
            r"\.regulatory summary",
        )
        for selector in selectors:
            rule = re.search(r"(?:^|\})" + selector + r"\{([^}]*)\}", CSS, re.M)
            self.assertIsNotNone(rule, selector)
            height = re.search(r"min-height:([\d.]+)rem", rule.group(1))
            self.assertIsNotNone(height, selector)
            self.assertGreaterEqual(float(height.group(1)) * rem, 24, selector)

    def test_status_regions_exist(self):
        self.assertIn('role="status"', (WEB / "index.html").read_text())
        self.assertIn('role="alert"', (WEB / "index.html").read_text())
        self.assertIn("aria-live", APP)

    def test_every_invalid_field_is_tied_to_a_message(self):
        # WCAG 3.3.1: each script site that marks a field invalid sits near an aria-describedby
        # link to its message, or its file builds the field with a describedby attribute.
        sites = 0
        for path in sorted(WEB.glob("*.js")):
            text = path.read_text()
            lines = text.splitlines()
            for number, line in enumerate(lines, 1):
                if 'setAttribute("aria-invalid", "true")' not in line:
                    continue
                sites += 1
                window = "\n".join(lines[max(number - 4, 0) : number + 3])
                built_with_describedby = re.search(
                    r'"aria-describedby":|setAttribute\("aria-describedby"', text
                )
                self.assertTrue(
                    "aria-describedby" in window or built_with_describedby, f"{path.name}:{number}"
                )
        invalid_msg = "new aria-invalid site: audit it and update this check and the record"
        self.assertEqual(sites, 9, invalid_msg)

    def test_saved_held_copy_field_is_tied_to_its_visible_message(self):
        # The eighth site (96): the saved Held copy file input must name the same element the
        # script fills and reveals as its visible message, and keep its visible label.
        text = (WEB / "role-screens.js").read_text()
        start = text.index("function fundingSavedCopyCheck(")
        body = text[start : text.index("function fundingDraftPanel(", start)]
        self.assertIn("id: `${id}-error`", body)
        self.assertRegex(body, r'h\("div", \{[^}]*class: "field-error"[^}]*id: `\$\{id\}-error`')
        self.assertIn('"aria-describedby": `${id}-error`', body)
        show = body[body.index("const show = ") : body.index("const input = ")]
        for step in (
            "error.textContent = flagged ? text",
            "error.hidden = !flagged",
            'input.setAttribute("aria-invalid", "true")',
            'input.removeAttribute("aria-invalid")',
        ):
            self.assertIn(step, show)
        self.assertRegex(
            body, r'h\("p", \{\}, h\("label", \{ for: id \}, "[^"]+"\), " ", input, error\)'
        )

    def test_exception_recovery_reason_field_is_tied_to_its_visible_message(self) -> None:
        # The ninth site (#135): the exception recovery audit-reason textarea names its hint and
        # visible alert message via aria-describedby, keeps a visible label, and takes focus.
        start = APP.index("function renderExceptionRecoveryForm(")
        body = APP[start : APP.index("async function exceptionsView(", start)]
        for piece in (
            "const errId = `ex-err-${index}`;",
            'h("p", { id: errId, class: "field-error", role: "alert", hidden: true })',
            '"aria-describedby": `${hintId} ${errId}`',
            'h("label", { for: reasonId }, "Audit reason (required, recorded in the audit log)")',
            'reasonInput.setAttribute("aria-invalid", "true")',
            'reasonInput.removeAttribute("aria-invalid")',
            "errNode.hidden = false",
            "errNode.hidden = true",
            "reasonInput.focus()",
        ):
            self.assertIn(piece, body)

    def test_fixed_launcher_cannot_hide_the_focused_control(self):
        # WCAG 2.4.11: the fixed chat launcher is 3.5rem tall plus its inset, so the page keeps
        # scroll padding at least that deep; a new fixed element must be audited and added here.
        padding = re.search(r"html\{scroll-padding-block-end:([\d.]+)rem\}", CSS)
        self.assertIsNotNone(padding)
        self.assertGreaterEqual(float(padding.group(1)), 3.5 + 1.0)
        fixed = []
        for path in sorted(WEB.glob("*.css")):
            fixed += [
                f"{path.name}:{rule}"
                for rule in re.findall(r"([^{}]+)\{[^{}]*position:fixed", path.read_text())
            ]
        self.assertEqual(len(fixed), 2, fixed)
        self.assertTrue(all(item.startswith("chat-widget.css:") for item in fixed), fixed)

    def test_pages_offer_no_drag_only_interaction(self):
        # WCAG 2.5.7: no script binds drag or touch handlers directly; the map pans with Leaflet
        # keyboard and zoom controls and has a list alternative.
        for path in sorted(WEB.glob("*.js")):
            self.assertNotRegex(
                path.read_text(), r"draggable|dragstart|mousedown|touchstart", path.name
            )

    def test_every_table_has_a_caption_and_column_headers(self) -> None:
        # WCAG 1.3.1 and 4.1.2: each script-built table is named by a caption and every header cell
        # declares its scope. The count forces a new table to be audited and added here.
        # 13 on 2026-11-11: the handoff waiting table (#83) was audited from source and added.
        # 14 on 2026-11-15: the exception queue competing-values table (#135) was audited and added.
        # 15 on 2026-11-15: sensorTable in ops.js (#151) gained a caption and scroll region.
        # 17 on 2026-11-22: the spreadsheet column-mapping and row-preview tables (#2008) were audited and added.
        # 18 on 2026-11-28: the AI observability counts table (#2486) has a caption and row and column headers.
        tables = 0
        for path in sorted(WEB.glob("*.js")):
            text = path.read_text()
            self.assertNotIn('h("th", {}', text, path.name)
            for match in re.finditer(r'h\("table", \{\},\s*(.{0,60})', text):
                tables += 1
                self.assertIn('h("caption"', match.group(1), f"{path.name}: {match.group(1)}")
        self.assertEqual(tables, 18, "new table: audit it and update this check and the record")

    def test_audit_record_names_target_gaps_and_makes_no_conformance_claim(self):
        self.assertIn("WCAG 2.2", DOC)
        self.assertIn("pending owner confirmation", DOC)
        self.assertIn("we do not claim conformance", DOC)
        for role in ("Retrofit Coordinator", "Quality Inspector", "Contractor view"):
            self.assertIn(role, DOC)
        self.assertNotRegex(DOC, r"(?i)\bfully conforms\b|\bis WCAG 2\.2 (AA )?compliant\b")


class PlainLanguageModeRegions(unittest.TestCase):
    CHAT = (WEB / "chat.js").read_text()

    def toggle(self):
        start = self.CHAT.index("function regulatoryPlainMode")
        return self.CHAT[start : self.CHAT.index("\n}\n", start)]

    def test_toggle_announces_in_its_own_polite_region_not_the_status_banner(self):
        body = self.toggle()
        self.assertIn('"aria-live": "polite", "aria-atomic": "true"', body)
        self.assertNotIn("role", body)
        self.assertNotIn("status", body)

    def test_alerts_panel_keeps_exactly_one_role_status_node(self):
        panel = self.CHAT[self.CHAT.index("function regulatoryAlertsPanel") : self.CHAT.index("const lookupMeanings")]
        self.assertEqual(panel.count('role: "status"'), 1)
        self.assertEqual(self.CHAT.count('regulatoryPlainMode(root, "alerts-plain-mode")'), 0)
        self.assertEqual(self.CHAT.count('regulatoryPlainMode(root, "chat-plain-mode")'), 1)

    def test_alerts_panel_has_no_checkbox_notes_block_or_prefix_and_always_shows_explanations(self):
        panel = self.CHAT[self.CHAT.index("function regulatoryAlertsPanel") : self.CHAT.index("const lookupMeanings")]
        for gone in ("regulatoryPlainMode", "regulatoryGuidance", "checkbox", "In plain words", "DPO"):
            self.assertNotIn(gone, panel)
        self.assertIn('class: "card regulatory plain-language"', panel)
        self.assertEqual(panel.count("This explanation is AI generated."), 1)
        self.assertIn("regulatorySources(alert.citations, false)", panel)
        # The cited lookup panel keeps its own toggle, notes block and prefixed copy.
        lookup = self.CHAT[self.CHAT.index("function regulatoryChatPanel") :]
        self.assertIn('regulatoryPlainMode(root, "chat-plain-mode")', lookup)
        self.assertIn("regulatoryGuidance(me.user.role)", lookup)
        self.assertIn("In plain words: the lookup found nothing it can show.", self.CHAT)

    def test_plain_language_flag_is_sent_to_each_chat_endpoint(self):
        self.assertNotIn("plain_language: plainMode.checked", self.CHAT)  # employee chat has no extra tab stop
        self.assertIn('plain_language: plainMode.querySelector("input").checked === true', self.CHAT)
        self.assertIn("answer.plain_summary", self.CHAT)

    def test_record_does_not_call_the_mode_text_a_status_region(self):
        self.assertNotIn('in a `role="status"` region', DOC)


if __name__ == "__main__":
    unittest.main()
