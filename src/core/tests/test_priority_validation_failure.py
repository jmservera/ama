"""A rejected priority model output records a content-free failure class (#2600), synthetic data."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from dataset import DATA
from zava_forward.core.store import Store


class PriorityValidationFailure(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        path = Path(self.tmp.name) / "synthetic.json"
        data = copy.deepcopy(DATA)
        path.write_text(json.dumps(data))
        self.user = data["staff"][0]
        self.store: Any = Store(str(path))  # type: ignore[no-untyped-call]

    def run_with(self, text: str | None) -> dict[str, Any]:
        def fake_run(
            task: str,
            system: str,
            user: str,
            template: str,
            strong: bool = False,
            check: Any = None,
            off: bool = False,
        ) -> dict[str, Any]:
            ok = bool(text) and (check(text) if check else True)
            if ok:
                return dict(text=text, source="ai", model="standard", validated=True, reason=None)
            return dict(
                text=template,
                source="template",
                model="standard",
                validated=False,
                ai_text=text,
                reason="model output failed validation",
            )

        self.store.ai.run = fake_run
        rec: dict[str, Any] = self.store.ai_priority(self.user, n=5)
        return rec

    def test_failure_classes_hold_no_model_text(self) -> None:
        cases = {
            "not json": "not_json",
            json.dumps({"case_id": "x"}): "not_list_of_objects",
            json.dumps([{"case_id": "NOPE", "reason": "r", "cites": ["c"]}]): (
                "unknown_or_duplicate_case"
            ),
            None: "empty_output",
        }
        for text, code in cases.items():
            with self.subTest(code=code):
                rec = self.run_with(text)
                self.assertEqual(rec["validation_failure"], code)
                self.assertNotIn(str(text), json.dumps(rec["validation_failure"]))

    def test_workflow_only_has_no_failure_class(self) -> None:
        rec = self.store.ai_priority(self.user, mode="workflow-only")
        self.assertIsNone(rec["validation_failure"])


if __name__ == "__main__":
    unittest.main()
