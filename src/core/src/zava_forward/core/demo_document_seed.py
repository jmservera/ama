"""Demo seed tool: synthetic case documents for one case owner (Refs #2767).

    ZF_STORE=mssql ... python -m zava_forward.core.demo_document_seed inspect [OWNER]
    ZF_STORE=mssql ... python -m zava_forward.core.demo_document_seed apply [OWNER]
    ZF_STORE=mssql ... python -m zava_forward.core.demo_document_seed revert

The demo cases hold placeholder document records with no stored file, so neither the AI reader
nor the gap check has anything to read. This tool stores real synthetic text files (EPC, Survey,
Design, Consent) for every case assigned to OWNER (default `Aadi Kapoor`). It prints counts only.

Cases are taken in id order. Every case whose position modulo 5 is 1 or 3 (40 percent, above the
30 percent floor in the issue) gets a deliberate gap so the gap finding can be shown:

* position modulo 5 is 1: the Consent file is not stored;
* position modulo 5 is 3: the Design file is an empty specification template and the Consent
  file is an unsigned form.

The capstone baseline case ZF-2025-0031 (Refs #2782) stores EPC and Survey only, so Design and
Consent stay Need. `repair-baseline` removes only seeded Design and Consent records from it and pins
`waiting_on` to the case owner.

Every other case receives four complete files. All text is invented: it names only the case
reference and the fictional address already on the case, and holds no resident name, phone
number or real certificate number. Files are stored with the synthetic-safe derivative label that
the constructed demo uses, so the model may read them. A case that already holds seeded files is
skipped. Each record carries `demo_document_seed`; `revert` removes the records and their files.
"""

import hashlib
import json
import os
import sys
import uuid
from datetime import datetime
from typing import Any

from .data_protection import CONSTRUCTED_DERIVATIVE

MARK = "demo_document_seed"
ACTION = "demo_document_seeded"
DEFAULT_OWNER = "Aadi Kapoor"
SOURCE = "SYN demo document seed"
SOURCE_VERSION = "2026-12-04"
REASON = "Synthetic demo documents so the AI summary and gap check have files to read"
KINDS = ("EPC", "Survey", "Design", "Consent")
GAP_POSITIONS = {1: "no-consent-file", 3: "blank-design-unsigned-consent"}
BASELINE_CASE = "ZF-2025-0031"
BASELINE_STYLE = "baseline-no-design-no-consent"
BASELINE_MISSING = ("Design", "Consent")
PIN_MARK = "demo_baseline_pin"
# The only unmarked uploads that belong on the baseline case; `repair_baseline` retires any other
# unmarked upload (probe and wrong-address files that `revert` cannot find).
BASELINE_KEEP_FILES = ("epic113-probe-clean.txt", "demo-assessment-ZF-2025-0031.txt")


def gap_style(position: int) -> str | None:
    return GAP_POSITIONS.get(position % 5)


def _header(case: dict[str, Any]) -> str:
    home = case.get("home") or {}
    place = ", ".join(str(home[k]) for k in ("address", "town", "postcode") if home.get(k))
    return (
        f"Case {case['id']}. Property: {place or 'synthetic address'}.\nSynthetic demo document.\n"
    )


