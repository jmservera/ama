"""Reproduce the assessment-preparation 500 inside the demo API container (#2708).

Runs one real turn on a case as the first staff member who may open it, then prints only the
exception type, the SQLSTATE, a bounded driver message and the frame names of the failure.
Usage: python3 capture_failure.py CASE SKILL QUESTION
"""
import json
import sys
import traceback

from zava_forward.core import lawstore
from zava_forward.core.factory import open_store
from zava_forward.core.mssqlstore import driver_sqlstate
from zava_forward.api.server import App

case, skill, question = sys.argv[1:4]
store = open_store()
app = App(store, "x", law=lawstore.LawStore.from_env())
user = None
for row in store.db.execute("SELECT body FROM staff").fetchall():
    rec = json.loads(row[0])
    try:
        cur = app.chat.current_user(rec)
        if app.chat.case_context(cur, case):
            user = cur
            break
    except Exception:
        continue
tid = app.chat.privacy.start_thread(user, case, "")
print("THREAD", tid)
try:
    reply = app.panel.ask(user, tid, question, skill=skill)
    print("OK", reply.get("kind"), reply.get("consumption", {}).get("withhold_reason"))
except BaseException as exc:
    print("FAIL", type(exc).__name__, "sqlstate", driver_sqlstate(exc) or "none")
    print("MSG", str(exc)[:300].replace("\n", " "))
    for frame in traceback.extract_tb(exc.__traceback__):
        print("FRAME", frame.filename.split("site-packages/")[-1].split("/src/")[-1], frame.lineno, frame.name)
