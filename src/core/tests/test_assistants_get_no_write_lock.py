"""GET-only assistant reads must not queue on the application-wide write lock (issue #2736)."""

from __future__ import annotations

import tempfile
import unittest
from typing import Any
from unittest.mock import patch

from telemetry_support import capture_telemetry
from test_rai_control_plane_218 import _make_sql_store, _pm_actor
from zava_forward.core import assistants as assistants_mod


class AssistantGetNoWriteLockTests(unittest.TestCase):
    def _service(self, tmp: str) -> tuple[Any, Any]:
        store = _make_sql_store(self, tmp)
        svc = assistants_mod.Assistants(store)
        self.addCleanup(svc.stop)
        return svc, _pm_actor(store)

    def _count_transactions(self, svc: Any) -> tuple[list[int], Any]:
        real = svc.transaction
        calls: list[int] = []

        def counting() -> Any:
            calls.append(1)
            return real()

        return calls, patch.object(svc, "transaction", counting)

    def test_registry_and_authorize_take_no_write_transaction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svc, actor = self._service(tmp)
            capability = next(iter(assistants_mod.REGISTRY))
            calls, counting = self._count_transactions(svc)
            with counting, patch.object(svc, "_demo_profile", return_value=False):
                svc.registry(actor)
                svc.authorize_user(actor, capability)
            self.assertEqual(calls, [])

    def test_registry_repeats_under_the_lock_for_a_demo_admission(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svc, actor = self._service(tmp)
            calls, counting = self._count_transactions(svc)
            with (
                counting,
                patch.object(svc, "_demo_profile", return_value=True),
                patch.object(svc, "admission", return_value={"reason": "not admitted"}),
            ):
                svc.registry(actor)
            self.assertEqual(calls, [1])

    def test_transaction_span_records_the_write_lock_wait(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svc, _ = self._service(tmp)
            with capture_telemetry() as captured:
                with svc.transaction() as db:
                    db.execute("SELECT 1")
                spans = [
                    s for s in captured.spans.get_finished_spans() if s.name == "db.transaction"
                ]
        self.assertEqual(len(spans), 1)
        wait = (spans[0].attributes or {}).get("zf.db.lock_wait_ms")
        assert isinstance(wait, int)
        self.assertGreaterEqual(wait, 0)


if __name__ == "__main__":
    unittest.main()
