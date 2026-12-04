"""Issue 116: every role against every endpoint, contractor canaries, free-text notes (synthetic fixtures only)."""
import json
import re
import unittest
from pathlib import Path

from zava_forward.core import projection
from zava_forward.api import server
from zava_forward.core.assistants import Assistants
from test_role_matrix import Matrix, PHONE, REASON, RESIDENT, ROLES

NOTE_CANARY = "FREETEXT-CANARY-reason-in-a-note"
OUTCOME_CANARY = "OUTCOME-CANARY-reason"

SERVER_SRC = (Path(server.__file__)).read_text()

GET_ENDPOINTS = ["/api/coordinator?as_of=2026-10-10T12:00:00Z", "/api/me", "/api/account/photo", "/api/cases?view=all", "/api/cases?view=all&q=Quentin", "/api/cases?view=all&q=" + REASON,
                 "/api/cases.csv?view=all", "/api/cases/ZF-1", "/api/ranking/policy", "/api/ranking/snapshot", "/api/ranking/publication", "/api/ai/priority",
                 "/api/facets", "/api/stats", "/api/progress", "/api/closed-cases", "/api/closed-cases.csv",
                 "/api/map", "/api/visits?view=all", "/api/funding", "/api/briefing",
                 "/api/audit-check",
                 "/api/handoffs", "/api/handoffs/unaccepted", "/api/handoffs/unaccepted.csv", "/api/handoffs/unowned", "/api/handoffs/escalated", "/api/packages", "/api/workorders", "/api/workorders/WO-0001/job-pack", "/api/workorders/WO-0001/field-intake", "/api/handoffs.csv", "/api/packages.csv", "/api/workorders.csv", "/api/visits.csv", "/api/funding.csv", "/api/finance.csv", "/api/asset/stock-queue.csv", "/api/checklists.csv", "/api/form-schemas.csv", "/api/checklists", "/api/ai/report", "/api/ai/meter", "/api/ai/cohort-evaluation", "/api/ai/heldout-evaluation", "/api/finance", "/api/finance/exposure", "/api/asset/stock-queue", "/api/resident/choice-queue",
                 "/api/governance", "/api/continuity", "/api/continuity/export", "/api/exceptions", "/api/retention", "/api/data-protection", "/api/docs/ZF-1/none",
                 "/api/resident/choice-queue.csv?limit=2",
                 "/api/time/status", "/api/time/mine", "/api/time/mine.csv", "/api/time/report", "/api/time/report.csv", "/api/law/watch", "/api/law/sources", "/api/law/sources.csv", "/api/law/search?q=x",
                 "/api/law/cards", "/api/law/cards/reviews", "/api/law/cards/hazard-awareness-clock", "/api/law/alerts",
                 "/api/aftercare/form", "/api/aftercare/concerns", "/api/aftercare/concerns.csv", "/api/aftercare/evaluator",
                 "/api/assistants", "/api/assistants/forecast", "/api/assistants/rai-metrics", "/api/assistants/proposals", "/api/assistants/proposals.csv", "/api/assistants/simulation/quality", "/api/chat/status", "/api/chat/threads", "/api/chat/memory", "/api/buildings/SYN-B1",
                 "/api/form-schemas", "/api/cases/ZF-1/form-candidates", "/api/cases/ZF-1/form-review", "/api/cases/ZF-1/form-review/SYN-DRAFT/held-export", "/api/cases/ZF-1/form-review/SYN-DRAFT/proposal-freshness", "/api/nothing"]
