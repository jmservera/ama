# ruff: noqa: S102
"""Live demo baseline apply job (template). Run with /tmp/jobrun.sh on database retrofit.

The deployed image predates the branch fix, so build_apply.py embeds the branch copies of
demo_document_seed.py and tools/demo_consent_mix.py in place of the two markers below.
Only allowlisted demo records are changed; case ids and home ids are logged, nothing else.
"""

import os

os.environ["ZF_STORE"] = "mssql"
SEED_SRC = "__SEED_SRC__"
MIX_SRC = "__MIX_SRC__"


def load(name, package, src):
    ns = {"__name__": name, "__package__": package}
    exec(compile(src, name, "exec"), ns)
    return ns


seed = load("zava_forward.core.demo_document_seed", "zava_forward.core", SEED_SRC)
mix = load("demo_consent_mix", "", MIX_SRC)

from zava_forward.core.factory import open_store

store = open_store()
print("REPAIR", seed["repair_baseline"](store))

DECLINED = ["0029", "0031", "0054", "0101", "0113", "0119", "0122", "0151", "0152", "0153"]
GRANTED = ["0030", "0032", "0041", "0090", "0098", "0111", "0123", "0141", "0148", "0150", "0355"]
changed = mix["merge_apply"](
    ["ZF-2025-" + n for n in GRANTED],
    ["ZF-2025-" + n for n in DECLINED],
    18,
)
print("CONSENT_AUDITED", changed)
