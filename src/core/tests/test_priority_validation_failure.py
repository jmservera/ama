"""A rejected priority model output records a content-free failure class (#2600), synthetic data."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from dataset import DATA
from telemetry_support import capture_telemetry
from zava_forward.core import projection, telemetry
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

    def test_prompt_lists_citable_labels_and_copied_labels_validate(self) -> None:
        prompts: list[str] = []
        first: dict[str, Any] = {}

        def fake_run(
            task: str,
            system: str,
            user: str,
            template: str,
            strong: bool = False,
            check: Any = None,
            off: bool = False,
        ) -> dict[str, Any]:
            prompts.append(user)
            block = user.split("Citable facts per case.", 1)[1].split("\n")
            rows = [ln.split(": ", 1) for ln in block if ln.startswith("ZF-")][:5]
            reply = json.dumps(
                [dict(case_id=c, reason="Waiting.", cites=[lab.split("; ")[0]]) for c, lab in rows]
            )
            first["ok"] = check(reply) if check else None
            return dict(text=reply, source="ai", model="standard", validated=True, reason=None)

        self.store.ai.run = fake_run
        rec: dict[str, Any] = self.store.ai_priority(self.user, n=5)
        self.assertIn("Stage: ", prompts[0].split("Citable facts per case.", 1)[1])
        self.assertTrue(first["ok"])
        self.assertIsNone(rec["validation_failure"])

    def test_workflow_only_has_no_failure_class(self) -> None:
        rec = self.store.ai_priority(self.user, mode="workflow-only")
        self.assertIsNone(rec["validation_failure"])

    def test_priority_reuses_screening_within_each_phase(self) -> None:
        events: list[str] = []
        scan = projection._out_of_scope_values
        run = self.store.ai.run

        def record_scan(*args: Any, **kwargs: Any) -> Any:
            events.append("screen")
            return scan(*args, **kwargs)

        def record_run(*args: Any, **kwargs: Any) -> Any:
            events.append("model phase")
            return run(*args, **kwargs)

        with (
            patch.object(projection, "_out_of_scope_values", side_effect=record_scan),
            patch.object(self.store.ai, "run", side_effect=record_run),
        ):
            rec = self.store.ai_priority(self.user, mode="workflow-only")

        self.assertGreater(len(rec["items"]), 1)
        self.assertEqual(events, ["screen", "model phase", "screen"])
        self.assertTrue(all(item["cites"] for item in rec["items"]))

    def test_priority_trace_separates_preparation_and_publication(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("http.server", method="POST"):
                self.store.ai_priority(self.user, mode="workflow-only")
            spans = {span.name: span for span in captured.spans.get_finished_spans()}

        root = spans["POST"]
        prepare = spans["stage priority.prepare"]
        preflight = spans["stage priority.preflight"]
        agent = spans["invoke_agent priority"]
        publish = spans["stage priority.publish"]
        for span in (prepare, preflight, agent, publish):
            self.assertEqual(span.parent, root.context)
        for stage, parent in (
            ("priority.prepare.visibility", prepare),
            ("priority.publish.view", publish),
        ):
            span = spans[f"stage {stage}"]
            self.assertEqual(span.parent, parent.context)
        for stage in (
            "priority.prepare",
            "priority.prepare.visibility",
            "priority.preflight",
            "priority.publish",
            "priority.publish.view",
        ):
            self.assertEqual(dict(spans[f"stage {stage}"].attributes or {}), {"zf.stage": stage})
        for before, after in ((prepare, preflight), (preflight, agent), (agent, publish)):
            end, start = before.end_time, after.start_time
            assert end is not None and start is not None
            self.assertLessEqual(end, start)


if __name__ == "__main__":
    unittest.main()
