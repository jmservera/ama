"""Read-only gap check: which required assessment items do the filed documents support (Refs #2618).

One Microsoft-Decision-1.1 request for the whole set of readable documents, one `noul` question
per item. An item cites a filed document only when one of the item's own kind is on file.
A noul answer is a probability in [0, 1]. Items that are missing, uncertain or not checked are
handed to a person; any refusal or failure abstains to the manual checklist. The check never writes
to the case. The release record below is a bounded constructed fixture: it grants no live reliance.
"""

import calendar
import os
import re
import threading
import time
from copy import deepcopy
from typing import Any

from . import ai_registry, data_protection, rai_release, task_contracts, telemetry
from .ai import DecisionUnavailable, DispatchDenied, InputRefused
from .doc_controls import is_available_case_document

TASK = "gap_check"
MAX_TEXT = 6000
PRESENT_AT = 0.8
MISSING_AT = 0.2
READABLE = ("text/", "application/json")
MANUAL = "Use the document checklist and read the filed documents."

# Constructed proposals, not approved thresholds.
ITEMS = {
    "EPC": "Is there an Energy Performance Certificate for the property in any of the documents, or does any document include one?",  # noqa: E501
    "Survey": "Does any of the documents contain a property or retrofit survey, such as a condition, moisture or asbestos survey?",  # noqa: E501
    "Design": "Does any of the documents contain a retrofit design, specification or measures schedule listing the works for the property? General energy saving recommendations are not a design.",  # noqa: E501
    "Consent": "Does any of the documents record the resident's signed consent to the works?",
}
STATUS_PRESENT = "likely present"
STATUS_MISSING = "likely missing"
STATUS_UNCERTAIN = "uncertain"
STATUS_UNCHECKED = "not checked"


class BoundSpent(RuntimeError):
    pass


class Bound:
    """In-process call and token bound taken from the release record; refuses once spent."""

    def __init__(self, max_calls: int, max_tokens: int) -> None:
        self.max_calls, self.max_tokens = max_calls, max_tokens
        self.calls = self.tokens = 0
        self.lock = threading.Lock()

    def reserve(self) -> None:
        with self.lock:
            if self.calls >= self.max_calls or self.tokens >= self.max_tokens:
                raise BoundSpent("release-bound-spent")
            self.calls += 1

    def settle(self, tokens: int) -> None:
        with self.lock:
            self.tokens += max(0, tokens)


def _expiry() -> float:
    return float(calendar.timegm((2026, 12, 31, 23, 59, 59)))


def release_record() -> dict[str, Any]:
    """Bounded constructed-fixture release record; validated by `rai_release.missing_contract`."""
    spec = ai_registry.get(TASK) or {}
    record: dict[str, Any] = dict(
        task=TASK,
        evidence_class="constructed-fixture",
        evidence=["constructed-fixture:synthetic-demo"],
        evaluation_decision="Pass",
        residual_risk_decision="Accept",
        residual_risk_note="Constructed fixture for the synthetic demo; not a real decision.",
        approver=dict(
            name="Demo owner", email="demo-owner@example.test", role="Retrofit Programme Manager"
        ),
        expires=_expiry(),
        release_version="gap-check-demo-2026-11-30",
        intended_use=spec.get("intended_use"),
        prohibited_uses=spec.get("prohibited_uses"),
        affected_stakeholders=spec.get("affected"),
        accountable_owner="Demo owner (not live authority)",
        impact_assessment="Constructed synthetic scenario only; no real resident reliance.",
        material_change_triggers=list(rai_release.CHANGE_TRIGGERS),
        scope=spec.get("scope"),
        serving_model="microsoft-decision-1.1",
        monitoring_declaration=deepcopy(spec.get("monitoring_declaration")),
        consumption=dict(
            max_calls=200,
            max_tokens=200000,
            alert_threshold_percent=80,
            alert_contact="Demo owner (not live authority)",
        ),
    )
    record["evaluation_summary"] = dict(
        evaluation_version=rai_release.EVALUATION_VERSION,
        decision="Pass",
        summary="Constructed synthetic evaluation summary; no real evaluation.",
        evidence_digest=rai_release.digest(record["evidence"]),
    )
    return record


def release_problems(now: float | None = None) -> list[str]:
    record = release_record()
    problems = rai_release.missing_contract(record, ai_registry.get(TASK) or {})
    if (time.time() if now is None else now) >= record["expires"]:
        problems.append("release expired")
    return problems


_DEFAULT_BOUND = Bound(
    release_record()["consumption"]["max_calls"], release_record()["consumption"]["max_tokens"]
)


def build_questions() -> dict[str, dict[str, Any]]:
    return {kind: dict(type="noul", instructions=text) for kind, text in ITEMS.items()}


def parse_answers(answers: Any) -> dict[str, float]:
    """Validated probabilities for exactly the asked items; anything else is a malformed answer."""
    if not isinstance(answers, dict) or set(answers) != set(ITEMS):
        raise DecisionUnavailable("malformed-response")
    out = {}
    for kind, value in answers.items():
        if isinstance(value, bool) or not isinstance(value, int | float) or not 0.0 <= value <= 1.0:
            raise DecisionUnavailable("malformed-response")
        out[kind] = float(value)
    return out


