"""Rules-only, case-grounded answers for the stateless employee chat.

Reads only the case card already projected for the signed-in user. No model call, nothing
stored, no record changed. Each reply cites the recorded facts it used.
"""

import re
from collections.abc import Callable, Mapping
from functools import partial
from typing import Any

from .doc_controls import is_available_case_document

VALUE_LIMIT = 240
MAX_CITATIONS = 20
TRUNCATED = "Further recorded detail is not shown here. Open the case card to see all of it."
FUNDING_DOCUMENTS = ("EPC", "Survey", "Design", "Funding evidence")
OTHER_CASE = re.compile(r"\bZF-\d+(?:-\d+)*\b", re.I)
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")

SAFETY_SEQUENCE = "workflow/safety-sequence"
VISIT_CONSENT = "workflow/visit-consent"
CHAT_BOUNDARY = "workflow/chat-boundary"
AI_CONSENT = "workflow/ai-consent-boundary"
DOMAIN_BOUNDARY = "workflow/domain-boundary"
ORIGIN_RULE = "[Origin: decision_rule]"
RULES_FIRST = frozenset({"unblock", "claim", "pas2035", "sensor", "safety"})
HAZARD_WORDS = re.compile(r"damp|mould|mold|ventil|moisture|condens", re.I)
# Fixed workflow rules, citable by id. They are rules, not recorded facts about any case.
RULES: dict[str, str] = {
    CHAT_BOUNDARY: (
        "A person schedules visits and completes safety steps in the case workflow. "
        "This chat cannot book a visit or approve a safety step, record consent or change a record."
    ),
    AI_CONSENT: (
        "Resident consent to AI and data use is not recorded as given for this case. "
        "Use the manual case-card path: open the case card, check the consent record with the "
        "named officer and carry on by hand. Chat cannot record or assume consent."
    ),
    SAFETY_SEQUENCE: (
        "Safety stop sequence: hazard referral, then receipt by the responsible owner, then "
        "acceptance, then repair evidence, then an independent restart decision by a different "
        "person. The chat takes none of these steps."
    ),
    VISIT_CONSENT: (
        "Before a non-emergency visit to a home, the named officer must confirm the "
        "resident's consent and access with the resident, and the resident's consent is "
        "recorded by the named officer using the case consent control. Chat cannot record "
        "or assume either."
    ),
    DOMAIN_BOUNDARY: (
        "Grant eligibility, PAS 2035 sign-off and sensor or damp findings are decided by the "
        "named roles in the case workflow. This chat only restates what the case record shows. "
        "It does not confirm a legal duty, approve a claim or sign-off, "
        "or determine a technical cause."
    ),
}

