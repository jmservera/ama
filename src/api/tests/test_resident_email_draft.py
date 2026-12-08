"""Issue #2771: case-grounded resident email draft and the Send Email compose link."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import release_support
from zava_forward.core.store import Store

import test_mvp

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "src" / "api" / "src" / "zava_forward" / "api" / "web"
APP = (WEB / "app.js").read_text()


class GroundedDraftTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        path = Path(self.tmp.name) / "zavaforward.json"
        path.write_text(json.dumps(test_mvp.DATA))
        self.store = Store(
            str(path),
            str(Path(self.tmp.name) / "live.json"),
            str(Path(self.tmp.name) / "audit.jsonl"),
        )
        self.sam = test_mvp.DATA["staff"][0]
        self.prompts: list[str] = []
        self.store.ai.endpoint = "http://scripted-model.invalid"

        def chat(*a: object, **k: object) -> str:
            self.prompts.append(json.dumps([a, k], default=str))
            return "Dear Pat. [[Stage: Contacting resident]]"

        self.store.ai._chat = chat
        release_support.install(self.store)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_template_draft_names_the_three_case_grounded_parts(self) -> None:
        out = self.store.ai_run(self.sam, "ZF-1", "message", mode="workflow")
        case = self.store.cases["ZF-1"]
        self.assertEqual(out["source"], "template")
        for heading in (
            "What we need to do",
            "What you may need to give us",
            "What the contractor or reviewer will need ready",
        ):
            self.assertIn(heading, out["text"])
        self.assertIn(case["stage"], out["text"])
        self.assertIn(case["home"]["address"], out["text"])
        self.assertIn("Document needed:", out["text"])
        self.assertIn(case["owner"], out["text"])

    def test_model_prompt_carries_needs_but_never_the_resident_contact_details(self) -> None:
        self.store.ai_run(self.sam, "ZF-1", "message")
        self.assertTrue(self.prompts)
        prompt = self.prompts[-1]
        self.assertIn("What the contractor or reviewer will need ready", prompt)
        self.assertIn("none left out", prompt)
        resident = self.store.cases["ZF-1"]["resident"]
        for key in ("email", "phone"):
            if resident.get(key):
                self.assertNotIn(resident[key], prompt)

    def test_representative_case_keeps_the_staff_only_fallback(self) -> None:
        case = self.store.cases["ZF-1"]
        case["resident"]["representative"] = dict(name="Sam", relationship="Carer", phone="0")
        out = self.store.ai_run(self.sam, "ZF-1", "message", mode="workflow")
        self.assertTrue(out["text"].startswith("Staff proposal only."))
        self.assertNotIn("What we need to do", out["text"])

    def test_plain_visit_template_is_unchanged(self) -> None:
        text = self.store.draft("ZF-1", "visit", user=self.sam)["text"]
        self.assertIn("We would like to arrange a visit", text)


class SendEmailControlTests(unittest.TestCase):
    @staticmethod
    def fn(name: str) -> str:
        found = re.search(rf"function {name}.*?\n}}\n", APP, re.S)
        assert found is not None
        return found.group(0)

    def test_link_is_built_client_side_with_encoded_fields_and_opened_with_noopener(self) -> None:
        self.assertIn(
            'const OUTLOOK_COMPOSE = "https://outlook.cloud.microsoft.com/mail/deeplink/compose";',
            APP,
        )
        build = self.fn("outlookComposeUrl")
        for field in ("to", "subject", "body"):
            self.assertIn(f'["{field}",', build)
        self.assertIn("encodeURIComponent(v)", build)
        self.assertIn('window.open(url, "_blank", "noopener,noreferrer")', APP)

    def test_button_is_a_labelled_native_button_with_a_polite_status_and_no_send_route(
        self,
    ) -> None:
        controls = self.fn("emailDraftControls")
        self.assertIn('h("button", { type: "button"', controls)
        self.assertIn('"Send Email"', controls)
        self.assertIn('role: "status", "aria-live": "polite"', controls)
        self.assertIn("Nothing is sent until you press Send there", controls)
        self.assertNotIn("api(", controls)
        self.assertNotIn("fetch(", controls)

    def test_button_is_offered_on_the_ai_message_draft_and_the_plain_templates(self) -> None:
        self.assertIn('task === "message" && emailDraftControls(c, () => ta.value)', APP)
        self.assertIn("emailDraftControls(c, () => tpl.value)", APP)

    def test_url_length_guard_exists(self) -> None:
        self.assertIn("url.length > OUTLOOK_URL_LIMIT", APP)

    @unittest.skipUnless(shutil.which("node"), "node is required to run the link builder")
    def test_compose_link_executes_with_encoded_fields_and_omits_an_empty_to(self) -> None:
        const = re.search(r"const OUTLOOK_COMPOSE = .*?;\n", APP)
        assert const is not None
        script = (
            const.group(0)
            + self.fn("outlookComposeUrl")
            + 'const body = "Hi & bye?\\n#1 ü";'
            + 'console.log(JSON.stringify([outlookComposeUrl("a@b.example", "S & T", body),'
            + 'outlookComposeUrl("", "S", "B")]));'
        )
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        with_to, without_to = json.loads(out.stdout)
        base = "https://outlook.cloud.microsoft.com/mail/deeplink/compose?"
        self.assertEqual(
            with_to,
            base + "to=a%40b.example&subject=S%20%26%20T&body=Hi%20%26%20bye%3F%0A%231%20%C3%BC",
        )
        self.assertEqual(without_to, base + "subject=S&body=B")


if __name__ == "__main__":
    unittest.main()
