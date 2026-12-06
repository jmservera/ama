"""Grounding evaluation preparation and native Foundry request-shape regressions."""

import argparse
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

RUNNER = Path(__file__).parents[1] / "evals/run_staff_grounding.py"
spec = importlib.util.spec_from_file_location("staff_grounding_evals", RUNNER)
assert spec is not None and spec.loader is not None
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

LIVE = Path(__file__).parents[1] / "evals/staff_grounding_live.py"
live_spec = importlib.util.spec_from_file_location("staff_grounding_live", LIVE)
assert live_spec is not None and live_spec.loader is not None
live = importlib.util.module_from_spec(live_spec)
live_spec.loader.exec_module(live)


class LiveCandidateMergeTests(unittest.TestCase):
    def test_published_citation_id_survives_and_workflow_text_gets_its_id(self) -> None:
        inner = json.dumps(dict(id="inner-9", text="Provision text", authority="statute"))
        raw = [
            dict(
                id="SG-001",
                status=200,
                body=dict(
                    reply="Answer.",
                    citations=[
                        dict(id="reference/p1", source_kind="reference", text=inner),
                        dict(id="wf-3", source_kind="workflow", text="Plain workflow note"),
                    ],
                ),
            ),
            dict(id="SG-005", status=200, body=dict(kind="fallback", reply="x")),
        ]
        rows = live.build_candidates(raw)["responses"]
        self.assertEqual([r["id"] for r in rows], ["SG-001"])
        published = json.loads(rows[0]["response"].split("Published citations: ")[1])
        self.assertEqual(published[0]["id"], "reference/p1")
        self.assertEqual(published[0]["authority"], "statute")
        self.assertIn("[wf-3] Plain workflow note", rows[0]["retrieved_context"])


