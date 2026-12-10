"""Citations, workflow-only mode and the comparison record for every AI task.

Every material AI output (briefing, message, catch-me-up summary, funding
wording, document reading, priority recommendation) carries citations that
must resolve to a real field or record of the case. Citations are checked on
the server. Output whose citations do not resolve is marked Unverified, and
uncited priority items or summary bullets are dropped. Output stays
"Not reviewed" until a person accepts, edits or rejects it.

Each task also leaves one comparison record in the recommendation store (same
for the JSON and SQLite stores): the input case ids, the AI output, the
workflow-only output, why there was a fallback, and what the reviewer did.
"""

import hashlib
import json
import os
import re
import time
import uuid
from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

from . import projection, ai_prompts, export_fields, taskqueues, tokenomics
from .ai import FORBIDDEN
from .doc_controls import is_available_case_document
from .resident_decisions import resident_status
from .stock import support_status

PROMPT_VERSION = "2026-10-09.1"
CITE_RE = re.compile(r"\[\[(.+?)\]\]")
EMPTY_SOURCES = re.compile(r"(?im)^[ \t]*sources?[ \t]*:[\s;,]*$")
BULLET = re.compile(r"^\s*[-*\u2022]\s")
STATEMENT_END = r"""[.!?\u2026][.!?\u2026"'\u2019\u201d)\]}]*"""
STATEMENT_ABBREVIATION = re.compile(
    r"\b(?:Mr|Mrs|Ms|Mx|Dr|Prof|Rev|Sr|Jr|St|e\.g|i\.e|vs|cf|approx|etc)\.(?=[ \t]+\w)",
    re.IGNORECASE,
)
REVIEW_ACTIONS = {"accept": "Accepted", "edit": "Edited", "reject": "Rejected"}
NOT_REVIEWED = "Not reviewed"
# Matches the 14 to 18 s default-acceptance pattern in the scripted review-effectiveness test (#223).
FAST_ACCEPT_SECONDS = 20.0
HOLD = "Hold"
DECISION_RULE = "decision_rule"
GENERATIVE_MODEL = "generative_model"
QUARANTINED = "Quarantined"


def origin_of(source: str | None) -> str:
    """Provenance of recommendation wording: only a model-sourced run is generative; every template is a rule."""
    return GENERATIVE_MODEL if source == "ai" else DECISION_RULE


def workflow_only(mode=None):
    """True when the person asked for the workflow-only path, or ZF_AI=off is set."""
    if os.environ.get("ZF_AI", "").strip().lower() in ("off", "workflow", "workflow-only"):
        return True
    return (
        str(mode).strip().lower() in ("off", "workflow", "workflow-only", "true")
        if mode not in (None, False, "")
        else False
    )


def norm(s):
    return " ".join(str(s).split()).casefold()


def source_labels(c: dict[str, Any], reason_ok: bool = False) -> list[str]:
    """Every citable fact of a case, as display labels."""
    export_fields.prompt_case(c)
    r, h = c["resident"], c["home"]
    out = [
        f"Stage: {c['stage']}",
        f"Days in stage: {c['days_in_stage']}",
        f"Waiting on: {c['waiting_on']}",
        f"Owner: {c['owner']}",
        f"Resident decision: {resident_status(c)}",
        f"Preferred contact: {r['preferred']}",
        f"Address: {h['address']}",
        f"Home type: {h['type']}",
        f"EPC band: {h['epc']}",
        f"Built: {h['built']}",
    ]
    m = c.get("measures")
    if m:
        out.append(f"Measures: {', '.join(m) if isinstance(m, list) else m}")
    f = c.get("funding")
    if f:
        out += [f"Funding: {f['route']} ({f['status']})", f"Funding route: {f['route']}"]
    open_h = [x for x in c.get("hazards", []) if not x["released"]]
    out.append(f"Open safety issues: {len(open_h)}")
    out += [
        f"Safety issue: {taskqueues.safe_category(x['category'], reason_ok)}"
        for x in c.get("hazards", [])
    ]
    has_adjustment = bool(r.get("adjustment")) and r["adjustment"] not in ("None", "Unknown")
    if support_status(r) == "Yes":
        out.append("Extra support: needed")
    elif support_status(r) == "Unknown":
        out.append("Extra support: Unknown")
    if reason_ok and has_adjustment:  # the reason is only visible to roles that may see it
        out.append(f"Extra support: {r['adjustment']}")
    if reason_ok and r.get("unavailable"):
        out.append(f"Unavailable: {r['unavailable']}")
    for k in c.get("contacts", [])[-10:]:
        d = str(k["at"])[:10]
        out += [f"Contact {d}: {k['outcome'] if reason_ok else k['channel']}", f"Case history {d}"]
    for e in (c.get("history") or [])[-10:]:
        if isinstance(e, dict) and e.get("at"):
            out.append(f"Case history {str(e['at'])[:10]}")
    out += [
        f"Document: {d['name']}" for d in c.get("documents", []) if is_available_case_document(d)
    ]
    return out


def cites_for(c, *prefixes, reason_ok=False):
    """Template citations: the case's own labels that start with any of the prefixes."""
    return [lab for lab in source_labels(c, reason_ok) if any(lab.startswith(p) for p in prefixes)]