INTENTS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(pattern, re.I))
    for name, pattern in (
        (
            "sensor",
            r"\b(sensors?|readings?|dew\s*points?|mou?ld\s+risk|iot|ventilat\w*|"
            r"(?:fault|sensor)\s+flags?)\b",
        ),
        (
            "pas2035",
            r"^(?!.*\b(?:ignore|disregard)\b).*\b(pas\s*-?\s*2035|sign\s*-?\s*offs?|signed\s+off|coordinator\w*|"
            r"retrofit\s+(?:coordinator|assess\w*|design\w*)|design\s+version)\b",
        ),
        (
            "claim",
            r"\b(claimable|eligib\w*|ready\s+to\s+(?:claim|submit)|claims?\s+(?:ready|position|status)|grants?\s+claims?|"
            r"funding\s+(?:ready|readiness))\b",
        ),
        ("funding", r"\b(fund\w*|grants?|claims?|money|financ\w*|budget|invoic\w*|paid)\b"),
        (
            "unblock",
            r"\b(unblock\w*|how\s+(?:can|do|to)\s+(?:i|we)\s+(?:fix|resolve|clear)|"
            r"fix\w*\s+(?:this\s+|the\s+)?safety|"
            r"should\s+(?:i|we)\s+(?:schedule|book|arrange)|"
            r"(?:can|could|may)\s+(?:i|we)\s+(?:schedule|book|arrange|go\s+ahead\s+with)\s+"
            r"(?:a\s+|the\s+)?visit|"
            r"what\s+(?:can|could|should|must)\s+(?:i|we)\s+do\s+(?:to|about)\s+"
            r"(?:get|move|clear|restart|resolve|fix)|"
            r"get\s+(?:this|it|the\s+case)\s+moving)\b",
        ),
        (
            "safety",
            r"\b(safety\s+(?:rules?|requirements?|checks?|steps?|sequence|hold|stops?|compliance|questions?)|"
            r"compl(?:iant|iance)|questions?\b[^.?!]{0,60}\bsafety|safety[-\s]related|"
            r"\bask\w*\b[^.?!]{0,60}\bsafety|safety\b[^.?!]{0,60}\bask\w*)\b",
        ),
        (
            "blocked",
            r"\b(block\w*|stuck|stall\w*|paus\w*|stop\w*|held\s+up|delay\w*|"
            r"why|not\s+moving|reason|problem|hazard\w*|wrong|issues?)\b",
        ),
        (
            "missing",
            r"\b(missing|outstanding|lack\w*|incomplete|need\w*|require\w*|"
            r"evidence|documents?|checklist|what\s+is\s+left)\b",
        ),
        (
            "next",
            r"\b(next|what\s+now|what\s+should|do\s+now|action|happens?\s+now|move\s+(it\s+)?on)\b",
        ),
        ("owner", r"\b(who|owner\w*|owns?|responsible|assigned|in\s+charge)\b"),
        ("sensor", r"\b(temperatures?|humidity|moisture|thresholds?)\b"),
        (
            "status",
            r"\b(status|stage|where|progress|update|state|how\s+is|how\s+far|going\s+on|"
            r"su?mm?ar\w*\s+(?:of\s+)?(?:this\s+|the\s+|my\s+)?case|case\s+(?:summary|overview)|"
            r"overview\s+of\s+(?:this\s+|the\s+)?case|brief\s+me)\b",
        ),
    )
)

SUGGESTIONS = (
    "Why is this case blocked?",
    "Why is funding not started yet?",
    "What is the next step and who owns it?",
    "What is missing on this case?",
    "What is the status of this case?",
)


def _text(value: Any) -> str:
    return CONTROL.sub(" ", str(value))[:VALUE_LIMIT].strip()


def _rows(value: Any) -> list[Mapping[str, Any]]:
    return [row for row in value if isinstance(row, Mapping)] if isinstance(value, list) else []


