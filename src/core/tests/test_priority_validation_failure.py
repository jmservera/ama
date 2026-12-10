"""A rejected priority model output records a content-free failure class (#2600), synthetic data."""

import copy
import json
import tempfile
import unicodedata
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from dataset import DATA
from telemetry_support import capture_telemetry
from zava_forward.core import ai_tasks, projection, telemetry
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

    def test_normalization_memo_is_exact_and_phase_local(self) -> None:
        values = [None, "", "  Ａ\u200bＢＣ\tStraße  ", "İ", "a  b", 42]
        expected = [projection.normalize_visibility_text(value) for value in values]
        original = unicodedata.normalize
        with patch.object(unicodedata, "normalize", wraps=original) as normalize:
            with projection.visibility_text_memo():
                for _ in range(3):
                    self.assertEqual(
                        [projection.normalize_visibility_text(value) for value in values], expected
                    )
                self.assertEqual(normalize.call_count, len(values) - 1)
            projection.normalize_visibility_text(values[2])
            self.assertEqual(normalize.call_count, len(values))

    def test_normalization_memo_restores_outer_context_after_failure(self) -> None:
        original = unicodedata.normalize
        with patch.object(unicodedata, "normalize", wraps=original) as normalize:
            with projection.visibility_text_memo():
                projection.normalize_visibility_text("SYN")
                with self.assertRaisesRegex(RuntimeError, "SYN failure"):
                    with projection.visibility_text_memo():
                        projection.normalize_visibility_text("SYN")
                        raise RuntimeError("SYN failure")
                projection.normalize_visibility_text("SYN")
                self.assertEqual(normalize.call_count, 2)
            projection.normalize_visibility_text("SYN")
            self.assertEqual(normalize.call_count, 3)

    def test_metadata_memo_reuses_analysis_without_caching_mutable_case_values(self) -> None:
        raw: dict[str, Any] = {
            "notes": ["SYN private alpha"] * 100,
            "funding": {"draft": "SYN generated text"},
            "documents": [{"summary": "SYN generated summary", "title": "SYN visible title"}],
        }
        expected = projection._collect_case_strings(raw)
        with (
            patch.object(
                projection, "_skip_ai_generated_path", wraps=projection._skip_ai_generated_path
            ) as skip,
            patch.object(
                projection, "_is_high_sensitivity_path", wraps=projection._is_high_sensitivity_path
            ) as sensitive,
            patch.object(
                projection,
                "_is_generic_reference_phrase",
                wraps=projection._is_generic_reference_phrase,
            ) as reference,
        ):
            with projection.visibility_text_memo():
                for _ in range(3):
                    self.assertEqual(projection._collect_case_strings(raw), expected)
                    self.assertIn("syn private alpha", projection.withheld_case_values(raw, {}))
                self.assertLess(skip.call_count, 20)
                self.assertLess(sensitive.call_count, 5)
                self.assertLess(reference.call_count, 5)
                raw["notes"].append("SYN private beta")
                self.assertIn("syn private beta", projection.withheld_case_values(raw, {}))
            before = skip.call_count
            with projection.visibility_text_memo():
                projection._collect_case_strings(raw)
            self.assertGreater(skip.call_count, before)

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

    def test_resolving_citation_metadata_does_not_match_an_unrelated_note(self) -> None:
        for value in ("Resident decision", "Open safety issues"):
            self.store.cases["ZF-5"]["contacts"].append(
                dict(at="2026-12-01T10:00:00", channel="Phone", outcome=value)
            )
        cites = [
            label
            for label in ai_tasks.source_labels(self.store.cases["ZF-4"], True)
            if label.startswith(("Resident decision:", "Open safety issues:"))
        ]
        reply = json.dumps([dict(case_id="ZF-4", reason="Safety needs attention.", cites=cites)])

        rec = self.run_with(reply)

        self.assertEqual(rec["source"], "ai")
        self.assertTrue(rec["validated"])
        self.assertEqual(rec["items"][0]["cites"], cites)
        self.assertIsNone(rec["validation_failure"])
        self.assertIsNone(rec["validation_failure_part"])

    def test_actual_withheld_reason_and_resolving_citation_still_fail(self) -> None:
        canary = "SYNTH-PRIVATE-CANARY"
        self.store.cases["ZF-4"]["finance"] = dict(note=canary)
        original = ai_tasks.source_labels

        def labels(case: Any, reason_ok: bool = False) -> list[str]:
            return list(original(case, reason_ok)) + [f"Document: {canary}"]

        for part in ("reason", "citation"):
            with self.subTest(part=part), patch.object(ai_tasks, "source_labels", new=labels):
                reply = json.dumps(
                    [
                        dict(
                            case_id="ZF-4",
                            reason=f"Review {canary}." if part == "reason" else "Review safety.",
                            cites=[f"Document: {canary}"]
                            if part == "citation"
                            else ["Open safety issues: 1"],
                        )
                    ]
                )
                rec = self.run_with(reply)
                self.assertEqual(rec["source"], "template")
                self.assertEqual(rec["validation_failure"], "withheld_value")
                self.assertEqual(rec["validation_failure_part"], part)
                self.assertNotIn(canary, json.dumps(rec))
                saved = json.loads(Path(self.store.live_path).read_text())
                self.assertEqual(saved["recommendations"][-1]["validation_failure_part"], part)

    def test_unresolved_or_dynamic_citation_metadata_is_still_screened(self) -> None:
        for citation, sources, withheld in (
            ("Resident decision: Not recorded", ["Open safety issues: 1"], "resident decision"),
            (
                "Contact SYNTH-PRIVATE: Completed",
                ["Contact SYNTH-PRIVATE: Completed"],
                "synth-private",
            ),
        ):
            with self.subTest(citation=citation):
                content = ai_tasks.priority_citation_content(citation, sources)
                self.assertTrue(projection.contains_withheld_value(content, [withheld]))

    def test_publication_rechecks_citation_visibility_for_current_role(self) -> None:
        canary = "SYNTH-ADJUSTMENT-CANARY"
        self.store.cases["ZF-4"]["resident"]["adjustment"] = canary
        reply = json.dumps(
            [
                dict(
                    case_id="ZF-4",
                    reason="Safety needs attention.",
                    cites=["Open safety issues: 1", f"Extra support: {canary}"],
                )
            ]
        )
        rec = self.run_with(reply)
        self.assertEqual(rec["source"], "ai")
        self.assertIn(f"Extra support: {canary}", rec["items"][0]["cites"])

        self.user["role"] = "Retrofit Coordinator"
        refreshed = self.store.latest_priority(self.user)

        self.assertEqual(refreshed["items"][0]["cites"], ["Open safety issues: 1"])
        self.assertNotIn(canary, json.dumps(refreshed))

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