def cite_instruction(sources):
    """Tell the model which labels it may cite, per case."""
    lines = []
    for cid, labels in sources.items():
        lines.append(f"{cid}: " + "; ".join(labels[:14]))
    multi = len(sources) > 1
    rule = ai_prompts.CITATION_RULE[1 if multi else 2]
    if multi:
        # A literal "CASE-ID" placeholder is copied by the model, so show a real id and label.
        cid, labels = next(iter(sources.items()))
        if labels:
            rule = rule.replace("CASE-ID: Stage: Survey booked", f"{cid}: {labels[0]}")
    return (
        "\n\nCitable facts (cite only these, copied exactly): \n"
        + "\n".join(lines)
        + ai_prompts.CITATION_RULE[0]
        + rule
    )


def priority_cite_instruction(sources):
    """The priority reply is JSON, so list the citable labels per case without the bracket rule used by text tasks."""
    lines = [f"{cid}: " + "; ".join(labels[:14]) for cid, labels in sources.items()]
    return (
        "\n\nCitable facts per case. Each cites entry must be one of these labels for that "
        "case_id, copied exactly:\n" + "\n".join(lines)
    )


def resolve(label, sources):
    """sources: {case_id: [labels]}. A label resolves when a case really has that field or record."""
    label = " ".join(str(label).split())
    cid, rest = None, label
    if ": " in label and label.split(": ", 1)[0] in sources:
        cid, rest = label.split(": ", 1)
    elif len(sources) == 1:
        cid = next(iter(sources))
    if cid is None:
        return False
    return norm(rest) in {norm(x) for x in sources[cid]}


def priority_citation_content(citation: str, sources: list[str]) -> str:
    """Screen values, not fixed field metadata, only for currently resolving labels."""
    label = norm(citation)
    field, separator, value = label.partition(":")
    if (
        separator
        and field in (
            "stage", "days in stage", "waiting on", "owner", "resident decision",
            "preferred contact", "address", "home type", "epc band", "built",
            "measures", "funding", "funding route", "open safety issues",
            "safety issue", "extra support", "unavailable", "document",
        )
        and label in {norm(source) for source in sources}
    ):
        return value.strip()
    return citation


def expand_marker(marker, sources):
    """Split a marker that joins several labels of one case with ";" into one marker per label.

    The model often writes [[ZF-1: Days in stage: 372; Open safety issues: 1]]. Every part must be a real
    label of that case; otherwise the marker is returned whole and stays unresolved."""
    if resolve(marker, sources) or ";" not in marker:
        return [marker]
    prefixed = ": " in marker and marker.split(": ", 1)[0] in sources
    cid, rest = marker.split(": ", 1) if prefixed else (None, marker)
    parts = [p.strip() for p in rest.split(";") if p.strip()]
    if len(parts) < 2 or (cid is None and len(sources) != 1):
        return [marker]
    labels = [f"{cid}: {p}" if prefixed else p for p in parts]
    return labels if all(resolve(x, sources) for x in labels) else [marker]


def analyse(text, sources, bullets=False):
    """Split model text into clean text, resolved citations, unresolved citations, dropped uncited bullets."""
    dropped = 0
    if bullets:
        kept = []
        for line in text.splitlines():
            if BULLET.match(line):
                marks = CITE_RE.findall(line)
                if not marks or not all(resolve(m, sources) for m in marks):
                    dropped += 1
                    continue
            kept.append(line)
        text = "\n".join(kept)
    marks = [x for m in CITE_RE.findall(text) for x in expand_marker(m.strip(), sources)]
    good = list(dict.fromkeys(m for m in marks if resolve(m, sources)))
    bad = list(dict.fromkeys(m for m in marks if not resolve(m, sources)))
    clean = CITE_RE.sub("", text)
    clean = EMPTY_SOURCES.sub("", clean)
    clean = re.sub(r"[ \t]+([.,;:!?\u2026])", r"\1", clean)
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    return clean, good, bad, dropped


def statement_sources(text: str, sources: Any, bullets: bool = False) -> list[dict[str, Any]]:
    """Keep declared references with their statement, without guessing missing ones."""
    if bullets:
        text = "\n".join(
            line for line in text.splitlines() if not analyse(line, sources, bullets=True)[3]
        )
    marks: list[str] = []

    def protect(match: re.Match[str]) -> str:
        marks.append(match.group())
        return f"\x00{len(marks) - 1}\x00"

    protected = CITE_RE.sub(protect, text)
    # A model may place the citation after the sentence's punctuation.
    protected = re.sub(
        rf"({STATEMENT_END})\s*(\x00\d+\x00(?:\s*\x00\d+\x00)*)([.!?\u2026\"'\u2019\u201d)\]}}]*)",
        lambda match: " " + " ".join(match[2].split()) + match[1] + match[3] + " ",
        protected,
    )

    def protect_abbreviation(match: re.Match[str]) -> str:
        word = match.group().casefold()
        following = match.string[match.end() :].lstrip(" \t")
        if word in ("approx.", "etc.") and not (following[0].islower() or following[0].isdigit()):
            return match.group()
        if word in ("jr.", "sr.") and following[0].isupper():
            # A suffix after a name can end a claim; titles before a name stay medial.
            if re.search(
                r"\b[A-Z][\w'\u2019-]*[ \t]+[A-Z][\w'\u2019-]*[ \t]+$",
                match.string[: match.start()],
            ):
                return match.group()
        if word == "st.":
            preceding = re.search(r"(\w+)[ \t]+$", match.string[: match.start()])
            # A capitalized street suffix is ambiguous; do not merge its next claim.
            if (
                preceding
                and preceding[1][0].isupper()
                and not re.match(r"\w+['\u2019]s\b", following)
            ):
                return match.group()
        return match.group().replace(".", "\x01")

    protected = STATEMENT_ABBREVIATION.sub(protect_abbreviation, protected)
    statements = []
    separated = re.sub(rf"({STATEMENT_END})\s+", r"\1\n", protected)
    for piece in re.split(r"\n+", separated):
        raw = (
            re.sub(r"\x00(\d+)\x00", lambda m: marks[int(m[1])], piece).replace("\x01", ".").strip()
        )
        if not raw:
            continue
        clean, good, bad, _ = analyse(raw, sources)
        if clean:
            statements.append(dict(text=clean, citations=good, unresolved=bad))
    return statements


