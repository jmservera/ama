"""Issue 2708: the per-agent-call record carries counts, hashes and codes, never case text."""

import io
import logging
import unittest
from typing import Any

from zava_forward.core import agent_diagnostics, diagnostic_logging


class FakeSpan:
    def __init__(self, tables: list[str], rows: int) -> None:
        self._tables, self._rows = tables, rows
        self.annotations: dict[str, object] = {}
        self.tables_set: list[str] | None = None

    def table_names(self) -> list[str]:
        return self._tables

    def row_total(self) -> int:
        return self._rows

    def annotate(self, **kw: object) -> None:
        self.annotations.update(kw)

    def tables(self, names: list[str]) -> None:
        self.tables_set = names


QUESTION = "Prepare the assessment for Jane Doe jane.doe@example.org, flat 4, damp in kitchen"


class AgentCallRecordTests(unittest.TestCase):
    def record(self, span: FakeSpan, **kw: object) -> tuple[dict[str, object], str]:
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        logger = logging.getLogger(agent_diagnostics.LOGGER)
        logger.addHandler(handler)
        previous = logger.level
        logger.setLevel(logging.INFO)
        try:
            fields = agent_diagnostics.record(
                skill="assessment-preparation",
                question=QUESTION,
                sources=["ZF-2025-0148/case.status", "ZF-2025-0148/notes.body"],
                outcome="withheld",
                reason="unsupported-number",
                spans=[span],  # type: ignore[list-item]
                **kw,  # type: ignore[arg-type]
            )
        finally:
            logger.removeHandler(handler)
            logger.setLevel(previous)
        return fields, stream.getvalue()

    def test_record_holds_skill_hash_length_tables_rows_outcome_and_reason(self) -> None:
        span = FakeSpan(["cases", "notes"], 7)
        fields, line = self.record(span, model_calls=1)
        self.assertEqual(fields["chars"], len(QUESTION))
        self.assertEqual(fields["tables"], ["cases", "notes"])
        self.assertEqual(fields["rows"], 7)
        self.assertEqual(
            span.annotations["question_hash"], agent_diagnostics.question_hash(QUESTION)
        )
        self.assertEqual(span.annotations["failure_reason"], "unsupported-number")
        self.assertIn("skill=assessment-preparation", line)
        self.assertIn("tables=cases_notes", line)

    def test_hash_ignores_case_and_spacing_but_not_wording(self) -> None:
        self.assertEqual(
            agent_diagnostics.question_hash("A  b"), agent_diagnostics.question_hash("a b")
        )
        self.assertNotEqual(
            agent_diagnostics.question_hash("a b"), agent_diagnostics.question_hash("a c")
        )

    def test_nothing_from_the_question_reaches_the_record_or_the_redacted_line(self) -> None:
        _, line = self.record(FakeSpan(["cases"], 1))
        redacted = diagnostic_logging.safe_text(line)
        for secret in ("Jane", "Doe", "example.org", "kitchen", "flat"):
            self.assertNotIn(secret, line)
            self.assertNotIn(secret, redacted)

    def test_unsafe_values_fall_back_to_closed_defaults(self) -> None:
        fields = agent_diagnostics.record(
            skill="x y", question="q", outcome="A b", reason="Jane Doe"
        )
        self.assertEqual(
            (fields["skill"], fields["outcome"], fields["reason"]), ("general", "unknown", "none")
        )


if __name__ == "__main__":
    unittest.main()


class LegacyTextTaskTests(unittest.TestCase):
    def test_briefing_style_run_records_hash_and_length_but_no_text(self) -> None:
        from telemetry_support import capture_telemetry
        from zava_forward.core import ai as ai_module
        from zava_forward.core import telemetry

        factory: Any = ai_module.Ai
        client = factory()
        prompt = "ZF-1 Jane Doe: Survey, 3 days."
        with capture_telemetry() as captured:
            client.run("briefing", "sys", prompt, "TEMPLATE", off=True)
            (span,) = captured.spans.get_finished_spans()
        attrs = dict(span.attributes or {})
        self.assertEqual(attrs["zf.question.chars"], len(prompt))
        self.assertEqual(attrs["zf.question.sha256"], agent_diagnostics.question_hash(prompt))
        self.assertEqual(attrs["zf.failure.reason"], "template-fallback")
        self.assertNotIn("Jane", str(attrs))
        self.assertNotIn("gen_ai.input.messages", attrs)
        self.assertIsNone(telemetry.current())
