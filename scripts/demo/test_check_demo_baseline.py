"""Tests for the read-only demo baseline check (issue 2784)."""

from __future__ import annotations

import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_demo_baseline as cdb

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=UTC)


def good_case() -> dict:
    return {
        "checklist": [
            {"kind": "EPC", "present": True},
            {"kind": "Survey", "present": True},
            {"kind": "Design", "present": False},
            {"kind": "Consent", "present": False},
        ],
        "owner": "Aadi Kapoor",
        "stock_epc": {"survey_status": "Not surveyed"},
        "funding_ok": False,
        "decision": {"status": "Not yet asked"},
        "days_in_stage": 212,
        "handoff": {
            "accountable_owner": "Aadi Kapoor",
            "proposed_receiver": "Miguel Garcia",
            "confirmed_receiver": None,
            "overdue": True,
            "due_at": "2026-10-16T08:00+00:00",
            "status": "Sent",
            "escalation_next_action": FIXED_NEXT,
        },
    }


def statuses(checks: list[cdb.Check]) -> list[str]:
    return [c.status for c in checks]


class FlagshipTests(unittest.TestCase):
    def test_baseline_case_passes(self) -> None:
        self.assertEqual(set(statuses(cdb.check_flagship(good_case(), []))), {cdb.PASS})

    def test_uploaded_design_and_ai_proposal_fail(self) -> None:
        case = good_case()
        case["checklist"][2]["present"] = True
        checks = cdb.check_flagship(
            case,
            [
                {"case_id": "ZF-2025-0031", "state": "ready"},
                {"case_id": "ZF-2025-0031", "state": "disabled"},
                {"case_id": "ZF-2025-0031", "state": "rejected", "review": {"action": "reject"}},
            ],
        )
        failed = [c.name for c in checks if c.status == cdb.FAIL]
        self.assertEqual(
            failed, ["EPC and Survey present, Design and Consent absent", "0 AI suggestions"]
        )
        self.assertIn("1 unreviewed", checks[-1].detail)

    def test_unseeded_readable_file_fails_gap_check_row(self) -> None:
        case = good_case()
        case["documents"] = [
            {"id": "D1", "ai_derivative": None},
            {"id": "s1", "ai_derivative": "synthetic_safe", "demo_document_seed": {"gap": None}},
            {"id": "x9", "ai_derivative": "synthetic_safe"},
        ]
        failed = [c for c in cdb.check_flagship(case, []) if c.status == cdb.FAIL]
        self.assertEqual(
            [c.name for c in failed], ["gap check reads only the seeded EPC and Survey files"]
        )
        self.assertIn("x9", failed[0].detail)
        self.assertNotIn("s1", failed[0].detail)

    def test_ledger_history_rows_are_not_suggestions(self) -> None:
        rows = [
            {"case_id": "ZF-2025-0031", "state": "disabled"},
            {"case_id": "ZF-2025-0031", "state": "failed"},
            {"case_id": "ZF-2025-0031", "state": "rejected", "review": {"action": "reject"}},
        ]
        self.assertEqual(set(statuses(cdb.check_flagship(good_case(), rows))), {cdb.PASS})

    def test_confirmed_handoff_fails(self) -> None:
        case = good_case()
        case["handoff"]["confirmed_receiver"] = "Miguel Garcia"
        self.assertIn(cdb.FAIL, statuses(cdb.check_flagship(case, [])))


LIVE_BEFORE_NEXT = (
    "Escalate overdue handoff to Aadi Kapoor; Aadi Kapoor remains accountable owner and must "
    "keep chasing Miguel Garcia."
)
FIXED_NEXT = (
    "Chase or escalate the overdue handoff to Miguel Garcia. Aadi Kapoor remains accountable."
)


def drift_case(fixed: bool) -> dict:
    """Documents and next action of ZF-2025-0031: the 4 December live state, or the fixed state."""
    docs = [
        {"name": "EPC certificate.pdf", "generated": True},
        {"name": "epic113-probe-clean.txt"},
        {"name": "demo-assessment-ZF-2025-0031.txt"},
        {"name": "epc-certificate.txt", "demo_document_seed": {}},
    ]
    if not fixed:
        docs += [{"name": "epc-43-twyford-close.txt"}, {"name": "epic113-probe-pending.txt"}]
    case = good_case()
    case["documents"] = docs
    case["handoff"]["escalation_next_action"] = FIXED_NEXT if fixed else LIVE_BEFORE_NEXT
    return case


