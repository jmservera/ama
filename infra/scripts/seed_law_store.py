"""Seed the live law store (Azure SQL `reg_*` tables and Blob snapshots) from the dated regulatory snapshots.

The API image does not carry the snapshots and the app does not seed the law store on start, so a new
environment answers "Reference availability: no-source" until this runs (Refs #2697).

Run it inside the private network, for example as a Container Apps job on the image built from
`infra/law-seed.Dockerfile`, with `ZF_LAW_STORE=mssql`, `ZF_SQL_*` and `ZF_LAW_BLOB_*` set. The snapshot
folder defaults to `/seed/regulatory`; pass another folder as the only argument to override it.

Seeding is idempotent: an unchanged hash adds nothing. Output is counts and source ids only.
"""

import json
import sys

DEFAULT_DIR = "/seed/regulatory"
TABLES = ("reg_source", "reg_version", "reg_provision", "reg_gap")


def seed(regulatory_dir: str) -> dict[str, object]:
    from zava_forward.core import lawstore

    store = lawstore.LawStore.from_env()
    if store is None:
        raise SystemExit("law store is not configured: set ZF_LAW_STORE=mssql")
    report = store.seed(regulatory_dir)
    counts = {t: store.sql.all(f"SELECT COUNT(*) AS n FROM {t}")[0]["n"] for t in TABLES}
    return {"counts": counts, "added": report["added"], "missing_files": report["missing_files"]}


def main(argv: list[str]) -> None:
    if len(argv) > 1:
        sys.exit(__doc__)
    print(json.dumps(seed(argv[0] if argv else DEFAULT_DIR), indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