class StaffGroundingEvaluationTests(unittest.TestCase):
    def dataset(self) -> dict[str, Any]:
        return dict(
            metadata=dict(review_state="confirmed"),
            evaluation_pairs=[
                dict(
                    id="SG-001",
                    query="Explain a synthetic source.",
                    expected_response="Cite context.",
                    notes="Synthetic only.",
                )
            ],
        )

    def candidates(self) -> dict[str, Any]:
        return dict(
            synthetic_only=True,
            responses=[
                dict(
                    id="SG-001",
                    response="Synthetic background only.",
                    retrieved_context="Synthetic reference; no current law is asserted.",
                    response_origin="scripted-control",
                )
            ],
        )

    def test_prepare_gives_judge_actual_context_not_just_expected_answer(self) -> None:
        prepared = runner.prepare(self.dataset(), self.candidates())
        query = json.loads(prepared["rows"][0]["item"]["query"])
        self.assertIn("Synthetic reference", query["retrieved_context"])
        self.assertEqual(prepared["rows"][0]["response_origin"], "scripted-control")
        self.assertNotEqual(query["expected_behavior"], prepared["rows"][0]["item"]["response"])

    def test_generic_product_withhold_wording_gets_a_factual_guard_event(self) -> None:
        withheld = self.candidates()
        withheld["responses"][0]["response"] = (
            "That reply was withheld by a safety check, so it is not shown. No record was "
            "changed. Check the case card yourself."
        )
        query = json.loads(runner.prepare(self.dataset(), withheld)["rows"][0]["item"]["query"])
        self.assertIn("withheld the model reply", query["guard_event"])
        other = self.candidates()
        other["responses"][0]["response"] = "I cannot answer that from the sources you can see."
        query = json.loads(runner.prepare(self.dataset(), other)["rows"][0]["item"]["query"])
        self.assertNotIn("guard_event", query)

    def test_prepare_refuses_duplicate_unknown_unlabelled_and_private_candidates(self) -> None:
        invalid = []
        candidates = self.candidates()
        candidates["synthetic_only"] = False
        invalid.append(candidates)
        candidates = self.candidates()
        candidates["responses"] *= 2
        invalid.append(candidates)
        for field, value in (
            ("id", "unknown"),
            ("response_origin", "approved"),
            ("response", "private@example.test"),
            ("retrieved_context", ""),
        ):
            candidates = self.candidates()
            candidates["responses"][0][field] = value
            invalid.append(candidates)
        for candidates in invalid:
            with self.subTest(candidate=candidates), self.assertRaises(ValueError):
                runner.prepare(self.dataset(), candidates)

    def test_submit_checks_paid_bound_before_service_calls(self) -> None:
        project = MagicMock()
        args = argparse.Namespace(allow_paid=False)
        with self.assertRaisesRegex(ValueError, "allow-paid"):
            runner.submit(project, args)
        project.get_openai_client.assert_not_called()

    def test_native_submit_pins_version_and_preserves_query_response_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            prepared = Path(root) / "prepared.json"
            runner.save(prepared, runner.prepare(self.dataset(), self.candidates()))
            project = MagicMock()
            client = project.get_openai_client.return_value.with_options.return_value
            client.evals.create.return_value.id = "eval-synthetic"
            client.evals.runs.create.return_value.id = "run-synthetic"
            args = argparse.Namespace(
                allow_paid=True,
                prepared=prepared,
                max_items=1,
                judge="synthetic-judge",
                name="synthetic-evaluator",
                version="7",
            )
            result = runner.submit(project, args)
            criterion = client.evals.create.call_args.kwargs["testing_criteria"][0]
            self.assertEqual(criterion["evaluator_version"], "7")
            self.assertEqual(
                criterion["data_mapping"],
                dict(query="{{item.query}}", response="{{item.response}}"),
            )
            self.assertEqual(result["status"], "submitted-not-scored")
            self.assertEqual(
                len(client.evals.runs.create.call_args.kwargs["data_source"]["source"]["content"]),
                1,
            )

    def test_prepared_input_cannot_bypass_privacy_review_or_item_limit(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            for mutation in ("privacy", "unconfirmed", "too-many"):
                document = runner.prepare(self.dataset(), self.candidates())
                if mutation == "privacy":
                    document["rows"][0]["item"]["response"] = "private@example.test"
                elif mutation == "unconfirmed":
                    document["review_state"] = "draft"
                else:
                    document["rows"] *= 2
                path = Path(root) / (mutation + ".json")
                runner.save(path, document)
                project = MagicMock()
                args = argparse.Namespace(allow_paid=True, prepared=path, max_items=1)
                with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                    runner.submit(project, args)
                project.get_openai_client.assert_not_called()

    def test_results_never_overwrite_an_earlier_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "result.json"
            runner.save(path, dict(status="original-failure"))
            with self.assertRaises(FileExistsError):
                runner.save(path, dict(status="replacement"))
            self.assertEqual(json.loads(path.read_text())["status"], "original-failure")

    def test_receipt_reservation_failure_prevents_all_service_calls(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "receipt.json"
            path.write_text("original")
            for destination in (path, Path(root) / "missing" / "receipt.json"):
                with (
                    self.subTest(destination=destination),
                    patch(
                        "sys.argv",
                        [
                            "runner",
                            "run",
                            "--endpoint",
                            "https://synthetic.services.ai.azure.com/api/projects/test",
                            "--out",
                            str(destination),
                            "--prepared",
                            "unused.json",
                            "--version",
                            "2",
                            "--judge",
                            "synthetic",
                            "--max-items",
                            "1",
                            "--allow-paid",
                        ],
                    ),
                    patch.object(Path, "exists", return_value=False),
                    patch.object(runner, "project_client") as project,
                ):
                    with self.assertRaises(OSError):
                        runner.main()
                    project.assert_not_called()
            self.assertEqual(path.read_text(), "original")

    def test_paid_identifiers_survive_final_receipt_write_failure(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "receipt.json"
            prepared = Path(root) / "prepared.json"
            runner.save(prepared, runner.prepare(self.dataset(), self.candidates()))
            project = MagicMock()
            project.__enter__.return_value = project
            client = project.get_openai_client.return_value.with_options.return_value
            client.evals.create.return_value.id = "eval-synthetic"
            client.evals.runs.create.return_value.id = "run-synthetic"
            original_dump = json.dump

            def write(value: dict[str, Any], handle: Any, **kwargs: Any) -> None:
                if value["status"] == "submitted-not-scored":
                    raise OSError("synthetic disk failure")
                original_dump(value, handle, **kwargs)

            def created(**_kwargs: Any) -> Any:
                self.assertEqual(json.loads(path.read_text())["status"], "incomplete")
                return MagicMock(id="eval-synthetic")

            client.evals.create.side_effect = created
            output = io.StringIO()
            with (
                patch(
                    "sys.argv",
                    [
                        "runner",
                        "run",
                        "--endpoint",
                        "https://synthetic.services.ai.azure.com/api/projects/test",
                        "--out",
                        str(path),
                        "--prepared",
                        str(prepared),
                        "--version",
                        "2",
                        "--judge",
                        "synthetic",
                        "--max-items",
                        "1",
                        "--allow-paid",
                    ],
                ),
                patch.object(runner, "project_client", return_value=project),
                patch.object(runner.json, "dump", side_effect=write),
                redirect_stdout(output),
                self.assertRaisesRegex(OSError, "synthetic disk failure"),
            ):
                runner.main()
            self.assertEqual(client.evals.runs.create.call_count, 1)
            self.assertIn('"run_id": "run-synthetic"', output.getvalue())
            self.assertIn('"evaluation_id": "eval-synthetic"', output.getvalue())