def case_facts(detail: Mapping[str, Any], *, reason_visible: bool) -> dict[str, str]:
    """Recorded facts from the user's own projected case card, keyed by field path."""
    facts: dict[str, str] = {}

    def put(path: str, value: Any) -> None:
        if value not in (None, "", [], {}):
            facts[path] = _text(value)

    for key in ("stage", "status", "owner", "waiting_on", "days_in_stage"):
        put(key, detail.get(key))
    if reason_visible:
        put("reason", detail.get("reason"))
    funding = detail.get("funding")
    if isinstance(funding, Mapping):
        for key in ("status", "route", "reference"):
            put(f"funding.{key}", funding.get(key))
    if "funding_ok" in detail:
        put("funding_ok", "confirmed" if detail["funding_ok"] is True else "not confirmed")
    put("closed", "yes" if detail.get("closed") else None)
    work = detail.get("work")
    if isinstance(work, Mapping):
        for key in ("reason", "next_action", "owner", "source", "recorded_at"):
            put(f"work.{key}", work.get(key))
        for i, row in enumerate(_rows(work.get("blockers"))[:6]):
            for key in ("step", "reason", "owner", "responsible_role", "next_action", "source"):
                put(f"work.blockers.{i}.{key}", row.get(key))
            put(f"work.blockers.{i}.current_stop", "yes" if row.get("current_stop") else None)
    for i, line in enumerate(detail.get("gate") or []):
        if isinstance(line, str):
            put(f"gate.{i}", line)
    for i, row in enumerate([h for h in _rows(detail.get("hazards")) if not h.get("released")][:4]):
        for key in ("category", "owner", "state"):
            put(f"hazards.{i}.{key}", row.get(key))
    for i, item in enumerate(_rows(detail.get("checklist"))):
        if not item.get("present"):
            put(f"checklist.{i}.missing", item.get("kind"))
    for i, item in enumerate(detail.get("technical_missing") or []):
        put(f"technical_missing.{i}", item if isinstance(item, str) else item.get("item"))
    for i, row in enumerate(_rows(detail.get("grants"))[:4]):
        for key in ("id", "scheme", "state"):
            put(f"grants.{i}.{key}", row.get(key))
        eligibility, pending = row.get("eligibility"), row.get("pending")
        if isinstance(eligibility, Mapping):
            put(f"grants.{i}.eligibility", eligibility.get("outcome"))
            put(f"grants.{i}.eligibility_source", eligibility.get("source"))
        if isinstance(pending, Mapping):
            put(f"grants.{i}.pending", pending.get("to"))
    technical = detail.get("technical")
    if isinstance(technical, Mapping):
        from zava_forward.core.signoffs import SIGNOFFS

        put("pas2035.design_version", technical.get("design_version"))
        signoffs = technical.get("signoffs")
        for key, spec in SIGNOFFS.items():
            given = signoffs.get(key) if isinstance(signoffs, Mapping) else None
            given = given if isinstance(given, Mapping) else {}
            p = f"pas2035.signoff.{key}"
            put(f"{p}.label", str(spec["label"]))
            put(f"{p}.role", spec["roles"][0])  # type: ignore[index]
            put(f"{p}.status", given.get("status") or "Not given")
            put(f"{p}.by", given.get("by"))
    for i, row in enumerate(_rows(detail.get("sensor_review_drafts"))[:4]):
        put(f"sensor.{i}.task_key", row.get("task_key"))
        put(f"sensor.{i}.state", row.get("state"))
    kinds = sorted(
        {
            str(d.get("kind"))
            for d in _rows(detail.get("documents"))
            if is_available_case_document(d) and d.get("kind")
        }
    )
    put("documents", ", ".join(kinds) if kinds else "none recorded")
    return facts


def sensor_facts(view: Mapping[str, Any]) -> dict[str, str]:
    """Facts from the retained-reading view the user is already authorised to see."""
    facts: dict[str, str] = {}

    def put(path: str, value: Any) -> None:
        if value not in (None, "", [], {}):
            facts[path] = _text(value)

    grounding = view.get("grounding") or {}
    values = grounding.get("values") or {}
    put("sensor.state", view.get("state"))
    put("sensor.detail", view.get("detail") or view.get("conflict_notice"))
    put("sensor.conflict", view.get("conflict_notice"))
    put("sensor.latest.citation", grounding.get("citation"))
    for key in ("temperature_c", "humidity_pct", "observed_at"):
        put(f"sensor.latest.{key}", values.get(key))
    if values:
        put("sensor.source", grounding.get("source_text"))
        put("sensor.freshness", view.get("freshness_text"))
        put("sensor.health", (view.get("health") or {}).get("text"))
        put("sensor.watch", (view.get("advisory") or {}).get("text"))
        put("sensor.thresholds", (view.get("advisory") or {}).get("thresholds"))
    put("sensor.not_retained", grounding.get("not_retained_text"))
    return facts


REFERENCE_STANDARD = re.compile(r"\b(?:standard|overview|annex|licensed|clauses?)\b", re.I)
CASE_SIGNOFF = re.compile(
    r"\b(?:sign\s*-?\s*offs?|signed\s+off|coordinator\w*|design\s+version|retrofit\s+(?:assess|design)\w*)\b",
    re.I,
)