def build_text(case: dict[str, Any], kind: str, style: str | None) -> tuple[str, str]:
    head = _header(case)
    if kind == "EPC":
        body = (
            "Energy Performance Certificate (EPC) for the property.\n"
            "Certificate reference: SYN-EPC-0031 (synthetic, not a real certificate).\n"
            "Current energy efficiency rating: D (62). Potential rating: B (84).\n"
            "The certificate lists general energy saving recommendations for information.\n"
            "It is not a retrofit design or a specification of works.\n"
        )
        return "epc-certificate.txt", head + body
    if kind == "Survey":
        body = (
            "Retrofit condition survey of the property.\n"
            "Moisture survey: no damp found in the walls or the roof space.\n"
            "Asbestos survey: no asbestos-containing material found in the areas to be worked on.\n"
            "Condition: walls sound, roof sound, windows serviceable.\n"
        )
        return "condition-survey.txt", head + body
    if kind == "Design":
        if style == "blank-design-unsigned-consent":
            body = (
                "Retrofit design and specification: template only.\n"
                "Measures schedule: not yet completed.\n"
                "Specification: not yet completed.\n"
            )
        else:
            body = (
                "Retrofit design and specification for the property.\n"
                "Measures schedule: 1 loft insulation to 300 mm; 2 cavity wall insulation;"
                " 3 air source heat pump with new radiators.\n"
                "Specification: materials, ventilation strategy and sequence of works agreed.\n"
            )
        return "retrofit-design.txt", head + body
    if style == "blank-design-unsigned-consent":
        body = (
            "Resident consent to the retrofit works: form not signed.\n"
            "Signature: not signed. Date signed: not recorded.\n"
        )
    else:
        body = (
            "Resident consent to the retrofit works.\n"
            "The resident has read the works schedule and agrees to the works.\n"
            "Signature: signed by the resident on the synthetic demo date 2026-11-30.\n"
        )
    return "resident-consent.txt", head + body


def plan(cases: list[dict[str, Any]]) -> list[tuple[dict[str, Any], str | None, list[str]]]:
    """Per case: style and the kinds to store, skipping a case that is already seeded."""
    out = []
    for position, case in enumerate(cases):
        if any(isinstance(d, dict) and MARK in d for d in case.get("documents", [])):
            continue
        style = BASELINE_STYLE if case.get("id") == BASELINE_CASE else gap_style(position)
        kinds = [
            k
            for k in KINDS
            if not (style == "no-consent-file" and k == "Consent")
            and not (style == BASELINE_STYLE and k in BASELINE_MISSING)
        ]
        out.append((case, style, kinds))
    return out


def _owned(store: Any, owner: str) -> list[dict[str, Any]]:
    return [
        store.cases[cid] for cid in sorted(store.cases) if store.cases[cid].get("owner") == owner
    ]


def _put(store: Any, case: dict[str, Any], kind: str, style: str | None, position: int) -> None:
    cid = case["id"]
    name, text = build_text(case, kind, style)
    data = text.encode("utf-8")
    did = uuid.uuid4().hex[:12]
    store.docstore.put(cid, did, data, "text/plain")
    scan = store.scan_new_document(cid, did, name, data, "text/plain")
    store._case(cid)["documents"].append(
        dict(
            id=did,
            name=name,
            kind=kind,
            at=datetime.now().date().isoformat(),
            by="Demo document seed",
            generated=False,
            mime="text/plain",
            summary="",
            content_sha256=hashlib.sha256(data).hexdigest(),
            version=1,
            scan=scan,
            source=SOURCE,
            source_version=SOURCE_VERSION,
            reason=REASON,
            ai_derivative=CONSTRUCTED_DERIVATIVE,
            **{MARK: {"synthetic": True, "gap": style, "position": position}},
        )
    )


def run(store: Any, *, apply: bool, owner: str = DEFAULT_OWNER) -> dict[str, Any]:
    with store.lock:
        cases = _owned(store, owner)
        positions = {c["id"]: i for i, c in enumerate(cases)}
        todo = plan(cases)
        gap_cases = sum(1 for _, style, _ in todo if style)
        report: dict[str, Any] = {
            "owner_cases": len(cases),
            "cases_to_seed": len(todo),
            "gap_cases": gap_cases,
            "files_to_write": sum(len(kinds) for _, _, kinds in todo),
            "applied": False,
        }
        if not apply or not todo:
            return report
        written = 0
        for case, style, kinds in todo:
            cid = case["id"]
            for kind in kinds:
                _put(store, case, kind, style, positions[cid])
                written += 1
        store.audit(
            "demo-document-seed",
            ACTION,
            "-",
            f"cases={len(todo)}; gap_cases={gap_cases}; files={written}; synthetic demo data only",
        )
        store.save()
        report["applied"] = True
        report["files_written"] = written
    return report


