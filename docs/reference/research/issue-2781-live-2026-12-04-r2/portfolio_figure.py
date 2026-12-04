"""Read-only live portfolio figure for issue 2781 (GET only, staff API).

Usage: python3 portfolio_figure.py COOKIE_FILE
The cookie file comes from scripts/demo/demo_session.py. Output is counts and case ids only.
"""

import json
import sys
import urllib.request

BASE = "https://ca-cutover-test-demo-api.happyriver-ace49996.uksouth.azurecontainerapps.io"
cookie = open(sys.argv[1]).read().strip()


def get(path):
    req = urllib.request.Request(BASE + path, headers={"Cookie": cookie})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


items, offset = [], 0
while True:
    page = get(f"/api/cases?limit=100&offset={offset}")
    items += page["items"]
    offset += 100
    if offset >= page["total"]:
        break
open_cases = [c for c in items if not c.get("closed")]
stalled = [c for c in open_cases if c["days"] > 60]
x_ids, both_ids = [], []
for c in stalled:
    kinds = {k["kind"]: k["present"] for k in get(f"/api/cases/{c['id']}")["checklist"]}
    missing = {k for k in ("Design", "Consent") if not kinds.get(k)}
    if missing:
        x_ids.append(c["id"])
    if len(missing) == 2:
        both_ids.append(c["id"])
print(
    json.dumps(
        {
            "total_listed": len(items),
            "open": len(open_cases),
            "N": len(stalled),
            "X": len(x_ids),
            "both_missing": len(both_ids),
            "includes_ZF-2025-0031": {
                "N": any(c["id"] == "ZF-2025-0031" for c in stalled),
                "X": "ZF-2025-0031" in x_ids,
                "both": "ZF-2025-0031" in both_ids,
            },
        }
    )
)