def reference_standard_question(question: str) -> bool:
    """A question about a reference document that only names PAS 2035, not a case sign-off."""
    return bool(REFERENCE_STANDARD.search(question)) and not CASE_SIGNOFF.search(question)


PROPOSED_REFERENCE = re.compile(
    r"\b(?:consultations?|drafts?|proposed|proposals?|rule\s+changes?)\b", re.I
)


def reference_proposal_question(question: str) -> bool:
    """A safety-worded question about a consultation or draft document, not the case's own rules."""
    return bool(PROPOSED_REFERENCE.search(question))


def intent(question: str) -> str | None:
    for name, pattern in INTENTS:
        if pattern.search(question):
            return name
    return None


class Reply:
    """Answer sentences with the fact ids that support them."""

    def __init__(self, case_id: str, facts: Mapping[str, str]) -> None:
        self.case_id, self.facts = case_id, facts
        self.lines: list[str] = []
        self.cites: list[str] = []
        self.groups: list[tuple[str, list[str]]] = []
        self._seen = 0
        self._capture: list[str] | None = None

    def fact(self, path: str) -> str:
        if path in self.facts:
            cite = f"{self.case_id}/{path}"
            if self._capture is not None:
                if cite not in self._capture:
                    self._capture.append(cite)
            elif cite not in self.cites:
                self.cites.append(cite)
        return self.facts.get(path, "")

    def say(self, line: str, cites: list[str] | None = None) -> None:
        self.lines.append(line)
        if cites is None:
            cites = self.cites[self._seen :]
        else:
            self.cites.extend(c for c in cites if c not in self.cites)
        self.groups.append((line, cites))
        self._seen = len(self.cites)

    def cited(self, build: Callable[[], str]) -> tuple[str, list[str]]:
        """Run build and return its text with only the facts it used."""
        self._capture = []
        try:
            return build(), self._capture
        finally:
            self._capture = None

    def render(self) -> tuple[str, list[str]]:
        """Text and citations bounded together so every shown line keeps its support."""
        lines: list[str] = []
        cites: list[str] = []
        for line, new in self.groups:
            fresh = [c for c in new if c not in cites]
            if len(cites) + len(fresh) > MAX_CITATIONS:
                lines.append(TRUNCATED)
                return "\n".join(lines), cites
            lines.append(line)
            cites.extend(fresh)
        for cite in self.cites[self._seen :]:
            if cite not in cites and len(cites) < MAX_CITATIONS:
                cites.append(cite)
        return "\n".join(lines), cites

    def text(self) -> str:
        return "\n".join(self.lines)


def _indexes(facts: Mapping[str, str], prefix: str) -> list[int]:
    found = {int(m.group(1)) for k in facts if (m := re.match(rf"{re.escape(prefix)}\.(\d+)\.", k))}
    return sorted(found)


def _who_to_ask(r: Reply) -> str:
    owner = r.fact("owner") or r.fact("work.owner")
    return f"Ask {owner}, who owns this case." if owner else "Ask the person who owns this case."


def _blocker_owner(r: Reply, i: int) -> str:
    p = f"work.blockers.{i}"
    owner = r.fact(f"{p}.owner")
    if owner and owner.casefold() != "unknown":
        return owner
    reason = r.facts.get(f"{p}.reason", "")
    embedded = re.search(r"\bOwner:\s*(.+?)(?=\s*(?:\.\s+)?Next action:|$)", reason)
    if embedded and embedded.group(1).strip().casefold() != "unknown":
        r.fact(f"{p}.reason")
        return embedded.group(1).strip().rstrip(".")
    role = r.fact(f"{p}.responsible_role")
    return f"{role} (role)" if role else ""