POST_ENDPOINTS = [("/api/ranking/publish", {}), ("/api/workorders/WO-0001/field-capture", {}), ("/api/workorders/WO-0001/field-correct", {}), ("/api/workorders/WO-0001/field-acknowledge", {}), ("/api/workorders/WO-0001/field-escalate", {}), ("/api/bulk-edits/preview", {}), ("/api/bulk-edits/apply", {}), ("/api/exceptions/recovery", {}), ("/api/handoffs/escalate-overdue", {}),
                  ("/api/ai/priority", {"n": 3}), ("/api/ai/candidate-comparison", {}), ("/api/cases/ZF-1/ai", {"task": "summary"}), ("/api/cases/ZF-1/ai", {"task": "message"}),
                  ("/api/form-schemas", {}), ("/api/cases/ZF-1/form-candidates", {}), ("/api/cases/ZF-1/form-review", {}),
                  ("/api/cases/ZF-1/form-review/SYN-DRAFT/held-export/freshness", {"draft_id": "SYN-DRAFT"}),
                  ("/api/cases/ZF-1/resident", {"action": "decision_record"}),
                  ("/api/cases/ZF-1/representative-view", {"representative_ref": "SYN-REP", "action": "view_task_briefing"}),
                  ("/api/cases/ZF-1/technical", {"action": "signoff_give", "type": "design"}),
                  ("/api/cases/ZF-1/stock-reconciliation", {}),
                  ("/api/cases/ZF-1/stock-query-event", {"query_id": "SQ-1", "action": "resolve"}),
                  ("/api/cases/ZF-1/hazard-raise", {"category": "Electrical", "priority": "Routine", "source": "Synthetic report", "aware_at": "2026-01-01T10:00:00Z"}),
                  ("/api/cases/ZF-1/hazard-refer", {"index": 0, "to": "u3@example.test", "job": "SYN", "evidence": "SYN"}),
                  ("/api/cases/ZF-1/hazard-receive", {"index": 0, "evidence": "SYN"}),
                  ("/api/cases/ZF-1/hazard-accept", {"index": 0, "evidence": "SYN"}),
                  ("/api/cases/ZF-1/hazard-times", {"index": 0, "evidence": "SYN", "responded_at": "2026-01-02T10:00:00Z"}),
                  ("/api/cases/ZF-1/hazard-repaired", {"index": 0, "evidence": "SYN"}),
                  ("/api/cases/ZF-1/hazard-release", {"index": 0, "note": "Synthetic independent check", "evidence": "SYN"}),
                  ("/api/cases/ZF-1/receive-handoff", {}), ("/api/cases/ZF-1/escalate-handoff", {"to": "u0@example.test", "reason": "Synthetic chase"}),
                  ("/api/cases/ZF-1/complete-handoff", {"note": "Synthetic completion"}),
                  ("/api/cases/ZF-1/draft", {"kind": "update"}), ("/api/cases/ZF-1/funding-draft", {}), ("/api/cases/ZF-1/read-doc", {}),
                  ("/api/cases/ZF-1/call", {"outcome": "x"}), ("/api/import-check", {"text": "a"}), ("/api/time/acknowledge", {}), ("/api/time/request-enable", {}), ("/api/time/enable", {}),
                  ("/api/ledger/digest", {}), ("/api/assistants/stock-prioritisation/invoke", {"case_id": "ZF-1"}),
                  ("/api/continuity/suspend", {}), ("/api/assistants/releases", {}),
                  ("/api/assistants/simulation/quality/observe", {}), ("/api/assistants/simulation/quality/request", {}),
                  ("/api/aftercare/concerns", {}),
                  ("/api/law/cards", {}), ("/api/law/cards/hazard-awareness-clock/1/approve", {}),
                  ("/api/law/checks/ZF-1", {}), ("/api/law/alerts/none/acknowledge", {"note": "SYN"})]