def gap_result(**over: object) -> dict:
    items = [
        {"kind": "EPC", "status": "likely present", "probability": 0.9, "source": {"id": "e"}},
        {"kind": "Survey", "status": "likely present", "probability": 0.99, "source": {"id": "s"}},
        {
            "kind": "Design",
            "status": "likely missing",
            "probability": 0.02,
            "source": None,
            "note": "No Design document on file.",
        },
        {
            "kind": "Consent",
            "status": "likely missing",
            "probability": 0.01,
            "source": None,
            "note": "No Consent document on file.",
        },
    ]
    result = {"outcome": "proposed", "model_calls": 1, "items": items, "reason": None}
    result.update(over)
    return result


class DriftTests(unittest.TestCase):
    def failed(self, checks: list[cdb.Check]) -> list[str]:
        return [c.name for c in checks if c.status == cdb.FAIL]

    def test_live_before_state_fails_each_drift_row(self) -> None:
        checks = cdb.check_drift(drift_case(False), "Done", drift_case(False))
        self.assertEqual(
            self.failed(checks),
            [
                "only the baseline documents on file",
                "Assessment step is not Done",
                "next action wording",
                "ZF-2025-0029 next action wording",
            ],
        )
        self.assertIn("epc-43-twyford-close.txt", checks[0].detail)

    def test_fixed_state_passes(self) -> None:
        other = drift_case(True)
        checks = cdb.check_drift(drift_case(True), "Earlier step not confirmed", other)
        self.assertEqual(set(statuses(checks)), {cdb.PASS})

    def test_unreadable_strip_is_blocked_not_pass(self) -> None:
        checks = cdb.check_drift(drift_case(True), None, None)
        self.assertEqual(
            [c.status for c in checks if "Assessment" in c.name or "0029" in c.name],
            [cdb.BLOCKED, cdb.BLOCKED],
        )

    def test_assessment_text_comes_from_the_shipped_journey(self) -> None:
        case = {"stage": "Waiting for block programme", "closed": False, "work": {"blockers": []}}
        case["checklist"] = good_case()["checklist"]
        self.assertEqual(cdb.assessment_step_text(case), "Earlier step not confirmed")
        case["checklist"] = [{"kind": "Design", "present": True}]
        self.assertEqual(cdb.assessment_step_text(case), "Done")


class GapCheckTests(unittest.TestCase):
    def failed(self, checks: list[cdb.Check]) -> list[str]:
        return [c.name for c in checks if c.status == cdb.FAIL]

    def test_baseline_pattern_passes(self) -> None:
        case = good_case()
        self.assertEqual(set(statuses(cdb.check_gap(gap_result(), case, dict(case)))), {cdb.PASS})

    def test_live_before_result_fails(self) -> None:
        items = gap_result()["items"]
        items[0].update(status="uncertain", probability=0.708)
        items[2].update(status="uncertain", probability=0.579, source={"id": "e", "name": "epc"})
        items[3].update(source={"id": "e", "name": "epc"})
        checks = cdb.check_gap(gap_result(items=items, model_calls=2), good_case(), good_case())
        self.assertEqual(
            self.failed(checks),
            [
                "EPC and Survey likely present, Design and Consent likely missing",
                "each item carries a real source",
                "1 model call",
            ],
        )

    def test_unsourced_item_detail_names_its_note(self) -> None:
        items = gap_result()["items"]
        items[0].update(
            source=None, note="A filed EPC file has no stored content; a person reads it."
        )
        checks = cdb.check_gap(gap_result(items=items), good_case(), good_case())
        row = next(c for c in checks if c.name == "each item carries a real source")
        self.assertEqual(row.status, cdb.FAIL)
        self.assertIn("EPC (A filed EPC file has no stored content", row.detail)

    def test_changed_case_fails_but_clock_fields_do_not(self) -> None:
        before, after = good_case(), good_case()
        after["handoff"]["elapsed_hours"] = 5.5
        self.assertEqual(self.failed(cdb.check_gap(gap_result(), before, after)), [])
        after["checklist"][2]["present"] = True
        self.assertEqual(
            self.failed(cdb.check_gap(gap_result(), before, after)), ["case unchanged"]
        )

    def test_abstained_run_is_not_a_pass(self) -> None:
        checks = cdb.check_gap(
            {"outcome": "abstained", "reason": "rate-limited", "model_calls": 1},
            good_case(),
            good_case(),
        )
        self.assertEqual(statuses(checks), [cdb.BLOCKED])
        self.assertIn("rate-limited", checks[0].detail)

    def test_gap_post_is_the_only_write_the_reader_allows(self) -> None:
        class Ctx:
            def __init__(self) -> None:
                self.calls: list[tuple[str, str]] = []

            def post(self, url: str, **kw: object) -> object:
                self.calls.append(("POST", url))
                return type("R", (), {"ok": True, "json": lambda self: {}})()

        ctx = Ctx()
        reader = cdb.StaffReader(ctx, "https://x.test")
        with self.assertRaises(cdb.ReadOnlyViolation):
            reader.request("POST", "/api/cases/ZF-2025-0031/gap-check")
        reader.run_gap_check()
        self.assertEqual(ctx.calls, [("POST", "https://x.test/api/cases/ZF-2025-0031/gap-check")])

    def test_gap_post_retries_once_after_a_busy_lock(self) -> None:
        class Ctx:
            def __init__(self, statuses: list[int]) -> None:
                self.statuses = statuses

            def post(self, url: str, **kw: object) -> object:
                status = self.statuses.pop(0)
                return type(
                    "R", (), {"ok": status == 200, "status": status, "json": lambda self: {"n": 1}}
                )()

        with mock.patch.object(cdb.time, "sleep") as sleep:
            self.assertEqual(
                cdb.StaffReader(Ctx([500, 200]), "https://x").run_gap_check(), {"n": 1}
            )
            sleep.assert_called_once_with(10)
            for statuses in ([500, 500], [403]):
                ctx = Ctx(statuses)
                with self.assertRaises(RuntimeError):
                    cdb.StaffReader(ctx, "https://x").run_gap_check()