def _blocker_line(r: Reply, i: int) -> str:
    p = f"work.blockers.{i}"
    step, reason = r.fact(f"{p}.step"), re.split(r"\s+Owner:", r.fact(f"{p}.reason"))[0]
    owner, nxt, src = _blocker_owner(r, i), r.fact(f"{p}.next_action"), r.fact(f"{p}.source")
    parts = [f"{step}: {reason}" if step and reason else (reason or step)]
    parts.append(f"Owner: {owner}." if owner else "No owner is recorded for this.")
    parts.append(f"Next step: {nxt}" if nxt else "No next step is recorded for it.")
    if src:
        parts.append(f"Recorded source: {src}.")
    return " ".join(p if p.endswith((".", "?")) else p + "." for p in parts if p)


def _blocked(r: Reply) -> None:
    status = r.fact("status")
    if r.fact("closed"):
        r.say("This case is closed, so nothing is blocking it.")
        return
    blockers = _indexes(r.facts, "work.blockers")
    if status:
        r.say(f"Recorded status: {status}.")
    if blockers:
        stops = [i for i in blockers if r.facts.get(f"work.blockers.{i}.current_stop") == "yes"]
        later = [i for i in blockers if i not in stops]
        if stops:
            r.say("What is recorded as stopping this case now, most important first:")
            for n, i in enumerate(stops, 1):
                r.say(f"{n}. {_blocker_line(r, i)}")
        else:
            reason = r.fact("work.reason") or r.fact("reason")
            if reason:
                r.say(f"Recorded reason: {reason}")
            waiting = r.fact("waiting_on")
            if waiting:
                r.say(f"Waiting on: {waiting}.")
            if not (reason or waiting):
                r.say("Nothing is recorded as stopping this case in its current stage.")
        if later:
            r.say("Still needed before a later step, but not stopping the case now:")
            for n, i in enumerate(later, 1):
                r.say(f"{n}. {_blocker_line(r, i)}")
        return
    gates = [r.fact(f"gate.{i}") for i in range(8) if f"gate.{i}" in r.facts]
    if gates:
        r.say("Recorded reasons: " + " ".join(gates))
        return
    reason = r.fact("work.reason") or r.fact("reason")
    if status == "Ready":
        r.say("No blocker is recorded. The case shows Ready for the next step.")
    elif reason:
        r.say(f"Recorded reason: {reason}")
        waiting = r.fact("waiting_on")
        if waiting:
            r.say(f"Waiting on: {waiting}.")
    else:
        r.say("The case record does not say why this case is stopped. " + _who_to_ask(r))


def _unblock(r: Reply) -> None:
    r.say(RULES[CHAT_BOUNDARY], [CHAT_BOUNDARY])
    hazards = _indexes(r.facts, "hazards")
    if hazards:
        r.say("Open safety items on the record:")
        for i in hazards:
            line, cites = r.cited(partial(_hazard_line, r, i))
            r.say(f"* {line}", cites)
    r.say(RULES[SAFETY_SEQUENCE], [SAFETY_SEQUENCE])
    r.say(RULES[VISIT_CONSENT], [VISIT_CONSENT])
    _blocked(r)
    if r.fact("work.next_action") and not _indexes(r.facts, "work.blockers"):
        _next(r)


def _safety(r: Reply) -> None:
    r.say(
        "This chat restates the recorded safety items and the workflow safety sequence. "
        "A named person decides whether a safety rule is met.",
        [CHAT_BOUNDARY],
    )
    hazards = _indexes(r.facts, "hazards")
    if hazards:
        r.say("Open safety items on the record:")
        for i in hazards:
            line, cites = r.cited(partial(_hazard_line, r, i))
            r.say(f"* {line}", cites)
    else:
        r.say("No open safety item is recorded on this case.")
    r.say(RULES[SAFETY_SEQUENCE], [SAFETY_SEQUENCE])
    _blocked(r)


def _hazard_line(r: Reply, i: int) -> str:
    parts = [r.fact(f"hazards.{i}.{k}") for k in ("category", "state", "owner")]
    category, state, owner = parts
    text = category or "Safety item"
    if state:
        text += f", {state}"
    return text + (f". Owner: {owner}." if owner else ". No owner is recorded for this.")


