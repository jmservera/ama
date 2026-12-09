"""One owner-approved synthetic-demo renewal; never resets consumption."""

import argparse
import json
import os
from datetime import UTC, datetime

from zava_forward.core import ledger
from zava_forward.core.assistants import Limits
from zava_forward.core.mssqlstore import _Conn, connection_string

AUTHORITY = "r18-1288-demo-20261130"
APPROVAL = "owner-demo-renewal-20261208-17f043a1"
ACTION = "assistant_allowance_renewed"
BEFORE = (1000, 10000000, 1798761599.0)
AFTER = (50000, 500000000, datetime(2027, 12, 31, 23, 59, 59, tzinfo=UTC).timestamp())
SELECT = (
    "SELECT calls,tokens,expires,used_calls,reserved_tokens "
    "FROM assistant_allowance WHERE id=?"
)


def renew(db, pool, *, apply=False):
    if apply:
        db.execute("BEGIN IMMEDIATE")
    try:
        row = db.execute(SELECT, (pool,)).fetchone()
        if row is None:
            raise ValueError("The approved allowance row is missing.")
        before = tuple(row)
        matches = db.execute(
            "SELECT detail,hash FROM audit WHERE action=? AND detail LIKE ?",
            (ACTION, f"%{APPROVAL}%"),
        ).fetchall()
        if matches:
            if len(matches) != 1:
                raise ValueError("The renewal audit reference is not unique.")
            detail = json.loads(matches[0][0])
            if (
                detail.get("approval_reference") != APPROVAL
                or detail.get("pool") != pool
                or tuple(detail.get("after", ())[:3]) != AFTER
                or before[:3] != AFTER
            ):
                raise ValueError(
                    "The stored allowance disagrees with the renewal audit."
                )
            result = {
                "status": "already-applied",
                "row": list(before),
                "audit_hash": matches[0][1],
            }
        else:
            if before[:3] != BEFORE:
                raise ValueError(
                    "Allowance bounds changed; obtain a fresh owner decision."
                )
            if (
                before[3] < 0
                or before[4] < 0
                or before[3] > AFTER[0]
                or before[4] > AFTER[1]
            ):
                raise ValueError("Consumption is outside the approved renewal bounds.")
            after = (*AFTER, *before[3:])
            result = {"status": "preview", "before": list(before), "after": list(after)}
            if apply:
                db.execute(
                    "UPDATE assistant_allowance SET calls=?,tokens=?,expires=? WHERE id=?",
                    (*AFTER, pool),
                )
                if tuple(db.execute(SELECT, (pool,)).fetchone()) != after:
                    raise ValueError(
                        "Renewal did not preserve the locked consumption counters."
                    )
                detail = json.dumps(
                    {
                        "approval_reference": APPROVAL,
                        "authorized_by": "repository-owner",
                        "pool": pool,
                        "before": list(before),
                        "after": list(after),
                        "scope": "synthetic-demo-only",
                        "reset_consumption": False,
                        "full_gate": "Owner explicitly directed focused demo validation.",
                    },
                    sort_keys=True,
                )
                count, head = db.execute(
                    "SELECT count,hash FROM audit_head WHERE id=1"
                ).fetchone()
                entry = ledger.make_entry(
                    "operator:owner-authorized-demo-maintenance",
                    ACTION,
                    "",
                    detail,
                    head,
                    datetime.now(UTC).isoformat(),
                )
                db.execute(
                    "INSERT INTO audit (at,who,action,case_id,detail,prev,hash) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (
                        entry["at"],
                        entry["who"],
                        ACTION,
                        "",
                        detail,
                        head,
                        entry["hash"],
                    ),
                )
                db.execute(
                    "UPDATE audit_head SET count=?,hash=? WHERE id=1",
                    (count + 1, entry["hash"]),
                )
                result.update(status="applied", audit_hash=entry["hash"])
        if apply:
            db.execute("COMMIT")
        return result
    except BaseException:
        if apply:
            db.execute("ROLLBACK")
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply", action="store_true", help="Apply the approved bounds atomically."
    )
    args = parser.parse_args()
    limits = Limits()
    if (
        os.environ.get("ZF_DEPLOYMENT_PROFILE") != "demo"
        or limits.authority != AUTHORITY
    ):
        raise ValueError("This approval is only for the existing named demo authority.")
    if not limits.valid or (
        limits.calls < AFTER[0] or limits.tokens < AFTER[1] or limits.expiry < AFTER[2]
    ):
        raise ValueError(
            "The runtime configuration does not cover the approved renewal."
        )
    db = _Conn(connection_string())
    try:
        result = renew(db, limits.pool, apply=args.apply)
    finally:
        db.close()
    if args.apply:
        check = _Conn(connection_string())
        try:
            current = tuple(check.execute(SELECT, (limits.pool,)).fetchone())
            if current[:3] != AFTER:
                raise ValueError("Fresh-connection renewal readback failed.")
            audit = check.execute(
                "SELECT at,who,action,case_id,detail,prev,hash FROM audit WHERE hash=?",
                (result["audit_hash"],),
            ).fetchone()
            if audit is None:
                raise ValueError("The committed renewal audit entry is missing.")
            entry = dict(
                zip(("at", "who", "action", "case", "detail", "prev", "hash"), audit)
            )
            if ledger.entry_hash(entry) != result["audit_hash"]:
                raise ValueError(
                    "The committed renewal audit entry failed its hash check."
                )
            result["fresh_row"] = list(current)
        finally:
            check.close()
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