class SensorTests(unittest.TestCase):
    def items(self, granted: int, declined: int) -> list[dict]:
        home = iter(cdb.COHORT_HOMES)
        rows = [{"id": next(home), "sensor": {"state": "fresh"}} for _ in range(granted)]
        rows += [
            {"id": next(home), "sensor": {"state": "consent-withheld"}} for _ in range(declined)
        ]
        # homes outside the cohort never count, whatever their state
        rows += [{"id": f"ZF-2025-9{n:03d}", "sensor": {"state": "fresh"}} for n in range(70)]
        return rows

    def test_ten_ten_mix(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1], "latest": {}}
        checks = cdb.check_sensors(self.items(10, 10), ok, ok)
        self.assertEqual(checks[0].status, cdb.PASS)
        self.assertEqual(checks[1].status, cdb.BLOCKED)

    def test_old_readings_still_count_as_granted(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1], "latest": {}}
        rows = self.items(10, 10)
        for state in ("offline", "future-dated"):
            rows[0]["sensor"]["state"] = state
            self.assertEqual(cdb.check_sensors(rows, ok, ok)[0].status, cdb.PASS)

    def test_wrong_mix_fails(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1]}
        self.assertEqual(cdb.check_sensors(self.items(11, 9), ok, ok)[0].status, cdb.FAIL)


def good_priority() -> dict:
    ranks = {
        "ZF-2025-0331": 7,
        "ZF-2025-0031": 27,
        "ZF-2025-0032": 28,
        "ZF-2025-0148": 4,
        "ZF-2025-0150": 5,
    }
    return {
        "source": "template",
        "validated": False,
        "validation_failure": "no_cited_items",
        "items": [{"case_id": k, "rank": v} for k, v in ranks.items()],
    }