# "No open safety issues" is a claim the record can confirm, not one it contradicts.
NEGATED_SAFETY = re.compile(r"\b(?:no|not|without|zero|nil)\b(?:\s+\w+){0,5}?\s+safety\b")


def split_case_markers(markers: list[str], case_ids: Any) -> list[str]:
    """Split a marker that lists several case ids, such as "ZF-1, ZF-2", into one marker per id."""
    out: list[str] = []
    for m in markers:
        parts = [x.strip() for x in re.split(r"[,;]", m) if x.strip()]
        out.extend(parts if len(parts) > 1 and all(x in case_ids for x in parts) else [m])
    return list(dict.fromkeys(out))


COUNT_WORDS = {
    w: i
    for i, w in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve".split()
    )
}
SALUTATION = re.compile(
    r"^\s*(?:good\s+(?:morning|afternoon|evening)|hello|hi|hey)\b[\s,;:!.-]*", re.IGNORECASE
)
OPEN_SAFETY_COUNT = re.compile(
    r"\b(\d+|"
    + "|".join(COUNT_WORDS)
    + r")\s+(?:cases|properties|homes)\s+with\s+(?:an?\s+|any\s+)?open\s+safety\b"
)


def briefing_facts(c: Mapping[str, Any]) -> dict[str, Any]:
    """The checkable facts of one case that a briefing item may state."""
    return dict(
        id=c["id"],
        address=c["home"]["address"],
        stage=c["stage"],
        days=c["days_in_stage"],
        open_safety=len([x for x in c.get("hazards", []) if not x["released"]]),
    )


def briefing_items(
    statements: list[dict[str, Any]], facts: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], int]:
    """Keep only statements about a case, with their case references and record matches.

    A greeting or closing remark names no case and cites nothing, so it is dropped rather than
    shown as an item. A bare case id marker points at the case; it is not a checked source."""
    by_id = {f["id"]: f for f in facts}
    open_count = sum(1 for f in facts if f["open_safety"])
    items, dropped = [], 0
    for st in statements:
        text = re.sub(r"\s*,(?=\s*[,.;!?])", "", st["text"]).strip()
        # A greeting that leads a real item is removed so the item starts with its content.
        text = SALUTATION.sub("", text)
        text = text[:1].upper() + text[1:]
        if not text:
            dropped += 1
            continue
        refs: list[str] = []
        unresolved = []
        for u in st.get("unresolved", []):
            # A model may list several case ids in one marker, such as "ZF-1, ZF-2".
            parts = [x.strip() for x in re.split(r"[,;]", u) if x.strip()]
            if parts and all(x in by_id for x in parts):
                refs.extend(parts)
            else:
                unresolved.append(u)
        for cite in st.get("citations", []):
            prefix = cite.split(": ", 1)[0]
            if prefix in by_id:
                refs.append(prefix)
        folded = text.casefold()
        refs += [f["id"] for f in facts if f["address"].casefold() in folded]
        refs = list(dict.fromkeys(refs))
        if not refs and not st.get("citations"):
            dropped += 1
            continue
        matched = []
        for cid in refs:
            f = by_id[cid]
            if f["stage"].casefold() in folded:
                matched.append(f"{cid}: Stage: {f['stage']}")
            if re.search(rf"\b{f['days']} days\b", text):
                matched.append(f"{cid}: Days in stage: {f['days']}")
            if f["address"].casefold() in folded:
                matched.append(f"{cid}: Address: {f['address']}")
            if f["open_safety"] and "safety" in folded:
                matched.append(f"{cid}: Open safety issues: {f['open_safety']}")
        days = {f["days"] for f in map(by_id.get, refs) if f}
        for n in re.findall(r"\b(\d+) days\b", text):
            if int(n) not in days:
                unresolved.append(f"{n} days is not a days-in-stage figure of the cases named here")
        asserts_safety = "safety" in NEGATED_SAFETY.sub("", folded)
        if asserts_safety and not any(by_id[c]["open_safety"] for c in refs):
            unresolved.append("safety issue is not open on the cases named here")
        # A "no safety issues" claim is contradicted when any case it names has one.
        if NEGATED_SAFETY.search(folded) and any(by_id[c]["open_safety"] for c in refs):
            unresolved.append("a case named here has an open safety issue")
        for word in OPEN_SAFETY_COUNT.findall(folded):
            if int(COUNT_WORDS.get(word, word)) != open_count:
                unresolved.append(
                    f"{word} cases with open safety issues is not the count in this briefing"
                )
        model_cites = list(st.get("citations", []))
        record_matches = [m for m in dict.fromkeys(matched) if m not in model_cites]
        # With no model citation, record matches stand in as the item's sources, labelled by origin.
        # A statement the record contradicts keeps its matches apart, so it is never shown as checked.
        if model_cites:
            basis = "model"
        elif record_matches and not unresolved:
            basis = "record_match"
        else:
            basis = "none"
        items.append(
            dict(
                text=text,
                citations=record_matches if basis == "record_match" else model_cites,
                citation_basis=basis,
                matched_sources=record_matches,
                case_refs=refs,
                unresolved=unresolved,
            )
        )
    return items, dropped