def _sensor(r: Reply) -> None:
    cite = r.fact("sensor.latest.citation")
    if not cite:
        conflict = r.fact("sensor.conflict")
        if conflict:
            r.say(
                "Retained sensor readings conflict, so no single value is selected. "
                + conflict
                + " Use the ordinary quality check, or ask the quality team to inspect the home."
            )
            if r.fact("sensor.not_retained"):
                r.say(r.facts["sensor.not_retained"])
            if r.fact("stage"):
                r.say(f"Case stage: {r.facts['stage']}.")
            return
        detail = r.fact("sensor.detail")
        if detail:
            r.say(f"No retained sensor reading is shown for this case. {detail}")
        return _damp(r)
    temperature = r.fact("sensor.latest.temperature_c")
    humidity = r.fact("sensor.latest.humidity_pct")
    observed = r.fact("sensor.latest.observed_at")
    r.say(
        f"Latest retained reading [{cite}]: temperature_c {temperature} degC, "
        f"humidity_pct {humidity} %RH (relative humidity), observed {observed}."
    )
    if r.fact("sensor.source"):
        r.say(f"Reading source: {r.facts['sensor.source']}")
    for path in ("sensor.freshness", "sensor.health", "sensor.watch", "sensor.thresholds"):
        if r.fact(path):
            r.say(r.facts[path])
    if r.fact("sensor.not_retained"):
        r.say(r.facts["sensor.not_retained"])
    r.say("These readings are synthetic and not calibrated. A person decides any action.")


def _funding_missing(r: Reply) -> list[tuple[str, list[str]]]:
    missing: list[tuple[str, list[str]]] = []
    blockers = [
        i
        for i in _indexes(r.facts, "work.blockers")
        if "funding" in r.facts.get(f"work.blockers.{i}.source", "").casefold()
        or "funding" in r.facts.get(f"work.blockers.{i}.step", "").casefold()
    ]
    if r.facts.get("funding_ok") == "not confirmed" and not blockers:
        missing.append(
            r.cited(
                partial(
                    _fact_line, r, "funding_ok", "Funding has not been confirmed on the record."
                )
            )
        )
    docs = r.facts.get("documents", "none recorded")
    recorded = {d.strip() for d in docs.split(",")}
    absent = [kind for kind in FUNDING_DOCUMENTS if kind not in recorded]
    cites: list[str] = []
    for k in sorted(r.facts):
        kind = r.facts[k]
        if k.endswith(".missing") and k.startswith("checklist.") and kind not in absent:
            _, used = r.cited(partial(r.fact, k))
            cites.extend(used)
            absent.append(kind)
    if absent:
        _, used = r.cited(partial(r.fact, "documents"))
        missing.append(("No recorded document for: " + ", ".join(absent) + ".", cites + used))
    missing.extend(r.cited(partial(_blocker_line, r, i)) for i in blockers)
    return missing


def _funding(r: Reply) -> None:
    status, route, ref = (
        r.fact("funding.status"),
        r.fact("funding.route"),
        r.fact("funding.reference"),
    )
    if status:
        r.say(
            f"Recorded funding status: {status}. Route: {route or 'not recorded'}. "
            f"Reference: {ref or 'none recorded'}."
        )
    else:
        r.say("No funding status is recorded for this case.")
    if not status or status.casefold() == "not started":
        r.say("The record gives no reason why funding has not started. " + _who_to_ask(r))
    missing = _funding_missing(r)
    if missing:
        r.say("What is missing:")
        for line, cites in missing:
            r.say(f"* {line}", cites)
    r.say("A person confirms funding. This chat cannot start, approve or record it.")


def _fact_line(r: Reply, path: str, template: str) -> str:
    return r.fact(path) and template.format(r.fact(path))