class RehearsalFixTests(unittest.TestCase):
    """Issue 2832: briefing, second opinion, sensor wording and runbook match the build."""

    def test_second_opinion_matches_rehearsal_order_and_ranks(self) -> None:
        self.assertEqual(set(statuses(cdb.check_second_opinion(good_priority()))), {cdb.PASS})

    def test_old_rank_26_and_missing_failure_code_fail(self) -> None:
        rec = good_priority()
        rec["items"][1]["rank"] = 26
        self.assertEqual(statuses(cdb.check_second_opinion(rec)), [cdb.FAIL, cdb.PASS])
        rec = good_priority()
        del rec["validation_failure"]
        self.assertEqual(statuses(cdb.check_second_opinion(rec)), [cdb.PASS, cdb.FAIL])

    def test_model_written_second_opinion_needs_no_failure_code(self) -> None:
        rec = good_priority()
        rec.update(source="ai", validated=True)
        del rec["validation_failure"]
        self.assertEqual(set(statuses(cdb.check_second_opinion(rec))), {cdb.PASS})

    def test_briefing_label_must_follow_source(self) -> None:
        ai = {
            "source": "ai",
            "label": "AI suggestion, not approved. Unverified",
            "scope": "programme",
        }
        rules = {"source": "template", "label": "Summary by rules", "scope": "programme"}
        self.assertEqual(set(statuses(cdb.check_briefing(ai))), {cdb.PASS})
        self.assertEqual(set(statuses(cdb.check_briefing(rules))), {cdb.PASS})
        wrong = dict(rules, label="AI suggestion, not approved")
        self.assertEqual(statuses(cdb.check_briefing(wrong)), [cdb.FAIL])
        self.assertEqual(statuses(cdb.check_briefing(dict(ai, scope="assigned"))), [cdb.FAIL])

    def test_withheld_home_must_show_withheld_alert_not_stale_alert(self) -> None:
        base = {
            "state": "consent-withheld",
            "readings": [],
        }
        self.assertEqual(set(statuses(cdb.check_resident_home(base))) - {cdb.BLOCKED}, {cdb.PASS})
        stale = dict(base, state="ok", freshness="stale")
        self.assertIn(cdb.FAIL, statuses(cdb.check_resident_home(stale)))

    def test_quality_home_must_be_fresh(self) -> None:
        ok = {"state": "ok", "freshness": "fresh", "readings": [1], "latest": {}}
        stale = dict(ok, freshness="stale")
        rows = SensorTests().items(10, 10)
        self.assertEqual(cdb.check_sensors(rows, ok, ok)[-1].status, cdb.PASS)
        self.assertEqual(cdb.check_sensors(rows, ok, stale)[-1].status, cdb.FAIL)

    def test_docs_check_fails_on_old_rank_and_passes_on_current_text(self) -> None:
        good = "rank 27\nSummarised by AI\nnot stored while sharing is off\n## 09:00 UTC pre-flight"
        self.assertEqual(
            set(statuses(cdb.check_docs({"runbook": good, "script": good}))), {cdb.PASS}
        )
        bad = good.replace("rank 27", "rank 26")
        self.assertIn(cdb.FAIL, statuses(cdb.check_docs({"runbook": bad, "script": good})))
        self.assertIn(cdb.FAIL, statuses(cdb.check_docs({"runbook": good, "script": bad})))


class OutcomeTests(unittest.TestCase):
    def test_exit_code_ignores_optional_blocked_only(self) -> None:
        optional = cdb.Check("AI", "model call", cdb.NOT_RUN, "", required=False)
        self.assertEqual(cdb.exit_code([cdb.Check("a", "b", cdb.PASS, ""), optional]), 0)
        self.assertEqual(cdb.exit_code([cdb.Check("a", "b", cdb.BLOCKED, "")]), 1)
        self.assertEqual(cdb.exit_code([cdb.Check("a", "b", cdb.FAIL, "")]), 1)

    def test_unreadable_source_is_blocked_not_pass(self) -> None:
        def get(path: str) -> dict:
            raise RuntimeError("HTTP 503")

        checks = cdb.collect(get, NOW)
        self.assertTrue(checks)
        self.assertEqual(set(statuses(checks)) - {cdb.NOT_RUN}, {cdb.BLOCKED})

    def test_release_expiry_bound_and_warning(self) -> None:
        tasks = {"registered_tasks": [{"release": {"version": "demo-2600-2026-11-30"}}]}
        count, bound = cdb.release_expiry_bound(tasks)
        self.assertEqual((count, bound.date().isoformat()), (1, "2026-12-14"))
        out = cdb.check_ai({"sources": []}, 0, tasks, False)
        self.assertEqual(out[2].status, cdb.BLOCKED)
        self.assertNotIn("WARN", out[2].detail)
        self.assertIn("not the stored expiry", out[2].detail)

    def test_wow_requires_flagship(self) -> None:
        row = {"case_id": "ZF-2025-0031", "needs_escalation": True, "chase_owner_code": "A"}
        self.assertEqual(cdb.check_wow([row], "A")[0].status, cdb.PASS)
        self.assertEqual(cdb.check_wow([row], "B")[0].status, cdb.FAIL)