PRIORITY_FAILURE_CODES = {
    "not JSON": "not_json",
    "not a list of objects": "not_list_of_objects",
    "duplicate or unknown case id": "unknown_or_duplicate_case",
    "missing reason": "missing_reason",
    "no cited items or too many": "no_cited_items",
}


def priority_items(text, n, sources):
    """Validate priority JSON. Returns (items, dropped, error). Items without resolving citations are dropped."""
    try:
        got = json.loads(text)
    except ValueError:
        return None, 0, "not JSON"
    if not isinstance(got, list) or not got or not all(isinstance(g, dict) for g in got):
        return None, 0, "not a list of objects"
    ids = [g.get("case_id") for g in got]
    if len(set(ids)) != len(ids) or any(i not in sources for i in ids):
        return None, 0, "duplicate or unknown case id"
    if not all(isinstance(g.get("reason"), str) and g["reason"].strip() for g in got):
        return None, 0, "missing reason"
    items, dropped = [], 0
    for g in got:
        cites = g.get("cites")
        cites = [str(x).strip() for x in cites] if isinstance(cites, list) else []
        if not cites or not all(resolve(f"{g['case_id']}: {x}", sources) for x in cites):
            dropped += 1
            continue
        items.append(dict(case_id=g["case_id"], reason=g["reason"].strip()[:300], cites=cites))
    if not items or len(items) > n:
        return None, dropped, "no cited items or too many"
    return items, dropped, None


def critical_misses(shown_ids, hazard_ids, k):
    """Open-safety cases that the recommended top-k leaves out. When there are more than k, the list must be all safety cases."""
    hazard_ids, shown = set(hazard_ids), set(shown_ids)
    if len(hazard_ids) > k:
        return [] if shown <= hazard_ids else sorted(hazard_ids - shown)
    return sorted(hazard_ids - shown)


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _elapsed_seconds(start, end):
    try:
        delta = datetime.fromisoformat(str(end)) - datetime.fromisoformat(str(start))
    except ValueError:
        return None
    return max(0.0, round(delta.total_seconds(), 1))


def add_record(store, user, **fields):
    with store.lock:
        rec = dict(
            id=uuid.uuid4().hex[:12],
            kind="ai_task",
            user=user["email"],
            created=_now(),
            status=NOT_REVIEWED,
            prompt_version=ai_prompts.version(fields["task"]),
            reviewer_action=None,
            reviewer_reason="",
            override_text=None,
            resolved_by=None,
            resolved_at=None,
        )
        rec.update(fields)
        store.data["recommendations"].append(rec)
        store.audit(
            user["email"],
            "ai_record",
            (rec["case_ids"] or ["-"])[0] if len(rec["case_ids"]) == 1 else "-",
            f"{rec['task']} {rec['id']} mode={rec['mode']} source={rec['source']} verified={rec['verified']}",
        )
        ranks, v0 = store._ranks, store.version
        store.save()
        if ranks and ranks[0] == v0:  # an AI record changes no case, so the ranking is still valid
            store._ranks = (store.version, ranks[1])
        return rec


def source_hashes(store, user, case_ids):
    """Current per-case source hashes as seen by this user; the same function stamps and rechecks a record."""
    ok = projection.can_see_reason(user)
    return source_snapshot_hashes({cid: source_labels(store._case(cid), ok) for cid in case_ids})


def source_snapshot_hashes(sources):
    return {
        cid: hashlib.sha256("\n".join(sorted(labels)).encode()).hexdigest()[:16]
        for cid, labels in sources.items()
    }


def _record_view(store, user, rec):
    """Project an AI comparison/review record for the caller's current role and case visibility."""
    out = dict(rec)
    if not isinstance(user, dict):
        return out
    is_author = bool(user.get("email") and rec.get("resolved_by") == user.get("email"))
    withheld = projection.withheld_scope_values(store, user, out.get("case_ids", []))
    reason_ok = projection.can_see_reason(user)
    if out.get("ai_output") and (
        FORBIDDEN.search(str(out["ai_output"]))
        or projection.contains_withheld_value(out["ai_output"], withheld)
    ):
        out["ai_output"] = projection.NOTE_HELD
    for key in ("shown_output", "workflow_output"):
        if out.get(key) and projection.contains_withheld_value(out[key], withheld):
            out[key] = projection.NOTE_HELD
    if not is_author:
        if out.get("override_text") and projection.contains_withheld_value(
            out["override_text"], withheld
        ):
            out["override_text"] = projection.NOTE_HELD
        for key in ("reason", "reviewer_reason"):
            if out.get(key) and (
                not reason_ok or projection.contains_withheld_value(out[key], withheld)
            ):
                out[key] = projection.NOTE_HELD
    if isinstance(out.get("citations"), list):
        out["citations"] = [
            c for c in out["citations"] if not projection.contains_withheld_value(c, withheld)
        ]
    if isinstance(out.get("unresolved"), list):
        out["unresolved"] = [
            u for u in out["unresolved"] if not projection.contains_withheld_value(u, withheld)
        ]
    ev = out.get("review_evidence")
    if isinstance(ev, dict):
        ev_copy = dict(ev)
        if (
            not is_author
            and ev_copy.get("reason")
            and (not reason_ok or projection.contains_withheld_value(ev_copy["reason"], withheld))
        ):
            ev_copy["reason"] = projection.NOTE_HELD
        comp = ev_copy.get("compared")
        if isinstance(comp, dict):
            comp_copy = dict(comp)
            if comp_copy.get("ai") and (
                FORBIDDEN.search(str(comp_copy["ai"]))
                or projection.contains_withheld_value(comp_copy["ai"], withheld)
            ):
                comp_copy["ai"] = projection.NOTE_HELD
            if comp_copy.get("workflow") and projection.contains_withheld_value(
                comp_copy["workflow"], withheld
            ):
                comp_copy["workflow"] = projection.NOTE_HELD
            ev_copy["compared"] = comp_copy
        out["review_evidence"] = ev_copy
    return out