def classify(probability: float | None) -> str:
    if probability is None:
        return STATUS_UNCHECKED
    if probability >= PRESENT_AT:
        return STATUS_PRESENT
    if probability <= MISSING_AT:
        return STATUS_MISSING
    return STATUS_UNCERTAIN


def _text(doc: dict[str, Any], data: bytes, eff_deriv: Any, eff_text: Any) -> str | None:
    if eff_deriv == "reviewed_redacted" and isinstance(eff_text, str) and eff_text.strip():
        return eff_text
    mime = doc.get("mime") or ""
    if not mime.startswith(READABLE):
        return None
    return data.decode("utf-8", errors="replace")


def _record_exchange(items: list[dict[str, Any]]) -> None:
    """Content events for Foundry: the fixed item questions and the per-item result.

    No document text, name or case identifier is passed. `exchange` is off unless
    ZF_TRACE_CONTENT=1.
    """
    observation = telemetry.current()
    if observation is not None:
        observation.exchange(
            "\n".join(f"{kind}: {text}" for kind, text in ITEMS.items()),
            "\n".join(
                f"{i['kind']}: {i['status']}"
                + ("" if i["probability"] is None else f" ({i['probability']})")
                for i in items
            ),
        )


def _abstain(reason: str, documents: list[dict[str, Any]], calls: int = 0) -> dict[str, Any]:
    observation = telemetry.current()
    if observation is not None:
        observation.annotate(outcome="abstained", failure_reason=reason)
    return dict(
        task=TASK,
        source="template",
        outcome="abstained",
        model=None,
        model_calls=calls,
        reason=reason,
        items=[dict(kind=k, status=STATUS_UNCHECKED, probability=None, source=None) for k in ITEMS],
        documents=documents,
        manual_route=MANUAL,
        approval="Not reviewed",
        read_only=True,
    )


@telemetry.operation("invoke_workflow", capability="gap-check")
def run(
    store: Any,
    user: dict[str, Any],
    case_id: str,
    *,
    env: Any = None,
    now: float | None = None,
    bound: Bound | None = None,
) -> dict[str, Any]:
    """Run the check for one case. Read-only: case, documents and checklist never change."""
    env = os.environ if env is None else env
    store._doc_role(user, "check")
    candidates = []
    unread: set[str] = set()
    with store.lock:
        if store.detail(case_id, user) is None:
            raise PermissionError("You do not have access to this case.")
        case = store._case(case_id)
        resident = case.get("resident") or {}
        consent = resident.get("ai_data_use_consent") if "ai_data_use_consent" in resident else None
        for doc in case["documents"]:
            if doc.get("generated") or doc.get("kind") == "Photo":
                continue
            store.ensure_scanned(case_id, doc, user["email"])
            if not is_available_case_document(doc):
                continue
            try:
                data = store.docstore.get(case_id, doc["id"])
            except KeyError:
                # No stored bytes: nothing to read, and not a missing case. Its kind cannot
                # be called missing, because the file may hold that item.
                unread.add(str(doc.get("kind")))
                continue
            candidates.append((deepcopy(doc), data))
    store.audit(user["email"], "ai_run_start", case_id, "gap_check")
    result = _run(store, case_id, candidates, consent, env, now, bound or _DEFAULT_BOUND, unread)
    store.audit(
        user["email"],
        "ai_run_end",
        case_id,
        f"gap_check outcome={result['outcome']} model_calls={result['model_calls']}",
    )
    return result


