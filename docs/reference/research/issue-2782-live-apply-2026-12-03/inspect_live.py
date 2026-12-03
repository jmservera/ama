# ruff: noqa: BLE001
import collections
import json
import os

os.environ["ZF_STORE"] = "mssql"
from zava_forward.core.factory import open_store
from zava_forward.core.sensor_consumer import SensorConsumer
from zava_forward.core.sensor_sql import SensorMssqlConnector

COHORT = [
    "0029",
    "0030",
    "0031",
    "0032",
    "0041",
    "0054",
    "0090",
    "0098",
    "0101",
    "0111",
    "0113",
    "0119",
    "0122",
    "0123",
    "0141",
    "0148",
    "0150",
    "0151",
    "0152",
    "0153",
]
COHORT = ["ZF-2025-" + n for n in COHORT]
store = open_store()
c = store.cases["ZF-2025-0031"]
print(
    "CASE0031 owner",
    c.get("owner"),
    c.get("owner_code"),
    "waiting_on",
    c.get("waiting_on"),
    "reason",
    c.get("reason"),
)
docs = c["documents"]
print(
    "CASE0031 docs",
    collections.Counter(
        (d["kind"], "seed" if "demo_document_seed" in d else "other") for d in docs
    ),
)
h = c.get("handoff")
print("CASE0031 handoff keys", sorted(h) if isinstance(h, dict) else h)
print("CASE0031 other keys", sorted(k for k in c if k not in ("documents",))[:80])
print("history keys", {k: len(v) for k, v in c.items() if isinstance(v, list)})

sc = SensorConsumer(SensorMssqlConnector(os.environ))
db = sc._connect()
pol = db.execute("SELECT body FROM sensor_consumer_policy").fetchone()
print("POLICY", pol[0])
rows = db.execute("SELECT body FROM sensor_consumer_control").fetchall()
ctrls = [json.loads(str(r[0])) for r in rows]
print(
    "CONTROLS total",
    len(ctrls),
    collections.Counter((x["consent"], x["mapping_end"][:10]) for x in ctrls),
)
for x in sorted(ctrls, key=lambda y: y["home_id"]):
    if x["home_id"] in COHORT or x["home_id"] == "ZF-2025-0355":
        print("CTRL", x["home_id"], x["consent"], x["mapping_end"], x["calibration_end"])
print("cohort without control", [h for h in COHORT if h not in {x["home_id"] for x in ctrls}])
print("0029 consent", sc.home_consent("ZF-2025-0029"))
print("non-cohort controls", len([x for x in ctrls if x["home_id"] not in COHORT]))
try:
    print(
        "LEDGER",
        db.execute(
            "SELECT ledger_type_desc FROM sys.tables WHERE name=N'assistant_events'"
        ).fetchall(),
    )
    print("EVENTS count", db.execute("SELECT COUNT(*) FROM assistant_events").fetchone()[0])
    cnt = collections.Counter()
    for tid, body in db.execute("SELECT task_id, body FROM assistant_events").fetchall():
        try:
            b = json.loads(body)
        except Exception:
            b = {}
        cnt[(tid, b.get("event") or b.get("type") or b.get("kind"))] += 1
    for k, v in cnt.most_common(30):
        print("EVT", k, v)
except Exception as e:
    print("EVENTS error", type(e).__name__)