def _run_audit_detail(task, result, verified, late):
    source, model = ("template", None) if late else (result["source"], result.get("model"))
    return f"{task} source={source} model={model} verified={verified}"


def finish(
    store,
    user,
    task,
    case_ids,
    r,
    workflow_text,
    sources,
    template_cites=None,
    bullets=False,
    record_cites=None,
    epoch0=None,
    item_facts=None,
    run_audit=False,
):
    """Turn an Ai result into the shown output, with citations checked, plus its comparison record."""
    raw_ai_output = r["text"] if r["source"] == "ai" else r.get("ai_text")
    dropped = 0
    if r["source"] == "ai" and record_cites is None:
        text, cites, bad, dropped = analyse(r["text"], sources, bullets)
        verified = bool(cites) and not bad and bool(text)
        if item_facts is not None:
            shaped, non_items = briefing_items(
                statement_sources(r["text"], sources, bullets), item_facts
            )
            text = " ".join(i["text"] for i in shaped)
            bad = split_case_markers(bad, sources)
            dropped += non_items
    else:
        text = r["text"]
        cites = list(record_cites if record_cites is not None else template_cites or [])
        bad = [x for x in cites if not resolve(x, sources)]
        cites = [x for x in cites if x not in bad]
        verified = bool(cites) and not bad
    reason = r.get("reason")
    mode = "workflow-only" if reason == "workflow-only mode selected" else "ai"
    from . import ai_registry

    src_hashes = {
        cid: hashlib.sha256("\n".join(sorted(labels)).encode()).hexdigest()[:16]
        for cid, labels in sources.items()
    }

    def publish(late):
        permitted = isinstance(user, dict) and user.get("role") in projection.STAFF_ROLES
        if permitted:
            cases_map = getattr(store, "cases", {}) or {}
            for cid in case_ids:
                if (
                    cid in cases_map
                    and projection.project_case_visibility(user, cases_map[cid]) is None
                ):
                    permitted = False
                    break
        withheld = projection.withheld_scope_values(store, user, case_ids)
        raw_markers = CITE_RE.findall(r.get("text") or "") if r["source"] == "ai" else []
        safe_bad = [x for x in bad if not projection.contains_withheld_value(x, withheld)]
        safe_cites = [x for x in cites if not projection.contains_withheld_value(x, withheld)]
        leaked_ai = bool(
            raw_ai_output
            and (
                not permitted
                or FORBIDDEN.search(str(raw_ai_output))
                or projection.contains_withheld_value(raw_ai_output, withheld)
            )
        )
        safe_ai_output = None if leaked_ai else raw_ai_output
        role_withheld = not permitted or (
            r["source"] == "ai"
            and (
                FORBIDDEN.search(str(r.get("text") or ""))
                or projection.contains_withheld_value(r.get("text"), withheld)
                or any(projection.contains_withheld_value(m, withheld) for m in raw_markers)
                or len(safe_cites) != len(cites)
                or len(safe_bad) != len(bad)
            )
        )
        if role_withheld:
            hold_why = "model output withheld by role visibility check; use the manual route"
            fb_cites = [
                x
                for x in list(record_cites if record_cites is not None else template_cites or [])
                if resolve(x, sources) and not projection.contains_withheld_value(x, withheld)
            ]
            eff_r = dict(
                r,
                text=workflow_text,
                source="template",
                model=None,
                validated=False,
                reason=hold_why,
            )
            eff_text, eff_cites, eff_bad, eff_verified = workflow_text, fb_cites, [], bool(fb_cites)
            eff_reason, eff_mode = hold_why, "workflow-only"
        else:
            eff_r = r
            eff_text, eff_cites, eff_bad, eff_verified = text, safe_cites, safe_bad, verified
            eff_reason, eff_mode = reason, mode
        env = ai_registry.envelope(
            task,
            case_ids,
            src_hashes,
            dict(eff_r, prompt_version=ai_prompts.version(task)),
            store.version,
        )
        why = "late result quarantined after a suspension or restart" if late else eff_reason
        shown, citations, checked = (
            (workflow_text, [], False) if late else (eff_text, eff_cites, eff_verified)
        )
        result = dict(eff_r, source="template", model=None, reason=why) if late else dict(eff_r)
        result.pop("ai_text", None)
        shown_mode = eff_mode
        if (
            run_audit
        ):  # queued under the lock so the record's save commits it, not a second write transaction
            store.audit(
                user["email"], "ai_run", "-", _run_audit_detail(task, result, checked, late)
            )
        rec = add_record(
            store,
            user,
            task=task,
            case_ids=list(case_ids),
            mode=eff_mode,
            source=eff_r["source"],
            model=eff_r.get("model"),
            latency_ms=eff_r.get("latency_ms"),
            ai_output=safe_ai_output,
            workflow_output=workflow_text,
            shown_output=shown,
            fallback_reason=why,
            envelope=env,
            release=eff_r.get("release"),
            verified=checked,
            instruction_status="Not an instruction",
            status=QUARANTINED if late else NOT_REVIEWED,
            continuity_epoch=epoch0,
            quarantine=dict(reason=why, at=_now()) if late else None,
            provenance=dict(
                citation_resolved=checked,
                source_verified=False,
                human_reviewed=False,
                source_hashes=env["source_versions"],
                case_version=store.version,
                hold=None,
            ),
            citations=citations,
            unresolved=eff_bad,
            dropped_uncited=dropped,
        )
        if r.get("meter_root"):
            held = store.ai.consumption.publish_output(
                r["meter_root"],
                rec["id"],
                eligible=not late and eff_r["source"] == "ai" and checked,
            )
            if held:
                why = f"Financial attribution held ({held['reason']}); use the manual route."
                shown, citations, checked = workflow_text, [], False
                shown_mode = "workflow-only"
                result = dict(
                    eff_r,
                    text=shown,
                    source="template",
                    model=None,
                    reason=why,
                    financial_attribution=held,
                )
                result.pop("ai_text", None)
                env.update(
                    ai_registry.envelope(
                        task, case_ids, env["source_versions"], result, store.version
                    )
                )
                rec.update(
                    source="template",
                    model=None,
                    mode="workflow-only",
                    shown_output=shown,
                    fallback_reason=why,
                    verified=False,
                    citations=[],
                    financial_attribution=held,
                )
                rec["provenance"]["citation_resolved"] = False
                rec["provenance"]["hold"] = held["reason"]
                if run_audit:
                    store.audit(
                        user["email"], "ai_run", "-", _run_audit_detail(task, result, False, late)
                    )
                store.save()
        raw_stmts = (
            (
                shaped
                if item_facts is not None
                else statement_sources(eff_r["text"], sources, bullets)
            )
            if not late and result["source"] == "ai"
            else [dict(text=shown, citations=citations, unresolved=[] if late else eff_bad)]
        )
        stmts = [
            dict(
                s,
                citations=[
                    c
                    for c in s.get("citations", [])
                    if not projection.contains_withheld_value(c, withheld)
                ],
                unresolved=[
                    u
                    for u in s.get("unresolved", [])
                    if not projection.contains_withheld_value(u, withheld)
                ],
                **(
                    {
                        "matched_sources": [
                            m
                            for m in s["matched_sources"]
                            if not projection.contains_withheld_value(m, withheld)
                        ]
                    }
                    if "matched_sources" in s
                    else {}
                ),
            )
            for s in raw_stmts
        ]
        return dict(
            result,
            text=shown,
            citations=citations,
            unresolved=eff_bad,
            dropped_uncited=dropped,
            verified=checked,
            approval=rec["status"],
            instruction_status="Not an instruction",
            envelope=env,
            record_id=rec["id"],
            continuity_epoch=epoch0,
            mode=shown_mode,
            prompt_version=ai_prompts.version(task),
            generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            source_case_ids=list(sources),
            statements=stmts,
        )

    return store.continuity_publish(task, epoch0, r["source"], publish)