def _run(
    store: Any,
    case_id: str,
    candidates: list[Any],
    consent: Any,
    env: Any,
    now: float | None,
    bound: Bound,
    unread: set[str],
) -> dict[str, Any]:
    problems = release_problems(now)
    if problems or not ai_registry.is_dispatch_enabled(TASK, env):
        return _abstain("release-unavailable" if problems else "not-enabled", [])
    if not candidates:
        return _abstain("no-readable-documents", [])
    documents: list[dict[str, Any]] = []
    sendable: list[tuple[dict[str, Any], str]] = []
    for doc, data in candidates:
        entry = dict(
            id=doc["id"],
            name=doc["name"],
            kind=doc.get("kind"),
            url=f"/api/docs/{case_id}/{doc['id']}",
            checked=False,
            note=None,
        )
        documents.append(entry)
        hold = data_protection.document_model_hold(
            doc,
            env,
            case_id=case_id,
            doc_id=str(doc["id"]),
            derivative=doc.get("ai_derivative"),
            necessity_exception=doc.get("necessity_exception"),
            resident_consent=consent,
        )
        if hold:
            entry["note"] = "Not sent to AI: " + hold
            continue
        text = _text(doc, data, doc.get("ai_derivative"), doc.get("derivative_text"))
        if text is None:
            entry["note"] = "Not a text file; a person reads it."
            continue
        sendable.append((entry, text))
    if not sendable:
        return _abstain("no-document-sent", documents)
    # One request for the whole file set: the model sees every eligible document once, with
    # neutral separators so a file name or kind cannot steer an answer.
    share = max(1, MAX_TEXT // len(sendable) - 24)
    entries = [entry for entry, _ in sendable]
    bundle = "\n".join(
        f"--- Document {n} ---\n{text[:share]}" for n, (_, text) in enumerate(sendable, 1)
    )[:MAX_TEXT]
    try:
        task_contracts.enforce(TASK, dict(document_text=bundle))
    except task_contracts.ContractRefusal:
        for entry in entries:
            entry["note"] = "Holds content that is not sent to AI; a person reads it."
        return _abstain("no-document-sent", documents)
    try:
        bound.reserve()
    except BoundSpent as error:
        return _abstain(str(error), documents)
    try:
        got = store.ai.decision(bundle, build_questions())
        probabilities = parse_answers(got["answers"])
        bound.settle(int(got.get("tokens") or 0))
    except DecisionUnavailable as error:
        for entry in entries:
            entry["note"] = "The model did not answer; a person reads it."
        return _abstain(error.reason, documents, 1)
    except (DispatchDenied, InputRefused) as error:
        for entry in entries:
            entry["note"] = "Not sent to AI."
        return _abstain(str(error) or "refused", documents, 1)
    model = got.get("model") or "microsoft-decision-1.1"
    for entry in entries:
        entry["checked"] = True
    calls, reason = 1, None
    items = []
    for kind in ITEMS:
        p = probabilities[kind]
        status, note = classify(p), _source_note(kind, p, entries)
        if kind in unread and status == STATUS_MISSING:
            status = STATUS_UNCERTAIN
            note = f"A filed {kind} file has no stored content; a person reads it."
        items.append(
            dict(
                kind=kind,
                probability=round(p, 3),
                status=status,
                source=_source(kind, entries),
                note=note,
            )
        )
    observation = telemetry.current()
    if observation is not None:
        observation.annotate(outcome="proposed")
    _record_exchange(items)
    return dict(
        task=TASK,
        source="decision",
        outcome="proposed",
        model=model,
        model_calls=calls,
        reason=reason,
        incomplete=bool(unread),
        items=items,
        documents=documents,
        manual_route=MANUAL,
        approval="Not reviewed",
        read_only=True,
        review_needed=[i["kind"] for i in items if i["status"] != STATUS_PRESENT],
        thresholds=dict(
            present_at=PRESENT_AT, missing_at=MISSING_AT, status="proposed, not approved"
        ),
    )


def _source(kind: str, entries: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The filed document of the item's own kind; never a file of another kind."""
    for entry in entries:
        if entry["kind"] == kind:
            return dict(id=entry["id"], name=entry["name"], url=entry["url"])
    return None


def _source_note(kind: str, p: float, entries: list[dict[str, Any]]) -> str | None:
    if _source(kind, entries) is not None:
        return None
    if p >= PRESENT_AT:
        return f"Found in a document filed under another kind; no {kind} document on file."
    return f"No {kind} document on file."


def percent_label(item: dict[str, Any]) -> str:
    """Status with the chance that the item is present, so a low number is not misread."""
    return f"{item['status']} (chance present {round(item['probability'] * 100)}%)"


_ASKS = re.compile(
    r"\bgap[- ]?check\b|\bgaps?\b.{0,40}\b(?:documents?|evidence|assessment)\b"
    r"|\b(?:documents?|evidence|assessment)\b.{0,40}\bgaps?\b"
    r"|\bdo (?:the|our|my) (?:filed )?documents (?:support|cover)\b",
    re.I,
)


def asks_for_gaps(question: object) -> bool:
    return isinstance(question, str) and bool(_ASKS.search(question[:2000]))


def chat_answer(result: dict[str, Any]) -> tuple[str, list[str], dict[str, str]]:
    """Chat text, citation ids and the citation texts for a gap-check result."""
    calls = f"Model calls: {result['model_calls']}."
    if result["outcome"] != "proposed":
        return (
            f"The gap check did not give an answer ({result['reason']}). {calls} {MANUAL} "
            "A person decides what is missing. No record was changed.",
            [],
            {},
        )
    lines, cites, extra = [], [], {}
    for item in result["items"]:
        if item["probability"] is None:
            lines.append(f"{item['kind']}: not checked, a person checks.")
            continue
        src = item["source"]
        if src:
            cite = f"documents/{src['id']}"
            cites.append(cite)
            extra[cite] = f"{src['name']} ({src['url']})"
        where = f"source {src['name']}" if src else item.get("note") or "no source document"
        lines.append(f"{item['kind']}: {percent_label(item)}, {where}.")
    text = (
        "Gap check by the Microsoft Decision model, one question per required item. "
        + " ".join(lines)
        + f" {calls} Items that are missing, uncertain or not checked go to a person. No record was changed."  # noqa: E501
        + (
            " Not every readable document was read, so no item is called missing."
            if result.get("incomplete")
            else ""
        )
    )
    return text, sorted(set(cites)), extra
