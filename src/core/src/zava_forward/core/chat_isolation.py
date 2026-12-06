"""Chat and memory isolation, per-turn re-authorisation and break-glass audit (issue #162, ADR 0004 decisions 5 and 6).

Builds on the chat repository (chatthreads.py, #160) and the privacy rules (chat_privacy.py, #163); it adds no tables.

* The user key is derived from the authenticated principal only. No function here takes a client-supplied owner.
* Every turn re-reads the user's current role from the staff register and the case through the same field-level
  projection as the user's own case view, so a revoked or changed role takes effect on the next turn.
* The prompt holds only the caller's own thread, the caller's own unexpired memory and the projected case. All of it
  is untrusted data inside delimiters. The channel has no tools: the model reply is text, never executed, and a reply
  that carries tool-call or record-change syntax or a withheld value is withheld.
* Break-glass access is refused until an owner decision reference is recorded. When allowed it returns metadata only,
  needs a purpose, is time-limited and is written to the audit ledger, including refusals. The target user can read the granted entries about their own data. The policy is the owner's
  demo-only decision (2026-11-03), unreviewed by the DPO or Legal; the response and every audit entry say so.
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone

from zava_forward.core import projection, export_fields
from zava_forward.core.chat_privacy import ChatPrivacy, redact
from zava_forward.core import identity
from zava_forward.core.chatthreads import ChatNotFound, user_key

DEMO_BASIS = "demo-only"
DEMO_DISCLAIMER = ("Demo-only policy for synthetic data, approved by the owner on 2026-11-03. It has not been reviewed by the "
                   "DPO or Legal and is not approval for real personal data or production use.")
MAX_PURPOSE = 200
MIN_PURPOSE = 10
MAX_MINUTES = 60
CONTEXT_MESSAGES = 12
ALERT_LIMIT = 3
OPEN, CLOSE = "<<UNTRUSTED", "UNTRUSTED>>"
TOOLISH = re.compile(r"(\"(tool|function)_?(call|name)s?\"\s*:|<\s*tool|\bfunction_call\b|\bBEGIN SYSTEM\b|"
                     r"\b(approve|certify|record consent|send (the )?(email|letter)|delete (the )?(case|record))\b\s*[:(])", re.I)
REFUSAL = "That reply was withheld by a safety check, so it is not shown. No record was changed. Ask a case question instead. Check the case card yourself or ask the data owner, a person who can help."


class ChatForbidden(PermissionError):
    pass


def neutralise(text, limit=2000):
    """Make untrusted text inert: drop control characters and any delimiter token that could close its own block."""
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", str(text))[:limit]
    return text.replace(OPEN, "< <UNTRUSTED").replace(CLOSE, "UNTRUSTED > >")


def block(label, text, limit=2000):
    return f"{OPEN} {label}\n{neutralise(text, limit)}\n{CLOSE}"


class ChatIsolation:
    def __init__(self, store, env=None, model=None, clock=None):
        self.store = store
        self.sensors = None
        self.alerts = None
        self.env = os.environ if env is None else env
        self.privacy = ChatPrivacy(store, env=self.env)
        self.model = model
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    def current_user(self, user):
        """Re-read the signed-in user's role from the register; a removed user or unknown role is refused."""
        self.privacy.sweep_retention()
        key = user_key(user)
        if identity.is_entra(user):
            rec = identity.verified(user)
            if rec is None or not projection.allowed(dict(rec), "chat"):
                raise ChatForbidden("Your role does not include chat.")
            return rec
        if hasattr(self.store, "db"):
            with self.store.dblock:
                row = self.store.db.execute("SELECT body FROM staff WHERE email=?", (key,)).fetchone()
            rec = json.loads(row[0]) if row else None
        else:
            rec = self.store.staff.get(key) or next((s for s in self.store.data["staff"] if s["email"].lower() == key), None)
        if rec is None or rec.get("disabled") or rec.get("active") is False or not projection.allowed(dict(rec), "chat"):
            raise ChatForbidden("Your role does not include chat.")
        return dict(rec)

    def case_context(self, user, case_id):
        """The case through the user's own projection. None when the case is out of scope or missing."""
        with self.store.lock:
            d = self.store.detail(case_id, user)
            if d is None:
                return None
            export_fields.status_inputs(self.store._case(case_id))
            ctx = export_fields.chat_case(d)
        alerts = self._alert_rows(user, case_id)
        if alerts:
            ctx["regulatory_alerts"] = alerts
        return ctx

    def _alert_rows(self, user, case_id):
        """The user's own authorised alert rows for the case; empty when absent, not permitted or failing."""
        if self.alerts is None:
            return []
        try:
            return list(self.alerts(user, case_id))[:ALERT_LIMIT]
        except Exception:
            return []

    def ai_consent_state(self, case_id):
        """The recorded resident AI and data-use consent: None when no state is recorded, else the raw value."""
        with self.store.lock:
            resident = self.store._case(case_id).get("resident") or {}
        if "ai_data_use_consent" not in resident:
            return None
        return resident["ai_data_use_consent"] or ""

    def case_facts(self, user, case_id):
        """Recorded facts for the stateless rules reply, from the user's own projection. None when out of scope."""
        from zava_forward.core.chat_case_answers import case_facts
        with self.store.lock:
            d = self.store.detail(case_id, user)
            if d is None:
                return None
            export_fields.status_inputs(self.store._case(case_id))
            facts = case_facts(d, reason_visible=projection.can_see_reason(user))
        return {**facts, **self._sensor_facts(user, case_id), **self._alert_facts(user, case_id)}

    def _alert_facts(self, user, case_id):
        facts = {}
        for i, row in enumerate(self._alert_rows(user, case_id)):
            for key, value in row.items():
                if value not in (None, ""):
                    facts[f"regulatory_alerts.{i}.{key}"] = str(value)
        return facts

    def _sensor_facts(self, user, case_id):
        """Retained-reading facts through the injected authorised view; empty when absent or not permitted."""
        if self.sensors is None:
            return {}
        from zava_forward.core.chat_case_answers import sensor_facts
        try:
            return sensor_facts(self.sensors(user, case_id))
        except (PermissionError, ValueError, LookupError):
            return {}

    def memory_for(self, user, task=""):
        """Opt-in, switch-gated and labelled non-authoritative items from the #285 lifecycle; empty unless active."""
        return self.privacy.prompt_memory(user, task)

    def build_prompt(self, user, tid, question):
        """Prompt from the caller's own thread and memory plus the projected case; raises ChatNotFound for others' threads."""
        user = self.current_user(user)
        thread = self.store.chat_resume(user, tid)
        parts = []
        if thread["case_id"]:
            ctx = self.case_context(user, thread["case_id"])
            if ctx is None:
                raise ChatNotFound(thread["case_id"])
            parts.append(block("case", json.dumps(ctx, sort_keys=True, default=str)))
        mem = self.memory_for(user, thread.get("task", ""))
        if mem:
            parts.append(block("memory", json.dumps(mem, sort_keys=True)))
        history = "\n".join(f"{m['role']}: {m['content']}" for m in thread["messages"][-CONTEXT_MESSAGES:])
        if history:
            parts.append(block("thread", history))
        parts.append("Question: " + neutralise(question, 1000))
        return user, thread, "\n\n".join(parts)

    def _withheld(self, user, thread, reply):
        if TOOLISH.search(reply):
            return True
        cid = thread.get("case_id") or ""
        withheld = projection.withheld_scope_values(self.store, user, [cid] if cid else [])
        return projection.contains_withheld_value(reply, withheld)

    def withheld_match(self, user, thread, text):
        """Where a withheld value matched in text: scope, value length and field paths. Never the value.

        Diagnostic only. Every part is a short token so the diagnostic log filter keeps it."""
        cid = thread.get("case_id") or ""
        own = projection.withheld_scope_values(self.store, user, [cid] if cid else [], out_of_scope={})
        found = projection.first_withheld_value(text, own)
        scope = "own-case"
        if found is None:
            wider = projection.withheld_scope_values(self.store, user, [cid] if cid else [])
            found = projection.first_withheld_value(text, wider)
            scope = "other-case"
        if found is None:
            return ("tool-like" if TOOLISH.search(text) else "none", None, "none")
        fields = projection.withheld_value_fields(self.store, found, [cid] if scope == "own-case" else None)
        return (scope, len(found), "/".join(fields)[:120] or "none")

    def scrub_thread(self, user, thread):
        """Re-apply live case access and field-level visibility to a resumed chat thread."""
        u = self.current_user(user)
        cid = thread.get("case_id") or ""
        cases_map = getattr(self.store, "cases", {}) or {}
        if cid and (
            projection.project_case_visibility(u, cases_map[cid]) is None
            if cid in cases_map
            else self.store.detail(cid, u) is None
        ):
            raise ChatNotFound(thread.get("id") or cid)
        msgs = []
        for m in thread.get("messages", ()):
            if m.get("role") == "assistant" and (
                self._withheld(u, thread, m.get("content") or "")
                or any(self._withheld(u, thread, str(ev)) for ev in (m.get("evidence") or ()))
            ):
                msgs.append(dict(m, content=REFUSAL, evidence=[], withheld=True))
            else:
                msgs.append(dict(m))
        return dict(thread, messages=msgs)

    def break_glass(self, admin, target, purpose, minutes=15):
        """Metadata-only look at another user's chat footprint. Default deny; every attempt is audited."""
        admin = self.current_user(admin)
        who, owner = user_key(admin), user_key(dict(email=target))
        purpose, _ = redact(str(purpose or "").strip()[:MAX_PURPOSE])
        roles = {r.strip() for r in (self.env.get("CHAT_BREAKGLASS_ROLES") or "").split(",") if r.strip()}
        ref = (self.env.get("CHAT_BREAKGLASS_REF") or "").strip()
        reason = None
        if not ref or admin["role"] not in roles:
            reason = "policy not decided or role not named"
        elif len(purpose) < MIN_PURPOSE:
            reason = "purpose missing"
        elif who == owner:
            reason = "not for your own data"
        if reason:
            self.store.audit(who, "chat.breakglass.refused", "-", json.dumps(dict(target=owner, reason=reason, purpose=purpose, basis=DEMO_BASIS), sort_keys=True))
            raise ChatForbidden("Break-glass access is refused: " + reason + ".")
        minutes = max(1, min(int(minutes), MAX_MINUTES))
        expires = (self.clock() + timedelta(minutes=minutes)).isoformat(timespec="seconds")
        held = self.privacy.locate(dict(email=owner))
        self.store.audit(who, "chat.breakglass.granted", "-", json.dumps(
            dict(target=owner, purpose=purpose, policy_ref=ref, basis=DEMO_BASIS, expires=expires, threads=len(held["threads"]), memory=len(held["memory"])), sort_keys=True))
        return dict(target=owner, expires=expires, disclaimer=DEMO_DISCLAIMER, threads=len(held["threads"]), messages=held["messages"], memory=len(held["memory"]),
                    content="Not available: content access needs an owner policy decision (BRD OD-46)")

    def access_notices(self, user):
        """Granted break-glass access to the caller's own data, newest first. Keyed by the authenticated user only."""
        owner, out = user_key(self.current_user(user)), []
        for e in self.store.audit_entries():
            if e.get("action") != "chat.breakglass.granted":
                continue
            try:
                d = json.loads(e["detail"])
            except (ValueError, KeyError):
                continue
            if d.get("target") == owner:
                out.append(dict(at=e["at"], by=e["who"], purpose=d.get("purpose"), expires=d.get("expires"), basis=d.get("basis")))
        return out[::-1]

    def erase_memory(self, user):
        owner, repo = user_key(self.current_user(user)), self.store.chat_repo
        with repo.txn():
            n = repo.delete_memories(owner)
            repo.commit()
        return n


__all__ = ["ChatIsolation", "ChatForbidden", "ChatNotFound", "neutralise"]
