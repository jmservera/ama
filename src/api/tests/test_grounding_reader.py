# ruff: noqa: E501
"""Grounding document reader: safe Markdown rendering rules and cited-passage matching (issue #2693)."""

import json
import re
import subprocess
import unittest
from pathlib import Path
from typing import Any

WEB = Path(__file__).resolve().parents[1] / "src" / "zava_forward" / "api" / "web"
SOURCE = (WEB / "grounding-reader.js").read_text()


def run_node(expression: str) -> Any:
    script = f"const g = require({json.dumps(str(WEB / 'grounding-reader.js'))}); console.log(JSON.stringify({expression}));"
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


class ReaderRenderingTests(unittest.TestCase):
    def test_source_text_never_reaches_the_page_as_markup(self) -> None:
        for banned in (
            "innerHTML",
            "outerHTML",
            "insertAdjacentHTML",
            "document.write",
            "eval(",
            "new Function",
            "DOMParser",
        ):
            self.assertNotIn(banned, SOURCE)
        for tag in (
            "script",
            "form",
            "img",
            "iframe",
            "video",
            "audio",
            "object",
            "embed",
            "input",
        ):
            self.assertNotRegex(SOURCE, rf'el\("{tag}"')

    def test_only_provision_references_open_the_reader(self) -> None:
        out = run_node(
            '[g.referenceId("reference/pas-2035-bsi-overview@v1#0003"), g.referenceId("reference/status"), g.referenceId("case/1"), g.referenceId("reference/x@v1#3")]'
        )
        self.assertEqual(out, ["pas-2035-bsi-overview@v1#0003", None, None, None])

    def test_ordinals_wider_than_four_digits_still_open(self) -> None:
        out = run_node('[g.referenceId("reference/uk-gdpr-current-text@v2#12345")]')
        self.assertEqual(out, ["uk-gdpr-current-text@v2#12345"])

    def test_every_grounded_reference_id_opens_the_reader(self) -> None:
        import tempfile

        from zava_forward.core import reference_grounding as rg
        from zava_forward.core.lawstore import LawStore

        root = Path(__file__).resolve().parents[3] / "docs" / "reference" / "regulatory"
        with tempfile.TemporaryDirectory() as tmp:
            store = LawStore(db_path=f"{tmp}/law.db", blob_dir=f"{tmp}/blobs")
            store.seed(root)
            grounding = rg.ReferenceGrounding(store)
            keys = [
                key
                for capability in rg.TOPICS
                for key in rg.citation_sources(grounding(capability, ""))
                if key != "reference/status"
            ]
        self.assertGreaterEqual(len({k.partition("@v")[0] for k in keys}), 6)
        self.assertEqual(
            run_node(f"{json.dumps(keys)}.map(k => g.referenceId(k))"),
            [k.removeprefix("reference/") for k in keys],
        )

    def test_regulatory_lookup_and_alert_sources_offer_the_reader(self) -> None:
        chat = (WEB / "chat.js").read_text()
        body = chat[
            chat.index("function regulatorySources") : chat.index("function regulatoryAlertsPanel")
        ]
        self.assertIn("GroundingReader?.button(`reference/${source.id}`)", body)

    def test_links_must_be_https_on_allowed_hosts_without_credentials(self) -> None:
        urls = [
            "https://www.gov.uk/guidance/x",
            "http://www.gov.uk/x",
            "javascript:alert(1)",
            "data:text/html,<script>1</script>",
            "https://evil.example/x",
            "https://www.gov.uk@evil.example/x",
            "https://user:pw@www.gov.uk/x",
        ]
        safe = run_node(f"{json.dumps(urls)}.map((u) => g.safeUrl(u))")
        self.assertEqual(
            safe, ["https://www.gov.uk/guidance/x", None, None, None, None, None, None]
        )

    def test_unsafe_link_images_and_html_stay_readable_text(self) -> None:
        inline = run_node(
            'g.parseInline("[go](javascript:alert(1)) ![pic](https://www.gov.uk/a.png) <script>x()</script> **bold** `code`")'
        )
        self.assertFalse([p for p in inline if p["t"] == "link"])
        text = "".join(p.get("v", "") for p in inline if p["t"] == "text")
        self.assertIn("go (javascript:alert(1))", text)
        self.assertIn("pic", text)
        self.assertIn("<script>x()</script>", text)
        self.assertEqual(
            [p["t"] for p in inline if p["t"] in ("strong", "code")], ["strong", "code"]
        )
        ok = run_node('g.parseInline("[guide](https://www.gov.uk/guidance/x)")')
        self.assertEqual(ok[0]["t"], "link")

    def test_blocks_keep_source_lines_for_frontmatter_code_tables_and_lists(self) -> None:
        md = "---\ntitle: T\n---\n# A\n\ntext one\ntext two\n\n- one\n  - nested\n- two\n\n| h1 | h2 |\n| --- | --- |\n| a | b |\n\n```\n# not a heading\n```\n\n> quote\n"
        blocks = run_node(f"g.parseBlocks({json.dumps(md)}).map((b) => [b.type, b.start, b.end])")
        self.assertEqual(
            blocks,
            [
                ["frontmatter", 0, 2],
                ["heading", 3, 3],
                ["paragraph", 5, 6],
                ["list", 8, 10],
                ["table", 12, 14],
                ["code", 16, 18],
                ["quote", 20, 20],
            ],
        )

    def test_cited_passage_is_marked_only_when_it_matches_whole_blocks(self) -> None:
        md = "intro\n\n# A\n\nbody a\n\n## B\n\nbody b\n"
        good = run_node(
            f'g.matchCited(g.parseBlocks({json.dumps(md)}), {{heading_path: "A", start_line: 2, end_line: 5}})'
        )
        self.assertTrue(good["ok"])
        self.assertEqual((good["first"], good["last"]), (1, 2))
        self.assertFalse(run_node(f"g.matchCited(g.parseBlocks({json.dumps(md)}), null)")["ok"])
        wrong_start = run_node(
            f'g.matchCited(g.parseBlocks({json.dumps(md)}), {{heading_path: "A", start_line: 3, end_line: 5}})'
        )
        self.assertFalse(wrong_start["ok"])

    def test_heading_inside_a_code_fence_is_not_marked_as_a_guess(self) -> None:
        md = "# A\n\n```\n# fake\ntext\n```\n"
        mid = run_node(
            f'g.matchCited(g.parseBlocks({json.dumps(md)}), {{heading_path: "A > fake", start_line: 3, end_line: 4}})'
        )
        self.assertFalse(mid["ok"])
        self.assertIn("starts inside another block", mid["reason"])

    def test_copy_text_carries_source_details_and_limits_without_markup(self) -> None:
        doc = {
            "title": "T",
            "version": 2,
            "id": "s@v2#0001",
            "effective": None,
            "retrieved": "2026-10-15",
            "completeness": "partial",
            "review_status": "not_reviewed",
            "content_hash": "abc",
            "caveats": ["Partial source."],
            "notice": "Reference copies only.",
            "text": "# Heading\n\nBody",
        }
        out = run_node(f"g.copyText({json.dumps(doc)})")
        for fragment in (
            "Saved version: 2",
            "Reference: s@v2#0001",
            "Effective: not recorded",
            "Caveat: Partial source.",
            "Notice: Reference copies only.",
            "# Heading\n\nBody",
        ):
            self.assertIn(fragment, out)
        self.assertNotRegex(out, re.compile(r"<[a-z]+", re.I))

    def test_reader_uses_a_native_modal_with_text_close_and_escape(self) -> None:
        for needle in (
            '"dialog"',
            "showModal()",
            '"Close"',
            'event.key === "Escape"',
            "Copy document",
            "Return to cited passage",
            "sequence",
        ):
            self.assertIn(needle, SOURCE)
        self.assertNotRegex((WEB / "grounding-reader.css").read_text(), r"position:\s*fixed")


if __name__ == "__main__":
    unittest.main()
