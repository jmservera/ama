"""Privacy, propagation and configuration contracts on real OTel SDK output."""

import contextvars
import json
import os
import threading
import unittest
from unittest.mock import patch

from opentelemetry import trace
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace.export import SpanExportResult
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from telemetry_support import capture_telemetry
from zava_forward.core import telemetry

CANARY = "resident=private@example.invalid prompt=PRIVATE_PAYLOAD"


class TelemetryTests(unittest.TestCase):
    def test_failure_detail_names_only_a_safe_finance_hold_code(self) -> None:
        self.assertEqual(
            telemetry.failure_detail("financial-held", "liability-unknown"),
            "ProposalFailed:financial-held:liability-unknown",
        )
        self.assertEqual(
            telemetry.failure_detail("financial-held", "Raw Error: secret"),
            "ProposalFailed:financial-held:unknown",
        )
        self.assertEqual(
            telemetry.failure_detail("timeout", "liability-unknown"), "ProposalFailed:timeout"
        )

    def test_default_off_has_no_spans_or_context(self) -> None:
        with patch.dict(os.environ, {}, clear=True), patch.object(telemetry, "_runtime", None):
            telemetry.initialize("zava-forward-api")
            with telemetry.operation("chat") as observation:
                observation.usage(1, 2)
                observation.http_status(503)
                observation.fail("timeout")
                self.assertIsNone(telemetry.carrier())
                self.assertEqual(telemetry.correlation(), {})
            self.assertIsNone(telemetry._runtime)

    def test_configuration_rejects_bad_values_without_echoing_them(self) -> None:
        base = {"ZF_OTEL_ENDPOINT": "http://localhost:4318"}
        cases = [
            {"ZF_OTEL_ENDPOINT": ""},
            {"ZF_OTEL_ENDPOINT": "http://external.example.invalid"},
            {"ZF_OTEL_ENDPOINT": "https://private:secret@example.invalid"},
            {"ZF_OTEL_ENDPOINT": "https://example.invalid/?password=secret"},
            {"ZF_OTEL_SAMPLE_RATIO": "nan"},
            {"ZF_OTEL_SAMPLE_RATIO": "2"},
            {"ZF_OTEL_HEADERS": CANARY},
            {"ZF_OTEL_HEADERS": '{"Authorization": "secret\\r\\nheader"}'},
            {"ZF_OTEL_HEADERS": '{"Authorization": "\\u0000"}'},
            {"ZF_OTEL_HEADERS": '{"Authorization": " secret"}'},
            {"ZF_OTEL_ENVIRONMENT": CANARY},
        ]
        for case in cases:
            with self.subTest(case=next(iter(case))), self.assertRaises(ValueError) as error:
                telemetry._configuration("zava-forward-api", base | case)
            self.assertEqual(str(error.exception), "Invalid telemetry configuration.")

    def test_initialize_is_idempotent_minimal_and_rejects_conflict(self) -> None:
        spans, reader = InMemorySpanExporter(), InMemoryMetricReader()
        env = {
            "ZF_OTEL_EXPORTER": "otlp",
            "ZF_OTEL_ENDPOINT": "http://localhost:4318",
            "OTEL_RESOURCE_ATTRIBUTES": "user.email=private@example.invalid",
            "OTEL_SERVICE_NAME": CANARY,
        }
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(telemetry, "_runtime", None),
            patch(
                "opentelemetry.exporter.otlp.proto.http.trace_exporter.OTLPSpanExporter",
                return_value=spans,
            ) as factory,
            patch(
                "opentelemetry.sdk.metrics.export.PeriodicExportingMetricReader",
                return_value=reader,
            ),
        ):
            try:
                telemetry.initialize("zava-forward-api")
                telemetry.initialize("zava-forward-api")
                with telemetry.operation("chat"):
                    pass
                runtime = telemetry._runtime
                assert runtime is not None
                runtime.traces.force_flush()
                attrs = spans.get_finished_spans()[0].resource.attributes
                self.assertEqual(attrs["service.name"], "zava-forward-api")
                self.assertFalse(any(k.startswith(("host.", "process.", "user.")) for k in attrs))
                self.assertNotIn("private", json.dumps(dict(attrs)))
                factory.assert_called_once()
                with self.assertRaisesRegex(ValueError, "Conflicting"):
                    telemetry.initialize("zava-forward-agents")
            finally:
                telemetry.shutdown()

    def test_unsupported_exporter_and_disabling_running_pipeline_are_explicit_errors(self) -> None:
        for exporter in ("azure-monitor", "PRIVATE_PAYLOAD", ""):
            with (
                patch.dict(os.environ, {"ZF_OTEL_EXPORTER": exporter}),
                self.assertRaises(ValueError) as error,
            ):
                telemetry.initialize("zava-forward-api")
            self.assertEqual(str(error.exception), "Invalid ZF_OTEL_EXPORTER.")
        with capture_telemetry(), patch.dict(os.environ, {"ZF_OTEL_EXPORTER": "none"}):
            with self.assertRaisesRegex(ValueError, "Conflicting telemetry"):
                telemetry.initialize("zava-forward-api")

    def test_blocked_export_does_not_block_controlled_work(self) -> None:
        entered, release, completed = threading.Event(), threading.Event(), threading.Event()
        exporter, reader = InMemorySpanExporter(), InMemoryMetricReader()

        def blocked_export(_spans: object) -> SpanExportResult:
            entered.set()
            release.wait(30)
            return SpanExportResult.SUCCESS

        def controlled_work() -> None:
            with telemetry.operation("invoke_workflow"):
                pass
            completed.set()

        env = {"ZF_OTEL_EXPORTER": "otlp", "ZF_OTEL_ENDPOINT": "http://localhost:4318"}
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(telemetry, "_runtime", None),
            patch.object(exporter, "export", side_effect=blocked_export),
            patch(
                "opentelemetry.exporter.otlp.proto.http.trace_exporter.OTLPSpanExporter",
                return_value=exporter,
            ),
            patch(
                "opentelemetry.sdk.metrics.export.PeriodicExportingMetricReader",
                return_value=reader,
            ),
        ):
            try:
                telemetry.initialize("zava-forward-api")
                for _ in range(128):
                    with telemetry.operation("chat"):
                        pass
                self.assertTrue(entered.wait(2))
                thread = threading.Thread(target=controlled_work, daemon=True)
                thread.start()
                try:
                    self.assertTrue(completed.wait(2), "Work waited for the blocked exporter")
                    self.assertFalse(release.is_set())
                finally:
                    release.set()
                    thread.join(2)
            finally:
                release.set()
                telemetry.shutdown()

    def test_named_invoke_span_carries_closed_provider(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="funding-evidence"):
                pass
            with telemetry.operation(
                "invoke_workflow", capability="gap-check", provider="microsoft.decision"
            ):
                pass
            with (
                self.assertRaises(ValueError),
                telemetry.operation(
                    "invoke_workflow",
                    capability="gap-check",
                    provider=CANARY,  # type: ignore[arg-type]
                ),
            ):
                pass
            first, second = captured.spans.get_finished_spans()
            self.assertEqual((first.attributes or {})["gen_ai.provider.name"], "azure.ai.openai")
            self.assertEqual(
                (second.attributes or {})["gen_ai.provider.name"], "microsoft.decision"
            )
            self.assertNotIn(CANARY, str([first.attributes, second.attributes]))

    def test_parent_context_crosses_threads_without_baggage(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="funding-evidence"):
                parent = telemetry.carrier()
                context = contextvars.copy_context()
                thread = threading.Thread(target=context.run, args=(self._child,))
                thread.start()
                thread.join(2)
                self.assertFalse(thread.is_alive())
            with telemetry.operation("messaging.process", parent=parent):
                propagated = telemetry.correlation()
            spans = captured.spans.get_finished_spans()
            child, root, consumer = spans
            assert child.parent is not None and consumer.parent is not None
            self.assertEqual(child.parent.span_id, root.context.span_id)
            self.assertEqual(consumer.parent.span_id, root.context.span_id)
            self.assertEqual(propagated["trace_id"], f"{root.context.trace_id:032x}")
            self.assertEqual(telemetry.correlation(), {})

    @staticmethod
    def _child() -> None:
        with telemetry.operation("chat"):
            pass

    def test_errors_metrics_and_usage_are_content_free_and_bounded(self) -> None:
        with capture_telemetry() as captured:
            with self.assertRaises(TimeoutError), telemetry.operation("chat") as observation:
                observation.usage(7, 3)
                raise TimeoutError(CANARY)
            with telemetry.operation("invoke_workflow", capability=CANARY):
                pass
            spans = captured.spans.get_finished_spans()
            self.assertEqual(spans[0].status.status_code, trace.StatusCode.ERROR)
            self.assertEqual(spans[0].events, ())
            self.assertEqual((spans[0].attributes or {})["gen_ai.usage.input_tokens"], 7)
            self.assertNotIn("gen_ai.agent.name", spans[1].attributes or {})
            self.assertNotIn("gen_ai.provider.name", spans[1].attributes or {})
            metrics = captured.metrics.get_metrics_data()
            assert metrics is not None
            serialized = metrics.to_json()
            self.assertNotIn("PRIVATE_PAYLOAD", serialized)
            self.assertNotIn("private@example.invalid", serialized)
            self.assertNotIn("task_id", serialized)
            self.assertIn("gen_ai.client.inference.duration", serialized)
            self.assertIn("gen_ai.client.inference.usage.output_tokens", serialized)
            for resource in metrics.resource_metrics:
                for scope in resource.scope_metrics:
                    for metric in scope.metrics:
                        for point in metric.data.data_points:
                            attributes = point.attributes or {}
                            self.assertLessEqual(len(attributes), 3)
                            self.assertNotIn("trace_id", attributes)
                            self.assertNotIn("span_id", attributes)

    def test_sampling_inherits_remote_decision_and_still_records_metrics(self) -> None:
        sampled = "00-11111111111111111111111111111111-2222222222222222-01"
        with capture_telemetry(ratio=0) as captured:
            with telemetry.operation("chat"):
                pass
            with telemetry.operation("chat", parent=sampled):
                pass
            self.assertEqual(len(captured.spans.get_finished_spans()), 1)
            self.assertIsNotNone(captured.metrics.get_metrics_data())

    def test_invalid_carriers_are_ignored_and_do_not_leak_context(self) -> None:
        for value in (CANARY, "", "00-" + "0" * 32 + "-" + "1" * 16 + "-01", {"baggage": CANARY}):
            with self.subTest(value=type(value).__name__):
                self.assertIsNone(telemetry.valid_traceparent(value))
        with capture_telemetry() as captured:
            with telemetry.operation("http.server", root=True, method=CANARY) as request:
                request.http_status(503)
            with telemetry.operation("http.server", root=True, method="GET"):
                pass
            first, second = captured.spans.get_finished_spans()
            self.assertIsNone(first.parent)
            self.assertIsNone(second.parent)
            self.assertNotEqual(first.context.trace_id, second.context.trace_id)
            self.assertEqual(first.name, "_OTHER")

    def test_retained_tasks_and_decision_emit_workflow_and_model_spans(self) -> None:
        import io
        from contextlib import nullcontext
        from typing import Any

        from zava_forward.core import ai as ai_module

        factory: Any = ai_module.Ai
        client: Any = factory()
        client.endpoint = "https://synthetic.openai.azure.com"
        client._decision_cache = ("tok", 9e9)
        decision_payload = json.dumps(
            {
                "model": "microsoft-decision-1.1",
                "answers": {"EPC": {"noul": 0.9}},
                "usage": {"input_tokens": 11, "output_tokens": 3},
            }
        ).encode()
        with capture_telemetry() as captured:
            out = client.run("funding_draft", "sys", CANARY, "TEMPLATE", off=True)
            self.assertEqual(out["source"], "template")
            doc_out = client.look_at("note.txt", CANARY.encode(), "text/plain", off=True)
            self.assertEqual(doc_out["source"], "template")
            stream = nullcontext(io.BytesIO(decision_payload))
            with (
                patch("urllib.request.urlopen", return_value=stream),
                patch("zava_forward.core.data_protection.dispatch_hold", return_value=None),
                telemetry.operation("invoke_workflow", capability="gap-check"),
            ):
                got = client.decision(CANARY, {"EPC": "question"})
                self.assertEqual(got["tokens"], 14)
            spans = captured.spans.get_finished_spans()
        by_name = {span.name: span for span in spans}
        self.assertIn("invoke_agent funding-draft", by_name)
        self.assertIn("invoke_agent read-document", by_name)
        gap = by_name["invoke_agent gap-check"]
        chat_span = by_name["chat"]
        assert chat_span.parent is not None and gap.context is not None
        self.assertEqual(chat_span.parent.span_id, gap.context.span_id)
        attrs = chat_span.attributes or {}
        self.assertEqual(attrs["gen_ai.provider.name"], "microsoft.decision")
        self.assertEqual(attrs["gen_ai.usage.input_tokens"], 11)
        self.assertEqual(attrs["gen_ai.usage.output_tokens"], 3)
        self.assertRegex(str(attrs.get("gen_ai.response.id", "")), r"^[0-9a-f]{16}$")
        self.assertNotIn("PRIVATE_PAYLOAD", "".join(s.to_json() for s in spans))

    def test_error_details_are_specific_bounded_and_suppressed_in_eval_harness(self) -> None:
        from zava_forward.core.ai import InputRefused
        from zava_forward.core.chat_isolation import ChatForbidden

        with capture_telemetry() as captured:
            with (
                self.assertRaises(ChatForbidden),
                telemetry.operation("invoke_workflow", capability="employee-assistant"),
            ):
                raise ChatForbidden(CANARY)
            with self.assertRaises(InputRefused), telemetry.operation("chat"):
                raise InputRefused("input-too-large")
            with (
                telemetry.suppress(),
                telemetry.operation("invoke_workflow", capability="employee-assistant"),
            ):
                self.assertEqual(telemetry.correlation(), {})
                self.assertIsNone(telemetry.carrier())
            spans = captured.spans.get_finished_spans()
        self.assertEqual(len(spans), 2)
        forbidden_span, input_span = spans
        self.assertEqual((forbidden_span.attributes or {})["error.type"], "rejected")
        self.assertEqual(forbidden_span.status.description, "ChatForbidden:access_denied")
        self.assertEqual((input_span.attributes or {})["error.type"], "rejected")
        self.assertEqual(input_span.status.description, "InputRefused:input-too-large")
        self.assertNotIn("PRIVATE_PAYLOAD", "".join(s.to_json() for s in spans))

    def test_model_kind_separates_generative_decision_and_rule_answers(self) -> None:
        self.assertEqual(telemetry.model_kind("ai"), "generative")
        self.assertEqual(telemetry.model_kind("generative-grounded"), "generative")
        self.assertEqual(telemetry.model_kind("decision-gap-check"), "decision")
        self.assertEqual(telemetry.model_kind("decision-rules"), "rule")
        self.assertEqual(telemetry.model_kind("withheld"), "none")
        envelope = dict(
            source="ai",
            outcome="returned",
            provider="azure-openai",
            deployment="gpt-fast",
            model="gpt-4.1-mini",
        )
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="employee-assistant"):
                telemetry.annotate_envelope(telemetry.current(), envelope)
            with telemetry.operation("invoke_workflow", capability="employee-assistant"):
                telemetry.annotate_envelope(
                    telemetry.current(), dict(envelope, source="unverified", outcome="timeout")
                )
            generative, none = (
                dict(s.attributes or {}) for s in captured.spans.get_finished_spans()
            )
        self.assertEqual(generative["zf.model.kind"], "generative")
        self.assertEqual(generative["gen_ai.response.model"], "gpt-4.1-mini")
        self.assertEqual(generative["zf.model.provider"], "azure-openai")
        self.assertEqual(generative["gen_ai.request.model"], "gpt-fast")
        self.assertEqual(generative["zf.model.deployment"], "gpt-fast")
        self.assertEqual(none["zf.model.kind"], "none")
        self.assertNotIn("gen_ai.response.model", none)

    def test_nested_model_call_reaches_the_agent_invocation_span(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="employee-assistant"):
                with telemetry.operation("chat") as chat:
                    chat.model_call(
                        "generative", provider="azure-openai", deployment="d1", model="m1"
                    )
            finished = captured.spans.get_finished_spans()
            spans = {s.name: dict(s.attributes or {}) for s in finished}
        for attrs in spans.values():
            self.assertEqual(attrs["zf.model.deployment"], "d1")
            self.assertEqual(attrs["gen_ai.response.model"], "m1")

    def test_tokens_provider_and_model_reach_every_enclosing_agent_span(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="employee-assistant"):
                with telemetry.operation("invoke_workflow", capability="general"):
                    for tokens in ((10, 2), (5, 1)):
                        with telemetry.operation("chat", provider="microsoft.decision") as chat:
                            chat.model_call(
                                "decision", provider="microsoft-decision", deployment="d", model="m"
                            )
                            chat.usage(*tokens)
            with telemetry.operation("invoke_workflow", capability="gap-check"):
                pass
            spans = {s.name: dict(s.attributes or {}) for s in captured.spans.get_finished_spans()}
        for name in ("invoke_agent employee-assistant", "invoke_agent general"):
            with self.subTest(span=name):
                self.assertEqual(spans[name]["gen_ai.usage.input_tokens"], 15)
                self.assertEqual(spans[name]["gen_ai.usage.output_tokens"], 3)
                self.assertEqual(spans[name]["gen_ai.request.model"], "d")
                self.assertEqual(spans[name]["gen_ai.provider.name"], "microsoft.decision")
        self.assertEqual(spans["invoke_agent gap-check"]["zf.model.kind"], "none")
        self.assertNotIn("gen_ai.usage.input_tokens", spans["invoke_agent gap-check"])

    def test_no_model_reply_does_not_hide_a_recorded_model_call(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="general"):
                with telemetry.operation("chat") as chat:
                    chat.model_call("generative", provider="azure-openai", deployment="d")
                observation = telemetry.current()
                assert observation is not None
                observation.model_call("none")
            spans = {s.name: dict(s.attributes or {}) for s in captured.spans.get_finished_spans()}
        self.assertEqual(spans["invoke_agent general"]["zf.model.kind"], "generative")
        self.assertEqual(spans["invoke_agent general"]["gen_ai.request.model"], "d")

    def test_span_identity_survives_a_crowded_span(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.operation("invoke_workflow", capability="general") as agent:
                assert agent.span is not None
                for i in range(telemetry.MAX_SPAN_ATTRIBUTES - 8):
                    agent.span.set_attribute(f"zf.filler.{i}", i)
            (span,) = captured.spans.get_finished_spans()
        self.assertEqual(dict(span.attributes or {})["gen_ai.agent.id"], "general")

    def test_gap_check_content_is_fixed_text_and_opt_in(self) -> None:
        from zava_forward.core import gap_check

        items = [dict(kind="EPC", status="likely present", probability=0.9, source=None)]

        def run() -> dict[str, object]:
            with capture_telemetry() as captured:
                with telemetry.operation("invoke_workflow", capability="gap-check"):
                    gap_check._record_exchange(items)
                (span,) = captured.spans.get_finished_spans()
            return dict(span.attributes or {})

        with patch.dict(os.environ, {"ZF_TRACE_CONTENT": ""}):
            self.assertNotIn("gen_ai.input.messages", run())
        with patch.dict(os.environ, {"ZF_TRACE_CONTENT": "1"}):
            on = run()
        self.assertIn(gap_check.ITEMS["EPC"], str(on["gen_ai.input.messages"]))
        self.assertIn("likely present (0.9)", str(on["gen_ai.output.messages"]))

    def test_exchange_is_opt_in_and_tokens_and_sources_are_bounded(self) -> None:
        def run() -> dict[str, object]:
            with capture_telemetry() as captured:
                with telemetry.operation("invoke_workflow", capability="employee-assistant"):
                    observation = telemetry.current()
                    assert observation is not None
                    observation.annotate(input_tokens=12, output_tokens=3)
                    observation.sources(["CASE-1/status", "bad value!"])
                    observation.exchange("What is blocked?", "The funding step.")
                (span,) = captured.spans.get_finished_spans()
            return dict(span.attributes or {})

        with patch.dict(os.environ, {"ZF_TRACE_CONTENT": ""}):
            off = run()
        with patch.dict(os.environ, {"ZF_TRACE_CONTENT": "1"}):
            on = run()
        self.assertNotIn("gen_ai.input.messages", off)
        self.assertEqual(on["gen_ai.usage.input_tokens"], 12)
        self.assertEqual(on["gen_ai.usage.output_tokens"], 3)
        self.assertEqual(on["zf.sources"], ("CASE-1/status",))
        self.assertIn("What is blocked?", str(on["gen_ai.input.messages"]))
        self.assertIn("The funding step.", str(on["gen_ai.output.messages"]))

    def test_sql_driver_error_records_number_state_and_scrubbed_message(self) -> None:
        driver_exc: type[Exception]
        try:
            import mssql_python

            driver_exc = mssql_python.ProgrammingError
        except ModuleNotFoundError:
            driver_exc = type(
                "ProgrammingError",
                (Exception,),
                {"__module__": "mssql_python.exceptions"},
            )

        error = driver_exc(
            "Driver Error: bad",
            "DDBC Error: [Microsoft][ODBC Driver 18 for SQL Server][SQL Server]Invalid object "
            "name 'dbo.cases'. Value 'jane@example.org' (42S02) (208) (SQLExecDirectW)",
        )
        with capture_telemetry() as captured:
            with self.assertRaises(driver_exc):
                with telemetry.operation("db.transaction"):
                    raise error
            (span,) = captured.spans.get_finished_spans()
        attrs = dict(span.attributes or {})
        self.assertEqual(attrs["db.response.status_code"], 208)
        message = str(attrs["exception.message"])
        self.assertIn("dbo.cases", message)
        self.assertNotIn("jane", message)
        self.assertTrue((span.status.description or "").endswith("sql_208"))
        self.assertTrue(str(attrs["zf.error.branch"]).startswith("test_telemetry.py"))

    def test_write_lock_timeout_has_its_own_span_reason(self) -> None:
        driver_exc = type(
            "ProgrammingError", (Exception,), {"__module__": "mssql_python.exceptions"}
        )
        lock = driver_exc("Syntax error or access violation; could not take the write lock")
        other = driver_exc("Syntax error or access violation; something else")
        self.assertEqual(
            telemetry._exception_error(lock), ("error", "ProgrammingError:sql_write_lock_timeout")
        )
        self.assertEqual(telemetry._exception_error(other), ("error", "ProgrammingError:sql_error"))

    def test_stage_is_a_span_only_timing_with_a_closed_vocabulary(self) -> None:
        with capture_telemetry() as captured:
            with telemetry.stage("listing.select"):
                pass
            with self.assertRaises(ValueError), telemetry.stage("free text"):  # type: ignore[arg-type]
                pass
            (span,) = captured.spans.get_finished_spans()
            data = captured.metrics.get_metrics_data()
        self.assertEqual(span.name, "stage listing.select")
        self.assertEqual(dict(span.attributes or {}), {"zf.stage": "listing.select"})
        names = [
            m.name
            for r in (data.resource_metrics if data else [])
            for s in r.scope_metrics
            for m in s.metrics
        ]
        self.assertEqual(names, [])
        with telemetry.stage("listing.views"):
            pass

    def test_listing_views_sub_stages_are_span_only_names(self) -> None:
        sub = (
            "listing.views.authorize",
            "listing.views.snapshot",
            "listing.views.sensors",
            "listing.views.visibility",
            "listing.views.guard",
        )
        with capture_telemetry() as captured:
            for name in sub:
                with telemetry.stage(name):  # type: ignore[arg-type]
                    pass
            spans = captured.spans.get_finished_spans()
            data = captured.metrics.get_metrics_data()
        self.assertEqual([s.name for s in spans], [f"stage {n}" for n in sub])
        self.assertEqual({tuple(s.attributes or {}) for s in spans}, {("zf.stage",)})
        self.assertEqual(
            [m for r in (data.resource_metrics if data else []) for m in r.scope_metrics], []
        )

    def test_unexpected_failure_records_type_branch_and_safe_context_only(self) -> None:
        with capture_telemetry() as captured:
            with (
                self.assertRaises(KeyError),
                telemetry.operation("invoke_workflow", capability="employee-assistant"),
            ):
                observation = telemetry.current()
                assert observation is not None
                observation.annotate(
                    user_hash=telemetry.pseudonym("Someone@Example.invalid"),
                    user_role="housing-officer",
                    prompt_id="chat-case-conversation",
                    prompt_sha256="a" * 64,
                    outcome=CANARY,
                    skill="not valid!",
                    unknown_key="x",
                    conversation_id="thread-0123abcd",
                )
                observation.annotate(conversation_id="someone@example.invalid")
                telemetry.record_sql(
                    "SELECT * FROM dbo.cases c JOIN [chat_messages] m ON 1=1 WHERE x = 'users'"
                )
                raise KeyError(CANARY)
            (span,) = captured.spans.get_finished_spans()
        attrs = span.attributes or {}
        self.assertEqual(attrs["exception.type"], "KeyError")
        self.assertRegex(str(attrs["zf.error.branch"]), r"^test_telemetry\.py:\d+:test_")
        self.assertEqual(attrs["db.collection.names"], ("cases", "chat_messages"))
        self.assertEqual(attrs["zf.user.role"], "housing-officer")
        self.assertRegex(str(attrs["enduser.pseudo.id"]), r"^[0-9a-f]{16}$")
        self.assertEqual(attrs["gen_ai.conversation.id"], "thread-0123abcd")
        self.assertNotIn("zf.outcome", attrs)
        self.assertNotIn("zf.chat.skill", attrs)
        self.assertNotIn("someone@example.invalid", span.to_json().lower())
        self.assertNotIn("PRIVATE_PAYLOAD", span.to_json())
        self.assertIsNone(telemetry.current())


if __name__ == "__main__":
    unittest.main()