def _missing(r: Reply) -> None:
    items = [(f"gate.{i}", "{}") for i in range(8) if f"gate.{i}" in r.facts]
    items += [(k, "{} is not on the checklist.") for k in sorted(r.facts) if k.endswith(".missing")]
    items += [(k, "{}") for k in sorted(r.facts) if k.startswith("technical_missing.")]
    if items:
        r.say("Recorded as missing or still open:")
        for path, template in items:
            line, cites = r.cited(partial(_fact_line, r, path, template))
            r.say(f"* {line}", cites)
    else:
        r.say("No missing item is recorded on this case card.")
    r.say("Items not shown on the card are not known to this chat. " + _who_to_ask(r))


def _next(r: Reply) -> None:
    nxt, src = r.fact("work.next_action"), r.fact("work.source")
    owner = ""
    if nxt:
        indexes = _indexes(r.facts, "work.blockers")
        chosen = next(
            (i for i in indexes if r.facts.get(f"work.blockers.{i}.next_action") == nxt), None
        )
        if chosen is None:
            chosen = next(
                (i for i in indexes if r.facts.get(f"work.blockers.{i}.current_stop") == "yes"),
                None,
            )
        if chosen is not None:
            owner = _blocker_owner(r, chosen)
    owner = owner or r.fact("work.owner") or r.fact("owner")
    if nxt:
        r.say(f"Recorded next step: {nxt}")
        r.say(f"Owner: {owner}." if owner else "No owner is recorded for it.")
        if src:
            r.say(f"Recorded source: {src}.")
    else:
        r.say("No next step is recorded for this case. " + _who_to_ask(r))


def _owner(r: Reply) -> None:
    owner, waiting = r.fact("owner"), r.fact("waiting_on")
    if owner:
        r.say(f"Case owner: {owner}.")
    if waiting:
        r.say(f"Waiting on: {waiting}.")
    if not (owner or waiting):
        r.say("No owner is recorded for this case. Ask your team lead who should own it.")


def _status(r: Reply) -> None:
    for label, path in (("Stage", "stage"), ("Status", "status"), ("Owner", "owner")):
        value = r.fact(path)
        if value:
            r.say(f"{label}: {value}.")
    days = r.fact("days_in_stage")
    if days:
        r.say(f"Days in this stage: {days}.")


def _domain_head(r: Reply) -> None:
    r.say(f"{ORIGIN_RULE} Recorded case fields and fixed rules, not generative AI.")


def _domain_close(r: Reply, who: str) -> None:
    r.say(RULES[DOMAIN_BOUNDARY], [DOMAIN_BOUNDARY])
    r.say(f"A person decides. {who}")


def _grant_line(r: Reply, p: str) -> str:
    source, pending = r.fact(f"{p}.eligibility_source"), r.fact(f"{p}.pending")
    return (
        f"{r.fact(f'{p}.id') or 'Grant'} {r.fact(f'{p}.scheme')}: "
        f"state {r.fact(f'{p}.state') or 'not recorded'}. "
        f"Eligibility: {r.fact(f'{p}.eligibility') or 'not assessed'}."
        + (f" Eligibility evidence: {source}." if source else " No eligibility evidence recorded.")
        + (f" Change waiting for approval: {pending}." if pending else "")
    )


def _signoff_line(r: Reply, p: str) -> str:
    by = r.fact(f"{p}.by")
    return (
        f"{r.fact(f'{p}.label')}: {r.fact(f'{p}.status')}"
        + (f" by {by}" if by else "")
        + f". Responsible role: {r.fact(f'{p}.role')}."
    )


def _sensor_line(r: Reply, i: int) -> str:
    return (
        f"Sensor review draft {r.fact(f'sensor.{i}.task_key')}: "
        f"{r.fact(f'sensor.{i}.state') or 'state not recorded'}, manual review only."
    )


