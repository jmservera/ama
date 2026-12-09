"""Printable assessment preparation, not a professional assessment or PAS certification."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from html import escape
from pathlib import Path

from .ai import FORBIDDEN
from .regulatory_output_guard import inspect_regulatory_output

MAX_DOCUMENT_BYTES = 64_000
MAX_TOTAL_BYTES = 256_000
MAX_SOURCES = 20
MAX_PROMPT_CHARS = 6_000
MAX_DECISION_CHARS = 2_500
PRESENT_AT = 0.8
MISSING_AT = 0.2
OWNER_ROLES = ("Retrofit Assessor", "Retrofit Coordinator", "Resident Liaison Officer")


@dataclass(frozen=True)
class AssessmentSource:
    id: str
    name: str
    kind: str
    version: str
    sha256: str
    text: str | None = None
    note: str = ""
    text_sha256: str = ""


@dataclass(frozen=True)
class ReadinessItem:
    id: str
    label: str
    question: str
    status: str
    probability: float | None = None


@dataclass(frozen=True)
class ReadinessCheck:
    source: str
    outcome: str
    model: str | None = None
    tokens: int = 0
    reason: str = ""
    items: tuple[ReadinessItem, ...] = ()


@dataclass(frozen=True)
class FieldCandidate:
    field_id: str
    label: str
    proposed_value: str
    status: str
    source_num: int | None = None
    line_num: int | None = None
    refs: tuple[tuple[int, int], ...] = ()


@dataclass(frozen=True)
class DiscrepancyItem:
    summary: str
    refs: tuple[tuple[int, int], ...]
    owner_role: str


@dataclass(frozen=True)
class GenerativePrefill:
    source: str
    outcome: str
    model: str | None = None
    tokens: int = 0
    reason: str = ""
    candidates: tuple[FieldCandidate, ...] = ()
    discrepancies: tuple[DiscrepancyItem, ...] = ()
    follow_up_questions: tuple[str, ...] = ()


PAS2035_READINESS_SPECS: tuple[tuple[str, str, str], ...] = (
    (
        "boiler_site_check",
        "Boiler position, gas route and flue clearance checked on site",
        "Boiler position, gas pipe route and flue clearance checked on site?",
    ),
    (
        "resident_access_needs",
        "Resident visit timing and notice requirement recorded",
        "Resident preferred visit timing and notice period recorded?",
    ),
    (
        "measured_loft_depth",
        "On-site measurement of existing loft insulation depth",
        "Survey measured existing loft insulation depth on site (not left unrecorded)?",
    ),
    (
        "whole_house_ventilation",
        "Measured extract flow rates and trickle vents on all windows",
        "Measured extract fan flow rates and trickle vents on both front and rear windows?",
    ),
    (
        "assessor_accreditation",
        "Complete EPC assessor accreditation number",
        "Complete, non-blank EPC assessor accreditation number recorded?",
    ),
    (
        "pas2035_design_plan",
        "Completed PAS 2035 Medium-Term Improvement Plan and design",
        "Completed PAS 2035 Medium-Term Improvement Plan and retrofit design included?",
    ),
)

PAS2035_FIELDS: tuple[tuple[str, str], ...] = (
    ("property_archetype", "Property type, approximate build year and floor area"),
    ("energy_baseline", "Current and potential EPC rating / annual energy cost"),
    ("wall_and_floor_fabric", "Wall and floor construction / insulation assumptions"),
    ("loft_insulation_evidence", "Loft hatch access and measured insulation depth"),
    ("heating_and_hot_water", "Main heating, flue clearance, hot water and controls"),
    ("emitter_defects", "Radiator accessibility and valve condition"),
    ("ventilation_and_damp", "Extract fans, window trickle vents and visible damp"),
    ("resident_visit_arrangements", "Resident visit preference, notice period and parking"),
)

HUMAN_ONLY_FIELDS: tuple[tuple[str, str], ...] = (
    ("assessor_signoff", "Competent Retrofit Assessor sign-off and accreditation check"),
    ("coordinator_mtip", "Retrofit Coordinator Medium-Term Improvement Plan and design"),
    ("resident_works_consent", "Informed resident agreement to scope and disruption"),
)

PREFILL_SYSTEM = (
    "You prepare unapproved PAS 2035 assessment field candidates from numbered synthetic "
    "source lines. Return JSON only with exact keys: "
    "{candidates:[{field_id:string,status:'cited'|'missing',proposed_value:string,"
    "source:int|null,line:int|null}],discrepancies:[{summary:string,"
    "refs:[{source:int,line:int}],owner_role:'Retrofit Assessor'|'Retrofit Coordinator'|"
    "'Resident Liaison Officer'}],follow_up_questions:[string]}. "
    "Rules: never invent measurements, compliance, consent or approvals; if a measurement "
    "was not recorded or left blank, say so explicitly; every 'cited' candidate must point "
    "to one real (source, line) integer pair from numbered_lines (multiple entries for the "
    "same field_id are allowed when citing multiple lines); include at most 8 discrepancies "
    "(each pointing to 1 to 4 real (source, line) pairs) and at most 8 follow_up_questions. "
    "Plain English, no legal advice."
)


SECTIONS = (
    (
        "Property and assessment scope",
        r"address|property type|^type:|year built|tenure|floor area|survey date|date of assessment",
        "Confirm property identity, construction, dimensions and the extent of the inspection "
        "with the responsible assessor. No new site inspection was performed for this draft.",
    ),
    (
        "Occupancy, access and resident requirements",
        r"occupancy:|resident|tenant|morning|notice|parking|access|hatch",
        "Confirm resident objectives, occupancy patterns, energy use and affordability, "
        "accessibility needs and consent directly with the resident. An access preference "
        "or an occupied survey is not consent to works.",
    ),
    (
        "Energy baseline and building services",
        r"rating:|energy cost|certificate reference|valid until|heating:|heating controls:"
        r"|hot water:|lighting:|gas boiler|gas meter|flue|radiator|thermostat|programmer",
        "Validate the EPC identity and assessor accreditation. Obtain a current measured "
        "energy assessment and confirm heating, hot-water and controls condition and sizing. "
        "EPC costs and potential ratings are source estimates, not promises.",
    ),
    (
        "Fabric, condition and inspection limits",
        r"walls:|roof:|floor:|windows:|loft|insulation|leak|storage|boarding|damp|mould",
        "Confirm construction assumptions, measured insulation depths and concealed condition. "
        "A depth described as not recorded remains unknown, even when an older EPC gives a "
        "value. Limited visual observations do not establish absence of defects, asbestos "
        "or moisture risk.",
    ),
    (
        "Ventilation, moisture and whole-dwelling interactions",
        r"\b(?:ventilation|extractors?|trickle|vents?|damp(?:ness)?|mould)\b",
        "No ventilation rates, airtightness measurements or moisture assessment are established "
        "by this draft. A competent professional must assess ventilation and moisture risks "
        "and the effects of insulation, heating and other proposed changes together.",
    ),
    (
        "Proposed measures and options",
        r"^\d+[.)]|replacement|upgrade|top-up|seized|feasible",
        "These are source recommendations or proposals, not a selected or approved design. "
        "Compare alternatives, constraints, costs, sequencing and interactions. Differences "
        "between EPC recommendations and survey proposals remain for the coordinator to resolve.",
    ),
)

STYLE = """
@page { size: A4; margin: 18mm; }
* { box-sizing: border-box; }
body { margin: auto; padding: 2rem 1rem; max-width: 62rem; font: 1rem/1.55
  'Segoe UI', sans-serif; color: #242424; background: #fff; overflow-wrap: anywhere; }
h1,h2,h3 { line-height: 1.2; text-wrap: balance; break-after: avoid; }
h1,h2,h3,.source-lines li { scroll-margin-top: 1rem; }
h1 { font-size: 2rem; } h2 { font-size: 1.35rem; margin-top: 2rem; }
a { color: #005a9e; text-decoration: underline; }
a:hover { color: #003e6c; } a:focus-visible { outline: 3px solid #005a9e; outline-offset: 3px; }
.notice { border: 2px solid #424242; padding: 1rem; background: #f5f5f5; }
.status { font-weight: 600; }
table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: .95rem; }
th,td { border: 1px solid #666; padding: .5rem .6rem; text-align: left; vertical-align: top;
  font-variant-numeric: tabular-nums; }
th { background: #f5f5f5; font-weight: 600; }
li { margin-block: .4rem; } dt { font-weight: 600; } dd { margin: 0 0 .5rem; }
.source-lines { white-space: pre-wrap; font-size: .9rem; }
.ref { font-size: .85rem; } .source { border-top: 1px solid #666; margin-top: 1rem; }
@media print { body { padding: 0; max-width: none; } a { color: inherit; }
  .notice,th { background: none; } .source { break-before: page; } }
"""


def build_readiness_questions() -> dict[str, dict[str, str]]:
    return {qid: {"type": "noul", "instructions": text} for qid, _, text in PAS2035_READINESS_SPECS}


def compact_readiness_bundle(
    sources: Sequence[AssessmentSource], max_chars: int = MAX_DECISION_CHARS
) -> str:
    """Compact readable sources so the 6-question request fits Decision 1.1's 1,000-token cap."""
    readable = [s for s in sources if s.text is not None]
    if not readable:
        return ""
    share = max(1, max_chars // len(readable) - 12)
    chunks: list[str] = []
    for n, source in enumerate(readable, 1):
        lines = [
            line.strip().lstrip("* ").strip()
            for line in (source.text or "").splitlines()
            if line.strip() and not line.strip().isupper()
        ]
        chunks.append(f"Doc {n}:\n" + "\n".join(lines)[:share])
    return "\n".join(chunks)[:max_chars]


def _classify_probability(prob: float | None) -> str:
    if prob is None:
        return "not checked"
    if prob >= PRESENT_AT:
        return "likely present"
    if prob <= MISSING_AT:
        return "likely missing"
    return "uncertain"


def abstain_readiness(reason: str, *, model: str | None = None, tokens: int = 0) -> ReadinessCheck:
    return ReadinessCheck(
        source="template",
        outcome="abstained",
        model=model,
        tokens=max(0, tokens),
        reason=reason,
        items=tuple(
            ReadinessItem(qid, label, text, "not checked", None)
            for qid, label, text in PAS2035_READINESS_SPECS
        ),
    )


def parse_readiness_check(raw_answers: object, *, model: str | None, tokens: int) -> ReadinessCheck:
    expected = {qid for qid, _, _ in PAS2035_READINESS_SPECS}
    if not isinstance(raw_answers, Mapping) or set(raw_answers) != expected:
        return abstain_readiness(
            "Decision model returned an unexpected question set; manual checklist preserved.",
            model=model,
            tokens=tokens,
        )
    items: list[ReadinessItem] = []
    for qid, label, text in PAS2035_READINESS_SPECS:
        val = raw_answers[qid]
        if (
            isinstance(val, bool)
            or not isinstance(val, int | float)
            or not math.isfinite(float(val))
            or not 0.0 <= float(val) <= 1.0
        ):
            return abstain_readiness(
                "Decision model returned an out-of-range probability; manual checklist preserved.",
                model=model,
                tokens=tokens,
            )
        prob = round(float(val), 3)
        items.append(ReadinessItem(qid, label, text, _classify_probability(prob), prob))
    return ReadinessCheck(
        source="decision",
        outcome="returned",
        model=model or "microsoft-decision-1.1",
        tokens=max(0, tokens),
        reason="",
        items=tuple(items),
    )


def build_prefill_prompt(
    case_id: str, sources: Sequence[AssessmentSource], max_chars: int = MAX_PROMPT_CHARS
) -> tuple[str, str] | None:
    numbered: list[str] = []
    used = 0
    for number, source in enumerate(sources, 1):
        if source.text is None:
            continue
        header = f"--- S{number} ({source.kind}) ---"
        if used + len(header) + 1 > max_chars:
            break
        numbered.append(header)
        used += len(header) + 1
        for line_number, line in enumerate(source.text.splitlines(), 1):
            clean = line.strip()
            if not clean:
                continue
            entry = f"S{number} L{line_number}: {clean}"
            if used + len(entry) + 1 > max_chars:
                break
            numbered.append(entry)
            used += len(entry) + 1
    if not any(item.startswith("S") for item in numbered):
        return None
    payload = {
        "capability": "assessment-preparation",
        "mode": "pas2035-prefill",
        "case_id": case_id,
        "fields": [{"field_id": fid, "label": label} for fid, label in PAS2035_FIELDS],
        "evidence": {"numbered_lines": "\n".join(numbered)},
    }
    return PREFILL_SYSTEM, json.dumps(payload, sort_keys=True, separators=(",", ":"))


def abstain_prefill(
    reason: str, *, outcome: str = "abstained", model: str | None = None, tokens: int = 0
) -> GenerativePrefill:
    return GenerativePrefill(
        source="template",
        outcome=outcome,
        model=model,
        tokens=max(0, tokens),
        reason=reason,
        candidates=tuple(
            FieldCandidate(
                fid,
                label,
                "AI pre-fill did not run or was withheld; use the deterministic section excerpts.",
                "missing",
            )
            for fid, label in PAS2035_FIELDS
        ),
    )


def _safe_model_text(value: object, *, limit: int = 400) -> str | None:
    if not isinstance(value, str):
        return None
    text = " ".join(value.split()).strip()
    if not 1 <= len(text) <= limit or FORBIDDEN.search(text):
        return None
    if not inspect_regulatory_output(text, on_violation="reject").passed:
        return None
    return text


def _strip_json_fence(raw_text: str) -> str:
    stripped = raw_text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if len(lines) >= 2 and lines[-1].strip() == "```":
            return "\n".join(lines[1:-1]).strip()
    return stripped


def parse_prefill(
    raw_text: str,
    sources: Sequence[AssessmentSource],
    *,
    model: str | None,
    tokens: int,
) -> GenerativePrefill:
    valid_lines = {
        (number, line_number)
        for number, source in enumerate(sources, 1)
        if source.text is not None
        for line_number, _ in enumerate(source.text.splitlines(), 1)
    }
    field_labels = dict(PAS2035_FIELDS)
    try:
        parsed = json.loads(_strip_json_fence(raw_text))
    except json.JSONDecodeError:
        return abstain_prefill(
            "Generative output was not valid JSON; deterministic template preserved.",
            outcome="withheld",
            model=model,
            tokens=tokens,
        )
    if not isinstance(parsed, Mapping) or set(parsed) != {
        "candidates",
        "discrepancies",
        "follow_up_questions",
    }:
        return abstain_prefill(
            "Generative output did not match PAS 2035 candidate schema; template preserved.",
            outcome="withheld",
            model=model,
            tokens=tokens,
        )
    raw_candidates = parsed["candidates"]
    raw_discrepancies = parsed["discrepancies"]
    raw_questions = parsed["follow_up_questions"]
    if (
        not isinstance(raw_candidates, list)
        or len(raw_candidates) > 64
        or not isinstance(raw_discrepancies, list)
        or len(raw_discrepancies) > 24
        or not isinstance(raw_questions, list)
        or len(raw_questions) > 24
    ):
        return abstain_prefill(
            "Generative output exceeded PAS 2035 candidate bounds; template preserved.",
            outcome="withheld",
            model=model,
            tokens=tokens,
        )
    values_by_field: dict[str, list[str]] = {}
    refs_by_field: dict[str, list[tuple[int, int]]] = {}
    for entry in raw_candidates:
        if not isinstance(entry, Mapping):
            return abstain_prefill(
                "Malformed PAS 2035 field candidate; template preserved.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        fid = entry.get("field_id")
        status = entry.get("status")
        proposed = _safe_model_text(entry.get("proposed_value"))
        if not isinstance(fid, str) or fid not in field_labels or not proposed:
            return abstain_prefill(
                "Unsupported or unsafe PAS 2035 field candidate; template preserved.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        if status == "cited":
            snum = entry.get("source")
            lnum = entry.get("line")
            if type(snum) is not int or type(lnum) is not int or (snum, lnum) not in valid_lines:
                return abstain_prefill(
                    "PAS 2035 field candidate cited a nonexistent source line; withheld.",
                    outcome="withheld",
                    model=model,
                    tokens=tokens,
                )
            refs_list = refs_by_field.setdefault(fid, [])
            if (snum, lnum) not in refs_list:
                refs_list.append((snum, lnum))
        elif status != "missing":
            return abstain_prefill(
                "PAS 2035 field candidate used an unknown status; template preserved.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        vals = values_by_field.setdefault(fid, [])
        if proposed not in vals:
            vals.append(proposed)
    by_field: dict[str, FieldCandidate] = {}
    for fid, vals in values_by_field.items():
        combined = " ".join(v if v.endswith((".", "!", "?", ";")) else f"{v}." for v in vals)
        merged_val = _safe_model_text(combined, limit=1200)
        if not merged_val:
            return abstain_prefill(
                "Merged PAS 2035 field candidate exceeded bounds; template preserved.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        f_refs = tuple(refs_by_field.get(fid, ()))
        if f_refs:
            by_field[fid] = FieldCandidate(
                fid, field_labels[fid], merged_val, "cited", f_refs[0][0], f_refs[0][1], f_refs
            )
        else:
            by_field[fid] = FieldCandidate(fid, field_labels[fid], merged_val, "missing")
    candidates = tuple(
        by_field.get(
            fid,
            FieldCandidate(fid, label, "Not extracted; check source lines manually.", "missing"),
        )
        for fid, label in PAS2035_FIELDS
    )
    discrepancies: list[DiscrepancyItem] = []
    for item in raw_discrepancies:
        if not isinstance(item, Mapping):
            return abstain_prefill(
                "Malformed discrepancy entry; template preserved.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        summary = _safe_model_text(item.get("summary"))
        role = item.get("owner_role")
        refs_raw = item.get("refs")
        if (
            not summary
            or role not in OWNER_ROLES
            or not isinstance(refs_raw, list)
            or not 1 <= len(refs_raw) <= 4
        ):
            return abstain_prefill(
                "Discrepancy lacked valid summary, owner role or bounded refs; withheld.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        refs: list[tuple[int, int]] = []
        for ref in refs_raw:
            if not isinstance(ref, Mapping):
                return abstain_prefill(
                    "Malformed discrepancy citation; withheld.",
                    outcome="withheld",
                    model=model,
                    tokens=tokens,
                )
            snum, lnum = ref.get("source"), ref.get("line")
            if type(snum) is not int or type(lnum) is not int or (snum, lnum) not in valid_lines:
                return abstain_prefill(
                    "Discrepancy cited a nonexistent source line; withheld.",
                    outcome="withheld",
                    model=model,
                    tokens=tokens,
                )
            if (snum, lnum) not in refs:
                refs.append((snum, lnum))
        discrepancies.append(DiscrepancyItem(summary, tuple(refs), str(role)))
    questions: list[str] = []
    for raw_q in raw_questions:
        clean_q = _safe_model_text(raw_q, limit=300)
        if not clean_q:
            return abstain_prefill(
                "Unsafe or invalid follow-up question; template preserved.",
                outcome="withheld",
                model=model,
                tokens=tokens,
            )
        questions.append(clean_q)
    return GenerativePrefill(
        source="ai",
        outcome="returned",
        model=model,
        tokens=max(0, tokens),
        reason="",
        candidates=candidates,
        discrepancies=tuple(discrepancies[:8]),
        follow_up_questions=tuple(questions[:8]),
    )


def _render_ai_sections(
    readiness: ReadinessCheck | None, prefill: GenerativePrefill | None
) -> list[str]:
    e = escape
    parts = [
        "<section><h2>10. Where rules, Decision 1.1 and generative AI fit in PAS 2035</h2>",
        "<p>Honest mechanism split used by Zava Forward:</p>",
        '<table><thead><tr><th scope="col">Mechanism</th>'
        '<th scope="col">What it does on this report</th>'
        '<th scope="col">What it never replaces</th></tr></thead><tbody>',
        "<tr><td>Coded rules &amp; template (0 model tokens)</td><td>Copies case identity, "
        "verifies SHA-256 hashes, enforces scan/consent/redaction controls, extracts exact "
        "line references and blocks human-only fields.</td><td>Cannot interpret varied free-text "
        "surveyor phrasing across unfamiliar formats.</td></tr>",
        "<tr><td>Microsoft Decision 1.1 (<code>noul</code> readiness check)</td><td>Scores "
        "fixed yes/no PAS 2035 evidence questions in one low-token call without generating "
        "prose.</td><td>Probabilities are unapproved reading aids, not site truth or "
        "engineering calculations.</td></tr>",
        "<tr><td>Generative model (cited pre-fill &amp; conflict check)</td><td>Proposes "
        "structured PAS 2035 form candidates and cross-document discrepancies, verified by code "
        "against real <code>[S#, line #]</code> anchors.</td><td>Cannot measure an unmeasured "
        "loft, calculate RdSAP/ventilation rates, or sign off as Assessor, Coordinator or "
        "Resident.</td></tr></tbody></table></section>",
    ]
    if readiness is not None:
        parts.append(
            '<section id="ai-readiness"><h2>11. PAS 2035 readiness check '
            "(Microsoft Decision 1.1)</h2>"
        )
        if readiness.source == "decision":
            parts.append(
                '<p class="status">AI suggestion, not approved (Decision model).</p>'
                f"<p>Model: {e(readiness.model or 'microsoft-decision-1.1')}. "
                f"Calls: 1. Tokens: {readiness.tokens}. Each score estimates the chance the "
                "permitted text records that item; review missing or uncertain items manually.</p>"
            )
        else:
            parts.append(
                '<p class="status">Template fallback (no Decision 1.1 score used).</p>'
                f"<p>{e(readiness.reason)} Tokens: {readiness.tokens}.</p>"
            )
        parts.append(
            '<table><thead><tr><th scope="col">PAS 2035 readiness item</th>'
            '<th scope="col">Status</th>'
            '<th scope="col">Chance present</th></tr></thead><tbody>'
        )
        for item in readiness.items:
            pct = (
                f"{round(item.probability * 100)}%"
                if item.probability is not None
                else "Not scored"
            )
            parts.append(
                f"<tr><td>{e(item.label)}</td><td>{e(item.status)}</td><td>{e(pct)}</td></tr>"
            )
        parts.append("</tbody></table></section>")
    if prefill is not None:
        parts.append(
            '<section id="ai-prefill"><h2>12. Cited PAS 2035 field candidates and '
            "cross-document conflicts (Generative AI)</h2>"
        )
        if prefill.source == "ai":
            parts.append(
                '<p class="status">AI suggestion, not approved (Generative model, '
                "citation-verified).</p>"
                f"<p>Model: {e(prefill.model or 'standard')}. Calls: 1. "
                f"Tokens: {prefill.tokens}. Every cited field candidate below resolved to an "
                "included source line; human-only fields remain locked.</p>"
            )
        else:
            parts.append(
                '<p class="status">Template fallback (generative pre-fill withheld or '
                "unavailable).</p>"
                f"<p>{e(prefill.reason)} Tokens: {prefill.tokens}.</p>"
            )
        parts.append(
            "<h3>Staged PAS 2035 form candidates (unapproved)</h3>"
            '<table><thead><tr><th scope="col">PAS 2035 field</th>'
            '<th scope="col">Proposed value or gap</th>'
            '<th scope="col">Source anchor</th></tr></thead><tbody>'
        )
        for cand in prefill.candidates:
            c_refs = cand.refs or (
                ((cand.source_num, cand.line_num),)
                if cand.source_num and cand.line_num
                else ()
            )
            anchor = (
                " ".join(
                    f'<a class="ref" href="#source-{snum}-L{lnum}">[S{snum}, line {lnum}]</a>'
                    for snum, lnum in c_refs
                )
                if cand.status == "cited" and c_refs
                else "Missing / manual check"
            )
            parts.append(
                f"<tr><td>{e(cand.label)}</td><td>{e(cand.proposed_value)}</td>"
                f"<td>{anchor}</td></tr>"
            )
        for _, human_label in HUMAN_ONLY_FIELDS:
            parts.append(
                f"<tr><td>{e(human_label)}</td>"
                "<td>Not filled: human professional or resident authority required.</td>"
                "<td>Human-only boundary</td></tr>"
            )
        parts.append("</tbody></table>")
        if prefill.discrepancies:
            parts.append("<h3>Cross-document discrepancies and risks flagged</h3><ul>")
            for disc in prefill.discrepancies:
                links = " ".join(
                    f'<a class="ref" href="#source-{snum}-L{lnum}">[S{snum}, line {lnum}]</a>'
                    for snum, lnum in disc.refs
                )
                parts.append(f"<li>{e(disc.summary)} (Owner: {e(disc.owner_role)}) {links}</li>")
            parts.append("</ul>")
        if prefill.follow_up_questions:
            parts.append("<h3>Suggested follow-up checks before PAS 2035 sign-off</h3><ul>")
            parts.extend(f"<li>{e(q)}</li>" for q in prefill.follow_up_questions)
            parts.append("</ul>")
        parts.append("</section>")
    return parts


def render_assessment(
    case_id: str,
    address: str,
    sources: Sequence[AssessmentSource],
    *,
    created_at: str,
    evidence_at: str = "Explicit offline inputs; no assistant snapshot",
    proposal_id: str = "",
    ai_notes: Sequence[str] = (),
    readiness: ReadinessCheck | None = None,
    prefill: GenerativePrefill | None = None,
) -> str:
    """Render inert, source-attributed text; no model, store or filesystem access."""
    e = escape
    ai_ran = readiness is not None or prefill is not None
    parts = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        "style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\">",
        f"<title>Assessment preparation draft - {e(case_id)}</title><style>{STYLE}</style>",
        '</head><body><a href="#report">Skip to assessment draft</a><main id="report">',
        "<header><p>Zava Forward | Synthetic demonstration</p>",
        "<h1>Whole-dwelling retrofit assessment preparation</h1>",
        f"<p>{e(address)}<br>Case: {e(case_id)}</p>",
        '<div class="notice"><p class="status">Template draft, not approved. '
        "Incomplete synthetic demo document.</p><p>PAS 2035-style preparation only. "
        "This is not a completed PAS 2035 assessment, compliance certificate, "
        "approved design or instruction to proceed. It does not replace the licensed "
        "standard, a site assessment or competent professional judgement.</p></div>",
        f"<p>Generated: {e(created_at)}. Proposal: {e(proposal_id or 'Offline example')}.</p>",
        f"<p>Evidence metadata captured: {e(evidence_at)}.</p>",
        "<p>The layout and quoted evidence below are assembled by a template, not by AI. "
        "Any existing AI notes and opt-in readiness/pre-fill checks are labelled separately. "
        "Downloading or accepting a proposal does not approve works or record resident consent. "
        "This point-in-time copy does not update when the case changes. Use the browser print "
        "command to save as PDF.</p></header>",
        "<h2>Evidence status</h2>",
        f"<p>{sum(s.text is not None for s in sources)} of {len(sources)} listed sources "
        "have readable text included. All assessment sections remain partial or incomplete. "
        "Source statements have not been independently verified.</p>",
    ]
    if ai_ran:
        summary_bits: list[str] = []
        if readiness is not None:
            present_n = sum(1 for item in readiness.items if item.status == "likely present")
            missing_n = sum(1 for item in readiness.items if item.status == "likely missing")
            summary_bits.append(
                f'<a href="#ai-readiness">Decision 1.1 readiness check</a>: '
                f"{e(readiness.source)} ({present_n} likely present, {missing_n} likely missing, "
                f"{readiness.tokens} tokens)"
            )
        if prefill is not None:
            cited_n = sum(1 for cand in prefill.candidates if cand.status == "cited")
            summary_bits.append(
                f'<a href="#ai-prefill">Generative PAS 2035 pre-fill</a>: '
                f"{e(prefill.source)} ({cited_n}/{len(prefill.candidates)} fields cited, "
                f"{len(prefill.discrepancies)} discrepancies flagged, {prefill.tokens} tokens)"
            )
        parts.append("<p>Opt-in AI checks on this draft: " + "; ".join(summary_bits) + ".</p>")
    for index, (title, pattern, gap) in enumerate(SECTIONS, 1):
        parts.append(
            f'<section><h2>{index}. {title}</h2><p class="status">Partial / incomplete</p>'
        )
        matches = []
        for number, source in enumerate(sources, 1):
            for line_number, line in enumerate((source.text or "").splitlines(), 1):
                if re.search(pattern, line, re.IGNORECASE):
                    matches.append(
                        f'<li><q>{e(line)}</q> <a class="ref" href="#source-{number}-L'
                        f'{line_number}">[S{number}, line {line_number}]</a></li>'
                    )
        parts.append(
            "<h3>Recorded source statements</h3><ul>" + "".join(matches) + "</ul>"
            if matches
            else "<p>No readable source statement located for this section.</p>"
        )
        parts.append(f"<h3>Outstanding work</h3><p>{gap}</p></section>")
    parts.extend(
        [
            "<section><h2>7. Medium-term improvement plan and design</h2>",
            '<p class="status">Not completed</p><p>This document does not establish a '
            "medium-term improvement plan, options appraisal, coordinated design, "
            "measure specifications, ventilation strategy, sequencing, funding eligibility "
            "or a costed business case. Record these separately with the responsible "
            "professionals before relying on them.</p></section>",
            "<section><h2>8. Unresolved evidence and required professional review</h2>",
            "<h3>Report preparation gaps (template annotations)</h3><ul>",
        ]
    )
    preparation_gaps = [
        f"<li>S{number}: {e(source.note)}</li>"
        for number, source in enumerate(sources, 1)
        if source.text is None
    ]
    parts.append(
        "".join(preparation_gaps) or "<li>No listed source text was withheld or unavailable.</li>"
    )
    parts.append("</ul><h3>Source-stated gaps (verbatim excerpts)</h3><ul>")
    unresolved = []
    for number, source in enumerate(sources, 1):
        for line_number, line in enumerate((source.text or "").splitlines(), 1):
            if re.search(r"not recorded|not measured|did not|blank|assumed|unknown", line, re.I):
                unresolved.append(
                    f'<li>{e(line)} <a href="#source-{number}-L{line_number}">'
                    f"[S{number}, line {line_number}]</a></li>"
                )
    parts.append(
        "".join(unresolved)
        or "<li>No explicit gap phrase located; this does not establish evidence completeness.</li>"
    )
    parts.extend(
        [
            "</ul><p>Owner: the retrofit coordinator and competent assessor. Next action: "
            "reconcile source differences, obtain missing measurements and records, and "
            "document each professional review and resident decision separately.</p>",
            "<dl><dt>Assessor review of this draft</dt><dd>Not recorded</dd>"
            "<dt>Coordinator review and design approval</dt><dd>Not recorded</dd>"
            "<dt>Resident agreement to measures and access</dt>"
            "<dd>Not established by this draft</dd>"
            "<dt>Installation, commissioning and evaluation</dt><dd>Not assessed</dd></dl>"
            "<p>A signature or declaration quoted from an input signs only that source. "
            "It is not a sign-off of this report.</p></section>",
            "<section><h2>9. Existing assistant proposal notes</h2>",
        ]
    )
    if ai_notes:
        extra_call_note = (
            "Opt-in Decision 1.1 and generative pre-fill checks appear in sections 11 and 12."
            if ai_ran
            else "No additional model call generated this report."
        )
        parts.append(
            '<p class="status">AI suggestion, not approved.</p><p>Copied from the existing '
            "proposal. The assistant used bounded case fields and document metadata, not "
            f"the full text reproduced here. {extra_call_note} "
            "Check each note against the sources; these notes are not source facts.</p><ul>"
        )
        parts.extend(f"<li>{e(note)}</li>" for note in ai_notes)
        parts.append("</ul>")
    else:
        parts.append(
            "<p>Offline template example. No AI notes supplied and no model call made.</p>"
        )
    parts.append("</section>")
    parts.extend(_render_ai_sections(readiness, prefill))
    parts.append("<section><h2>Source register and quoted text</h2>")
    if not sources:
        parts.append("<p>No sources captured. Obtain EPC, survey and design evidence.</p>")
    for number, source in enumerate(sources, 1):
        parts.extend(
            [
                f'<article class="source" id="source-{number}">'
                f"<h3>S{number}. {e(source.name)}</h3>",
                f"<dl><dt>ID / kind / version</dt><dd>{e(source.id)} / {e(source.kind)} / "
                f"{e(source.version)}</dd><dt>Captured file SHA-256</dt><dd>{e(source.sha256)}</dd>"
                "<dt>Included text SHA-256 (UTF-8)</dt>"
                f"<dd>{e(source.text_sha256 or 'Not included')}"
                "</dd></dl>",
                f"<p>{e(source.note)}</p>",
            ]
        )
        if source.text is not None:
            parts.append('<ol class="source-lines">')
            parts.extend(
                f'<li id="source-{number}-L{line_number}">{e(line)}</li>'
                for line_number, line in enumerate(source.text.splitlines(), 1)
            )
            parts.append("</ol>")
        else:
            parts.append('<p class="status">Text unavailable: incomplete evidence.</p>')
        parts.append("</article>")
    parts.append("</section></main></body></html>")
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--address", required=True)
    parser.add_argument("--epc", type=Path, required=True)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sources = []
    for kind, path in (("EPC", args.epc), ("Survey", args.survey)):
        raw = path.read_bytes()
        if len(raw) > MAX_DOCUMENT_BYTES:
            parser.error(f"{path}: exceeds {MAX_DOCUMENT_BYTES} bytes")
        text = raw.decode("utf-8")
        sources.append(
            AssessmentSource(
                id=path.name,
                name=path.name,
                kind=kind,
                version="Explicit offline input",
                sha256=hashlib.sha256(raw).hexdigest(),
                text=text,
                note="Explicitly supplied synthetic text; not a stored or approved assessment.",
                text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
            )
        )
    args.output.write_text(
        render_assessment(
            args.case_id,
            args.address,
            sources,
            created_at=datetime.now(UTC).isoformat(timespec="seconds"),
        ),
        encoding="utf-8",
    )
    print(args.output)


if __name__ == "__main__":
    main()
