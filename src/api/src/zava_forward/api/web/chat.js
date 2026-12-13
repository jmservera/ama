"use strict";

const chatLabel = "AI suggestion, not approved";
const chatProposalNames = {
  "stock-prioritisation": "Stock facts and prioritisation",
  "assessment-preparation": "Assessment preparation",
  "funding-evidence": "Funding evidence",
  "works-resident-coordination": "Works and resident coordination",
  "quality-evidence": "Quality evidence",
};

const chatAdministratorRole = "Application Administrator";

function unavailableNote(feature, error, manual) {
  if (error && error.roleDenied) return `${feature} is not available for your role. Owner: your team manager. Next action: ask them for access. ${manual}`;
  return `${feature} is not available right now: ${error.message} Owner: application support. Next action: ${manual}`;
}

const employeeChat = (() => {
  let widget = null, controller = null;
  const launcher = () => document.getElementById("employee-chat-launcher");
  function reset(hide = false) {
    controller?.abort();
    controller = null;
    widget?.dispose();
    widget = null;
    launcher().hidden = hide || !me || me.user.role === "Contractor";
    launcher().onclick = open;
  }
  function install() {
    const button = launcher();
    const unauthorised = !me || me.user.role === "Contractor";
    if (unauthorised) button.hidden = true;
    else if (!widget) button.hidden = false;
    if (unauthorised) return;
    if (typeof window.ChatWidget?.create !== "function") {
      button.hidden = true;
      const session = me;
      workspaceStatus.textContent = "Loading chat. Ordinary work remains available.";
      retryWorkspaceScript("/chat-widget.js").then(() => {
        if (me !== session) return;
        if (typeof window.ChatWidget?.create === "function") install();
        else workspaceStatus.textContent = "Chat could not load. Owner: application support. Next action: reload the page to try again, or continue with the ordinary workflow.";
      });
      return;
    }
    if (!widget) {
      button.onclick = open;
      window.ChatWidget.decorateLauncher(button);
    }
  }
  function limitsNote(limits) {
    return `Limits for each question: ${limits.calls_per_turn} model call, ${limits.retries} repair retry when a reply cannot be matched to its sources, `
      + `up to ${limits.context_chars} characters of context and ${limits.history_chars} characters of your earlier questions, and ${limits.turns_per_thread} questions in one conversation. `
      + (limits.calls_per_request === undefined ? "" : `Most model calls for one request: ${limits.calls_per_request}. `)
      + (limits.agent_depth === undefined ? "" : `Assistant depth: ${limits.agent_depth}, ${limits.agent_depth > 1 ? "so the general assistant can ask specialist assistants about different parts of one question" : "a single assistant with no helper assistants"}. `)
      + (limits.memory_caps ? `Saved notes are not sent to the assistant (up to ${limits.memory_caps.max_items} notes of ${limits.memory_caps.max_item_chars} characters can be kept). ` : "")
      + "Earlier assistant replies are not sent back. These are engineering caps, not spend authorization. "
      + "A question over a cap gets workflow-only help; continue with the ordinary case workflow.";
  }
  const RULE_PARTS = ["ga" + "te.", "work.", "waiting_on", "hazards.", "sensor.source", "sensor.conflict", "sensor.watch", "sensor.thresholds", "sensor.health", "sensor.freshness", "sensor.not_retained"];
  function sourceKind(source) {
    const id = String(source.id || "");
    const kind = source.source_kind || (id.startsWith("workflow/") ? "workflow-rule"
      : RULE_PARTS.some(part => id.includes("/" + part)) ? "decision-rule" : "case-record");
    return kind === "workflow-rule" ? "Workflow rule" : kind === "decision-rule" ? "Decision rule"
      : kind === "regulatory-reference" ? "Regulatory reference" : "Case record";
  }
  function sourceLine(source) {
    return `[${sourceKind(source)}] ${String(source.id || "")}: ${source.text}`;
  }
  function sourceLabel(source, index) {
    return `Source ${index + 1}: ${sourceKind(source)}`;
  }
  const ORIGIN = "Answer origin: ";
  const RULE_LABEL = ORIGIN + "Deterministic decision or workflow rule (not generative AI; no record changed)";
  const MODEL_LABEL = ORIGIN + "Generative model suggestion (unapproved; check cited sources; no record changed)";
  const WITHHELD_LABEL = ORIGIN + "Withheld. Cited sources did not support a stated status or figure (no record changed)";
  function attribution(answer) {
    const isAnswer = answer.kind === "answer";
    const calls = answer.consumption && answer.consumption.model_calls > 0;
    const source = answer.answer_source || (isAnswer && answer.model === "workflow-only" ? "decision-rules"
      : isAnswer && answer.model ? "generative-grounded" : "");
    const check = " Check the sources.";
    if (source === "decision-rules-fallback") return {
      label: RULE_LABEL,
      detail: "Source: deterministic decision rules from recorded case facts. The generative draft did not pass the source check and was not shown." + check };
    if (source === "reference-rules") return {
      label: ORIGIN + "Deterministic answer quoted from stored reference provisions (not generative AI; no record changed)",
      detail: "Source: the saved copies of the law, quoted unchanged (0 generative calls). The generative model was held or its draft did not pass the source check. Check the sources." };
    if (source === "decision-rules") return {
      label: RULE_LABEL,
      detail: "Source: deterministic decision rules from recorded case facts (0 generative calls)." + check };
    if (source === "generative-grounded") return {
      label: MODEL_LABEL,
      detail: `Source: generative AI model (${answer.model}) grounded on case rules and records. AI-generated content may be incorrect.${check}` };
    if (source === "generative-demo-unverified") return {
      label: ORIGIN + "Unverified generative AI draft (synthetic demo only; numeric source check failed; may be wrong; no record changed)",
      detail: `Source: generative AI model (${answer.model}). Numeric source check failed. Numbers, dates and deadlines may be wrong. Do not rely on this draft; ask a named legal or compliance owner to check it.` };
    if (source === "decision-gap-check") return {
      label: ORIGIN + "Microsoft Decision model gap check (unapproved; probabilities are proposals; no record changed)",
      detail: `Source: Microsoft Decision model (${answer.model}), one question per required item. Check the linked documents. Check the sources.` };
    if (source === "withheld" || source === "abstain" || (calls && !isAnswer)) return {
      label: source === "abstain" ? ORIGIN + "Withheld. The permitted sources do not cover the question (no record changed)" : WITHHELD_LABEL,
      detail: "Source: no answer was shown. The reply checks stopped the draft. No record changed." };
    return { label: answer.workflow_only ? "Workflow-only help, no record changed" : answer.label,
      detail: "Workflow-only or unverified help. No record changed." };
  }
  function statusFor(kind) {
    if (kind === "withheld" || kind === "abstain") return "Reply withheld. Check the case card for recorded facts.";
    if (kind === "refused") return "Request refused. A person must take that action in the workflow.";
    if (kind === "fallback") return "Workflow-only help added. No assistant answer was given. Check the case card for recorded facts.";
    return "Answer added. Check the sources before relying on it.";
  }
  const outcomeNames = { answer: "answer", withheld: "withheld", abstain: "withheld", refused: "refused", fallback: "workflow-only help" };
  function usageNote(receipt, source) {
    if (!receipt) return "";
    const tokens = receipt.tokens && Number.isInteger(receipt.tokens.total_tokens) ? receipt.tokens.total_tokens : "Unknown";
    return `${conversationNote(receipt)}Model calls: ${receipt.model_calls}. Tokens: ${tokens}. Outcome: ${receipt.outcome}. Cost: ${receipt.cost}. `
      + (Number.isInteger(receipt.thread_turns_used) ? `Questions in this conversation: ${receipt.thread_turns_used} of ${receipt.thread_turn_limit}. ` : "")
      + groundingNote(receipt, source);
  }
  function groundingNote(receipt, source) {
    const ids = Array.isArray(receipt.grounding_sources) ? receipt.grounding_sources : [];
    if (!ids.length) return "";
    const store = receipt.grounding_store || {};
    const label = source === "generative-demo-unverified" ? "Cited reference documents (numeric check failed)" : "Grounded on reference documents";
    return `${label}: ${ids.join(", ")}. Content hashes: ${ids.map(id => String(store[id] || "unknown").slice(0, 12)).join(", ")}. `;
  }
  function conversationNote(receipt) {
    const id = receipt && typeof receipt.thread_id === "string" ? receipt.thread_id : "";
    return /^CT-[0-9a-f]+$/.test(id) ? `Conversation id: ${id}. ` : "";
  }
  async function open() {
    if (widget) { widget.open(); return; }
    if (typeof window.ChatWidget?.create !== "function") { install(); return; }
    const session = me;
    if (!session || session.user.role === "Contractor") return;
    controller = new AbortController();
    const signal = controller.signal;
    const match = location.hash.match(/^#\/case\/([^?]+)/);
    const caseId = match ? decodeURIComponent(match[1]) : "";
    let tid = null, stored = true;
    const ui = window.ChatWidget.create({
      id: "employee-chat", title: "Employee assistant", launcher: launcher(),
      questionLabel: "Your work question", skillLabel: "Agent skill", visibleLabels: true, resizable: true, stayOpen: true, size: { width: 40, height: 80 },
    });
    widget = ui;
    const { input, select, send } = ui;
    input.disabled = true;
    const current = () => widget === ui && me === session && !signal.aborted;
    const deny = () => {
      const ownedFocus = ui.root.contains(document.activeElement);
      reset();
      workspaceStatus.textContent = "Chat access ended. Reopen from a record you can see, or sign in again.";
      if (ownedFocus) app.focus();
      launcher().hidden = !me || me.user.role === "Contractor";
    };
    select.append(ui.node("option", "General work help", { value: "general" }));
    input.setAttribute("aria-describedby", "employee-chat-entry-warning employee-chat-error employee-chat-keys");
    ui.beforeInput.append(
      ui.node("small",
        "Do not enter personal or sensitive resident information. Chat cannot approve or change records.",
        { id: "employee-chat-entry-warning", class: "chat-widget-meta" }));
    input.addEventListener("input", () => {
      if (input.value) {
        input.dataset.caseDirty = "true";
        ui.form.dataset.unsaved = "true";
      } else {
        delete input.dataset.caseDirty;
        delete ui.form.dataset.unsaved;
      }
    });
    ui.intro.append(
      h("p", {}, caseId ? `Context: case ${caseId}. Only facts your role may see are used.` : "General work help. No case or home record is visible. Open a case for record questions."),
      h("p", { id: "employee-chat-privacy" }, `${chatLabel}. Chat cannot approve, send, book or change records. Do not enter resident names, contact details or sensitive personal information. Stored questions are masked where possible; masking can miss details.`),
      ui.node("a", "Open references", {
        href: "/law.html", target: "_blank", rel: "noopener noreferrer", class: "btn alt",
        "aria-label": "Open references (opens new tab)",
      }));
    ui.form.onsubmit = async event => {
      event.preventDefault();
      if (send.disabled) return;
      const question = input.value.trim();
      if (!question) { ui.fail("Type a question first."); ui.focusInput(); return; }
      const draft = input.value, skill = select.value;
      ui.clearError();
      input.value = "";
      delete input.dataset.caseDirty;
      delete ui.form.dataset.unsaved;
      ui.busy(true);
      ui.setStatus("Asking the assistant.");
      ui.message("user", question);
      try {
        let answer;
        if (stored) {
          if (!tid) {
            const thread = await api("/api/chat/threads", { case_id: caseId }, signal);
            if (!current()) return;
            tid = thread.id;
          }
          answer = await api(`/api/chat/threads/${encodeURIComponent(tid)}/ask`, { content: question, skill }, signal);
        } else {
          answer = await api("/api/chat/unstored-ask", { content: question, skill, case_id: caseId }, signal);
        }
        if (!current()) return;
        const view = attribution(answer);
        ui.message("assistant", answer.plain_summary ? `Plain-language summary: ${answer.plain_summary}\n\n${answer.reply}` : answer.reply, {
          label: view.label,
          outcome: outcomeNames[answer.kind] || "unknown",
          routing: answer.routing && answer.routing.text ? answer.routing.text : "",
          detail: `Skill: ${answer.skill}. ${usageNote(answer.consumption, answer.answer_source)}${view.detail}`,
          sources: (answer.citations || []).map((citation, index) => ({ label: sourceLabel(citation, index), text: sourceLine(citation), reference: window.GroundingReader?.referenceId(citation.id) || "" })),
        });
        ui.setStatus(statusFor(answer.kind));
      } catch (error) {
        if (!current()) return;
        if ([401, 403, 404].includes(error.status)) { deny(); return; }
        input.value = input.value ? `${draft}\n\n${input.value}` : draft;
        input.dataset.caseDirty = "true";
        ui.form.dataset.unsaved = "true";
        ui.fail(`Your question was not sent. Your text is back in the box. Please try again. Chat unavailable: ${error.message} Owner: application support. Next action: try again or continue with the ordinary workflow.`);
      } finally {
        if (current()) ui.busy(false);
      }
    };
    ui.open();
    ui.busy(true);
    ui.setStatus("Loading skills.");
    try {
      const [data, admission] = await Promise.all([
        api("/api/chat/skills", undefined, signal),
        api("/api/chat/status", undefined, signal),
      ]);
      if (!current()) return;
      if (typeof admission.warning !== "string" || !admission.warning.trim()) {
        throw new Error("The privacy warning is missing.");
      }
      if (admission.demo_activation && typeof admission.demo_disclaimer === "string") {
        const notice = h("span", { class: "chat-widget-warning" },
          h("button", { type: "button", class: "chat-widget-warning-sign", "aria-label": "Demonstration notice", "aria-describedby": "chat-demo-disclaimer" }, "\u26A0"),
          h("span", { id: "chat-demo-disclaimer", class: "chat-widget-demo-note", role: "tooltip" }, admission.demo_disclaimer));
        ui.root.querySelector("h2").after(notice);
      }
      ui.intro.append(h("p", { id: "chat-privacy" },
        `${admission.warning} Retention: ${admission.retention}. Synthetic data only. ${admission.demo_activation ? "" : "Model activation requires separate approval."}`));
      if (admission.limits) ui.intro.append(h("p", { id: "chat-limits" }, limitsNote(admission.limits)));
      input.setAttribute("aria-describedby", "employee-chat-entry-warning chat-privacy employee-chat-error employee-chat-keys" + (admission.demo_activation ? " chat-demo-disclaimer" : ""));
      stored = admission.storage_approved !== false;
      if (!stored) ui.intro.append(h("p", { id: "chat-unstored" },
        "Chat storage is not approved yet. Replies use rules only on the case you have open, nothing you type is saved and no AI model is used."));
      for (const skill of data.skills) select.append(h("option", { value: skill.id }, `${skill.id}: ${skill.purpose}`));
      input.disabled = false;
      ui.busy(false);
      ui.setStatus("Choose a skill or ask a general work question.");
    } catch (error) {
      if (!current()) return;
      if ([401, 403, 404].includes(error.status)) {
        deny();
        return;
      }
      ui.busy(false);
      send.disabled = true;
      ui.fail(`Chat unavailable: ${error.message} Owner: application support. Next action: reload the page to try again, or continue with the ordinary workflow.`);
    }
  }
  return { install, reset, open };
})();

function clearSubmittedQuestion(sent) {
  if (!caseFieldUnchanged(sent)) return;
  sent.field.value = "";
  sent.field.removeAttribute("data-case-dirty");
}

function chatCasePanel(id) {
  let threadId = null;
  const status = h("p", { role: "status" }, "");
  const proposals = h("div", { class: "row" });
  const say = (text) => { status.textContent = text; };
  const ensureThread = async () => {
    if (threadId) return threadId;
    threadId = (await api("/api/chat/threads", { case_id: id })).id;
    return threadId;
  };
  const requestProposal = async (capability) => {
    say("Requesting a proposal for independent review.");
    try {
      const tid = await ensureThread();
      await api(`/api/chat/threads/${encodeURIComponent(tid)}/proposals`, { capability });
      say("Proposal requested. Find it in the proposals panel and the review queue.");
    } catch (e) { say(`Proposal not requested: ${e.message} Owner: application support. Next action: check the proposals panel before asking again, or continue ordinary case work manually.`); }
  };
  const manualNote = "Continue ordinary case work manually.";
  if (me.user.role === chatAdministratorRole || me.user.contractor) {
    say(`Proposal requests are not available for your role. ${manualNote}`);
  } else {
    api("/api/assistants").then((registry) => {
      for (const a of registry.assistants || []) {
        proposals.append(h("button", { type: "button", class: "alt", onclick: () => requestProposal(a.id) },
          `Request proposal: ${chatProposalNames[a.id] || a.id}`));
      }
    }).catch(error => say(unavailableNote("Proposal requests", error, manualNote)));
  }
  return h("details", { class: "card", id: "chat-panel" },
    h("summary", {}, "Ask the assistant about this case (optional)"),
    h("p", { class: "muted" }, `${chatLabel}. Answers cite only sources your role may see. The assistant cannot change a record, approve, send or book anything; it can only request a proposal that someone else reviews. Do not type personal details about residents.`),
    h("button", { type: "button", onclick: () => employeeChat.open() }, "Open chat"),
    proposals, status, regulatoryChatPanel(id));
}

const regulatoryRoleHelp = {
  "Resident Liaison Officer": "Repairs and intake: recognise a possible hazard and use the human hazard service immediately. Record the reported awareness time without guessing. Do not wait for chat or a check.",
  "Building Safety Liaison": "Building Safety: review hazard categorisation, recorded clocks and independent evidence. Completion is not safety assurance; only an authorised human can make a restart decision for stopped retrofit work.",
  "Retrofit Coordinator": "Assessment and coordination: check appointed roles, risk path and independent evidence. Only a PAS 2035 overview is held; licensed text and contract incorporation are unverified.",
  "Quality Inspector": "Assessment and quality: check independent evidence and the appointed coordinator's review. Completion is not assurance. Licensed PAS 2035 text and contract incorporation are unverified.",
  "Retrofit Programme Manager": "Programme: distinguish policy targets from duties in force. Check source status and dependencies before planning; a target or allocation is not an approved commitment or award.",
  "Programme Support Officer": "Programme support: check the current step, evidence and named owner. Do not treat a policy target as an active duty, or a completed task as assurance.",
  "Grants and Evidence Officer": "Finance and grants: obtain the actual award letter and grant agreement. An allocation annex is not authority to claim. No commitment, signature or submission is made by chat.",
};

function regulatoryGuidance(role) {
  return h("div", { class: "regulatory-guidance" },
    h("p", {}, regulatoryRoleHelp[role] || "Recognise the trigger, preserve evidence and ask the named human owner. This guidance grants no additional permissions."),
    h("p", {}, "For everyone handling data: use only the necessary resident information. Health and vulnerability information needs special care. Consent is not the same as another lawful basis. Significant decisions need meaningful human involvement; ask the DPO owner if unsure."),
    h("p", {}, "In doubt: Juan Manuel Servera is the exercise Legal, Compliance and DPO owner, for synthetic-demo review only. Real safety, consent, finance and legal decisions remain with the relevant authorised humans. No operational approval is claimed."));
}

function regulatoryPlainMode(root, id) {
  const input = h("input", { type: "checkbox", id, checked: true });
  const state = h("span", { class: "regulatory-mode-state", "aria-live": "polite", "aria-atomic": "true" }, "Plain-language explanations are shown.");
  root.classList.add("regulatory", "plain-language");
  input.addEventListener("change", () => {
    root.classList.toggle("plain-language", input.checked);
    state.textContent = input.checked ? "Plain-language explanations are shown." : "Plain-language explanations are hidden.";
  });
  return h("div", { class: "regulatory-mode" },
    h("label", { for: id }, input, " Plain-language explanations"), state,
    h("span", { class: "muted" }, "Show or hide extra notes that explain this panel. Safety warnings, summaries and recorded details stay visible. This does not run or change any checks."));
}

const regulatoryStates = new Set(["breach risk", "attention", "unknown", "clear", "not applicable", "answer", "refused", "conflict"]);
const regulatoryStateLabel = (value) => (regulatoryStates.has(value) ? value : "unknown");
const regulatoryStateClass = (value) => `regulatory-state state-${regulatoryStates.has(value) ? value.replace(" ", "-") : "unknown"}`;

function regulatorySources(citations, withPrefix = true) {
  const list = h("ul", { "aria-label": "Provision and fact citations" });
  if (!citations?.length) {
    list.append(h("li", { class: "regulatory-state state-no-source" }, "No source held for this answer. Do not infer a duty or terms; ask the named human owner."),
      h("li", { class: "plain-explanation" }, withPrefix
        ? "In plain words: the lookup found nothing it can show. Treat the question as open and ask the named owner what to do next."
        : "The lookup found nothing it can show. Treat the question as open and ask the named owner what to do next."));
  }
  for (const source of citations || []) {
    const link = `/api/law/provisions/${encodeURIComponent(source.id)}`;
    const open = window.GroundingReader?.button(`reference/${source.id}`);
    list.append(h("li", {},
      source.source_id || source.link?.startsWith("/api/law/provisions/") ? h("a", { href: link, target: "_blank", rel: "noopener" }, `${source.id} (source record, opens new tab)`) : h("code", {}, source.id),
      ` | Status: ${source.status || "unknown"} | Effective: ${source.effective || "unknown"} | Retrieved/observed: ${source.retrieved || "unknown"}`,
      (source.reference?.page ?? source.page) ? ` | Page: ${source.reference?.page ?? source.page}` : "",
      source.review_status ? ` | Review: ${source.review_status}` : "",
      source.completeness ? ` | Completeness: ${source.completeness}` : "",
      source.currentness ? ` | ${source.currentness}` : "",
      source.excerpt_truncated ? " | Short excerpt; open source record for the full provision." : "",
      open ? [" ", open] : null));
  }
  return list;
}

function regulatoryAlertsPanel(caseId) {
  const root = h("section", { class: "card regulatory plain-language", id: "regulatory-alerts", "aria-labelledby": "regulatory-alerts-title" });
  const status = h("p", { role: "status", "aria-atomic": "true" }, "Loading role-scoped alerts. Coverage is unknown.");
  const explanation = h("p", { class: "plain-explanation regulatory-coverage-explanation" });
  const list = h("div", { class: "regulatory-alert-list" });
  const meanings = {
    "breach risk": "A recorded check needs urgent human review. This is not a legal finding.",
    attention: "A recorded trigger needs human attention.",
    unknown: "Evidence is missing or cannot be relied on. Do not treat this as clear. Ask the decision owner what to check next.",
    clear: "This bounded check is clear; it does not establish compliance.",
    "not applicable": "This check did not apply to the recorded evidence; it is not a legal decision.",
  };
  const refresh = h("button", { type: "button", class: "alt", onclick: load }, "Refresh alerts");
  async function load() {
    // Disabling a focused button drops focus to the page; give it back only if nobody took it.
    const held = document.activeElement === refresh;
    let moved = false;
    const claim = (event) => { if (event.target !== refresh) moved = true; };
    document.addEventListener("focusin", claim, true);
    document.addEventListener("pointerdown", claim, true);
    refresh.disabled = true;
    try { await showAlerts(); } finally {
      refresh.disabled = false;
      document.removeEventListener("focusin", claim, true);
      document.removeEventListener("pointerdown", claim, true);
      if (held && !moved && document.activeElement === document.body) refresh.focus();
    }
  }
  async function showAlerts() {
    status.textContent = "Loading role-scoped alerts. Coverage is unknown.";
    explanation.textContent = "The service is looking for checks you are allowed to see for this home. Until it responds, we do not know which checks are available.";
    status.className = "regulatory-state state-unknown";
    if (me.services?.law_alerts === false) {
      list.replaceChildren();
      status.textContent = "Alert coverage unknown: the law store is not loaded, so no rule checks have run. Use the existing human emergency or hazard service; do not wait for checks.";
      explanation.textContent = "This service has no rules available to check this home. It cannot tell you whether a requirement has been met. Ask the named human owner what needs checking.";
      return;
    }
    try {
      const data = await api(`/api/law/alerts?case=${encodeURIComponent(caseId)}`);
      const alerts = (data.homes || []).flatMap((home) => home.alerts);
      list.replaceChildren(...alerts.map((alert, index) => h("article", { class: "regulatory-alert", "aria-labelledby": `regulatory-alert-${index}` },
        h("h3", { id: `regulatory-alert-${index}`, class: regulatoryStateClass(alert.result) }, `Status: ${regulatoryStateLabel(alert.result)}`),
        h("p", { class: "regulatory-plain-summary" }, h("strong", {}, "Plain-language summary: "),
          `status ${regulatoryStateLabel(alert.result)}. Safe action: ${alert.safe_action || "use the human owner route; do not infer an action"}. Decision owner: ${alert.decision_owner || "unassigned"}.`),
        h("p", { class: "plain-explanation" }, meanings[alert.result] || meanings.unknown),
        alert.exercise && h("p", {}, "synthetic-demo: fictional exercise control, not law or operational approval."),
        h("dl", {},
          h("dt", {}, "What was noticed"), h("dd", {}, alert.noticed || "Unknown"),
          h("dt", {}, "Safe action"), h("dd", {}, alert.safe_action || "Use the human owner route; do not infer an action."),
          h("dt", {}, "Decision owner"), h("dd", {}, `${alert.decision_owner || "Unassigned"}; route: ${alert.escalation_role || "unknown"}`),
          h("dt", {}, "Clock"), h("dd", {}, `${alert.clock || "No approved clock held"}; due: ${alert.due_at || "unknown, not calculated here"}`),
          h("dt", {}, "Check recorded at"), h("dd", {}, `${alert.at || "unknown"}; step: ${alert.step || "unknown"}; card: ${alert.card_id}@${alert.card_version}`),
          h("dt", {}, "Current control"), h("dd", {}, alert.active_control ? "Active: a limited, recorded check" : "Not active or source uncertain; retained risk still needs human review"),
          h("dt", {}, "Latest check"), h("dd", {}, `${alert.latest_result || "unknown"} at ${alert.latest_evaluated_at || "unknown"}`)),
        h("p", {}, alert.usage ? "Model calls per check and alert: 0. No AI model is used for any role. Service cost: Unknown; price and billing allocation are not held." : "Historical model usage was not recorded. Service cost: Unknown."),
        h("h4", {}, "Source and status"), regulatorySources(alert.citations, false),
        h("p", {}, `Owner acknowledgement: ${alert.requires_acknowledgement ? "required" : "not outstanding"}. Owner outcome: ${alert.requires_outcome ? "required" : "not outstanding"}. This panel cannot acknowledge, decide compliance or restart stopped retrofit work.`))));
      status.className = data.coverage_status && data.coverage_status !== "unknown" ? "" : "regulatory-state state-unknown";
      status.textContent = `${alerts.length} visible alerts. Coverage: ${data.coverage_status || "unknown"}. ${alerts.length ? "Only alerts permitted for your role are shown." : "No visible alerts does not mean no risk, complete coverage or compliance."}`;
      explanation.textContent = alerts.length
        ? "The alerts below show recorded checks you are allowed to see, not a complete safety or legal assessment. Each alert explains what a person needs to review."
        : "There are no alerts you can see for this home. Checks may be missing or outside your role. This does not mean the home is safe or that every requirement has been met.";
    } catch (e) {
      list.replaceChildren();
      status.textContent = `Alert coverage unknown: ${e.message} Use the existing human emergency or hazard service; do not wait for checks. Owner: application support. Next action: reload to check again.`;
      explanation.textContent = "The service could not return the checks for this home. You cannot use this failed request as evidence that there is no risk. Ask application support for help and use the human owner route.";
    }
  }
  root.append(h("h2", { id: "regulatory-alerts-title" }, "Regulatory alerts for this home"),
    h("p", { class: "notice" }, "Possible emergency or hazard? Use the existing human emergency or hazard service now. Do not wait for alerts, chat or this application. No resident message is sent."),
    status, explanation, h("p", { class: "muted regulatory-ai-notice" }, "This explanation is AI generated."), list, refresh);
  load();
  return root;
}

const lookupMeanings = {
  answer: "In plain words: sources were found and quoted below. This is not a decision about which duty applies.",
  refused: "In plain words: the lookup cannot answer this question. Ask the named owner, who decides what to do next.",
  conflict: "In plain words: the sources disagree. Do not pick one. The named owner compares them and decides.",
};

function regulatoryChatPanel(caseId) {
  const summary = h("summary", {}, "Cited regulatory lookup (synthetic-demo)");
  const root = h("details", { id: "regulatory-chat" }, summary);
  root.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !root.open) return;
    event.preventDefault();
    root.open = false;
    summary.focus();
  });
  const status = h("p", { role: "status" });
  const privacy = h("p", { id: "regulatory-privacy", class: "muted" },
    "Synthetic data only. Do not enter resident personal or special-category details. DPIA and retention review remain incomplete.");
  const usageStatus = h("p", { id: "regulatory-usage", "aria-live": "polite", "aria-atomic": "true" },
    "Recorded usage is not available yet. No model calls are permitted.");
  const showUsage = (usage) => {
    const n = new Intl.NumberFormat();
    const day = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeZone: "UTC" })
      .format(new Date(`${usage.period}T00:00:00Z`));
    usageStatus.textContent = `Your current role: ${usage.role}. Recorded usage for ${day} (UTC): ${n.format(usage.recorded_turns)} turns; ${n.format(usage.outcomes.answer)} answers, ${n.format(usage.outcomes.refused)} refusals, ${n.format(usage.outcomes.conflict)} conflicts. ${usage.coverage === "bounded_partial" ? "Counts cover part of the audit period only." : "Counts come from audit records only."} This is not an exact turn total. Model-call limit per role and UTC day: 0. Service cost: Unknown; accepted-check counts, prices, billing allocation and review effort are not held.`;
  };
  const refreshUsage = async () => {
    try { showUsage(await api("/api/chat/regulatory/usage")); }
    catch (e) { usageStatus.textContent = `Recorded usage unavailable: ${e.message} No model calls are permitted; use the human owner route. Owner: application support. Next action: reload to check again.`; }
  };
  const log = h("ol", { "aria-label": "Cited regulatory turns" });
  const liveLog = h("div", { role: "log", "aria-live": "polite", "aria-label": "Cited regulatory updates" }, log);
  const input = h("textarea", { id: "regulatory-question", name: "regulatory-question", autocomplete: "off", maxlength: "1000", rows: "3", "aria-describedby": "regulatory-privacy" });
  const button = h("button", { type: "submit" }, "Look up cited sources");
  let tid = null;
  const plainMode = regulatoryPlainMode(root, "chat-plain-mode");
  const show = (answer, thread) => {
    const sections = answer.sections;
    const item = h("li", { class: "regulatory-turn" },
      h("h3", { class: regulatoryStateClass(answer.kind) }, `Lookup status: ${answer.kind}`),
      h("p", { class: "plain-explanation" }, lookupMeanings[answer.kind] || lookupMeanings.refused),
      answer.plain_summary ? h("p", { class: "regulatory-plain-summary" }, h("strong", {}, "Plain-language summary: "), answer.plain_summary) :null,
      h("p", {}, answer.label || "synthetic-demo: not legal advice or approval"),
      h("p", {}, answer.usage ? "Model calls for this question: 0. No AI model is used. Service cost: Unknown, not zero." : "Historical model usage was not recorded. Service cost: Unknown."));
    if (sections) {
      item.append(h("h4", {}, "What the sources say"),
        h("p", { class: "plain-explanation" }, "These are exact excerpts, not a decision about which duty applies. Check the source status and dates."),
        ...sections.what_sources_say.map((source) => h("blockquote", {}, `[${source.citation}] ${source.quote}`)),
        h("h4", {}, "Recorded home facts"),
        ...sections.recorded_home_facts.map((fact) => h("p", {}, `[${fact.id}] ${fact.text}`)),
        h("h4", {}, "Unknown or missing"),
        h("ul", {}, sections.unknown_or_missing.map((text) => h("li", {}, text))),
        h("h4", {}, "Safe next action"), h("p", {}, sections.safe_next_action),
        h("h4", {}, "Who decides"), h("p", {}, sections.who_decides));
    } else item.append(h("p", {}, answer.reply));
    const citations = regulatorySources(answer.citations);
    for (const card of answer.cards || []) {
      const freshness = card.source_freshness;
      citations.append(h("li", {},
        h("a", { href: card.link, target: "_blank", rel: "noopener" }, card.id),
        ` | ${freshness?.label || "Historical source monitoring cadence unknown."} | as of: ${freshness?.as_of || "unknown"}`));
    }
    const doubt = h("button", { type: "button", class: "alt", onclick: async () => {
      if (doubt.getAttribute("aria-disabled") === "true") return;
      doubt.setAttribute("aria-disabled", "true");
      try {
        const receipt = await api(`/api/chat/regulatory/threads/${encodeURIComponent(thread)}/doubt`, { turn: answer.turn });
        status.textContent = `${receipt.label}: sent to ${receipt.owner}'s exercise inbox. No legal approval or resident message.`;
        doubt.textContent = "Sent to exercise owner; awaiting human review";
        doubt.classList.add("regulatory-state", "state-sent");
      } catch (e) {
        status.textContent = `Doubt route failed: ${e.message} Owner: application support. Next action: try again, or ask Juan Manuel Servera directly.`;
        doubt.removeAttribute("aria-disabled");
      }
    } }, "In doubt: send this turn to Juan Manuel Servera");
    if (answer.escalation) {
      doubt.setAttribute("aria-disabled", "true");
      doubt.textContent = "Sent to exercise owner; awaiting human review";
      doubt.classList.add("regulatory-state", "state-sent");
      item.append(h("p", {}, `Turn sent to ${answer.escalation.owner}'s exercise inbox. No legal decision recorded.`));
    }
    item.append(citations,
      h("p", { class: "plain-explanation" }, "In plain words: sending this to the named owner asks a person to check it. Sending does not approve or decide anything, and no resident is contacted."),
      doubt);
    log.append(item);
  };
  root.append(h("p", {}, "synthetic-demo only. Exact source excerpts and recorded facts, not legal interpretation. Ask about hazard sources or automated decisions. Safety routes and deterministic alerts remain independent."),
    privacy, usageStatus,
    plainMode,
    h("p", { class: "plain-explanation" }, "Use short questions to find sources. Missing, conflicting, stale or future sources are not proof of a duty. For lease, grant or contract terms, obtain the actual document and ask the named human owner."),
    regulatoryGuidance(me.user.role),
    liveLog, h("form", { onsubmit: async (event) => {
      event.preventDefault();
      if (button.disabled) return;
      const question = input.value.trim();
      if (!question) { status.textContent = "Enter a source question."; input.focus(); return; }
      const sent = snapshotCaseFields([input])[0];
      button.disabled = true;
      status.textContent = "Looking up cited sources. Human safety routes remain available.";
      try {
        if (!tid) tid = (await api("/api/chat/regulatory/threads", { case_id: caseId })).id;
        const answer = await api(`/api/chat/regulatory/threads/${encodeURIComponent(tid)}/ask`, { content: question, plain_language: plainMode.querySelector("input").checked === true });
        log.append(h("li", {}, h("strong", {}, "You"), " ", question));
        show(answer, tid);
        status.textContent = `${answer.kind}: synthetic-demo turn stored with its sources.${answer.escalation ? " Conflict sent to the exercise owner for human review." : ""}`;
        clearSubmittedQuestion(sent);
        void refreshUsage();
      } catch (e) { status.textContent = `Cited lookup unavailable: ${e.message} Use the ordinary human route. Owner: application support. Next action: try the lookup again later.`; }
      finally { button.disabled = false; input.focus(); }
    } }, h("label", { for: "regulatory-question" }, "Cited source question"), input, button),
    h("button", { type: "button", class: "alt", onclick: async () => {
      try {
        const inbox = await api("/api/chat/regulatory/inbox");
        const here = inbox.threads.filter((thread) => thread.case_id === caseId);
        for (const thread of here) {
          const turn = thread.messages[1];
          const answer = JSON.parse(turn.content);
          log.append(h("li", {}, h("strong", {}, "Exercise doubt inbox"),
            h("p", {}, thread.messages[0].content), h("p", { class: "regulatory-excerpt" }, answer.reply)));
        }
        status.textContent = `${here.length} synthetic-demo referrals for this home. No decision recorded.`;
      } catch (e) { status.textContent = `Exercise inbox unavailable: ${e.message} Owner: application support. Next action: reload, or ask Juan Manuel Servera directly.`; }
    } }, "Open my exercise doubt inbox (named owner only)"), status);
  const regulatoryRoleMissing = me.user.auth_provider === "trusted-proxy"
    && !(me.user.rule_roles || []).includes("regulatory_chat");
  const admissionRequest = me.user.role === chatAdministratorRole || regulatoryRoleMissing
    ? Promise.reject(Object.assign(new Error("Not available for your role."), { status: 403, roleDenied: true }))
    : api("/api/chat/regulatory/status");
  admissionRequest.then(async (admission) => {
    status.textContent = "Synthetic source lookup available. No legal approval is implied.";
    const schedule = admission.privacy.chat;
    privacy.textContent = `${admission.warning} DPIA: draft for DPO review. Retention: ${schedule.status === "simulated" ? `${schedule.days} days (simulated only)` : "unknown, DPO period not set"}. No automatic deletion or operational approval.`;
    showUsage(admission.usage);
    try {
      const threads = await api("/api/chat/threads");
      const latest = threads.find((thread) => thread.case_id === caseId &&
        thread.title === "regulatory-home-chat: synthetic-demo");
      if (!latest) return;
      const history = await api(`/api/chat/regulatory/threads/${encodeURIComponent(latest.id)}`);
      tid = history.id;
      const receipts = new Map(history.messages.filter((turn) => turn.role === "assistant")
        .map((turn) => JSON.parse(turn.content)).filter((turn) => Number.isInteger(turn.referred_turn))
        .map((receipt) => [receipt.referred_turn, receipt]));
      for (const turn of history.messages) {
        if (turn.role === "user") log.append(h("li", {}, h("strong", {}, "You"), " ", turn.content));
        else {
          const answer = JSON.parse(turn.content);
          if (answer.schema === "regulatory-chat-v1") show({ ...answer, turn: turn.seq, escalation: receipts.get(turn.seq) }, tid);
        }
      }
      status.textContent = "Stored synthetic-demo excerpts restored. These are historical records; ask again for a fresh lookup.";
    } catch (e) { status.textContent = `Stored regulatory chat unavailable: ${e.message} Owner: application support. Next action: reload, or use the ordinary human route.`; }
  }).catch((e) => {
    input.disabled = true;
    button.disabled = true;
    status.textContent = unavailableNote("Cited lookup", e, "Continue with the human owner route; safety and alerts do not depend on chat.");
  });
  return root;
}