class MapTests(unittest.TestCase):
    def test_viewport_count_that_differs_from_the_list_without_a_label_fails(self) -> None:
        old = {"total": 12, "items": []}
        self.assertEqual(statuses(cdb.check_map_count(old, 46)), [cdb.FAIL])

    def test_selected_count_labels_the_viewport_difference(self) -> None:
        new = {"total": 12, "selected": 46, "items": []}
        self.assertEqual(statuses(cdb.check_map_count(new, 46)), [cdb.PASS])
        self.assertEqual(statuses(cdb.check_map_count({"total": 46, "items": []}, 46)), [cdb.PASS])
        self.assertEqual(
            statuses(cdb.check_map_count({"total": 12, "selected": 40}, 46)), [cdb.FAIL]
        )

    def test_flagship_must_be_in_the_filtered_map(self) -> None:
        items = [
            {"id": "ZF-2025-0031", "lat": 1.0, "lon": 2.0},
            {"id": "ZF-2025-0041", "lat": 1.0, "lon": 2.0},
        ]
        self.assertEqual(statuses(cdb.check_shared_coordinates(items)), [cdb.PASS])
        self.assertEqual(statuses(cdb.check_shared_coordinates(items[1:])), [cdb.FAIL])

    def test_reader_must_close_on_navigation(self) -> None:
        self.assertEqual(statuses(cdb.check_dialog_source("dialog.close()")), [cdb.FAIL])
        self.assertEqual(
            statuses(
                cdb.check_dialog_source("addEventListener('hashchange', () => dialog.close())")
            ),
            [cdb.PASS],
        )
        source = cdb.READER_SOURCE.read_text(encoding="utf-8")
        self.assertEqual(statuses(cdb.check_dialog_source(source)), [cdb.PASS])


class FakeLocator:
    def __init__(self, page: FakePage, kind: str, index: int = 0) -> None:
        self.page, self.kind, self.index = page, kind, index
        self.first = self

    def wait_for(self, timeout: int = 0) -> None:
        return None

    def count(self) -> int:
        if self.kind == "group":
            return self.page.groups
        return 1 if self.kind == "picker" and self.page.picker_open else 0

    def nth(self, index: int) -> FakeLocator:
        return FakeLocator(self.page, self.kind, index)

    def locator(self, selector: str) -> FakeLocator:
        return self

    def dispatch_event(self, name: str, timeout: int = 120000) -> None:
        self.page.timeouts.append(timeout)
        if self.page.broken_markers > self.index:
            raise TimeoutError("marker re-rendered")
        self.page.picker_open = True

    def click(self, timeout: int = 0) -> None:
        return None


class FakePage:
    def __init__(self, groups: int, broken_markers: int) -> None:
        self.groups, self.broken_markers = groups, broken_markers
        self.picker_open = False
        self.timeouts: list[int] = []

    def goto(self, url: str, wait_until: str = "") -> None:
        return None

    def get_by_role(self, role: str, name: str = "") -> FakeLocator:
        return FakeLocator(self, "button")

    def select_option(self, selector: str, value: str) -> None:
        return None

    def locator(self, selector: str, has_text: str = "") -> FakeLocator:
        return FakeLocator(self, "group" if selector == ".map-group" else "picker")

    def wait_for_url(self, pattern: str, timeout: int = 0) -> None:
        return None


class MapRouteTests(unittest.TestCase):
    def test_stale_marker_is_skipped_with_a_short_timeout(self) -> None:
        page = FakePage(groups=2, broken_markers=1)
        check = cdb.map_route(page, "https://x.example")
        self.assertEqual(check.status, cdb.PASS, check.detail)
        self.assertEqual(set(page.timeouts), {5000})

    def test_every_marker_stale_fails_without_raising(self) -> None:
        check = cdb.map_route(FakePage(groups=2, broken_markers=2), "https://x.example")
        self.assertEqual(check.status, cdb.FAIL)
        self.assertIn("no picker lists", check.detail)