class RoleEndpointInventory(Matrix):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        c = cls.store.cases["ZF-1"]
        c["contacts"].append(dict(at="2026-01-02T10:00", purpose="Update", channel="Phone", direction="Outbound",
                                  outcome=OUTCOME_CANARY, note=NOTE_CANARY, by="User 1"))
        c["hazards"].append(dict(category="Damp", priority="Routine", state="Raised", job="", owner="User 1", released=False,
                                 raised_by="User 1", note=NOTE_CANARY))
        cls.store.audit("u1@example.test", "log_contact", "ZF-1", REASON)

    def email(self, role):
        return next(s["email"] for s in self.store.data["staff"] if s["role"] == role)

    def test_inventory_covers_every_route_in_the_server(self):
        routes = set(re.findall(r'"(/api/[a-z./-]+?)/?"', SERVER_SRC)) | set(re.findall(r'url\.path == "(/api/[a-z./-]+)"', SERVER_SRC))
        routes -= {"/api/login", "/api/logout"}
        tested = {u.split("?")[0].rstrip("/") for u in GET_ENDPOINTS} | {p for p, _ in POST_ENDPOINTS}
        missing = sorted(r for r in routes if not any(t == r or t.startswith(r + "/") for t in tested))
        self.assertEqual(missing, [], "add these routes to the role inventory")

    def test_simulation_routes_refuse_before_any_work_and_expose_nothing_private(self):
        # This fixture has no durable assistant store or simulation lane, so every staff role is refused with
        # the manual route (503) and the contractor with 403; the per-role gate with a live lane is covered
        # by test_quality_simulation_lane.
        paths = [("/api/assistants/simulation/quality", None),
                 ("/api/assistants/simulation/quality/observe", {}),
                 ("/api/assistants/simulation/quality/request", {})]
        for role in ROLES:
            ck = self.session(self.email(role))
            for path, body in paths:
                code, text = self.call(ck, path, body) if body is not None else self.call(ck, path)
                self.assertIn(code, (403, 503), (role, path))
                if role == projection.CONTRACTOR:
                    self.assertEqual(code, 403, (role, path))
                for canary in (REASON, PHONE, RESIDENT, NOTE_CANARY, OUTCOME_CANARY):
                    self.assertNotIn(canary, text, (role, path, canary))

    def test_inventory_covers_held_export_route(self):
        self.assertIn("/api/cases/ZF-1/form-review/SYN-DRAFT/held-export", GET_ENDPOINTS)
        self.assertIn('form_parts[5] == "held-export"', SERVER_SRC)
        self.assertIn(("/api/cases/ZF-1/form-review/SYN-DRAFT/held-export/freshness", {"draft_id": "SYN-DRAFT"}), POST_ENDPOINTS)
        self.assertIn('parts[5:] == ["held-export", "freshness"]', SERVER_SRC)

    def test_inventory_covers_dynamic_workorder_job_pack_route(self):
        self.assertIn("/api/workorders/WO-0001/job-pack", GET_ENDPOINTS)
        self.assertIn('endswith("/job-pack")', SERVER_SRC)

    def test_job_pack_per_role_with_an_existing_work_order(self):
        import copy
        from dataset import RESIDENT_BINDINGS, supplied_contract_fixture, supplied_resident_fixture
        proc = self.store._proc()
        snapshot = copy.deepcopy(proc)
        self.addCleanup(lambda: (proc.clear(), proc.update(snapshot)))
        self.addCleanup(self.store.cases.pop, "ZF-ROLE-ORDER", None)
        mgr = {s["role"]: s for s in self.store.data["staff"]}["Retrofit Programme Manager"]
        pid = self.store.create_package(mgr, "Wave", "2026-01-01", "2099-12-31", "Loft", "CALL-1", "SYN-1")
        order_case = copy.deepcopy(self.store.cases["ZF-1"])
        order_case.update(id="ZF-ROLE-ORDER", hazards=[])
        self.store.cases[order_case["id"]] = order_case
        supplied_resident_fixture(order_case)
        for contractor in ("Test Ltd", "Other Ltd"):
            details = supplied_contract_fixture(self.store, pid, mgr, contractor)
            self.store.set_capacity(mgr, pid, contractor, 2, 2, "SYN signed commitment", details)
        wid = self.store.issue_work_order(mgr, pid, order_case["id"], resident_bindings=RESIDENT_BINDINGS)
        self.assertEqual(wid, "WO-0001")
        path = f"/api/workorders/{wid}/job-pack"
        for role in ROLES + ["Mystery"]:
            if role == "Mystery":
                self.store.staff["u0@example.test"]["role"] = "Mystery"
                ck = self.session("u0@example.test")
            else:
                ck = self.session(self.email(role))
            try:
                code, text = self.call(ck, path)
            finally:
                self.store.staff["u0@example.test"]["role"] = ROLES[0]
            if role in ("Mystery", projection.CONTRACTOR):
                self.assertIn(code, (403, 404), role)
            else:
                self.assertEqual(code, 200, role)
            for canary in (REASON, PHONE, RESIDENT, "health", "vulnerab"):
                self.assertNotIn(canary, text.lower() if canary.islower() else text, (role, canary))

    def test_inventory_covers_dynamic_case_actions_added_by_integration(self):
        tested = {path.rsplit("/", 1)[-1] for path, _ in POST_ENDPOINTS}
        for action in ("resident", "representative-view", "technical", "stock-reconciliation", "stock-query-event", "form-candidates", "form-review"):
            self.assertIn(action, tested)

    def test_every_role_against_every_endpoint(self):
        for role in ROLES + ["Mystery"]:
            if role == "Mystery":
                self.store.staff["u0@example.test"]["role"] = "Mystery"
                ck = self.session("u0@example.test")
            else:
                ck = self.session(self.email(role))
            try:
                results = [(p, *self.call(ck, p)) for p in GET_ENDPOINTS] + [(p, *self.call(ck, p, b)) for p, b in POST_ENDPOINTS]
            finally:
                self.store.staff["u0@example.test"]["role"] = ROLES[0]
            for path, code, text in results:
                self.assertNotEqual(code, 500, (role, path))
                if role in ("Mystery", projection.CONTRACTOR) and path not in ("/api/me", "/api/account/photo"):
                    allowed = role == projection.CONTRACTOR and path.split("?")[0] in ("/api/cases", "/api/cases/ZF-1", "/api/workorders")
                    if not allowed and path.split("?")[0] != "/api/cases":
                        self.assertIn(code, (403, 404), (role, path))
                if role not in projection.DEFAULT_REASON_ROLES:
                    self.assertNotIn(REASON, text, (role, path))
                if role == projection.CONTRACTOR:
                    for canary in (REASON, PHONE, RESIDENT, NOTE_CANARY, OUTCOME_CANARY, "adjustment", "priority_support"):
                        self.assertNotIn(canary, text, (role, path, canary))
                if role not in projection.DEFAULT_REASON_ROLES and path.startswith("/api/cases/ZF-1"):
                    self.assertNotIn(NOTE_CANARY, text, (role, path))

    def test_exceptions_route_outcome_is_specific_to_role_and_naming(self):
        import os
        from unittest import mock
        from zava_forward.core import exception_register
        managers = ("Retrofit Programme Manager", "Programme Support Officer")
        with mock.patch.dict("os.environ", {}):
            os.environ.pop(exception_register.STAFF_ENV, None)
            for role in ROLES:
                code, text = self.call(self.session(self.email(role)), "/api/exceptions")
                if role in managers:
                    self.assertEqual((code, json.loads(text)["state"]), (200, "roles_not_named"), role)
                else:
                    self.assertEqual(code, 403, role)
        named = json.dumps({self.email("Quality Inspector"): ["digital_operator"]})
        with mock.patch.dict("os.environ", {exception_register.STAFF_ENV: named}):
            self.assertEqual(self.call(self.session(self.email("Quality Inspector")), "/api/exceptions")[0], 200)
            self.assertEqual(self.call(self.session(self.email("Retrofit Programme Manager")), "/api/exceptions")[0], 403)

    def test_contractor_audit_view_and_export_are_denied(self):
        ck = self.session("u7@example.test")
        for path in ("/api/audit-check", "/api/cases.csv?view=all", "/api/continuity/export", "/api/ai/report", "/api/ai/cohort-evaluation", "/api/ai/heldout-evaluation", "/api/assistants/proposals"):
            self.assertEqual(self.call(ck, path)[0], 403, path)

    def test_staff_without_need_see_notes_held_but_need_roles_see_them(self):
        for role in ROLES:
            if role == projection.CONTRACTOR:
                continue
            text = self.call(self.session(self.email(role)), "/api/cases/ZF-1")[1]
            if role in projection.DEFAULT_REASON_ROLES:
                self.assertIn(NOTE_CANARY, text, role)
            else:
                self.assertNotIn(NOTE_CANARY, text, role)
                self.assertNotIn(OUTCOME_CANARY, text, role)
                self.assertIn(projection.NOTE_HELD, text, role)

    def test_notes_held_in_list_export_search_and_case_for_roles_without_need(self):
        c = self.store.cases["ZF-1"]
        c["appointments"].append(dict(type="Survey", date="2026-01-03", slot="AM", outcome=OUTCOME_CANARY))
        c["quality"] = [dict(measure="Loft", state="Accepted", checklist_version="1", items=[],
                             history=[dict(at="2026-01-02", by="x", note=NOTE_CANARY)], aftercare=[dict(note=NOTE_CANARY)])]
        views = ["/api/cases?view=all", "/api/cases?view=all&q=" + OUTCOME_CANARY, "/api/cases?view=all&q=" + NOTE_CANARY,
                 "/api/cases.csv?view=all", "/api/cases/ZF-1", "/api/briefing", "/api/visits?view=all"]
        for role in ROLES:
            if role == projection.CONTRACTOR or role in projection.DEFAULT_REASON_ROLES:
                continue
            ck = self.session(self.email(role))
            for path in views:
                text = self.call(ck, path)[1]
                for canary in (NOTE_CANARY, OUTCOME_CANARY):
                    self.assertNotIn(canary, text, (role, path))

    def test_ai_citations_and_assistant_source_hold_outcomes_without_need(self):
        from zava_forward.core import ai_tasks, assistants
        c = self.store.cases["ZF-1"]
        self.assertTrue(any(OUTCOME_CANARY in x for x in ai_tasks.cites_for(c, "Contact", reason_ok=True)))
        self.assertFalse(any(OUTCOME_CANARY in x for x in ai_tasks.cites_for(c, "Contact")))
        c["appointments"].append(dict(type="Survey", date="2026-01-03", slot="AM", outcome=OUTCOME_CANARY))
        src = assistants.capture("works-resident-coordination", c)
        self.assertNotIn(OUTCOME_CANARY, json.dumps(src))

    def test_provider_never_called_for_contractor_and_prompts_carry_no_free_text(self):
        prompts = []
        self.store.ai.endpoint = "http://x"
        self.store.ai._chat = lambda *a, **k: prompts.append(json.dumps(a) + json.dumps(k)) or "Draft."
        self.store.ai.evidence = lambda *a, **k: prompts.append(json.dumps(a) + json.dumps(k)) or ""
        try:
            ck = self.session("u7@example.test")
            for path, body in POST_ENDPOINTS:
                self.call(ck, path, body)
            self.assertEqual(prompts, [])
            for role in ROLES[:-1]:
                if role in projection.DEFAULT_REASON_ROLES:
                    continue
                ck = self.session(self.email(role))
                for path, body in POST_ENDPOINTS:
                    self.call(ck, path, body)
            joined = "".join(prompts)
            for canary in (REASON, NOTE_CANARY, OUTCOME_CANARY):
                self.assertNotIn(canary, joined)
        finally:
            self.store.ai.endpoint = ""
            del self.store.ai._chat
            del self.store.ai.evidence

    def test_assistant_capture_never_carries_reason_or_notes(self):
        from zava_forward.core import assistants
        c = self.store.cases["ZF-1"]
        for cap in assistants.REGISTRY:
            text = json.dumps(assistants.capture(cap, c))
            for canary in (REASON, NOTE_CANARY, OUTCOME_CANARY, PHONE, RESIDENT):
                self.assertNotIn(canary, text, cap)

    def test_post_provider_canaries_rechecked_across_roles_on_outputs_reviews_proposals_and_exports(self):
        import release_support
        c = self.store.cases["ZF-1"]
        finance_canary = "FINANCE-DRAFT-CANARY-901"
        safe_contact_canary = "SAFE-CONTACT-CANARY-116"
        old_draft = c.get("funding", {}).get("draft")
        old_safe_contact = c.get("resident_safe_contact")
        old_recs = list(self.store.data.get("recommendations", []))
        old_props = list(self.store.data.get("assistant_proposals", []))
        release_support.install(self.store)
        self.store.ai.endpoint = "http://adversarial.invalid"
        try:
            c.setdefault("funding", {})["draft"] = f"Grant note {REASON} and {finance_canary}"
            c["resident_safe_contact"] = {"channel": safe_contact_canary}
            # Seed adversarial assistant proposal whose model output & review note echo withheld fields
            self.store.data.setdefault("assistant_proposals", []).append({
                "id": "AP-ADV-116",
                "capability": "stock-prioritisation",
                "title": "Stock Prioritisation Assistant",
                "case_id": "ZF-1",
                "case_ids": ["ZF-1"],
                "created_at": "2026-11-15T10:00:00Z",
                "created_by": "u0@example.test",
                "created_role": "Retrofit Programme Manager",
                "source": "ai",
                "model": "gpt-synth",
                "prompt_version": "v1",
                "source_hash": "abc123",
                "case_version": 1,
                "source_versions": {"ZF-1": "1"},
                "status": "Pending human review",
                "approved": False,
                "live_write": False,
                "output": {"headline": f"Echo {REASON} / {safe_contact_canary}", "band": "High"},
                "fallback": {"headline": "Safe deterministic fallback", "band": "High"},
                "citations": [f"Reason: {REASON}", "Stage: Survey booked"],
                "unresolved": [f"Safe contact: {safe_contact_canary}"],
                "abstention": None,
                "verification_note": f"Verify {REASON}",
                "review_note": f"Reviewed {NOTE_CANARY}",
                "provenance": {"note": f"Note {OUTCOME_CANARY}"},
            })
            # Adversarial provider echoes REASON, safe_contact_canary, NOTE_CANARY, and OUTCOME_CANARY
            self.store.ai._chat = lambda *a, **k: (
                f"- Action for {safe_contact_canary} on {REASON} / {NOTE_CANARY} / {OUTCOME_CANARY} "
                f"[[ZF-1: Stage: {c['stage']}]] [[Reason: {REASON}]]"
            )
            for role in ROLES:
                ck = self.session(self.email(role))
                reason_ok = role in projection.DEFAULT_REASON_ROLES
                resident_ok = role in projection.RESIDENT_VIEW_ROLES and role != projection.CONTRACTOR
                finance_ok = role in projection.FINANCE_VIEW

                for path, body in (
                    ("/api/cases/ZF-1/ai", {"task": "summary"}),
                    ("/api/ai/priority", {"n": 2}),
                ):
                    code, text = self.call(ck, path, body)
                    if role == projection.CONTRACTOR:
                        self.assertEqual(code, 403, (role, path))
                        for canary in (RESIDENT, PHONE):
                            self.assertNotIn(canary, text, (role, path, canary))
                    if not reason_ok:
                        for canary in (REASON, NOTE_CANARY, OUTCOME_CANARY):
                            self.assertNotIn(canary, text, (role, path, canary))
                    if not resident_ok:
                        self.assertNotIn(safe_contact_canary, text, (role, path))

                for get_path in (
                    "/api/cases/ZF-1",
                    "/api/ai/priority",
                    "/api/ai/report",
                    "/api/assistants/proposals",
                    "/api/assistants/proposals.csv",
                    "/api/continuity/export",
                ):
                    code, text = self.call(ck, get_path)
                    if role == projection.CONTRACTOR:
                        if get_path != "/api/cases/ZF-1":
                            self.assertIn(code, (403, 404), (role, get_path))
                        for canary in (RESIDENT, PHONE):
                            self.assertNotIn(canary, text, (role, get_path, canary))
                    if not reason_ok:
                        for canary in (REASON, NOTE_CANARY, OUTCOME_CANARY):
                            self.assertNotIn(canary, text, (role, get_path, canary))
                    if not resident_ok:
                        self.assertNotIn(safe_contact_canary, text, (role, get_path))
                    if not finance_ok:
                        self.assertNotIn(finance_canary, text, (role, get_path))
        finally:
            self.store.ai.endpoint = ""
            if hasattr(self.store.ai, "_chat"):
                del self.store.ai._chat
            if old_draft is None:
                c.get("funding", {}).pop("draft", None)
            else:
                c["funding"]["draft"] = old_draft
            if old_safe_contact is None:
                c.pop("resident_safe_contact", None)
            else:
                c["resident_safe_contact"] = old_safe_contact
            self.store.data["recommendations"] = old_recs
            self.store.data["assistant_proposals"] = old_props
            self.store.data.pop("ai_releases", None)

    def test_document_ai_denial_preserves_role_source_permissions_and_manual_download(self):
        import base64
        from dataset import change_metadata
        raw_doc = b"MATRIX-RAW-DOC-CANARY: manual surveyor reading remains available."
        rc_ck = self.session(self.email("Retrofit Coordinator"))
        code, doc_text = self.call(rc_ck, "/api/cases/ZF-1/upload", {
            "name": "matrix-survey.txt",
            "kind": "Survey",
            "data": base64.b64encode(raw_doc).decode(),
            **change_metadata(self.store, "ZF-1"),
        })
        self.assertEqual(code, 200, doc_text)
        doc_id = next(d["id"] for d in json.loads(doc_text)["documents"] if d["name"] == "matrix-survey.txt")
        c = self.store.cases["ZF-1"]
        calls = []
        self.store.ai.endpoint = "http://127.0.0.1:9"
        self.store.ai._chat = lambda *a, **k: calls.append(1) or "Unexpected model call"
        try:
            for role in ROLES:
                ck = self.session(self.email(role))
                rd_code, rd_text = self.call(ck, "/api/cases/ZF-1/read-doc", {"id": doc_id})
                dl_code, dl_text = self.call(ck, f"/api/docs/ZF-1/{doc_id}")
                if role == projection.CONTRACTOR:
                    self.assertEqual(rd_code, 403, role)
                    self.assertEqual(dl_code, 403, role)
                else:
                    self.assertEqual(rd_code, 200, role)
                    self.assertEqual(json.loads(rd_text)["source"], "template", role)
                    self.assertEqual(dl_code, 200, role)
                    self.assertIn("MATRIX-RAW-DOC-CANARY", dl_text, role)
            self.assertEqual(calls, [])
        finally:
            self.store.ai.endpoint = ""
            del self.store.ai._chat
            c["documents"] = [d for d in c["documents"] if d["id"] != doc_id]


del Matrix
if __name__ == "__main__":
    unittest.main()