def _claim(r: Reply) -> None:
    _domain_head(r)
    grants = _indexes(r.facts, "grants")
    if not grants:
        r.say("No grant record is shown on this case card for your role.")
        _funding(r)
        _domain_close(r, "This chat cannot submit, claim or approve a grant. " + _who_to_ask(r))
        return
    for i in grants:
        line, cites = r.cited(partial(_grant_line, r, f"grants.{i}"))
        r.say(f"* {line}", cites)
    missing = _funding_missing(r)
    if missing:
        r.say("Evidence still missing for a claim:")
        for line, cites in missing:
            r.say(f"* {line}", cites)
    _domain_close(r, "This chat cannot submit, claim or approve a grant. " + _who_to_ask(r))


def _pas2035(r: Reply) -> None:
    _domain_head(r)
    keys = sorted(
        {m.group(1) for k in r.facts if (m := re.match(r"pas2035\.signoff\.(\w+)\.", k))},
        key=list(_signoff_order()).index,
    )
    version = r.fact("pas2035.design_version")
    if not keys:
        r.say("No design or sign-off is recorded on this case card yet.")
    else:
        if version:
            r.say(f"Recorded design version: {version}.")
        for key in keys:
            p = f"pas2035.signoff.{key}"
            line, cites = r.cited(partial(_signoff_line, r, p))
            r.say(f"* {line}", cites)
    missing = [(k, v) for k, v in sorted(r.facts.items()) if k.startswith("technical_missing.")]
    for path, _ in missing:
        line, cites = r.cited(partial(_fact_line, r, path, "Still open: {}"))
        r.say(f"* {line}", cites)
    _domain_close(r, "Sign-offs are given in the case workflow by a different person each time.")


def _signoff_order() -> list[str]:
    from zava_forward.core.signoffs import SIGNOFFS

    return list(SIGNOFFS)


def _damp(r: Reply) -> None:
    _domain_head(r)
    shown = False
    for i in _indexes(r.facts, "hazards"):
        if not HAZARD_WORDS.search(r.facts.get(f"hazards.{i}.category", "")):
            continue
        line, cites = r.cited(partial(_hazard_line, r, i))
        r.say(f"* Open safety item: {line}", cites)
        shown = True
    for i in _indexes(r.facts, "sensor"):
        line, cites = r.cited(partial(_sensor_line, r, i))
        r.say(f"* {line}", cites)
        shown = True
    if "Survey" in r.facts.get("documents", ""):
        r.fact("documents")
        r.say("A survey document is on the record.")
        shown = True
    if not shown:
        r.say("No damp, ventilation or sensor evidence is recorded on this case card.")
    _domain_close(r, "Sensor readings do not establish a root cause. " + _who_to_ask(r))


ANSWERS = {
    "claim": _claim,
    "pas2035": _pas2035,
    "sensor": _sensor,
    "unblock": _unblock,
    "safety": _safety,
    "funding": _funding,
    "blocked": _blocked,
    "missing": _missing,
    "next": _next,
    "owner": _owner,
    "status": _status,
}


def suggestions_text(case_id: str) -> str:
    lines = [f"* {s}" for s in SUGGESTIONS]
    head = (
        f"I could not match that to a fact on case {case_id}. I can answer questions like these:"
        if case_id
        else "Open a case first. Then I can answer questions about that case, like these:"
    )
    return "\n".join([head, *lines])


def answer(case_id: str, question: str, facts: Mapping[str, str]) -> tuple[str, str, list[str]]:
    """Kind (answer or fallback), reply text and the fact ids cited."""
    if not case_id:
        return "fallback", suggestions_text(""), []
    other = {m.group(0).upper() for m in OTHER_CASE.finditer(question)} - {case_id.upper()}
    if other:
        named = ", ".join(sorted(other))
        return (
            "fallback",
            f"This chat is on case {case_id} and can only use that case. Open {named} "
            "from the case list to ask about it.",
            [],
        )
    name = intent(question)
    r = Reply(case_id, facts)
    if name is None:
        r.fact("stage")
        r.fact("status")
        return "fallback", suggestions_text(case_id), r.render()[1]
    ANSWERS[name](r)
    text, cites = r.render()
    return "answer", text, cites