class MapRouteUnreadableTests(unittest.TestCase):
    def test_overview_timeout_before_any_click_is_blocked_not_fail(self) -> None:
        class SlowPage(FakePage):
            def goto(self, url: str, wait_until: str = "") -> None:
                raise TimeoutError("overview")

        check = cdb.map_route(SlowPage(groups=1, broken_markers=0), "https://x.example")
        self.assertEqual(check.status, cdb.BLOCKED)

    def test_map_that_never_renders_is_blocked_not_fail(self) -> None:
        class NeverRenders(FakePage):
            def locator(self, selector: str, has_text: str = "") -> FakeLocator:
                loc = super().locator(selector, has_text)
                if selector == ".map-group":
                    loc.wait_for = self.raise_timeout  # type: ignore[method-assign]
                return loc

            @staticmethod
            def raise_timeout(timeout: int = 0) -> None:
                raise TimeoutError("map")

        check = cdb.map_route(NeverRenders(groups=0, broken_markers=0), "https://x.example")
        self.assertEqual(check.status, cdb.BLOCKED)


class LawAnswerTests(unittest.TestCase):
    """Issue 2828: the answer must state the three timescales from grounded provisions."""

    GOOD: ClassVar[dict] = {
        "kind": "answer",
        "answer_origin": "generative_model",
        "reply": "Emergency hazards: 24 hours. Significant hazards: investigate within 10 working "
        "days, then complete safety work within 5 working days.",
        "citations": [{"id": "reference/awaabs-law-phase-1-guidance-2025@v1#0006"}],
        "consumption": {"model_calls": 1, "thread_id": "CT-a91bdac3ae14459b"},
    }
    # Shapes recorded live on 2026-12-04 before the fix (case page, home page).
    CASE_CARD: ClassVar[dict] = dict(
        GOOD,
        answer_origin="decision_rule",
        reply="No missing item is recorded on this case card.",
        citations=[{"id": "reference/awaabs-law-regulations-2025@v2#0061"}],
    )
    REFUSAL: ClassVar[dict] = dict(
        GOOD,
        reply="The provided sources do not specify detailed requirements for damp and mould "
        "under Awaab's Law.",
    )

    def test_good_answer_passes(self) -> None:
        self.assertEqual(cdb.check_law_answer("home page", 1, self.GOOD, 12).status, cdb.PASS)

    def test_live_before_waits_fail_the_budget(self) -> None:
        for seconds in (21.2, 14.4 + 6, 31.6):
            with self.subTest(seconds):
                check = cdb.check_law_answer("home page", 1, self.GOOD, seconds)
                self.assertEqual(check.status, cdb.FAIL)
                self.assertIn("budget", check.detail)

    def test_chat_source_must_show_the_conversation_id(self) -> None:
        self.assertEqual(statuses(cdb.check_chat_source("renderUsage(x)")), [cdb.FAIL])
        source = cdb.CHAT_SOURCE.read_text(encoding="utf-8")
        self.assertEqual(statuses(cdb.check_chat_source(source)), [cdb.PASS])

    def test_pre_fix_answers_fail(self) -> None:
        for answer in (self.CASE_CARD, self.REFUSAL):
            self.assertEqual(cdb.check_law_answer("case page", 1, answer, 5).status, cdb.FAIL)

    def test_each_requirement_is_checked(self) -> None:
        cases = {
            "model calls": dict(self.GOOD, consumption={"model_calls": 0, "thread_id": "CT-1"}),
            "missing 5 working days": dict(self.GOOD, reply="24 hours and 10 working days."),
            "no Awaab's Law provision": dict(
                self.GOOD, citations=[{"id": "reference/uk-gdpr@v1#1"}]
            ),
            "no conversation id": dict(self.GOOD, consumption={"model_calls": 1}),
            "kind withheld": dict(self.GOOD, kind="withheld"),
        }
        for expect, answer in cases.items():
            with self.subTest(expect):
                check = cdb.check_law_answer("home page", 1, answer, 5)
                self.assertEqual(check.status, cdb.FAIL)
                self.assertIn(expect.split()[0], check.detail)

    def test_spend_held_fallback_names_the_hold(self) -> None:
        held = dict(
            self.GOOD,
            answer_origin="decision_rule",
            reply="The stored provisions state these timescales. Hold reason: liability-unknown.",
            consumption={
                "model_calls": 0,
                "thread_id": "CT-1",
                "provider_outcome": "spend-held",
            },
        )
        check = cdb.check_law_answer("home page", 1, held, 5)
        self.assertEqual(check.status, cdb.FAIL)
        self.assertIn("provider spend-held, hold liability-unknown", check.detail)

    def test_runs_cover_both_entries_three_times_and_block_on_error(self) -> None:
        asked: list[str] = []

        def ask(case_id: str, question: str) -> tuple[dict, float]:
            asked.append(case_id)
            if len(asked) == 6:
                raise RuntimeError("HTTP 500")
            return self.GOOD, 1.0

        checks = cdb.run_law_checks(ask)
        self.assertEqual(asked, ["ZF-2025-0031"] * 3 + [""] * 3)
        self.assertEqual([c.status for c in checks].count(cdb.PASS), 5)
        self.assertEqual(checks[-1].status, cdb.BLOCKED)

    def test_default_run_never_asks(self) -> None:
        def get(path: str):
            raise RuntimeError("offline")

        def ask(case_id: str, question: str):
            raise AssertionError("asked without the flag")

        cdb.collect(get, NOW, with_model_call=False, ask=ask)


