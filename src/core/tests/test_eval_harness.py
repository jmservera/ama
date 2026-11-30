"""Frozen evaluation harness: schema, deterministic offline runner, version invalidation (#2312)."""

from __future__ import annotations

import copy
import json
import socket
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from zava_forward.core import eval_harness

EXAMPLE = Path(__file__).resolve().parents[1] / "evals" / "synthetic_eval_manifest.json"
ALL_RIGHT = {"SYN-001": "pass", "SYN-002": "pass", "SYN-003": "fail", "SYN-004": "pass"}


def _manifest() -> dict[str, Any]:
    manifest: dict[str, Any] = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    return manifest


class EvalHarnessTests(unittest.TestCase):
    def test_checked_in_example_is_valid(self) -> None:
        self.assertEqual(eval_harness.validate_manifest(_manifest()), [])

    def test_schema_rejects_bad_manifests(self) -> None:
        bad: list[dict[str, Any]] = []
        for index in range(4):
            manifest = _manifest()
            if index == 0:
                del manifest["versions"]["policy"]
            elif index == 1:
                manifest["approval_status"] = "approved"
            elif index == 2:
                manifest["held_out_split"].append("NOPE")
            else:
                manifest["thresholds"]["min_pass_rate"] = 2
            bad.append(manifest)
        for manifest in bad:
            self.assertTrue(eval_harness.validate_manifest(manifest))

    def test_runner_is_deterministic_and_offline(self) -> None:
        manifest = _manifest()
        with mock.patch.object(socket, "socket", side_effect=AssertionError("network")):
            first = eval_harness.run_evaluation(manifest, ALL_RIGHT)
            second = eval_harness.run_evaluation(manifest, dict(reversed(list(ALL_RIGHT.items()))))
        self.assertEqual(first, second)
        self.assertTrue(first["overall_pass"])
        self.assertEqual(first["approval_status"], "unapproved")

    def test_reports_threshold_and_critical_failure(self) -> None:
        observed = dict(ALL_RIGHT, **{"SYN-003": "pass"})
        result = eval_harness.run_evaluation(_manifest(), observed)
        by_name = {item["name"]: item for item in result["threshold_results"]}
        self.assertTrue(by_name["min_pass_rate"]["passed"])
        self.assertFalse(by_name["max_critical_errors"]["passed"])
        self.assertTrue(result["critical_error_results"][0]["triggered"])
        self.assertFalse(result["overall_pass"])
        low = eval_harness.run_evaluation(_manifest(), dict(observed, **{"SYN-001": "fail"}))
        low_rate = next(i for i in low["threshold_results"] if i["name"] == "min_pass_rate")
        self.assertFalse(low_rate["passed"])

    def test_missing_observation_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            eval_harness.run_evaluation(_manifest(), {"SYN-001": "pass"})

    def test_changing_any_frozen_version_invalidates_result(self) -> None:
        manifest = _manifest()
        result = eval_harness.run_evaluation(manifest, ALL_RIGHT)
        self.assertEqual(eval_harness.verify_result(result, manifest), [])
        for key in eval_harness.VERSION_KEYS:
            changed = copy.deepcopy(manifest)
            changed["versions"][key] += "-next"
            reasons = eval_harness.verify_result(result, changed)
            self.assertIn(f"frozen version changed: {key}", reasons)
            self.assertIn("manifest digest changed", reasons)
        edited = copy.deepcopy(manifest)
        edited["thresholds"]["min_pass_rate"] = 0.1
        self.assertTrue(eval_harness.verify_result(result, edited))


if __name__ == "__main__":
    unittest.main()
