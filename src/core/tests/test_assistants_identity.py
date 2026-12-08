"""Identity fields never carry free text or secret-shaped values (#107, #432)."""

from __future__ import annotations

import re
import unittest
from typing import Any
from unittest import mock

from zava_forward.core import ai_consumption, assistants, diagnostic_logging

TASK: dict[str, Any] = dict(
    capability="c", version="v", case_id="k", source_signature="s", snapshot={}
)
LIMITS = assistants.Limits({})
UNVERIFIED = "unverified-identity"
SECRETS = (
    "sk-SENTINEL0123456789",
    "0123456789abcdef0123456789abcdef",
    "eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0.c2lnbmF0dXJl",
    "AKIAIOSFODNN7EXAMPLE",
    "ghp_abc",
    "github_pat_11ABC",
    "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6",
    "SK-SENTINEL0123456789",
    "line one\nsk-SENTINEL0123456789",
    "Bearer SENTINEL0123456789",
    "raw case text with spaces",
    " leading",
    "tab\tvalue",
)
ACCEPTED = (
    "trusted-proxy",
    "scripted",
    "local-test-double",
    "azure-openai",
    "password",
    "offline-extractive; zero model calls",
    "test",
    "capable",
    "d",
    "standard",
    "test-model",
    "offline-extractive",
    "none",
    "synthetic",
    "m1",
    "m-1",
    "m",
    "live",
    "other-model",
    "model-id",
    "unattested",
    "gpt-4o-2024-08-06",
    "task-fast",
    "risk-model",
    "gpt-4o-mask-v1",
    "gpt-4.1-nano",
    "gpt-4.1-mini",
    "resident-mini",
    "task-summarisation-v1",
    "offline-fixture",
    "m-" * 40,
)


def shaped(**fields: Any) -> dict[str, Any]:
    result = dict(
        outcome="returned",
        source="ai",
        usage=None,
        text=None,
        provider="p",
        deployment="d",
        model="m",
    )
    result.update(fields)
    return assistants.shape_result(TASK, result, LIMITS)[0]


class IdentityFields(unittest.TestCase):
    def test_secret_shaped_values_are_replaced_in_every_field(self) -> None:
        for field in ("provider", "deployment", "model"):
            for value in SECRETS:
                with self.subTest(field=field, value=value):
                    self.assertEqual(shaped(**{field: value})[field], UNVERIFIED)

    def test_accepted_values_are_preserved_byte_for_byte(self) -> None:
        for field in ("provider", "deployment", "model"):
            for value in ACCEPTED:
                with self.subTest(field=field, value=value):
                    self.assertEqual(shaped(**{field: value})[field], value)

    def test_type_and_length_edges(self) -> None:
        class Sub(str):
            pass

        for field in ("provider", "deployment", "model"):
            self.assertIsNone(shaped(**{field: Sub("m")})[field])
            self.assertIsNone(shaped(**{field: 7})[field])
            self.assertIsNone(shaped(**{field: None})[field])
        for field in ("provider", "deployment", "model"):
            self.assertEqual(shaped(**{field: "m-" * 40})[field], "m-" * 40)
            self.assertEqual(shaped(**{field: "m-" * 41})[field], UNVERIFIED)
            self.assertEqual(shaped(**{field: "sk-" + "a" * 200})[field], UNVERIFIED)

    def test_bounded_model_is_the_shared_ledger_boundary(self) -> None:
        self.assertEqual(ai_consumption.bounded_model("sk-SENTINEL0123456789"), UNVERIFIED)
        self.assertEqual(ai_consumption.bounded_model("a\nb"), UNVERIFIED)
        self.assertEqual(ai_consumption.bounded_model("m-1"), "m-1")
        self.assertEqual(ai_consumption.bounded_model("m-" * 41), UNVERIFIED)

    def test_post_back_envelope_is_sanitised(self) -> None:
        raw = dict(
            provider="sk-SENTINEL0123456789",
            deployment="a b",
            model="x\ny",
            outcome="returned",
            source="ai",
        )
        clean = assistants.sanitize_identity(raw)
        self.assertEqual(
            (clean["provider"], clean["deployment"], clean["model"]), (UNVERIFIED,) * 3
        )
        self.assertEqual(raw["provider"], "sk-SENTINEL0123456789")


class RejectionLogging(unittest.TestCase):
    def reject(self, text: str) -> tuple[str, Any]:
        result = dict(outcome="returned", source="ai", usage=None, text=text)
        with self.assertLogs(assistants.LOG, "WARNING") as logs:
            _, output, failure = assistants.shape_result(TASK, result, LIMITS)
        self.assertIsNone(output)
        self.assertIn("malformed", failure)
        return logs.output[0], failure

    def test_rejected_reply_logs_a_closed_reason_without_model_text(self) -> None:
        line, _ = self.reject("sk-SENTINEL0123456789 not json")
        self.assertIn("capability=c reason=not-json", line)
        self.assertNotIn("SENTINEL", line)
        line, _ = self.reject('{"summary": "sk-SENTINEL0123456789"}')
        self.assertIn("reason=expected-summary-findings-and-unknowns", line)
        self.assertNotIn("SENTINEL", line)

    def test_every_rule_reason_survives_log_redaction(self) -> None:
        for rule in assistants.REJECTION_RULES:
            code = re.sub(r"[^a-z0-9]+", "-", rule.lower()).strip("-")
            self.assertEqual(diagnostic_logging._safe_arg(code), code)

    def test_unlisted_value_error_logs_a_fixed_code(self) -> None:
        with mock.patch.object(
            assistants, "validate_output", side_effect=ValueError("x sk-SENTINEL")
        ):
            result = dict(outcome="returned", source="ai", usage=None, text="{}")
            with self.assertLogs(assistants.LOG, "WARNING") as logs:
                assistants.shape_result(TASK, result, LIMITS)
        self.assertIn("reason=value-error", logs.output[0])
        self.assertNotIn("SENTINEL", logs.output[0])


if __name__ == "__main__":
    unittest.main()
