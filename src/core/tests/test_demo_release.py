"""Demo release provisioning keeps live admission intact (issue #2600); synthetic evidence."""

import sqlite3
import time
import unittest
from typing import Any

from release_support import fixture
from zava_forward.core import ai_registry, demo_release
from zava_forward.core import assistant_release as rel
from zava_forward.core.rai_control_plane import LiveActivationApprovalError


class Ai:
    provider = "azure-openai"
    endpoint = "https://example.invalid"
    fast = "standard"
    strong = "standard"
    model_version = "gpt-test-1"
    model_version_strong = "gpt-test-1"


class DemoRelease(unittest.TestCase):
    def setUp(self) -> None:
        self.db = sqlite3.connect(":memory:", isolation_level=None)
        for ddl in rel.SQLITE_DDL:
            self.db.execute(ddl)
        self.db.execute(
            "CREATE TABLE assistant_events "
            "(id TEXT PRIMARY KEY, task_id TEXT NOT NULL, at REAL NOT NULL, body TEXT NOT NULL)"
        )
        self.ai = Ai()
        self.now = time.time()

    def provision(self, **over: Any) -> dict[str, str]:
        args = dict(
            approver_name="Pat Morgan",
            approver_email="pat.morgan@contoso.test",
            approval_id="DEMO-APPROVAL-0001",
        )
        return demo_release.provision(self.db, self.now, self.ai, **dict(args, **over))

    def binding(self, task: str) -> dict[str, Any]:
        binding: dict[str, Any] = ai_registry.legacy_binding(
            task, self.ai, ai_registry.legacy_deployment(task, self.ai)
        )
        return binding

    def test_four_tasks_pass_live_admission_with_a_named_approver(self) -> None:
        self.assertEqual(set(self.provision()), set(demo_release.TASKS))
        for task in demo_release.TASKS:
            with self.subTest(task=task):
                self.assertIsNone(
                    rel.admission(
                        self.db, f"legacy:{task}", self.binding(task), self.now, live=True
                    )
                )

    def test_records_are_bounded_and_expire(self) -> None:
        self.provision(days=1)
        for task in demo_release.TASKS:
            (rec,) = rel.releases(self.db, f"legacy:{task}")
            self.assertEqual(rec["consumption"]["max_calls"], demo_release.CALL_LIMIT)
            self.assertLessEqual(rec["expires"] - self.now, 86400 + 1)
            denied = rel.admission(
                self.db, f"legacy:{task}", self.binding(task), self.now + 2 * 86400, live=True
            )
            self.assertIn("unexpired release", denied["missing"])

    def test_constructed_fixture_cannot_satisfy_live_admission(self) -> None:
        task = "briefing"
        rec = fixture(f"legacy:{task}", self.binding(task), self.ai.model_version)
        self.db.execute(
            "INSERT INTO assistant_releases VALUES ('fx',?,'active',?,1)",
            (f"legacy:{task}", rel.canonical(rec)),
        )
        denied = rel.admission(self.db, f"legacy:{task}", self.binding(task), self.now, live=True)
        self.assertIn("actual authorisation with serving-version attestation", denied["missing"])

    def test_placeholder_approval_is_refused_and_nothing_is_recorded(self) -> None:
        for over in (dict(approval_id="TBD"), dict(approver_name="Automation Bot")):
            with self.subTest(over=over), self.assertRaises(LiveActivationApprovalError):
                self.provision(**over)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM assistant_releases").fetchone()[0], 0
        )

    def test_unattested_build_and_long_expiry_are_refused(self) -> None:
        self.ai.model_version = "unattested"
        with self.assertRaises(ValueError):
            self.provision()
        self.ai.model_version = "gpt-test-1"
        with self.assertRaises(ValueError):
            self.provision(days=demo_release.MAX_DAYS + 1)

    def test_programme_manager_is_not_added_to_briefing_or_read_document(self) -> None:
        for task in ("briefing", "read_document"):
            self.assertNotIn("Retrofit Programme Manager", ai_registry.LEGACY[task]["roles"])


if __name__ == "__main__":
    unittest.main()