def meter(**override: object) -> dict:
    body = {
        "window": {"calls_limit": 1_000_000, "calls_left": 999_950},
        "ledger": {"rows": 10_278, "capacity": 50_000, "rows_left": 39_722, "held": None},
        "recent": {"hours": 3, "rows_by_kind": {"reserved": 20, "completed": 20, "output": 18}},
    }
    body.update(override)
    return body


class MeterHeadroomTests(unittest.TestCase):
    def test_healthy_meter_passes_every_row(self) -> None:
        out = cdb.check_meter(meter(), NOW)
        self.assertEqual(len(out), 4)
        self.assertEqual(set(statuses(out)), {cdb.PASS})

    def test_fewer_than_twenty_window_calls_fails(self) -> None:
        low = meter(window={"calls_limit": 100, "calls_left": 19})
        self.assertEqual(cdb.check_meter(low, NOW)[0].status, cdb.FAIL)
        edge = meter(window={"calls_limit": 100, "calls_left": 20})
        self.assertEqual(cdb.check_meter(edge, NOW)[0].status, cdb.PASS)

    def test_ledger_full_or_held_fails_the_rehearsal_cause(self) -> None:
        held = {
            "rows": 10_001,
            "capacity": 10_000,
            "rows_left": 0,
            "held": "meter-capacity-reached",
        }
        out = cdb.check_meter(meter(ledger=held), NOW)
        self.assertEqual([c.status for c in out[1:3]], [cdb.FAIL, cdb.FAIL])

    def test_rows_must_cover_the_days_to_the_panel(self) -> None:
        thin = {"rows": 30_000, "capacity": 50_000, "rows_left": 20_000, "held": None}
        out = cdb.check_meter(meter(ledger=thin), NOW)
        self.assertEqual((out[1].status, out[2].status), (cdb.PASS, cdb.FAIL))

    def test_alert_flood_in_recent_hours_fails(self) -> None:
        flood = meter(recent={"hours": 3, "rows_by_kind": {"alert": 201}})
        self.assertEqual(cdb.check_meter(flood, NOW)[3].status, cdb.FAIL)
        edge = meter(recent={"hours": 3, "rows_by_kind": {"alert": 200}})
        self.assertEqual(cdb.check_meter(edge, NOW)[3].status, cdb.PASS)

    def test_missing_endpoint_blocks_not_passes(self) -> None:
        def get(path: str) -> dict:
            if path == "/api/ai/meter":
                raise RuntimeError("HTTP 404 for /api/ai/meter")
            raise RuntimeError("HTTP 503")

        rows = [c for c in cdb.collect(get, NOW) if "headroom" in c.name]
        self.assertEqual([c.status for c in rows], [cdb.BLOCKED])


class ReadOnlyTests(unittest.TestCase):
    def test_only_get_reaches_the_network(self) -> None:
        class Ctx:
            def __init__(self) -> None:
                self.calls: list[str] = []

            def get(self, url: str) -> None:
                self.calls.append(url)

        ctx = Ctx()
        reader = cdb.StaffReader(ctx, "https://x.example")
        for verb in ("POST", "PUT", "PATCH", "DELETE"):
            with self.assertRaises(cdb.ReadOnlyViolation):
                reader.request(verb, "/api/cases/ZF-2025-0031")
        reader.request("get", "/api/me")
        self.assertEqual(ctx.calls, ["https://x.example/api/me"])


if __name__ == "__main__":
    unittest.main()
