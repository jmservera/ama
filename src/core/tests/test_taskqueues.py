"""Synthetic queue boundaries, snapshot semantics and store paging parity."""

import copy
import json
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch

from building_fixture import fixture, hold, open_store
from dataset import DATA, change_metadata
from test_sqlreads import STAFF, dataset, queue_cases
from test_stock_reconciliation import query
from zava_forward.core import ranking, taskqueues
from zava_forward.core.sqlstore import SqlStore
from zava_forward.core.store import Store

AS_OF = "2026-10-16"


def evaluate(case: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
    args: dict[str, Any] = dict(
        as_of=AS_OF,
        reason_ok=True,
        policy=ranking.CURRENT,
        stock_queries=[],
        building_reasons=[],
        resident_reasons=[],
        technical_missing=[],
        handoff=None,
    )
    args.update(kwargs)
    return taskqueues.context(case, **args)


class QueueDefinitions(unittest.TestCase):
    def setUp(self) -> None:
        self.case = copy.deepcopy(DATA["cases"][0])
        self.case["funding_ok"] = True

    def test_only_explicit_true_funding_clears_the_final_checks_blocker(self) -> None:
        self.case["stage"] = "Final checks before ordering"
        for value in (True, False, None, "yes", "false", 1, "absent"):
            with self.subTest(value=value):
                if value == "absent":
                    self.case.pop("funding_ok", None)
                else:
                    self.case["funding_ok"] = value
                blockers = [
                    b
                    for b in evaluate(self.case)["blockers"]
                    if b["step"] == "Final checks: funding"
                ]
                if value is True:
                    self.assertEqual(blockers, [])
                else:
                    self.assertEqual(len(blockers), 1)
                    self.assertTrue(blockers[0]["current_stop"])

    def test_stage_window_and_unknown_observations(self) -> None:
        for date, expected in (
            ("2026-10-16", True),
            ("2026-10-09", True),
            ("2026-10-08", False),
            ("2026-10-17", False),
            ("bad", False),
            (None, False),
        ):
            with self.subTest(date=date):
                self.case["stage_since"] = date
                self.assertEqual("new" in evaluate(self.case)["queues"], expected)

    def test_freshness_exact_boundaries_and_last_supplied_evidence(self) -> None:
        for kind, boundary, before, after in (
            ("EPC", "2026-09-16", "2026-09-17", "2026-09-15"),
            ("Survey", "2026-04-19", "2026-04-20", "2026-04-18"),
        ):
            for date, expected in (
                (boundary, False),
                (before, False),
                (after, True),
                ("2026-10-17", False),
                ("bad", False),
                (None, False),
            ):
                with self.subTest(kind=kind, date=date):
                    self.case["documents"] = [dict(kind=kind, at=date, id="SYN-DOC", version=3)]
                    work = evaluate(self.case)
                    self.assertEqual("stale" in work["queues"], expected)
                    row = next(x for x in work["evidence_freshness"] if x["kind"] == kind)
                    if date in (None, "bad", "2026-10-17"):
                        self.assertEqual(row["status"], "Unknown")
            self.case["documents"] = [
                dict(kind=kind, at=after),
                dict(kind=kind, at=before),
            ]
            self.assertNotIn("stale", evaluate(self.case)["queues"])
        self.case["documents"] = []
        self.case["technical"] = dict(signoffs={"design": {"status": "Needs reassessment"}})
        self.assertIn("stale", evaluate(self.case)["queues"])

    def test_draft_policy_cannot_become_approved_priority_from_accepted_ai_advice(self) -> None:
        self.case["recommendations"] = [dict(status="Accepted")]
        work = evaluate(self.case)
        self.assertNotIn("priority", work["queues"])
        spec = taskqueues.contract(ranking.CURRENT)
        self.assertEqual(spec["version"], taskqueues.VERSION)
        self.assertEqual(len(spec["definitions"]), 6)
        priority = next(x for x in spec["definitions"] if x["id"] == "priority")
        self.assertFalse(priority["available"])
        self.assertIn("not recorded", priority["limitation"])
        self.assertIsNone(spec["selection"])
        self.assertEqual(spec["default"]["queue"], "")

    def test_pending_states_retain_accountability_not_receipt_as_ownership(self) -> None:
        for state in (
            "Offered",
            "Received",
            "Escalated",
            "Accepted",
            "Completed",
            "Declined",
            "Withdrawn",
        ):
            with self.subTest(state=state):
                handoff = dict(
                    state=state,
                    proposed_receiver="Rae",
                    confirmed_receiver=None,
                    chase_owner="Sam",
                    due_at="2026-10-15T23:59:00Z",
                )
                work = evaluate(self.case, handoff=handoff)
                pending = state in taskqueues.PENDING
                self.assertEqual("unowned" in work["queues"], pending)
                self.assertEqual("overdue" in work["queues"], pending)
                self.assertEqual(work["owner"], "Sam Example")
                self.assertEqual(work["handoff"]["confirmed_receiver"], "Unknown")
                self.assertEqual(work["handoff"]["chase_owner"], "Sam")

    def test_deadlines_need_outstanding_work_and_strictly_past_instant(self) -> None:
        for due, expected in (
            ("2026-10-15T23:59:00Z", True),
            ("2026-10-16T00:00:00Z", False),
            ("2026-10-16T00:01:00Z", False),
            (None, False),
            ("bad", False),
            ("2026-10-15T10:00", False),
        ):
            self.case["resident_update"] = dict(owner="Rae", due_at=due)
            self.assertEqual("overdue" in evaluate(self.case)["queues"], expected)
        self.case["resident_update"] = dict(
            owner="Rae", due_at="2026-10-15T10:00Z", completed_at="2026-10-15T11:00Z"
        )
        self.assertNotIn("overdue", evaluate(self.case)["queues"])
        self.case["resident_update"]["completed_at"] = "2026-10-17T11:00Z"
        self.assertIn("overdue", evaluate(self.case)["queues"])

    def test_independent_external_clocks_and_legacy_unknown_awareness(self) -> None:
        hazard = copy.deepcopy(DATA["cases"][3]["hazards"][0])
        hazard.update(
            response_due_at="2026-10-14T10:00Z",
            responded_at="2026-10-14T11:00Z",
            resident_update_due_at="2026-10-15T10:00Z",
        )
        self.case["hazards"] = [hazard]
        work = evaluate(self.case)
        self.assertEqual(work["hazard_clocks"][0]["owner"], "Bea Safe")
        self.assertTrue(work["hazard_clocks"][0]["owner_named"])
        self.assertEqual(work["hazard_clocks"][0]["response_state"], "Completed")
        self.assertEqual(work["hazard_clocks"][0]["resident_update_state"], "Overdue")
        self.assertEqual(work["hazard_clocks"][0]["aware_at"], "Unknown")
        self.assertIsNone(work["hazard_clocks"][0]["elapsed_hours"])
        self.assertEqual(
            [x["task"] for x in work["overdue"]], ["External safety service resident update"]
        )
        hazard.update(aware_at="2026-10-15T12:00Z", resident_updated_at="2026-10-15T11:00Z")
        work = evaluate(self.case)
        self.assertEqual(work["hazard_clocks"][0]["elapsed_hours"], 12)
        self.assertNotIn("overdue", work["queues"])
        hazard.update(released=True, resident_updated_at=None)
        work = evaluate(self.case)
        self.assertEqual(work["hazard_clocks"][0]["resident_update_state"], "Overdue")
        self.assertIn("overdue", work["queues"])

    def test_unnamed_clock_owner_is_stated_plainly_and_never_invented(self) -> None:
        hazard = copy.deepcopy(DATA["cases"][3]["hazards"][0])
        for key in ("accepted_by", "sender", "owner"):
            hazard.pop(key, None)
        hazard.update(response_due_at="2026-10-20", resident_update_due_at=None)
        self.case["hazards"] = [hazard]
        clock = evaluate(self.case)["hazard_clocks"][0]
        self.assertEqual(clock["owner"], "Unknown")
        self.assertFalse(clock["owner_named"])
        self.assertIn("No named follow-up owner is recorded", clock["owner_status"])
        self.assertIn(self.case["owner"], clock["owner_status"])
        self.assertEqual(clock["response_state"], "Open")
        self.assertEqual(clock["resident_update_state"], "Unknown")

    def test_released_item_with_open_deadline_keeps_its_clock_and_blank_owner_falls_back(
        self,
    ) -> None:
        hazard = copy.deepcopy(DATA["cases"][3]["hazards"][0])
        for key in ("accepted_by", "sender"):
            hazard.pop(key, None)
        hazard.update(
            released=True,
            owner="   ",
            category="Safeguarding",
            response_due_at="2026-12-20",
            responded_at=None,
        )
        self.case["hazards"] = [hazard]
        clock = evaluate(self.case)["hazard_clocks"][0]
        self.assertEqual(clock["accountable_owner"], taskqueues.ESCALATION_OWNER)
        self.assertTrue(clock["clock_text"].startswith("Safeguarding clock"))
        held = evaluate(self.case, reason_ok=False)["hazard_clocks"][0]
        self.assertNotIn("afeguard", held["clock_text"])
        hazard.update(responded_at="2026-10-01", resident_update_due_at=None)
        self.assertEqual(evaluate(self.case)["hazard_clocks"], [])

    def test_structured_blockers_never_invent_person_from_role(self) -> None:
        work = evaluate(
            self.case,
            building_reasons=["SYN-BUILDING-BLOCK"],
            technical_missing=[dict(item="Evidence: Design", assigned_to="Technical role")],
        )
        self.assertEqual(work["blockers"][0]["step"], "Shared building review")
        self.assertEqual(work["blockers"][0]["owner"], "Unknown")
        self.assertEqual(work["blockers"][1]["owner"], "Unknown")
        self.assertEqual(work["blockers"][1]["responsible_role"], "Technical role")
        self.assertFalse(work["blockers"][1]["current_stop"])
        self.assertEqual(work["reason"], "SYN-BUILDING-BLOCK")
        self.assertEqual(work["source"], "case:ZF-1/building")

    def test_clock_only_overdue_preserves_exact_order_ownership_and_provenance(self) -> None:
        self.case["hazards"] = [
            dict(
                released=True,
                accepted_by={"name": "Safety reviewer"},
                response_due_at="2026-10-15T10:00Z",
                resident_update_due_at="2026-10-15T11:00Z",
            ),
            dict(
                sender={"name": "Safety sender"},
                response_due_at="2026-10-15T12:00Z",
                responded_at="2026-10-16T00:00:01Z",
                resident_update_due_at="2026-10-15T13:00Z",
                resident_updated_at="2026-10-16T00:00:00Z",
            ),
            dict(owner="Fallback owner", response_due_at="2026-10-15"),
            dict(response_due_at="2026-10-15"),
        ]
        self.case["resident_update"] = dict(due_at="2026-10-15T14:00Z", owner="Update owner")
        handoff = dict(state="Received", due_at="2026-10-15T15:00Z", chase_owner="Handoff sender")
        expected = [
            dict(
                task=label,
                owner=owner,
                due_at=due,
                completion="Not evidenced",
                case_id=self.case["id"],
                source=f"case:{self.case['id']}/{path}",
                version="Unknown",
                as_of=AS_OF,
            )
            for label, owner, due, path in (
                (
                    "External safety service response",
                    "Safety reviewer",
                    "2026-10-15T10:00Z",
                    "hazards/0",
                ),
                (
                    "External safety service resident update",
                    "Safety reviewer",
                    "2026-10-15T11:00Z",
                    "hazards/0",
                ),
                (
                    "External safety service response",
                    "Safety sender",
                    "2026-10-15T12:00Z",
                    "hazards/1",
                ),
                ("External safety service response", "Fallback owner", "2026-10-15", "hazards/2"),
                ("External safety service response", "Unknown", "2026-10-15", "hazards/3"),
                ("Resident update", "Update owner", "2026-10-15T14:00Z", "resident_update"),
                ("Handoff acceptance", "Handoff sender", "2026-10-15T15:00Z", "handoff"),
            )
        ]
        self.assertEqual(
            taskqueues.overdue_tasks(self.case, as_of=AS_OF, handoff=handoff), expected
        )
        self.assertEqual(evaluate(self.case, handoff=handoff)["overdue"], expected)

    def test_overdue_nomination_next_update_is_a_staff_task_only(self) -> None:
        self.case["nomination_records"] = [
            dict(owner={"name": "Named officer"}, next_update="2026-10-15"),
            dict(owner={"name": "Future owner"}, next_update="2026-10-16"),
            dict(owner=None, next_update="2026-10-01"),
            dict(owner={"name": "No date"}, next_update=None),
            dict(owner={"name": "Bad date"}, next_update="soon"),
        ]
        before = copy.deepcopy(self.case)
        work = evaluate(self.case)
        self.assertEqual(
            [(x["task"], x["owner"], x["source"]) for x in work["overdue"]],
            [
                (
                    "Nomination or self-referral next update",
                    "Named officer",
                    f"case:{self.case['id']}/nomination_records/0",
                ),
                (
                    "Nomination or self-referral next update",
                    "Unknown",
                    f"case:{self.case['id']}/nomination_records/2",
                ),
            ],
        )
        self.assertIn("overdue", work["queues"])
        self.assertEqual(self.case, before)
        self.case["closed"] = True
        self.assertNotIn("overdue", evaluate(self.case)["queues"])

    def test_clock_only_overdue_keeps_snapshot_and_completion_boundaries(self) -> None:
        for due, completed, count in (
            ("2026-10-15T23:59:59Z", None, 1),
            ("2026-10-16T00:00:00Z", None, 0),
            ("2026-10-16T00:00:01Z", None, 0),
            ("2026-10-16T01:00:00+02:00", None, 1),
            ("2026-10-15T12:00:00", None, 0),
            ("bad", None, 0),
            (None, None, 0),
            ("2026-10-15", "2026-10-16T00:00:00Z", 0),
            ("2026-10-15", "2026-10-16T00:00:01Z", 1),
            ("2026-10-15", "bad", 1),
        ):
            with self.subTest(due=due, completed=completed):
                self.case["resident_update"] = dict(due_at=due, completed_at=completed)
                self.assertEqual(
                    len(taskqueues.overdue_tasks(self.case, as_of=AS_OF, handoff=None)), count
                )
        for as_of in ("bad", "", "2026-10-16T00:00"):
            with (
                self.subTest(as_of=as_of),
                self.assertRaisesRegex(ValueError, "valid dataset as_of snapshot"),
            ):
                taskqueues.overdue_tasks(self.case, as_of=as_of, handoff=None)

    def test_returned_work_exposes_sender_and_stays_held_for_restricted_roles(self) -> None:
        self.case["returns"] = [
            dict(
                to_stage=self.case["stage"],
                from_stage="Quality check",
                reason="SENTINEL-REASON",
                next_action="Fix it",
                actor=dict(name="Quinn Inspector"),
                at="2026-10-01T09:00:00+00:00",
            )
        ]
        returned = evaluate(self.case)["returned"]
        self.assertEqual(returned["sender"], "Quinn Inspector")
        self.assertEqual(returned["reason"], "SENTINEL-REASON")
        self.assertEqual(returned["from_stage"], "Quality check")
        restricted = evaluate(self.case, reason_ok=False)
        self.assertNotIn("SENTINEL", json.dumps(restricted))
        self.assertEqual(restricted["returned"]["sender"], taskqueues.HELD)
        pending = evaluate(self.case, handoff=dict(state="Offered"))
        self.assertEqual(pending["returned"]["sender"], "Quinn Inspector")
        self.assertIn("unowned", pending["queues"])
        self.case["returns"][0].pop("actor")
        self.case["returns"][0]["by"] = "Legacy Sender"
        self.assertEqual(evaluate(self.case)["returned"]["sender"], "Legacy Sender")
        self.case["returns"][0]["event_type"] = "advance"
        self.assertIsNone(evaluate(self.case)["returned"])
        self.case["returns"][0]["event_type"] = "reopen"
        self.assertIsNone(evaluate(self.case)["returned"])
        self.case["returns"][0].pop("event_type")
        self.case["returns"][0]["reopened"] = True
        self.assertIsNone(evaluate(self.case)["returned"])
        self.case["returns"][0].pop("reopened")
        handoff = evaluate(self.case, handoff=dict(state="Offered", from_name="Sam"))["handoff"]
        self.assertEqual(handoff["sender"], "Sam")

    def test_projection_for_human_context_and_per_case_sources(self) -> None:
        self.case["returns"] = [
            dict(
                to_stage=self.case["stage"],
                reason="SENTINEL-REASON",
                next_action="SENTINEL-ACTION",
                source="SENTINEL-SOURCE",
                version=4,
            )
        ]
        allowed = evaluate(self.case)
        restricted = evaluate(self.case, reason_ok=False)
        self.assertEqual(allowed["reason"], "SENTINEL-REASON")
        self.assertEqual(restricted["reason"], taskqueues.HELD)
        self.assertNotIn("SENTINEL", json.dumps(restricted))
        self.assertEqual(allowed["version"], 4)
        second = copy.deepcopy(self.case)
        second.update(id="ZF-OTHER", returns=[])
        self.assertEqual(evaluate(second)["source"], "case:ZF-OTHER/stage")
        self.assertNotIn("SENTINEL", json.dumps(evaluate(second)))


class SafeguardingClock(unittest.TestCase):
    def setUp(self) -> None:
        self.case = copy.deepcopy(DATA["cases"][0])
        self.case["funding_ok"] = True
        self.case["safeguarding_items"] = [
            dict(
                referred_at="2026-10-15T12:00Z",
                response_due_at="2026-10-17",
                owner=dict(name="Sam Guard", role="Safeguarding lead"),
                note="SYN-PRIVATE-NOTE",
            )
        ]

    def test_authorised_role_sees_clock_and_named_owner_without_free_text(self) -> None:
        work = evaluate(self.case)
        clock = work["safeguarding_clocks"][0]
        self.assertEqual(clock["owner"], "Sam Guard")
        self.assertEqual(clock["owner_role"], "Safeguarding lead")
        self.assertTrue(clock["owner_named"])
        self.assertEqual(clock["elapsed_hours"], 12)
        self.assertEqual(clock["response_state"], "Open")
        self.assertNotIn("SYN-PRIVATE-NOTE", json.dumps(work))

    def test_unauthorised_role_gets_nothing_about_the_item(self) -> None:
        work = evaluate(self.case, reason_ok=False)
        self.assertEqual(work["safeguarding_clocks"], [])
        self.assertNotIn("Sam Guard", json.dumps(work))
        self.assertNotIn("SYN-PRIVATE-NOTE", json.dumps(work))
        self.assertEqual(work["safeguarding_visibility"], taskqueues.SAFEGUARDING_HELD)
        self.assertEqual(
            work["safeguarding_visibility"],
            evaluate(
                {k: v for k, v in self.case.items() if k != "safeguarding_items"}, reason_ok=False
            )["safeguarding_visibility"],
        )

    def test_missing_owner_is_unknown_and_never_invented(self) -> None:
        item = self.case["safeguarding_items"][0]
        item.pop("owner")
        item.pop("response_due_at")
        clock = evaluate(self.case)["safeguarding_clocks"][0]
        self.assertEqual(clock["owner"], "Unknown")
        self.assertFalse(clock["owner_named"])
        self.assertIn("No named accountable owner", clock["owner_status"])
        self.assertEqual(clock["response_due_at"], "Unknown")
        self.assertEqual(clock["response_state"], "Unknown")

    def test_overdue_completed_and_closed_items(self) -> None:
        item = self.case["safeguarding_items"][0]
        item["response_due_at"] = "2026-10-15T23:00Z"
        self.assertEqual(evaluate(self.case)["safeguarding_clocks"][0]["response_state"], "Overdue")
        item["responded_at"] = "2026-10-15T20:00Z"
        self.assertEqual(
            evaluate(self.case)["safeguarding_clocks"][0]["response_state"], "Completed"
        )
        item["closed"] = True
        self.assertEqual(evaluate(self.case)["safeguarding_clocks"], [])

    def test_safeguarding_does_not_change_queue_membership(self) -> None:
        plain = {k: v for k, v in self.case.items() if k != "safeguarding_items"}
        self.assertEqual(evaluate(self.case)["queues"], evaluate(plain)["queues"])


class StoreQueueParity(unittest.TestCase):
    def test_current_stage_requirements_through_real_stores(self) -> None:
        data: dict[str, Any] = copy.deepcopy(DATA)
        data["as_of"] = AS_OF
        data["cases"] = []
        for stage in (
            "Contacting resident",
            "Survey booked",
            "Final checks before ordering",
            "Install booked",
        ):
            for kind in ("clear", "funding", "resident", "technical"):
                case = copy.deepcopy(DATA["cases"][2])
                case.update(id=f"{stage}-{kind}", stage=stage)
                if kind == "funding":
                    case["funding_ok"] = False
                elif kind == "resident":
                    case["measure_decisions"] = {}
                elif kind == "technical":
                    case["technical"]["signoffs"].pop("coordination")
                if stage == "Final checks before ordering":
                    case["handoff"] = dict(state="Offered", next_action="Chase the receiver.")
                data["cases"].append(case)
        for sql in (False, True):
            with tempfile.TemporaryDirectory() as tmp:
                store = open_store(tmp, sql, data)
                try:
                    members = {
                        row["id"]
                        for row in store.list_cases(
                            DATA["staff"][1], "all", filters={"queue": "blocked"}
                        )
                    }
                    for case in data["cases"]:
                        with self.subTest(sql=sql, case=case["id"]):
                            work = store.detail(case["id"], DATA["staff"][1])["work"]
                            expected = case["stage"] == "Final checks before ordering" and not case[
                                "id"
                            ].endswith("-clear")
                            self.assertEqual(case["id"] in members, expected)
                            self.assertEqual(
                                bool(work["blockers"]), not case["id"].endswith("-clear")
                            )
                            self.assertEqual(
                                any(b["current_stop"] for b in work["blockers"]), expected
                            )
                            if expected:
                                selected = work["blockers"][0]
                                self.assertEqual(work["reason"], selected["reason"])
                                self.assertEqual(work["next_action"], selected["next_action"])
                                self.assertTrue(store.gate_reasons(store.cases[case["id"]]))
                            elif case["stage"] != "Final checks before ordering":
                                self.assertEqual(work["reason"], case["reason"])
                                self.assertEqual(
                                    work["next_action"],
                                    "Ask Sam Example to record the next action.",
                                )
                finally:
                    if sql:
                        store.db.close()

    def test_current_holds_keep_membership_owner_and_hazard_clock(self) -> None:
        for sql in (False, True):
            with self.subTest(sql=sql), tempfile.TemporaryDirectory() as tmp:
                data = fixture()
                data["as_of"] = AS_OF
                data["buildings"][0]["holds"].append(hold())
                case = data["cases"][0]
                case.update(stage="Contacting resident", funding_ok=False)
                case["hazards"] = [
                    dict(
                        category="Damp",
                        priority="P1",
                        released=False,
                        owner="Bea Safe",
                        aware_at="2026-10-15T12:00Z",
                    )
                ]
                store = open_store(tmp, sql, data)
                try:
                    store.stock_reconcile(DATA["staff"][0], "ZF-2", query())
                    work = store.detail("ZF-2", DATA["staff"][1])["work"]
                    current = [b for b in work["blockers"] if b["current_stop"]]
                    self.assertEqual(
                        [b["step"] for b in current],
                        ["Safety review", "Stock review", "Shared building review"],
                    )
                    self.assertEqual(current[0]["owner"], "Bea Safe")
                    self.assertEqual(current[1]["owner"], "Sam Example")
                    self.assertEqual(work["hazard_clocks"][0]["elapsed_hours"], 12)
                    self.assertEqual(work["hazard_clocks"][0]["owner"], "Bea Safe")
                    self.assertEqual(work["reason"], current[0]["reason"])
                    self.assertEqual(work["next_action"], current[0]["next_action"])
                    self.assertIn(
                        "ZF-2",
                        {
                            r["id"]
                            for r in store.list_cases(
                                DATA["staff"][1], "all", filters={"queue": "blocked"}
                            )
                        },
                    )
                    self.assertFalse(work["blockers"][-1]["current_stop"])
                finally:
                    if sql:
                        store.db.close()

    def test_json_prerequisite_clearing_and_stage_changes_survive_restart(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data: dict[str, Any] = copy.deepcopy(DATA)
            data["as_of"] = AS_OF
            data["cases"] = [copy.deepcopy(DATA["cases"][2])]
            store = open_store(tmp, False, data)
            for stage, funded, blocked in (
                ("Contacting resident", False, False),
                ("Final checks before ordering", False, True),
                ("Final checks before ordering", True, False),
                ("Install booked", False, False),
            ):
                with self.subTest(stage=stage, funded=funded):
                    with store.lock:
                        store.cases["ZF-3"].update(stage=stage, funding_ok=funded)
                        store.save()
                    for target in (store, open_store(tmp, False)):
                        rows = target.list_cases(
                            DATA["staff"][1], "all", filters={"queue": "blocked"}
                        )
                        self.assertEqual([r["id"] for r in rows], ["ZF-3"] if blocked else [])

    @patch.dict(ranking.CURRENT, dict(ranking.CURRENT, status="Approved", owner="Synthetic owner"))
    def test_all_queue_filters_sorts_and_visibility_match_uncached_selection(self) -> None:
        frozen = datetime.now(UTC)

        class FrozenDatetime(datetime):
            @classmethod
            def now(cls, tz: Any = None) -> "FrozenDatetime":
                return cls.fromtimestamp(frozen.timestamp(), tz)

        with patch.object(taskqueues, "datetime", FrozenDatetime):
            self._queue_parity()

    def _queue_parity(self) -> None:
        data = dataset(queue_cases(90))
        data["as_of"] = AS_OF
        with tempfile.TemporaryDirectory() as tmp:
            seed = Path(tmp) / "synthetic.json"
            seed.write_text(json.dumps(data))
            for sql in (False, True):
                store = (
                    SqlStore(str(seed), str(seed.with_suffix(".sqlite")))
                    if sql
                    else Store(str(seed))
                )
                try:
                    for queue, _, _ in taskqueues.DEFINITIONS:
                        for sort in (
                            "urgent",
                            "waiting",
                            "name",
                            "contact",
                            "visit",
                            "bogus",
                            "",
                            None,
                        ):
                            for user, view, filters, query in (
                                (STAFF[1], "all", {}, ""),
                                (STAFF[1], "mine", {}, ""),
                                (STAFF[0], "all", {}, ""),
                                (STAFF[1], "closed", {}, ""),
                                (STAFF[0], "mine", {"area": "North", "flag": "long"}, ""),
                                (STAFF[1], "all", {"wave": "Wave 1", "owner": "PM-01"}, "TE"),
                                (STAFF[1], "all", {"flag": "nodecision"}, ""),
                            ):
                                args = dict(
                                    view=view,
                                    filters=dict(filters, queue=queue),
                                    q=query,
                                    sort=sort,
                                    limit=7,
                                    offset=2,
                                )
                                with self.subTest(sql=sql, queue=queue, args=args):
                                    actual = store.page_cases(user, **args)

                                    def uncached(
                                        name: str, target: Store = store
                                    ) -> list[dict[str, Any]]:
                                        return [
                                            c
                                            for c in target.cases.values()
                                            if name in target.work_context(c, None)["queues"]
                                        ]

                                    with patch.object(store, "_queue_candidates", new=uncached):
                                        expected = store.page_cases(user, **args)
                                    self.assertEqual(actual, expected)
                finally:
                    if isinstance(store, SqlStore):
                        store.db.close()

    def test_warm_pages_exports_and_denials_do_not_rescan_context(self) -> None:
        data = dataset(queue_cases(90))
        data["as_of"] = AS_OF
        for sql in (False, True):
            with self.subTest(sql=sql), tempfile.TemporaryDirectory() as tmp:
                store = open_store(tmp, sql, data)
                try:
                    store.page_cases(STAFF[1], "all", filters={"queue": "new"}, limit=2)
                    for user in (STAFF[0], STAFF[1]):
                        for queue, _, _ in taskqueues.DEFINITIONS:
                            with patch.object(
                                store, "work_context", wraps=store.work_context
                            ) as ctx:
                                page = store.page_cases(
                                    user, "mine", filters={"queue": queue}, limit=2
                                )
                                self.assertEqual(ctx.call_count, len(page["items"]))
                            with patch.object(
                                store, "work_context", wraps=store.work_context
                            ) as ctx:
                                rows = store.list_cases(user, "all", filters={"queue": queue})
                                self.assertEqual(ctx.call_count, len(rows))
                                self.assertEqual(
                                    len(store.export_csv(rows).splitlines()), len(rows) + 1
                                )
                    with patch.object(store, "_queue_candidates", side_effect=AssertionError):
                        for user, filters, error in (
                            (STAFF[2], {"queue": "new"}, PermissionError),
                            (STAFF[1], {"queue": "invented"}, ValueError),
                        ):
                            with self.assertRaises(error):
                                store.page_cases(user, "all", filters=filters, limit=2)
                        with self.assertRaises(PermissionError):
                            store.page_cases(STAFF[0], "closed", filters={"queue": "new"})
                        closed = store.page_cases(STAFF[1], "closed", filters={"queue": "new"})
                        self.assertEqual(closed["total"], sum(c["closed"] for c in data["cases"]))
                finally:
                    if sql:
                        store.db.close()

    def test_snapshot_policy_and_current_day_invalidate_membership(self) -> None:
        for sql in (False, True):
            with self.subTest(sql=sql), tempfile.TemporaryDirectory() as tmp:
                data: dict[str, Any] = copy.deepcopy(DATA)
                data["as_of"] = AS_OF
                data["cases"][0]["stage_since"] = AS_OF
                data["cases"][2]["resident"]["first_contact_at"] = "2026-01-01"
                store = open_store(tmp, sql, data)
                try:

                    def ids(queue: str, target: Store = store) -> set[str]:
                        return {
                            r["id"]
                            for r in target.list_cases(
                                DATA["staff"][1], "all", filters={"queue": queue}
                            )
                        }

                    self.assertEqual(ids("new"), {"ZF-1"})
                    store.as_of = "2026-11-01"
                    self.assertEqual(ids("new"), set())
                    self.assertEqual(ids("priority"), set())
                    approved = dict(ranking.CURRENT, status="Approved", owner="Synthetic owner")
                    with patch.dict(ranking.CURRENT, approved):
                        self.assertEqual(ids("priority"), set(store.cases))
                    self.assertEqual(ids("priority"), set())
                    with patch("zava_forward.core.controls.today", return_value="2026-10-16"):
                        self.assertNotIn("ZF-3", ids("blocked"))
                    with patch("zava_forward.core.controls.today", return_value="2032-01-01"):
                        self.assertIn("ZF-3", ids("blocked"))
                    store.as_of = "invalid"
                    with self.assertRaises(ValueError):
                        ids("new")
                    store.as_of = AS_OF
                    self.assertEqual(ids("new"), {"ZF-1"})
                finally:
                    if sql:
                        store.db.close()

    def test_saved_case_and_shared_changes_invalidate_json_and_other_sql_process(self) -> None:
        for sql in (False, True):
            with self.subTest(sql=sql), tempfile.TemporaryDirectory() as tmp:
                data = fixture()
                data["as_of"] = AS_OF
                writer = open_store(tmp, sql, data)
                reader = open_store(tmp, sql) if sql else writer
                try:

                    def ids(queue: str, target: Store = reader) -> set[str]:
                        return {
                            r["id"]
                            for r in target.list_cases(
                                DATA["staff"][1], "all", filters={"queue": queue}
                            )
                        }

                    self.assertEqual(ids("blocked"), set())
                    with writer.lock:
                        writer.data["buildings"][0]["holds"].append(hold())
                        writer.save()
                    self.assertEqual(ids("blocked"), {"ZF-2"})
                    with writer.lock:
                        writer.data["buildings"][0]["holds"].clear()
                        writer.save()
                    self.assertEqual(ids("blocked"), set())
                    self.assertEqual(ids("unowned"), set())
                    writer.offer_handoff(
                        data["staff"][0],
                        "ZF-2",
                        data["staff"][1]["email"],
                        metadata=change_metadata(writer, "ZF-2"),
                    )
                    self.assertEqual(ids("unowned"), {"ZF-2"})
                    writer.withdraw_handoff(data["staff"][0], "ZF-2")
                    self.assertEqual(ids("unowned"), set())
                    with writer.lock:
                        case = writer._case("ZF-2")
                        case.update(closed=True, stage_since=AS_OF)
                        writer.save()
                    self.assertNotIn("ZF-2", ids("new"))
                finally:
                    if sql:
                        reader.db.close()
                        writer.db.close()

    def test_filter_before_paging_sort_export_and_unchanged_records(self) -> None:
        data: dict[str, Any] = copy.deepcopy(DATA)
        data["as_of"] = AS_OF
        data["cases"] = []
        for i in range(120):
            case = copy.deepcopy(DATA["cases"][0])
            case.update(id=f"Q-{i:03}", stage_since="2026-10-09" if i % 2 == 0 else "2026-10-01")
            case["resident"]["name"] = f"Person {119 - i:03}"
            data["cases"].append(case)
        with tempfile.TemporaryDirectory() as tmp:
            seed = Path(tmp) / "seed.json"
            seed.write_text(json.dumps(data))
            for sql in (False, True):
                with self.subTest(sql=sql):
                    store = (
                        SqlStore(str(seed), str(seed.with_suffix(".sqlite")))
                        if sql
                        else (Store(str(seed)))
                    )
                    try:
                        user = data["staff"][0]
                        before = copy.deepcopy(store.data)
                        filters = dict(queue="new", area="Test", wave="Wave 1", owner="RLO-01")
                        first = store.page_cases(user, filters=filters, limit=50)
                        second = store.page_cases(
                            user, filters=filters, limit=50, after=first["next_cursor"]
                        )
                        expected = [f"Q-{i:03}" for i in range(0, 120, 2)]
                        actual = [r["id"] for r in first["items"] + second["items"]]
                        self.assertEqual(actual, expected)
                        self.assertEqual(first["total"], 60)
                        self.assertEqual(second["total"], 60)
                        self.assertEqual(len(set(actual)), 60)
                        by_name = store.list_cases(user, filters=filters, sort="name")
                        self.assertEqual([r["id"] for r in by_name], expected[::-1])
                        self.assertEqual(len(store.export_csv(by_name).splitlines()), 61)
                        detail = store.detail(first["items"][0]["id"], user)
                        self.assertEqual(first["items"][0]["work"], detail["work"])
                        self.assertEqual(store.data, before)
                        with self.assertRaises(ValueError):
                            store.page_cases(user, filters={"queue": "invented"}, limit=50)
                    finally:
                        if isinstance(store, SqlStore):
                            store.db.close()


if __name__ == "__main__":
    unittest.main()


class SafeguardingClockInputs(unittest.TestCase):
    def test_string_owner_and_invalid_due_date_do_not_raise(self) -> None:
        case = copy.deepcopy(DATA["cases"][0])
        case["funding_ok"] = True
        case["safeguarding_items"] = [
            dict(owner="  Sam Guard  ", response_due_at=12345),
            dict(owner=dict(name="  ", role=7), response_due_at="not-a-date"),
        ]
        first, second = evaluate(case)["safeguarding_clocks"]
        self.assertEqual(first["owner"], "Sam Guard")
        self.assertEqual(first["response_due_at"], "Unknown")
        self.assertFalse(second["owner_named"])
        self.assertEqual(second["response_state"], "Unknown")


class QueueHelperBoundaries(unittest.TestCase):
    NOW = datetime(2026, 10, 16, 12, tzinfo=UTC)

    def test_queue_filter_accepts_blank_and_published_keys_only(self) -> None:
        taskqueues.validate_queue("")
        for key, _, _ in taskqueues.DEFINITIONS:
            taskqueues.validate_queue(key)
        with self.assertRaises(ValueError):
            taskqueues.validate_queue("everything")

    def test_instant_parses_only_recorded_instants(self) -> None:
        for bad in (None, 5, "", "not a date", "2026-10-16T12:00:00"):
            self.assertIsNone(taskqueues.instant(bad))
        self.assertEqual(taskqueues.instant("2026-10-16"), datetime(2026, 10, 16, tzinfo=UTC))
        self.assertEqual(
            taskqueues.instant("2026-10-16T13:00:00+01:00"), datetime(2026, 10, 16, 12, tzinfo=UTC)
        )

    def test_timing_needs_a_completion_not_after_the_snapshot(self) -> None:
        now = self.NOW
        self.assertEqual(taskqueues.timing("2026-10-16", "2026-10-16T12:00:00Z", now), "Completed")
        self.assertEqual(taskqueues.timing("2026-10-15", None, now), "Overdue")
        self.assertEqual(taskqueues.timing("2026-10-17", None, now), "Open")
        self.assertEqual(taskqueues.timing(None, None, now), "Unknown")
        self.assertEqual(taskqueues.timing("2026-10-15", "2026-10-17T00:00:00Z", now), "Overdue")

    def test_safeguarding_label_needs_reason_visibility(self) -> None:
        self.assertEqual(taskqueues.safe_category("Safeguarding concern", False), "Safety review")
        self.assertEqual(
            taskqueues.safe_category("Safeguarding concern", True), "Safeguarding concern"
        )
        self.assertEqual(taskqueues.safe_category("Damp", False), "Damp")
        self.assertEqual(taskqueues.safe_category(None, False), "Unknown")

    def test_priority_queue_needs_approved_policy_with_a_named_owner(self) -> None:
        self.assertTrue(taskqueues.approved_priority({"status": "Approved", "owner": "Ops"}))
        for owner in (None, "", "Unknown", "to be named"):
            self.assertFalse(taskqueues.approved_priority({"status": "Approved", "owner": owner}))
        self.assertFalse(taskqueues.approved_priority({"status": "Draft", "owner": "Ops"}))

    def test_open_safety_item_fails_closed_on_unclear_state(self) -> None:
        self.assertFalse(taskqueues.is_open_safety_item({"released": True}))
        self.assertTrue(taskqueues.is_open_safety_item({"released": "yes"}))
        self.assertTrue(taskqueues.is_open_safety_item({"released": False, "status": "Open"}))
        self.assertTrue(taskqueues.is_open_safety_item({}))
        for status in (" Closed ", "RESOLVED", "released"):
            self.assertFalse(taskqueues.is_open_safety_item({"status": status}))

    def test_malformed_safety_containers_count_as_open_safety(self) -> None:
        self.assertFalse(taskqueues.has_open_safety({}))
        self.assertFalse(taskqueues.has_open_safety({"hazards": [{"status": "Closed"}]}))
        for case in (
            {"hazards": "none"},
            {"hazards": [{"status": "Closed"}, "note"]},
            {"safeguarding_items": {"status": "Closed"}},
            {"safeguarding": "see notes"},
            {"safeguarding": [{"status": "Closed"}, 3]},
        ):
            with self.subTest(case=case):
                self.assertTrue(taskqueues.has_open_safety(case))

    def test_open_safeguarding_ignores_note_only_containers_and_closed_items(self) -> None:
        self.assertFalse(taskqueues.has_open_safeguarding({"safeguarding": {"note": "text"}}))
        self.assertFalse(
            taskqueues.has_open_safeguarding({"safeguarding_items": [{"status": "closed"}]})
        )
        self.assertTrue(
            taskqueues.has_open_safeguarding({"safeguarding": {"status": "Open", "id": "S1"}})
        )
        self.assertTrue(taskqueues.has_open_safeguarding({"safeguarding_items": [{"id": "S2"}]}))
        self.assertTrue(
            taskqueues.has_open_safeguarding({"hazards": [{"category": "Safeguarding concern"}]})
        )
        self.assertFalse(taskqueues.has_open_safeguarding({"hazards": [{"category": "Damp"}]}))

    def test_safeguarding_item_kind_and_unrecorded_owner_tokens(self) -> None:
        self.assertTrue(taskqueues.is_safeguarding_item({}, default_kind="safeguarding"))
        self.assertTrue(taskqueues.is_safeguarding_item({"kind": " Safeguarding "}))
        self.assertTrue(taskqueues.is_safeguarding_item({"category": "Safeguarding concern"}))
        self.assertFalse(taskqueues.is_safeguarding_item({"category": "Damp"}))
        for value in ("", "  TBD ", "Unassigned", "To be named", 7, None):
            self.assertIsNone(taskqueues._clean_name(value))
        self.assertEqual(taskqueues._clean_name("  A. Khan "), "A. Khan")
        self.assertEqual(taskqueues.accountable_owner("  "), taskqueues.ESCALATION_OWNER)