def require_registered(task):
    from . import ai_registry

    ai_registry.require_registered(task)


def run_text_task(
    store,
    user,
    task,
    cases,
    sysmsg,
    prompt,
    template,
    template_cites,
    strong=False,
    check=None,
    mode=None,
    bullets=False,
    items=False,
    run_audit=False,
):
    require_registered(task)
    with store.lock:
        ok = projection.can_see_reason(user)
        sources = {c["id"]: source_labels(c, ok) for c in cases}
    epoch0 = store.continuity_epoch()
    r = store.ai.run(
        task,
        sysmsg,
        prompt + cite_instruction(sources),
        template,
        strong,
        check,
        off=workflow_only(mode),
    )
    return finish(
        store,
        user,
        task,
        list(sources),
        r,
        template,
        sources,
        template_cites,
        bullets,
        epoch0=epoch0,
        item_facts=[briefing_facts(c) for c in cases] if items else None,
        run_audit=run_audit,
    )


def run_document(
    store,
    user,
    case_id,
    doc,
    data,
    mode=None,
    *,
    derivative=None,
    necessity_exception=None,
    resident_consent=None,
    dispatch_mime=None,
):
    import os
    from . import data_protection

    require_registered("read_document")
    export_fields.scalars(doc, ("name", "mime"))
    if isinstance(doc, Mapping) and (
        doc.get("generated") is False or "scan" in doc or "scan_status" in doc
    ):
        store.require_clean(doc)
    with store.lock:
        sources = {case_id: source_labels(store._case(case_id), projection.can_see_reason(user))}
    off = workflow_only(mode)
    epoch0 = store.continuity_epoch()
    t0 = time.perf_counter()
    eff_mime = dispatch_mime or doc["mime"]
    readable_mime = (
        eff_mime.startswith("image/")
        or eff_mime.startswith("text/")
        or eff_mime in ("application/json", "text/csv")
    )
    hold = (
        data_protection.document_model_hold(
            doc,
            os.environ,
            case_id=case_id,
            doc_id=str(doc.get("id") or ""),
            derivative=derivative,
            necessity_exception=necessity_exception,
            resident_consent=resident_consent,
        )
        if readable_mime and not off
        else None
    )
    if hold:
        from . import telemetry

        with telemetry.operation("invoke_workflow", capability="read-document"):
            r = dict(
                text="The file is stored. It is not sent to AI; add a short note about what it is.",
                source="template",
                model=None,
                validated=True,
                task="read_document",
                reason=hold,
            )
    else:
        try:
            r = store.ai.look_at(
                doc["name"],
                data,
                eff_mime,
                off=off,
                derivative=derivative,
                necessity_exception=necessity_exception,
                case_id=case_id,
                doc_id=str(doc.get("id") or ""),
                resident_consent=resident_consent,
                doc=doc,
            )
        except TypeError:
            r = store.ai.look_at(doc["name"], data, eff_mime, off=off)
    r.setdefault("reason", None if r["source"] == "ai" else "file type is stored but not read")
    r["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    label = f"Document: {doc['name']}"
    return finish(
        store,
        user,
        "read_document",
        [case_id],
        r,
        "The file is stored. Add a short note about what it is.",
        sources,
        record_cites=[label],
        epoch0=epoch0,
    )


def review(store, user, rec_id, action, reason="", text=None):
    if action not in REVIEW_ACTIONS:
        raise ValueError("Choose accept, edit or reject.")
    if not isinstance(user, dict) or user.get("role") not in projection.STAFF_ROLES:
        raise PermissionError("Your role cannot review AI proposals.")
    reason = (reason or "").strip()[:300]
    if action in ("edit", "reject") and not reason:
        raise ValueError("Say why.")
    with store.lock:
        rec = next(
            (
                r
                for r in store.data["recommendations"]
                if r["id"] == rec_id and r.get("kind") == "ai_task"
            ),
            None,
        )
        if not rec:
            raise KeyError(rec_id)
        if rec["user"] != user["email"]:
            raise PermissionError("This AI output was made for someone else.")
        cases_map = getattr(store, "cases", {}) or {}
        for cid in rec.get("case_ids", []):
            if (
                cid in cases_map
                and projection.project_case_visibility(user, cases_map[cid]) is None
            ):
                raise PermissionError("You do not have access to this case.")
        if rec["status"] == QUARANTINED:
            raise PermissionError(
                "This AI output was quarantined after a suspension or restart and cannot be relied on."
            )
        if rec["status"] != NOT_REVIEWED:
            repaired = store._repair_ai_review(rec, action, REVIEW_ACTIONS[action])
            if repaired is not None:
                return _record_view(store, user, repaired)
            raise ValueError("This AI output has already been reviewed.")
        from . import resident_decisions

        if (
            action != "reject"
            and resident_decisions.priority_challenge_state(
                store,
                rec,
                resident_decisions.priority_correction_lookup(
                    store, sql_current=hasattr(store, "db")
                ),
            )["stale"]
        ):
            raise PermissionError(
                "A supplied correction affects this suggestion. Owner: its reviewer. "
                "Create a fresh suggestion or use the manual route."
            )
        if action != "reject" and store.continuity_suspension(rec["task"]):
            raise PermissionError(store.continuity_block(rec["task"]))
        if action != "reject" and rec["source"] == "ai":
            if not store.ai_epoch_current(rec):
                raise PermissionError(
                    "AI output epoch changed or is unavailable; use fresh work or the manual route."
                )
            store.continuity_fence()
        if (
            action != "reject"
            and rec["source"] == "ai"
            and not store.release_current(rec["task"], rec.get("release"), rec.get("model"))
        ):
            store.audit(
                user["email"],
                "ai_release_denied",
                "-",
                f"{rec['task']} {rec_id}; use the manual route",
            )
            raise PermissionError("Release changed; use the ordinary case controls.")
        prov = rec.setdefault(
            "provenance",
            dict(
                citation_resolved=rec.get("verified", False),
                source_verified=False,
                human_reviewed=False,
                source_hashes={},
                hold=None,
            ),
        )
        try:
            now_hashes = source_hashes(store, user, rec["case_ids"])
        except (KeyError, PermissionError):
            now_hashes = None
        if prov.get("source_hashes") and now_hashes != prov["source_hashes"]:
            # Changed, missing or no-longer-visible source: nothing is accepted; an owned hold stays visible.
            prov["hold"] = dict(
                owner=rec["user"],
                reason="source changed or unavailable since the proposal",
                at=_now(),
            )
            rec["status"] = HOLD
            store.audit(user["email"], "ai_review_hold", "-", f"{rec['task']} {rec_id}")
            store.save()
            raise ValueError(
                "The source changed since this proposal. Nothing was accepted; the owner needs to request a fresh review."
            )
        metered = bool(rec.get("envelope", {}).get("meter_root"))
        disposition = "edit-accept" if action == "edit" else action
        intent = (
            store.ai.consumption.review_intent(
                rec_id, disposition, root=rec["envelope"]["meter_root"]
            )
            if metered
            else None
        )
        rec.update(
            status=REVIEW_ACTIONS[action],
            reviewer_action=action,
            reviewer_reason=reason,
            override_text=str(text)[:6000] if action == "edit" and text is not None else None,
            resolved_by=user["email"],
            resolved_at=_now(),
        )
        prov["human_reviewed"] = True
        rec["review_evidence"] = dict(
            reviewer=user["email"],
            disposition=action,
            reason=reason,
            compared=dict(ai=rec.get("ai_output"), workflow=rec.get("workflow_output")),
            source_hashes=now_hashes,
            case_version=store.version,
            review_seconds=_elapsed_seconds(rec.get("created"), rec["resolved_at"]),
            effect="Not an instruction; records the review only; any task or draft is created separately by the person",
        )
        store.audit(
            user["email"],
            f"ai_review_{action}",
            rec["case_ids"][0] if len(rec["case_ids"]) == 1 else "-",
            f"{rec['task']} {rec_id} {reason}".strip(),
        )
        store.save()
        if metered:
            store.ai.consumption.review(rec_id, disposition, intent=intent)
        return _record_view(store, user, rec)


def _mean_seconds(bucket):
    return round(bucket["total_seconds"] / bucket["timed"], 2) if bucket["timed"] else None


def _effort_delta_seconds(by_source):
    """AI mean review time minus workflow-only mean, or None unless both are timed."""
    ai, wf = by_source.get("ai"), by_source.get("workflow")
    if not (ai and wf and ai["timed"] and wf["timed"]):
        return None
    return round(_mean_seconds(ai) - _mean_seconds(wf), 2)


def live_report(store, user=None, *, start=None, end=None, as_of=None, assistants_service=None):
    """Reviewer outcomes, fallback reasons and AI consumption economics recorded so far."""
    from . import rai_control_plane

    if user is not None and user.get("role") not in projection.STAFF_ROLES:
        raise PermissionError("Only authorised staff can read the AI live report.")
    reason_ok = True if user is None else projection.can_see_reason(user)
    with store.lock:
        recs = list(store.data["recommendations"])
    econ = tokenomics.store_ai_consumption_economics(
        store,
        start=start,
        end=end,
        as_of=as_of,
    )
    tasks, reasons, fallbacks = {}, [], {}
    effort: dict[str, dict[str, Any]] = {}
    # Each withheld-value scan covers every case, so share it between recommendations on the same cases.
    withheld_by_scope: dict[tuple[str, ...], tuple[str, ...]] = {}
    for r in recs:
        task = "priority" if r.get("kind") != "ai_task" else r["task"]
        status = NOT_REVIEWED if r["status"] == "Proposed" else r["status"]
        t = tasks.setdefault(
            task,
            dict(
                total=0,
                ai=0,
                workflow=0,
                unverified=0,
                **{
                    s: 0
                    for s in (NOT_REVIEWED, "Accepted", "Edited", "Rejected", HOLD, QUARANTINED)
                },
            ),
        )
        t["total"] += 1
        t["ai" if r["source"] == "ai" else "workflow"] += 1
        t["unverified"] += 0 if r.get("verified", r.get("validated", True)) else 1
        t[status] += 1
        ev = r.get("review_evidence")
        if isinstance(ev, dict):
            e = effort.setdefault(
                task,
                dict(
                    reviewed=0,
                    timed=0,
                    total_seconds=0.0,
                    by_source={},
                    ai_accepts=0,
                    fast_accepts=0,
                ),
            )
            e["reviewed"] += 1
            secs = ev.get("review_seconds")
            if isinstance(secs, (int, float)) and not isinstance(secs, bool) and secs >= 0:
                src = e["by_source"].setdefault(
                    "ai" if r["source"] == "ai" else "workflow", dict(timed=0, total_seconds=0.0)
                )
                for bucket in (e, src):
                    bucket["timed"] += 1
                    bucket["total_seconds"] = round(bucket["total_seconds"] + secs, 2)
                if r["source"] == "ai" and ev.get("disposition") == "accept":
                    e["ai_accepts"] += 1
                    e["fast_accepts"] += secs < FAST_ACCEPT_SECONDS
        why = r.get("fallback_reason")
        if why:
            fallbacks[why] = fallbacks.get(why, 0) + 1
        if status in ("Edited", "Rejected") and r.get("reason", r.get("reviewer_reason")):
            raw_reason = r.get("reason") or r.get("reviewer_reason")
            shown_reason = raw_reason
            if user is not None:
                if not reason_ok:
                    shown_reason = projection.NOTE_HELD
                else:
                    scope = tuple(dict.fromkeys(str(c) for c in r.get("case_ids", []) if c))
                    if scope not in withheld_by_scope:
                        withheld_by_scope[scope] = projection.withheld_scope_values(
                            store, user, scope
                        )
                    withheld = withheld_by_scope[scope]
                    if projection.contains_withheld_value(raw_reason, withheld):
                        shown_reason = projection.NOTE_HELD
            reasons.append(dict(task=task, action=status, reason=shown_reason))
    readiness = rai_control_plane.exercise_acceptance_report(
        store,
        user=user,
        assistants_service=assistants_service,
    )
    return dict(
        prompt_version=PROMPT_VERSION,
        tasks=tasks,
        review_effort={
            k: dict(
                {f: x for f, x in v.items() if f != "ai_accepts"},
                fast_accept_share=round(v["fast_accepts"] / v["ai_accepts"], 2)
                if v["ai_accepts"]
                else None,
                mean_seconds=_mean_seconds(v),
                effort_delta_seconds=_effort_delta_seconds(v["by_source"]),
                by_source={
                    s: dict(b, mean_seconds=_mean_seconds(b)) for s, b in v["by_source"].items()
                },
            )
            for k, v in effort.items()
        },
        fallback_reasons=fallbacks,
        reviewer_reasons=reasons[-50:],
        ai_consumption_economics=econ,
        **readiness,
    )