def revert(store: Any) -> dict[str, Any]:
    """Remove every file this tool stored, found by its `demo_document_seed` marker."""
    removed = 0
    with store.lock:
        for cid in sorted(store.cases):
            docs = store._case(cid)["documents"]
            marked = [d for d in docs if isinstance(d, dict) and MARK in d]
            for doc in marked:
                docs.remove(doc)
                store.docstore.delete(cid, doc["id"])
                removed += 1
        if removed:
            store.audit(
                "demo-document-seed",
                ACTION + "_reverted",
                "-",
                f"files_removed={removed}; synthetic demo data only",
            )
            store.save()
    return {"files_removed": removed, "applied": bool(removed)}


def repair_baseline(store: Any) -> dict[str, Any]:
    """Remove seeded Design and Consent records from the baseline case and pin the next action.

    Also retires every unmarked, non-generated upload not named in BASELINE_KEEP_FILES (a probe
    upload filed as Design or Consent makes the case journey show Assessment as Done, and any extra
    readable file breaks the gap check), and replaces a seeded EPC file whose text is older than the
    current seed text. Generated documents stay.
    `waiting_on` is set to the case owner (the demo overlay owner) when it names someone else; the
    earlier value is kept under `demo_baseline_pin` and the change is audited with the reason
    `demo baseline reset`.
    """
    removed = 0
    pinned = False
    with store.lock:
        case = store.cases.get(BASELINE_CASE)
        if case is not None:
            docs = store._case(BASELINE_CASE)["documents"]
            marked = [
                d
                for d in docs
                if isinstance(d, dict) and MARK in d and d.get("kind") in BASELINE_MISSING
            ]
            stray = [
                d
                for d in docs
                if isinstance(d, dict)
                and MARK not in d
                and not d.get("generated")
                and d.get("name") not in BASELINE_KEEP_FILES
            ]
            _, current = build_text(store._case(BASELINE_CASE), "EPC", BASELINE_STYLE)
            current_sha = hashlib.sha256(current.encode("utf-8")).hexdigest()
            outdated = [
                d
                for d in docs
                if isinstance(d, dict)
                and MARK in d
                and d.get("kind") == "EPC"
                and d.get("content_sha256") != current_sha
            ]
            for doc in marked + stray + outdated:
                docs.remove(doc)
                store.docstore.delete(BASELINE_CASE, doc["id"])
                removed += 1
            for doc in outdated:
                _put(
                    store, store._case(BASELINE_CASE), "EPC", BASELINE_STYLE, doc[MARK]["position"]
                )
            owner = case.get("owner")
            if owner and case.get("waiting_on") != owner:
                live = store._case(BASELINE_CASE)
                live[PIN_MARK] = {"synthetic": True, "waiting_on_was": live.get("waiting_on")}
                live["waiting_on"] = owner
                pinned = True
            if removed or pinned:
                store.audit(
                    "demo-document-seed",
                    ACTION + "_baseline_repaired",
                    BASELINE_CASE,
                    f"files_removed={removed}; waiting_on_pinned={pinned}; "
                    "reason=demo baseline reset; synthetic demo data only",
                )
                store.save()
    return {
        "files_removed": removed,
        "waiting_on_pinned": pinned,
        "applied": bool(removed or pinned),
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not 1 <= len(args) <= 2 or args[0] not in (
        "inspect",
        "apply",
        "revert",
        "repair-baseline",
    ):
        print(
            "usage: demo_document_seed inspect|apply|revert|repair-baseline [OWNER]",
            file=sys.stderr,
        )
        return 2
    if (os.environ.get("ZF_STORE") or "").lower() not in ("sqlite", "mssql"):
        print("ZF_STORE must be sqlite or mssql.", file=sys.stderr)
        return 2
    from .factory import open_store

    store = open_store()  # type: ignore[no-untyped-call]
    if args[0] == "revert":
        result = revert(store)
    elif args[0] == "repair-baseline":
        result = repair_baseline(store)
    else:
        result = run(
            store, apply=args[0] == "apply", owner=args[1] if len(args) == 2 else DEFAULT_OWNER
        )
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
