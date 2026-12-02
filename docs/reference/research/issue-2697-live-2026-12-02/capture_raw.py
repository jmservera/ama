"""Capture the raw model reply and the exact contract failure for one skill and question (#2697).

Runs inside the demo API container (read-only: no thread is stored, no record changes).
Usage: python3 capture_raw.py CASE SKILL QUESTION
"""
import json, os, sys, uuid
from zava_forward.core import chat_panel as cp
from zava_forward.core.reference_grounding import citation_sources
from zava_forward.core.factory import open_store
from zava_forward.core import lawstore
from zava_forward.api.server import App

case, skill, question = sys.argv[1:4]
store = open_store()
app = App(store, "x", law=lawstore.LawStore.from_env())
user = None
for row in store.db.execute("SELECT body FROM staff").fetchall():
    rec = json.loads(row[0])
    try:
        cur = app.chat.current_user(rec)
        ctx = app.chat.case_context(cur, case)
    except Exception:
        continue
    if ctx:
        user = cur
        break
sources = cp.skill_sources(skill, cp.permitted_sources(case, ctx))
case_sources = dict(sources)
bundle = app.panel.references(skill, question)
sources = {**sources, **citation_sources(bundle)}
system = cp.SYSTEM + " " + cp.REFERENCE_INSTRUCTIONS + cp.REFERENCE_REPLY_INSTRUCTIONS
system += f" Selected advisory skill: {skill}. Purpose: {cp.REGISTRY[skill]['purpose']}. {cp.BOUNDARY}"
sj = json.dumps(sources, sort_keys=True)
prompt = cp.block("sources", sj, len(sj)) + "\n\nQuestion: " + cp.neutralise(question, cp.MAX_QUESTION_CHARS)
root = cp.reference(uuid.uuid4().hex)
with cp.call_context(cp.CallContext(root, root, cp.TASK, "retrofit-case", cp.reference(cp.TASK), cp.reference(system))):
    try:
        result = app.panel.model(system, prompt)
    except cp.ModelUnavailable as exc:
        print("MODEL UNAVAILABLE", exc.outcome, getattr(exc, "reason", None))
        raise SystemExit(1)
raw = result.text
print("SOURCE_IDS", sorted(sources))
print("USAGE", result.usage, "CALLS", result.calls)
print("RAW<<", raw, ">>RAW")
try:
    sections = cp.parse_reference_reply(raw, sources)
    print("CONTRACT ok", bool(sections))
except Exception as exc:
    print("CONTRACT FAIL", type(exc).__name__, exc)
    try:
        obj = json.loads(raw)
        print("KEYS", sorted(obj) if isinstance(obj, dict) else type(obj).__name__)
    except Exception as e2:
        print("JSON FAIL", e2)
