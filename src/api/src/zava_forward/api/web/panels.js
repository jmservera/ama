"use strict";
// Case panels for finance, grants, technical sign-offs and resident decisions. Plain words; every action is one record at a time.
const FIN_ROLES = ["Grants and Evidence Officer", "Retrofit Programme Manager", "Programme Support Officer"];
const financeDecisionLabel = (d) => (d === "Keep on hold" ? "Keep payment paused" : d);
const money = (n) => `£${Number(n).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const caseApi = (id, part, body) => api(`/api/cases/${encodeURIComponent(id)}/${part}`, body);
// Keeps a message that already names an owner and a next action; otherwise adds both.
const panelOwned = (message, owner, next, status) => {
  const m = String(message ?? "").trim().replace(/([^.!?])$/, "$1.");
  const o = m.indexOf("Owner:");
  if (o >= 0 && m.indexOf("Next action:") > o) return m;
  const refused = status >= 400 && status < 500;
  return `${m} Owner: ${refused ? "your team manager" : owner}. Next action: ${refused ? "follow the advice above, or ask your team manager if you cannot" : next}`;
};
const PANEL_SUPPORT = "application support";

function bindCaseMutationForm(session, key, form, button, status) {
  session.rawFormStates ||= new Map();
  if (!session.rawFormStates.has(key)) session.rawFormStates.set(key, { pending: false, message: "" });
  const state = session.rawFormStates.get(key);
  const update = () => {
    state.update = update;
    if (state.checkHistory && !state.pending && !session.historyBarrier) {
      state.checkHistory = false;
      state.message = "Case history reloaded. Check the recorded events before another action. Your unsubmitted edits are retained.";
    }
    button.disabled = state.pending || state.recordedForm === form || Boolean(session.historyBarrier);
    if (state.pending) button.setAttribute("aria-busy", "true");
    else button.removeAttribute("aria-busy");
    status.textContent = state.pending ? "Recording the supplied evidence."
      : session.historyBarrier ? state.checkHistory ? state.message
        : "Another action needs confirmation. Reload and check the history before another action."
      : state.recordedForm === form
        ? "Only the submitted values were recorded. Your later edits remain an unsaved draft; they were not submitted. Discard this draft before recording another action."
      : state.message;
    if (state.focus) { status.focus(); state.focus = false; }
  };
  form.updateMutationState = update;
  update();
  return state;
}

function actForm(title, fields, run, label) {
  const slug = (v) => String(v || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "field";
  const formSlug = slug(title);
  const seen = new Map();
  const inputs = fields.map(([name, text, opts]) => {
    const base = `f-${formSlug}-${slug(name)}`;
    const count = (seen.get(base) || 0) + 1;
    seen.set(base, count);
    const fieldId = count > 1 ? `${base}-${count}` : base;
    const el = opts && opts.options
      ? h("select", { id: fieldId, name, autocomplete: "off" }, opts.options.map((o) => (typeof o === "object" ? h("option", { value: o.value }, o.label) : h("option", { value: o }, o))))
      : h("input", { id: fieldId, name, autocomplete: "off", type: (opts && opts.type) || "text", maxlength: 300 });
    return [name, text, el];
  });
  const body = () => Object.fromEntries(inputs.map(([name, , el]) => [name, el.value]));
  const button = h("button", { type: "button", onclick: async () => {
    if (button.disabled) return;
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
    try {
      const outcome = await run(body(), inputs.map(([, , input]) => input));
      button.disabled = outcome === "check-history";
    } finally {
      button.removeAttribute("aria-busy");
    }
  } }, label || title);
  return h("details", {}, h("summary", {}, title),
    inputs.flatMap(([name, text, el]) => [h("label", { for: el.id }, text), el]),
    h("p", {}, button));
}

function financePanel(c, id, refresh) {
  const f = c.finance;
  if (!FIN_ROLES.includes(me.user.role)) return null;
  const go = (action, extra, submitted) => refresh(() => caseApi(id, "finance", Object.assign({ action }, extra)), submitted);
  const fx = f || { budget: null, commitments: [], invoices: [] };
  const invoiceIds = fx.invoices.map((i) => i.id);
  const pick = (o) => Object.assign({ options: invoiceIds.length ? invoiceIds : [""] }, o);
  return h("section", { class: "card" }, h("h2", {}, "Budget, commitments and invoices"),
    h("p", { class: "muted" }, "This records what people decided. The system never pays anything. A different person must approve what you prepare."),
    h("p", {}, fx.budget ? `Budget ${money(fx.budget.amount)}: ${fx.budget.status.toLowerCase()}${fx.budget.approved_by ? ` by ${fx.budget.approved_by}` : ` (prepared by ${fx.budget.proposed_name})`}.` : "No budget recorded yet."),
    fx.commitments.length ? h("ul", {}, fx.commitments.map((m) => h("li", {}, `${m.id}: ${m.supplier}, ${m.measure}, ${money(m.amount)}, work order ${m.work_order}. ${m.status}${m.approved_by ? ` by ${m.approved_by}` : ` (raised by ${m.raised_name})`}.`))) : h("p", { class: "muted" }, "No commitments yet."),
    fx.invoices.length ? fx.invoices.map((i) => h("div", { class: "card" },
      h("strong", {}, `${i.id}: ${(i.kind || "").toLowerCase()} ${i.ref} from ${i.supplier}. ${i.status}.`),
      h("div", { class: "muted" }, `Payment: ${i.payment_status}. ${i.disposition ? `Finance decision: ${financeDecisionLabel(i.disposition)} (${i.disposition_by}).` : "No Finance decision yet."}${i.hold ? ` Payment paused: ${i.hold.reason}.` : ""}`),
      i.exceptions.length ? h("ul", {}, i.exceptions.map((e) => h("li", {}, panelOwned(`${e.line == null ? "Whole invoice" : `Line ${e.line + 1}`}: ${e.message}`, "the finance officer", "correct this invoice item or ask the supplier for a corrected invoice")))) : null)) : null,
    actForm("Propose a budget", [["amount", "Amount in pounds"], ["note", "Note"]], (b, submitted) => go("budget_propose", b, submitted), "Save proposed budget"),
    fx.budget && fx.budget.status === "Proposed" ? h("p", {}, h("button", { onclick: () => go("budget_approve") }, `Approve the budget as ${me.user.name}`)) : null,
    actForm("Raise a commitment", [["supplier", "Supplier"], ["contract", "Contract reference"], ["work_order", "Work order"], ["measure", "Measure"], ["amount", "Amount in pounds"], ["quantity", "Quantity"]], (b, submitted) => go("commit_raise", b, submitted), "Raise commitment"),
    actForm("Approve a commitment", [["id", "Commitment", { options: fx.commitments.filter((m) => m.status === "Raised").map((m) => m.id).concat([""]) }]], (b, submitted) => go("commit_approve", b, submitted), "Approve"),
    actForm("Record an invoice or valuation", [["kind", "Kind", { options: ["Invoice", "Valuation"] }], ["supplier", "Supplier"], ["work_order", "Work order"], ["ref", "Provider's reference"], ["measure", "Measure on the line"], ["quantity", "Quantity"], ["amount", "Line amount in pounds"], ["milestone_ref", "Accepted milestone evidence reference (leave blank if unknown)"]],
      (b, submitted) => go("invoice_receive", { kind: b.kind, supplier: b.supplier, work_order: b.work_order, ref: b.ref, lines: [{ measure: b.measure, quantity: b.quantity, amount: b.amount, milestone_ref: b.milestone_ref }] }, submitted), "Record invoice"),
    invoiceIds.length ? [
      actForm("Check an invoice against the commitment", [["id", "Invoice", pick()]], (b, submitted) => go("invoice_match", b, submitted), "Check now"),
      actForm("Pause payment on an invoice", [["id", "Invoice", pick()], ["reason", "Why"]], (b, submitted) => go("hold_place", b, submitted), "Pause payment"),
      actForm("Restart payment on an invoice", [["id", "Invoice", pick()], ["note", "Why it is restarted"]], (b, submitted) => go("hold_release", b, submitted), "Restart payment"),
      actForm("Finance decision", [["id", "Invoice", pick()], ["decision", "Decision", { options: ["Accept for payment", "Reject and return to provider", { value: "Keep on hold", label: "Keep payment paused" }] }], ["note", "Note"]], (b, submitted) => go("disposition", b, submitted), "Record decision"),
      actForm("Note the payment status", [["id", "Invoice", pick()], ["status", "Status", { options: ["Not payable yet", "Awaiting payment run", "Paid outside this system"] }]], (b, submitted) => go("payment_status", b, submitted), "Save note"),
    ] : null);
}

function grantPanel(c, id, refresh) {
  if (!FIN_ROLES.includes(me.user.role)) return null;
  const grants = c.grants || [];
  const go = (action, extra, submitted) => refresh(() => caseApi(id, "grant", Object.assign({ action }, extra)), submitted);
  const ids = grants.map((g) => g.id);
  return h("section", { class: "card" }, h("h2", {}, "Grant stages"),
    h("p", { class: "muted" }, "Each stage is kept on its own with its evidence and who approved it. Grants are separate from invoices and payments."),
    grants.length ? grants.map((g) => h("div", {}, h("strong", {}, `${g.id}: ${g.scheme}. Now: ${g.state}.`),
      g.pending ? h("div", { class: "muted" }, `Waiting for approval: ${g.pending.to}, proposed by ${g.pending.name}. Evidence: ${g.pending.source}. Eligibility check: ${(g.eligibility || { outcome: "Not assessed" }).outcome}.`) : null,
      h("ul", {}, g.history.map((x) => h("li", {}, `${x.state}: ${x.source}. Proposed by ${x.proposed_by}, approved by ${x.approved_by}.${x.amount ? ` ${money(x.amount)}.` : ""}`))))) : h("p", { class: "muted" }, "No grant recorded."),
    actForm("Add a grant", [["scheme", "Scheme or funder"], ["source", "Evidence for the opportunity"]], (b, submitted) => go("grant_open", b, submitted), "Add grant"),
    ids.length ? [
      actForm("Propose the next stage", [["id", "Grant", { options: ids }], ["to", "Next stage", { options: ["Award", "Claimable", "Submitted", "Accepted", "Rejected", "Cash received"] }], ["source", "Evidence"], ["amount", "Amount in pounds (needed for cash received)"]], (b, submitted) => go("grant_propose", b, submitted), "Propose"),
      actForm("Record the eligibility check (Grants Officer, while Claimable)", [["id", "Grant", { options: ids }], ["eligibility", "Outcome", { options: ["Eligible", "Not eligible", "Not assessed"] }], ["eligibility_source", "Eligibility evidence reference"]], (b, submitted) => go("grant_eligibility", b, submitted), "Record eligibility"),
      actForm("Approve a proposed stage", [["id", "Grant", { options: ids }]], (b, submitted) => go("grant_approve", b, submitted), "Approve"),
      actForm("Withdraw a proposal", [["id", "Grant", { options: ids }]], (b, submitted) => go("grant_withdraw", b, submitted), "Withdraw"),
    ] : null);
}

function stockPanel(c) {
  const queries = c.stock_reconciliation || [];
  const assertion = (label, value) => h("section", {},
    h("h4", {}, label),
    h("dl", {}, ["value", "source_id", "date", "version", "validation_state"].flatMap((key) =>
      [h("dt", {}, key.replaceAll("_", " ")), h("dd", {}, String(value[key]))])));
  return h("section", { class: "card", "aria-labelledby": "stock-heading" },
    h("h2", { id: "stock-heading" }, "Stock source comparisons"),
    h("p", {}, "Competing evidence stays visible. No source is selected automatically; a named person owns each query."),
    queries.length ? queries.map((q) => h("section", {},
      h("h3", {}, `${q.id}: ${q.field}. ${q.status}`),
      h("p", {}, `Query owner: ${q.query_owner.name}, ${q.query_owner.role}.`),
      h("div", { class: "grid" }, assertion("First source", q.left), assertion("Compared source", q.right)),
      h("p", {}, `Authority: ${q.authority}. Resolution: ${q.resolution}. Eligibility: ${q.eligibility}.`),
      ...(c.stock_reconciliation_events || []).filter((e) => e.query_id === q.id).map((e) =>
        h("p", {}, `${e.id}: ${e.status}, recorded by ${e.recorded_by.name} (${e.recorded_by.role}) at ${e.at}. Reason: ${e.reason}. Evidence: ${e.evidence || "Not supplied"}.`)))) :
      h("p", {}, "No comparison recorded. Source authority and eligibility are Unknown."));
}

function technicalPanel(c, id, refresh) {
  const t = c.technical;
  const go = (action, extra, submitted) => refresh(() => caseApi(id, "technical", Object.assign({ action }, extra)), submitted);
  const TYPES = [["assessment", "Retrofit assessment"], ["design", "Design"], ["building", "Building and safety dependency"], ["coordination", "Coordination"]];
  return h("section", { class: "card" }, h("h2", {}, "Assessment and technical sign-offs"),
    !t ? h("p", { class: "muted" }, "No design recorded yet.") : [
      h("p", {}, `Design version ${t.design_version}, recorded by ${t.design_name}. The person who recorded the design cannot sign it off. Owner: a different technical reviewer. Next action: ask a different technical reviewer to sign off this design version.`),
      h("p", {}, "Technical sign-off is a named human professional decision, never an AI approval. Role membership alone does not attest competence."),
      h("div", { class: "table-scroll", role: "region", tabindex: 0, "aria-label": "Technical sign-offs table" },
        h("table", {}, h("caption", { class: "sr-only" }, "Technical sign-offs"), h("thead", {}, h("tr", {}, ["Sign-off", "State", "Design version", "By", "Note"].map((x) => h("th", { scope: "col" }, x)))),
          h("tbody", {}, TYPES.map(([k, label]) => { const s = t.signoffs[k]; return h("tr", {}, h("th", { scope: "row" }, label), h("td", {}, s ? s.status : "Not given"), h("td", {}, s && s.version ? String(s.version) : "Not given"), h("td", {}, s && s.by ? s.by : ""), h("td", {}, s ? (s.reason || s.note || "") : "")); })))),
      c.technical_missing.length ? [h("p", {}, "Still needed before this stage can pass:"), h("ul", {}, c.technical_missing.map((m) => h("li", {}, `${m.item}. For the ${m.assigned_to}.`)))] : h("p", {}, "Every sign-off and piece of evidence is in place."),
    ],
    !t ? actForm("Record the design", [["note", "What the design covers"]], (b, submitted) => go("design_submit", b, submitted), "Record design")
      : actForm("The design has changed", [["note", "What changed"], ["affects", "Which sign-offs this affects", { options: ["All that depend on the design", "design", "building", "coordination"] }]],
        (b, submitted) => go("design_change", { note: b.note, affects: b.affects.startsWith("All") ? undefined : [b.affects] }, submitted), "Record change"),
    t ? [
      actForm("Give a sign-off", [["type", "Which one", { options: TYPES.map((x) => x[0]) }], ["note", "Note"]], (b, submitted) => go("signoff_give", b, submitted), `Sign off as ${me.user.name}`),
      actForm("Send a sign-off back", [["type", "Which one", { options: TYPES.map((x) => x[0]) }], ["reason", "Why"]], (b, submitted) => go("signoff_return", b, submitted), "Send back"),
    ] : null);
}

function residentPanel(c, id, refresh) {
  if (c.resident_readiness) {
    return h("section", { class: "card" }, h("h2", {}, "Decision for each measure"),
      c.resident_readiness.map((m) => {
        const proceed = m.flag === "Proceed";
        const flagText = m.flag === null || m.flag === undefined || m.flag === "" ? "Unknown" : String(m.flag);
        const cue = proceed ? "Confirmed" : "Action needed";
        return h("p", {}, `${m.measure}: `,
          h("span", { class: proceed ? "flag" : "flag danger", "data-state-cue": "readiness" }, `${cue}: ${flagText}`));
      }));
  }
  const recordForm = (...args) => c.can_record_resident ? actForm(...args) : null;
  const go = (action, extra, submitted) => refresh(() => {
    const body = Object.assign({ action }, extra);
    for (const key of ["context_revision", "design_version", "review_decision_version"]) {
      if (body[key] !== undefined) body[key] = Number(body[key]);
    }
    return caseApi(id, "resident", body);
  }, submitted);
  const measures = (c.measure_decisions || []);
  const reqs = c.service_requests || [];
  const residentRoles = ["Resident Liaison Officer", "Retrofit Coordinator", "Retrofit Programme Manager", "Programme Support Officer"];
  const staff = (me.staff || []).filter((s) => residentRoles.includes(s.role));
  const who = staff.map((s) => s.email);
  const update = c.resident_update;
  const stamp = (value) => {
    const date = value ? new Date(value) : null;
    return date && !Number.isNaN(date.getTime())
      ? new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" }).format(date)
      : "Unknown";
  };
  const named = (owner) => owner?.name || "Unknown";
  const panelChoiceCues = { Accepted: "Confirmed", Declined: "Confirmed", Paused: "Confirmed", Withdrawn: "Confirmed", Waiting: "Waiting for resident", "Not recorded": "Waiting for resident" };
  const panelReadinessCues = { "Resident decision current": "Confirmed", "Needs human review": "Action needed" };
  const panelUpdateCues = { Outstanding: "Action needed", Proposed: "Action needed" };
  const panelServiceCues = { Open: "Action needed", "In progress": "Action needed", Resolved: "Action needed", Closed: "Confirmed" };
  const panelCue = (table, value, fallback = "Action needed") => {
    const text = value === null || value === undefined || value === "" ? "Unknown" : String(value);
    return `${Object.hasOwn(table, text) ? table[text] : fallback}: ${text}`;
  };
  const panelReadiness = (value) => value === null || value === undefined || value === "" ? "Waiting for resident: Unknown" : panelCue(panelReadinessCues, value);
  const panelServiceState = (value) => {
    const text = value === null || value === undefined || value === "" ? "Unknown" : String(value);
    return Object.hasOwn(panelServiceCues, text) ? panelServiceCues[text] : "Action needed";
  };
  const residentForm = (key, title, fields, action, build = (body) => body, label = title) => {
    if (!residentRoles.includes(me.user.role)) return null;
    const session = caseSession;
    const status = h("p", { id: `${key}-feedback`, role: "status", "aria-live": "polite", tabindex: -1 });
    const inputs = fields.map(([name, label, options]) => {
      const attrs = { id: `${key}-${name}`, name, autocomplete: "off", "aria-describedby": `${key}-feedback` };
      const input = options ? h("select", attrs, options.map((o) => h("option", { value: o }, o)))
        : h("input", { ...attrs, type: name === "due_at" ? "datetime-local" : name === "next_update" ? "date" : name === "review_decision_version" ? "number" : "text", maxlength: 300 });
      return { name, label, input };
    });
    const button = h("button", { type: "submit" }, label);
    const form = h("form", { id: key, oninput: () => { form.dataset.unsaved = "true"; }, onsubmit: async (event) => {
      event.preventDefault();
      if (button.disabled || session?.historyBarrier) { mutation.update(); return; }
      mutation.pending = true;
      mutation.update();
      let dispatched = false;
      try {
        const submitted = snapshotCaseFields(inputs.map(({ input }) => input));
        const body = Object.fromEntries(inputs.map(({ name, input }) => [name, input.value]));
        const payload = { action, ...build(body) };
        dispatched = true;
        await api(`/api/cases/${encodeURIComponent(id)}/resident`, payload, new AbortController().signal);
        if (submitted.every(caseFieldUnchanged)) delete form.dataset.unsaved;
        const result = await refresh(async () => {}, submitted);
        mutation.checkHistory = result === "check-history";
        mutation.message = mutation.checkHistory
          ? panelOwned("The evidence was recorded, but case history could not be reloaded. Reload and check the history before another action. Your unsubmitted edits are retained.", PANEL_SUPPORT, "reload and check the case history before another action")
          : "Supplied evidence recorded. Your unsubmitted edits are retained.";
      } catch (error) {
        const checkHistory = dispatched && mutationNeedsHistory(error);
        if (checkHistory) requireCaseHistory(session);
        mutation.checkHistory = checkHistory;
        mutation.message = checkHistory
          ? panelOwned("Confirmation is unavailable. Reload and check the history before another action.", PANEL_SUPPORT, "reload and check the case history before another action")
          : panelOwned(error.message, PANEL_SUPPORT, "correct the entries or refresh, then try again", error.status);
        mutation.focus = true;
      } finally {
        mutation.pending = false;
        mutation.update();
      }
    } }, inputs.flatMap(({ label, input }) => [h("label", { for: input.id }, label), input]), status, button);
    const mutation = bindCaseMutationForm(session, key, form, button, status);
    return h("details", {}, h("summary", {}, title), form);
  };
  const serviceForm = (key, title, fields, action, build = (body) => body, label = title) =>
    residentForm(key, title, fields.map(([name, text, opts]) => [name, text, opts?.options]), action, build, label);
  return h("section", { class: "card" }, h("h2", {}, "Decision for each measure"),
    h("p", { class: "muted" }, "These start as not recorded. Only write what the resident told you. Contact or access is never treated as a yes."),
    !c.can_record_resident ? h("p", {}, "Read-only resident decisions. Neighbourhood, Resident Engagement and Retrofit coordination staff record supplied answers.") : null,
    h("div", { class: "table-scroll", role: "region", "aria-label": "Resident decisions by measure", tabindex: 0 },
      h("table", {}, h("caption", { class: "sr-only" }, "Resident decisions by measure"), h("thead", {}, h("tr", {}, ["Measure", "Their answer", "Versions"].map((x) => h("th", { scope: "col" }, x)))),
        h("tbody", {}, measures.map((m) => h("tr", {},
          h("th", { scope: "row" }, `${m.measure}: ${m.context ? `scope ${m.context.scope}, revision ${m.context.revision}, design ${m.context.design_version}` : "Current scope not recorded"}`),
          h("td", {}, `${panelCue(panelChoiceCues, m.status, "Action needed")}. ${panelReadiness(m.readiness)}`),
          h("td", {}, (m.versions || []).length
            ? m.versions.map((v) => `${panelCue(panelChoiceCues, v.status, "Action needed")}: v${v.version} (${v.answered_by}, recorded by ${v.recorded_by}${v.note ? `: ${v.note}` : ""})`).join("; ")
            : "Waiting for resident: None")))))),
    recordForm("Record the measure scope", [["measure", "Measure", { options: ["", ...measures.map((m) => m.measure)] }], ["scope", "Exact scope reference"], ["design_version", "Current technical design version", { type: "number" }], ["source", "Supplied scope source reference"]], (b, submitted) => go("scope_record", b, submitted), "Record scope"),
    recordForm("Record what the resident said", [["measure", "Measure", { options: ["", ...measures.map((m) => m.measure)] }], ["context_revision", "Current scope revision", { type: "number" }], ["status", "Their supplied answer", { options: ["", "Waiting", "Accepted", "Declined", "Paused", "Withdrawn"] }], ["answered_by", "Who said it", { options: ["", "The resident", "Their representative"] }], ["source", "Supplied answer source reference"], ["representative_ref", "Reference for the representative, if any"], ["review_ref", "Human review evidence if restarting after a pause or withdrawal"], ["note", "In their words (needed for declined, paused or withdrawn)"]], (b, submitted) => go("decision_record", b, submitted), "Save supplied answer"),
    h("h3", {}, "Representative authority"),
    h("p", { class: "muted" }, "A person confirms authority with the resident. Unclear, disputed or expired authority stops representative steps. Nothing is sent here."),
    h("details", {}, h("summary", {}, "Authority, safe contact and retention rules"),
      h("p", { class: "muted" }, "Scheduling or interpreting is not authority for works consent. A changed safe contact also stops representative steps. Retention is five years from first recorded resident contact, including withdrawn or expired records.")),
    recordForm("Confirm the safe contact reference", [["safe_contact_ref", "Resident-confirmed safe contact reference"], ["source", "Supplied confirmation source"]], (b, submitted) => go("safe_contact_record", b, submitted), "Record confirmation"),
    recordForm("Record representative authority", [["measure", "Measure", { options: ["", ...measures.map((m) => m.measure)] }], ["context_revision", "Current scope revision", { type: "number" }], ["representative_ref", "Representative reference"], ["status", "Authority status", { options: ["", "Confirmed", "Unclear", "Disputed", "Revoked"] }], ["task", "Evidenced task", { options: ["", "Receive information", "Communicate", "Attend", "Works decision"] }], ["authority_date", "Authority evidence date", { type: "date" }], ["review_date", "Review due date (authority unavailable from this date)", { type: "date" }], ["safe_contact_ref", "Current safe contact reference"], ["source", "Authority evidence reference"], ["resident_wishes", "Resident's own stated wishes"]],
      (b, submitted) => go("representative_record", Object.assign({}, b, { tasks: [b.task] }), submitted), "Record authority version"),
    recordForm("Check a representative task", [["measure", "Measure", { options: ["", ...measures.map((m) => m.measure)] }], ["context_revision", "Current scope revision", { type: "number" }], ["representative_ref", "Representative reference"], ["task", "Task", { options: ["", "Receive information", "Communicate", "Attend", "Works decision"] }]], (b, submitted) => go("disclosure_check", b, submitted), "Check only; nothing sent"),
    h("h2", {}, "Resident-update commitment"),
    h("p", {}, "A commitment is not a message. Nothing is sent or marked received here. Handoffs do not clear or reassign it."),
    update ? h("p", {}, `${panelCue(panelUpdateCues, update.status)}: ${update.purpose || "Unknown purpose"}. Owner: ${named(update.owner_identity)}. Due: ${stamp(update.due_at)}. Basis: ${update.basis || "Unknown"}. Safe route reference: ${update.safe_contact_ref || "Unknown"}. Status date: ${stamp(update.at)}. Original date: ${stamp(update.opened_at)}. Version ${update.version || 0}.`) : h("p", {}, "Action needed: No commitment recorded."),
    residentForm("ru-record", "Record or reassign update commitment", [
      ["purpose", "Update purpose or linked issue"], ["owner", "Named update owner", who],
      ["due_at", "Human-selected due date"], ["basis", "Basis for the due date"],
      ["safe_contact_ref", "Safe contact reference (blank means Unknown)"],
      ["status", "Commitment status", ["Outstanding", "Proposed"]]
    ], "update_record", (body) => ({ ...body, expected_version: update?.version || 0,
      due_at: body.due_at ? new Date(body.due_at).toISOString() : "" })),
    h("h2", {}, "Service requests and complaints"),
    h("p", {}, "Response closure is separate from remedy completion, defects, charge queries, package completion, handover and finance."),
    reqs.length ? reqs.map((r) => {
      const remedyStatus = r.remedy?.status || "Unknown";
      return h("div", {}, h("strong", {}, `${r.id}: ${r.route}. ${panelCue(panelServiceCues, r.status)}.`),
        h("div", { class: "muted" }, `${r.summary || "Unknown"}. They want: ${r.desired_outcome || "Unknown"}. Dealt with by ${r.service_owner}. Redress owner: ${r.redress_owner}. Contact needs: ${(r.accessibility || ["Unknown"]).join(", ")}. Representative: ${r.representative_ref || "Unknown"}. Next update ${r.next_update || "Unknown"}.`),
        h("p", {}, `State: ${panelServiceState(r.status)}. Response: ${r.status}. Owner: ${named(r.status_owner)}. Status date: ${stamp(r.status_at)}. Original date: ${stamp(r.opened_at)}.`),
        (r.history || []).filter((event) => event.kind === "Response owner reassigned").map((event) =>
          h("p", {}, `Response ${event.responsibility} owner changed from ${named(event.changes?.old)} to ${named(event.changes?.new)} by ${named(event.actor)} on ${stamp(event.at)}. Reason: ${event.note || "Unknown"}.`)),
        ["Retrofit Programme Manager", "Programme Support Officer"].includes(me.user.role)
          ? residentForm(`response-owner-${r.id}`, `Reassign response responsibility for ${r.id}`, [
            ["responsibility", "Response responsibility", ["service", "redress"]],
            ["owner", "New named response owner", ["", ...who]],
            ["note", "Reason for response-owner reassignment"]
          ], "service_reassign", (body) => ({ ...body, id: r.id, expected_version: r.version || 0 }))
          : null,
        h("p", {}, `State: ${panelServiceState(remedyStatus)}. Remedy: ${remedyStatus}. Owner: ${named(r.remedy?.owner)}. Status date: ${stamp(r.remedy?.at)}. Original date: ${stamp(r.remedy?.opened_at)}. Age band: Unknown (Housing/Complaints have not configured bands).`),
        r.remedy?.version ? residentForm(`remedy-${r.id}`, `Record remedy progress for ${r.id}`, [
          ["status", "Remedy status", ["Open", "In progress", "Resolved", "Closed"]],
          ["owner", "Reassign remedy owner (blank keeps current owner)", ["", ...who]],
          ["note", "Supplied progress or reopening evidence"]
        ], "remedy_update", (body) => ({ ...body, id: r.id, expected_version: r.remedy.version }))
          : residentForm(`remedy-${r.id}`, `Confirm legacy remedy responsibility for ${r.id}`, [
            ["owner", "Named remedy owner", who], ["basis", "Supplied responsibility basis"]
          ], "remedy_confirm", (body) => ({ ...body, id: r.id, expected_version: 0 })),
        r.status === "Closed" ? residentForm(`response-${r.id}`, `Reopen response for ${r.id}`, [
          ["note", "Why the response is reopened"]
        ], "service_reopen", (body) => ({ ...body, id: r.id, expected_version: r.version || 0 })) : null
      );
    }) : h("p", { class: "muted" }, "State: None recorded. No requests recorded."),
    serviceForm("request-open", "Open a request or complaint", [["route", "Type", { options: ["Service request", "Complaint", "Repair", "Defect", "Hazard", "Charge query", "Household dispute"] }], ["summary", "Short summary"], ["desired_outcome", "What the resident wants"], ["service_owner", "Who deals with it", { options: who }], ["redress_owner", "Who owns the redress", { options: who }], ["accessibility", "Contact need", { options: ["Unknown", "None", "Large print", "Phone only", "Plain language", "Interpreter", "Representative contact", "Safe route needed"] }], ["next_update", "Next update date", { type: "date" }]],
      "service_open", (b) => ({ ...b, accessibility: [b.accessibility] }), "Open"),
    h("p", { class: "muted" }, "Ask your named officer for independent human review or the association's formal complaints route, including by phone or an accessible non-digital route. Recording a request here does not send it to a live complaints service, change works choices, stop urgent repairs or sanction future engagement."),
    serviceForm("review-open", "Request independent human review", [["review_measure", "Contested measure", { options: ["", ...measures.map((m) => m.measure)] }], ["review_decision_version", "Contested decision version", { type: "number" }], ["review_reference", "Review evidence reference"], ["summary", "Short summary"], ["desired_outcome", "What the resident wants"], ["service_owner", "Request handler", { options: who }], ["redress_owner", "Independent reviewer", { options: who }], ["next_update", "Next update date", { type: "date" }]], "service_open", (b) => ({ ...b, route: "Independent review", review_decision_version: Number(b.review_decision_version) }), "Record review request"),
    reqs.length ? [
      serviceForm("request-update", "Update a request", [["id", "Request", { options: reqs.map((r) => r.id) }], ["status", "Status", { options: ["Open", "In progress", "Resolved"] }], ["next_update", "Next update date", { type: "date" }], ["note", "Note"]], "service_update", (b) => b, "Save update"),
      serviceForm("request-close", "Close a request response", [["id", "Request", { options: reqs.map((r) => r.id) }], ["note", "Response outcome (remedy stays separate)"]], "service_close", (b) => b, "Close response"),
    ] : null);
}

function captureChallengeDrafts(caseId) {
  return [...document.querySelectorAll("form[data-challenge-case][data-unsaved=true]")]
    .filter((form) => form.dataset.challengeCase === caseId)
    .map((form) => ({ form, details: form.parentElement, open: form.parentElement.open }));
}

function restoreChallengeDrafts(drafts) {
  for (const draft of drafts) {
    const replacement = document.getElementById(draft.form.id);
    if (replacement) {
      replacement.parentElement.open = draft.open;
      replacement.replaceWith(draft.form);
      draft.form.updateMutationState?.();
    } else {
      const containerId = draft.form.id.startsWith("challenge-resolve-")
        ? "challenge-record-history-content"
        : draft.form.id.startsWith("nomination-")
          ? "nominations"
          : "affected-challenges";
      document.getElementById(containerId)?.append(draft.details);
      draft.form.updateMutationState?.();
    }
  }
}

// View and dual-route staff intake forms for recorded nominations, acknowledgements and corrections.
function nominationPanel(c, id, refresh) {
  if (!c.challenge_targets && !Array.isArray(c.nomination_records)) return null;
  const records = Array.isArray(c.nomination_records) ? c.nomination_records : [];
  const perms = c.nomination_permissions && typeof c.nomination_permissions === "object"
    ? c.nomination_permissions : null;
  const interactive = Boolean(id && typeof refresh === "function" && perms && perms.can_write);
  const ackIds = interactive && Array.isArray(perms.acknowledgeable_nomination_ids)
    ? perms.acknowledgeable_nomination_ids : [];
  const corrIds = interactive && Array.isArray(perms.correctable_nomination_ids)
    ? perms.correctable_nomination_ids : [];
  const staffOwners = interactive && Array.isArray(perms.staff_owners) ? perms.staff_owners : [];
  const repRefs = interactive && Array.isArray(perms.representative_authorities)
    ? perms.representative_authorities : [];
  const challengeIds = Array.isArray(c.affected_challenges)
    ? c.affected_challenges.map((ch) => ch && ch.id).filter(Boolean) : [];
  const text = (value) => (typeof value === "string" && value.trim() ? value : "Not recorded");
  const unknown = (value) => {
    const shown = Array.isArray(value) ? value.filter((item) => typeof item === "string" && item.trim()).join(", ") : value;
    return typeof shown === "string" && shown.trim() ? shown : "Unknown";
  };
  const person = (who) => (who && typeof who === "object" && typeof who.name === "string" && who.name.trim()
    ? (who.role ? `${who.name} (${who.role})` : who.name) : "Unknown");
  const stamp = (value) => {
    const date = value ? new Date(value) : null;
    return date && !Number.isNaN(date.getTime())
      ? new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" }).format(date) + " UTC"
      : "Unknown";
  };
  const day = (value) => {
    const date = typeof value === "string" ? new Date(`${value}T00:00:00Z`) : null;
    return date && !Number.isNaN(date.getTime())
      ? new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeZone: "UTC" }).format(date) : "Unknown";
  };
  const fields = (rows) => h("dl", {}, rows.map(([label, value]) => h("div", {}, h("dt", {}, label), h("dd", {}, value))));
  const supplied = (title, item) => h("div", {},
    h("h4", {}, title),
    fields([
      ["Unverified subject reference", text(item.reported_subject_ref)],
      ["Account as supplied", text(item.account)],
      ["Source", text(item.source)],
      ["Channel", item.assisted_channel
        ? `${text(item.channel)} (${item.assisted_channel.replaceAll("_", " ")})`
        : text(item.channel)],
      ["Recorded by", person(item.recorded_by)],
      ["Recorded at", stamp(item.at)],
    ]));
  const overdue = (value) => (value === true ? "Overdue" : value === false ? "Not overdue" : "Unknown");
  const reviewState = (review, record) => {
    if (review.stale_from_version !== undefined && review.stale_from_version !== null) {
      return `Stale: recorded for version ${review.record_version}; the record changed at version ${review.stale_from_version}`;
    }
    return review.record_version === record.version
      ? `Current for version ${review.record_version}` : `Not current: recorded for version ${review.record_version}, record is at version ${record.version}`;
  };
  const card = (record, index) => {
    const follow = record.follow_up && typeof record.follow_up === "object" ? record.follow_up : null;
    const ack = record.acknowledgement && typeof record.acknowledgement === "object" ? record.acknowledgement : null;
    const corrections = Array.isArray(record.corrections) ? record.corrections : [];
    const reviews = Array.isArray(record.reviews) ? record.reviews : [];
    const original = record.original && typeof record.original === "object" ? record.original : {};
    const missing = follow && Array.isArray(follow.missing) ? follow.missing : null;
    const explanation = record.plain_language_explanation
      || (follow && follow.plain_language_explanation) || null;
    const ownerOptions = staffOwners.map((p) => [p.email, p.role ? `${p.name} (${p.role})` : p.name]);
    const currentOwnerEmail = record.owner && typeof record.owner.email === "string"
      ? record.owner.email : (staffOwners.length === 1 ? staffOwners[0].email : "");
    const assistedMediums = [
      ["", "Select assisted non-digital medium"], ["phone", "Phone"], ["paper", "Paper"],
      ["letter", "Letter"], ["in_person", "In person"], ["trusted_intermediary", "Trusted intermediary"],
    ];
    const nonDigitalRule = {
      showWhen: (v) => v.channel === "staff_recorded_non_digital",
      requiredWhen: (v) => v.channel === "staff_recorded_non_digital",
    };
    const ackForm = interactive && ackIds.includes(record.id)
      ? nominationPanel._routeForm({
        caseId: id, key: `nomination-ack-${record.id}`, title: `Record acknowledgement for ${record.id}`,
        submitLabel: "Record acknowledgement", actionWord: "acknowledgement", refresh,
        fields: [
          ["channel", "Acknowledgement intake route", [["", "Select intake route"], ["digital", "Digital route"], ["staff_recorded_non_digital", "Staff-recorded non-digital route"]]],
          ["assisted_channel", "Assisted non-digital medium", assistedMediums, nonDigitalRule],
          ["owner", "Named follow-up owner", [["", "Select named follow-up owner"], ...ownerOptions], { initial: currentOwnerEmail }],
          ...(perms.can_reassign_owner ? [["owner_reassignment_reason", "Owner reassignment reason (optional)", null, { maxlength: 500, requiredWhen: () => false }]] : []),
          ["acknowledgement_ref", "Staff-recorded acknowledgement evidence reference", null, { maxlength: 500 }],
          ["non_digital_route", "Staffed phone, paper, letter or in-person contact route", null, { maxlength: 500, initial: typeof record.non_digital_route === "string" ? record.non_digital_route : "" }],
          ["next_update", "Next update date", null, { initial: typeof record.next_update === "string" ? record.next_update : "" }],
        ],
        build: (body) => {
          const payload = {
            action: "nomination_acknowledge", case_id: id, id: record.id, expected_version: record.version,
            channel: body.channel, owner: body.owner, acknowledgement_ref: body.acknowledgement_ref,
            non_digital_route: body.non_digital_route, next_update: body.next_update,
          };
          if (body.channel === "staff_recorded_non_digital") payload.assisted_channel = body.assisted_channel;
          if (perms.can_reassign_owner && body.owner_reassignment_reason && body.owner_reassignment_reason.trim()) {
            payload.owner_reassignment_reason = body.owner_reassignment_reason;
          }
          return payload;
        },
      }) : null;
    const corrForm = interactive && corrIds.includes(record.id)
      ? nominationPanel._routeForm({
        caseId: id, key: `nomination-correct-${record.id}`, title: `Record competing correction for ${record.id}`,
        submitLabel: "Record competing correction", actionWord: "correction", refresh,
        fields: [
          ["channel", "Correction intake route", [["", "Select correction intake route"], ["digital", "Digital route"], ["staff_recorded_non_digital", "Staff-recorded non-digital route"]]],
          ["assisted_channel", "Assisted non-digital medium", assistedMediums, nonDigitalRule],
          ["raised_by", "Who supplied the correction", [["Resident", "Resident"], ["Officer", "Officer"], ...(repRefs.length ? [["Representative", "Representative"]] : [])], { initial: "Resident" }],
          ...(repRefs.length ? [["representative_ref", "Confirmed representative reference", [["", "Select confirmed representative"], ...repRefs.map((ref) => [ref, ref])], { showWhen: (v) => v.raised_by === "Representative", requiredWhen: (v) => v.raised_by === "Representative" }]] : []),
          ["reported_subject_ref", "Corrected unverified subject reference", null, { maxlength: 100, initial: typeof original.reported_subject_ref === "string" ? original.reported_subject_ref : "" }],
          ["account", "Competing corrected account", null, { multiline: true, maxlength: 4000 }],
          ["source", "Supplied correction evidence reference", null, { maxlength: 500 }],
          ["challenge_id", "Linked challenge reference (optional)", [["", "No linked challenge"], ...challengeIds.map((cid) => [cid, cid])], { requiredWhen: () => false }],
          ["next_update", "Correction next update date"],
        ],
        build: (body) => {
          const payload = {
            action: "nomination_correct", case_id: id, id: record.id, expected_version: record.version,
            reported_subject_ref: body.reported_subject_ref, account: body.account, source: body.source,
            channel: body.channel, next_update: body.next_update,
            challenge_id: body.challenge_id ? body.challenge_id : null, raised_by: body.raised_by || "Resident",
          };
          if (body.channel === "staff_recorded_non_digital") payload.assisted_channel = body.assisted_channel;
          if (body.raised_by === "Representative" && body.representative_ref) payload.representative_ref = body.representative_ref;
          return payload;
        },
      }) : null;
    return h("details", { class: "nomination-record", open: index < 5, "data-nomination": text(record.id) },
      h("summary", {}, `${text(record.kind)} ${text(record.id)}, version ${record.version ?? "Unknown"}. ${unknown(record.review_status)}`),
      supplied("Original supplied account", original),
      corrections.map((item) => supplied(`Corrected account, version ${item.version ?? "Unknown"} (competing evidence; the original is kept)`, item)),
      nominationPanel._explanationView(explanation),
      h("div", {}, h("h4", {}, "Follow-up"), fields([
        ["Named owner", person(record.owner)],
        ["Next update", `${day(record.next_update)}. ${overdue(follow ? follow.next_update_overdue : undefined)}`],
        ["Staffed non-digital route", text(record.non_digital_route)],
        ["Staff-recorded acknowledgement", ack && typeof ack.reference === "string" && ack.reference.trim()
          ? `${ack.reference}. Delivery unverified: this system has not confirmed it reached anyone.`
          : "Not recorded. Delivery unverified."],
        ["Identity status", unknown(record.identity_status)],
        ["Support needs", unknown(record.support_needs)],
        ["Risk flags", unknown(record.risk_flags)],
        ["Missing from this record", missing ? (missing.length ? missing.join(", ") : "Nothing listed") : "Unknown"],
        ["Review owner", unknown(follow && follow.review_owner)],
      ]),
      h("p", { class: "muted" }, `This view does not infer: ${follow && Array.isArray(follow.not_inferred) && follow.not_inferred.length
        ? follow.not_inferred.join(", ") : "Unknown"}.`)),
      h("div", {}, h("h4", {}, "Human review"),
        follow && follow.re_review_pending ? h("p", {}, "Correction awaiting human re-review.") : null,
        reviews.length ? reviews.map((review) => h("div", {},
          h("p", {}, h("strong", {}, reviewState(review, record))),
          fields([
            ["Outcome recorded", text(review.outcome)],
            ["Reviewer reasons", text(review.rationale)],
            ["Evidence considered", text(review.evidence_ref)],
            ["Corrections seen (versions)", Array.isArray(review.competing_evidence_versions) && review.competing_evidence_versions.length
              ? review.competing_evidence_versions.join(", ") : "None recorded"],
            ["Reviewer", person(review.reviewer)],
            ["Reviewed at", stamp(review.at)],
          ]))) : h("p", {}, "No human review recorded."),
        h("p", { class: "muted" }, "A recorded review is a staff record, not an approval or an eligibility decision.")),
      ackForm,
      corrForm);
  };
  return h("section", { id: "nominations", class: "card nominations", "aria-labelledby": "nominations-title" },
    h("h2", { id: "nominations-title" }, "Nominations and self-referrals"),
    h("p", {}, interactive
      ? "Record supplied digital or staff-recorded non-digital acknowledgements and competing corrections. Urgent hazards use the hazard reporting route immediately. A named person owns every review and response."
      : "Read only. This view shows what was supplied and recorded. It does not contact a resident, decide eligibility, change priority or assign an owner."),
    records.length ? records.map(card) : h("p", {}, "No nomination or self-referral is recorded for this home."));
}

nominationPanel._explanationView = function (expl, heading = "How decisions, sources and AI apply") {
  if (!expl || typeof expl !== "object" || expl.permitted !== true) return null;
  const clean = (val) => (typeof val === "string" && val.trim() ? val : "Unknown");
  const listText = (arr, sep) => {
    const items = Array.isArray(arr) ? arr.filter((item) => typeof item === "string" && item.trim()) : [];
    return items.length ? items.join(sep) : "Unknown";
  };
  const row = (label, val) => h("div", {}, h("dt", {}, label), h("dd", {}, val));
  return h("div", { class: "plain-language-explanation" },
    h("h4", {}, heading),
    h("dl", {}, [
      row("Human decision owner", clean(expl.human_decision_owner)),
      row("AI involvement", clean(expl.ai_involvement_explanation)),
      row("Sources recorded", listText(expl.sources, "; ")),
      row("Policy reasons", listText(expl.policy_reasons, " ")),
      row("Uncertainty and unverified items", clean(expl.uncertainty_note)),
    ]));
};

nominationPanel._routeForm = function ({
  caseId, key, title, submitLabel, resetLabel, fields, build, refresh,
  actionWord = "challenge", confirmSubmit = null,
}) {
  const session = typeof caseSession !== "undefined" ? caseSession : null;
  const status = h("p", { id: `${key}-feedback`, role: "status", "aria-live": "polite", tabindex: -1 });
  if (!status.id) status.id = `${key}-feedback`;
  const inputs = fields.map((spec) => {
    const [name, label, options, config = {}] = spec;
    const attrs = { id: `${key}-${name}`, name, autocomplete: "off", "aria-describedby": status.id, ...(config.attrs || {}) };
    let input;
    if (options) {
      input = h("select", attrs, options.map((option) => {
        const [val, optionLabel] = Array.isArray(option) ? option : [option, option];
        return h("option", { value: val, ...(config.initial === val ? { selected: true } : {}) }, optionLabel);
      }));
    } else if (config.multiline) {
      input = h("textarea", { ...attrs, maxlength: config.maxlength || 4000 }, config.initial || "");
    } else {
      input = h("input", { ...attrs, type: name === "next_update" ? "date" : "text", maxlength: config.maxlength || 300, ...(config.initial ? { value: config.initial } : {}) });
    }
    if (config.initial !== undefined && "value" in input) input.value = config.initial;
    const labelNode = h("label", { for: attrs.id }, label);
    return { name, label, labelNode, input, isSelect: Boolean(options), requiredWhen: config.requiredWhen || null, showWhen: config.showWhen || null };
  });
  const currentValues = () => Object.fromEntries(inputs.map(({ name, input }) => [name, input.value || ""]));
  const setHidden = (node, flag) => {
    if ("hidden" in node) node.hidden = flag;
    else if (node && node.attrs) node.attrs.hidden = flag;
  };
  const syncVisibility = () => {
    const vals = currentValues();
    for (const entry of inputs) {
      if (!entry.showWhen) continue;
      const visible = Boolean(entry.showWhen(vals));
      setHidden(entry.labelNode, !visible);
      setHidden(entry.input, !visible);
      if (!visible && typeof entry.input.removeAttribute === "function") entry.input.removeAttribute("aria-invalid");
    }
  };
  let mutation = { pending: false, message: "", recordedForm: null, checkHistory: false, focus: false, update: () => {} };
  for (const { input, isSelect } of inputs) {
    if (typeof input.addEventListener === "function") {
      const clearInvalid = () => {
        input.removeAttribute("aria-invalid");
        syncVisibility();
        if (!mutation.pending && !session?.historyBarrier) mutation.message = "";
        mutation.update();
      };
      input.addEventListener("input", clearInvalid);
      if (isSelect) input.addEventListener("change", clearInvalid);
    }
  }
  syncVisibility();
  const button = h("button", { type: "submit" }, submitLabel || title);
  const form = h("form", {
    id: key,
    "data-challenge-case": caseId,
    novalidate: true,
    oninput: () => {
      if (form.dataset) form.dataset.unsaved = "true";
      syncVisibility();
    },
    onreset: (event) => {
      if (typeof window !== "undefined" && typeof window.confirm === "function"
          && !window.confirm(`Discard only this unsaved ${actionWord} draft?`)) {
        event.preventDefault();
        return;
      }
      if (form.dataset) delete form.dataset.unsaved;
      inputs.forEach(({ input }) => {
        if (typeof input.removeAttribute === "function") input.removeAttribute("aria-invalid");
      });
      syncVisibility();
      if (!mutation.pending && !session?.historyBarrier) {
        mutation.message = "";
        mutation.recordedForm = null;
      }
      mutation.update();
    },
    onsubmit: async (event) => {
      event.preventDefault();
      if (button.disabled || session?.historyBarrier) { mutation.update(); return; }
      const vals = currentValues();
      for (const { input, label, requiredWhen, showWhen } of inputs) {
        if (typeof input.removeAttribute === "function") input.removeAttribute("aria-invalid");
        if (showWhen && !showWhen(vals)) continue;
        const mustHave = requiredWhen ? requiredWhen(vals) : true;
        const valid = input.validity ? input.validity.valid : true;
        if ((mustHave && !String(input.value || "").trim()) || !valid) {
          input.setAttribute("aria-invalid", "true");
          status.textContent = actionWord === "challenge" ? `Enter ${label.toLowerCase()} before recording this challenge.` : `Enter ${label.toLowerCase()} before recording this ${actionWord}.`;
          input.focus();
          return;
        }
      }
      const body = currentValues();
      if (confirmSubmit && !confirmSubmit(body)) return;
      mutation.pending = true;
      mutation.update();
      let dispatched = false;
      const dispatchSignal = typeof routeController !== "undefined" && routeController ? routeController.signal : null;
      try {
        const payload = build(body);
        dispatched = true;
        await api(`/api/cases/${encodeURIComponent(caseId)}/resident`, payload, new AbortController().signal);
        const latest = currentValues();
        const changed = inputs.some(({ name }) => latest[name] !== body[name]);
        mutation.recordedForm = changed ? form : null;
        if (changed) {
          if (form.dataset) form.dataset.unsaved = "true";
          mutation.message = typeof panelOwned === "function"
            ? panelOwned("Only the submitted values were recorded. Your later edits remain an unsaved draft; they were not submitted. Check the history before another action.", "the person recording the evidence", "check the case history, then submit your later edits again if they are still needed")
            : "Only the submitted values were recorded.";
        } else if (form.dataset) {
          delete form.dataset.unsaved;
        }
        if (dispatchSignal && dispatchSignal.aborted) return;
        const result = await refresh(async () => {});
        mutation.checkHistory = result === "check-history";
        if (mutation.checkHistory) mutation.message = typeof panelOwned === "function"
          ? panelOwned("The evidence was recorded, but case history could not be reloaded. Reload and check the history before another action. Your unsubmitted edits are retained.", PANEL_SUPPORT, "reload and check the case history before another action")
          : "Reload and check the case history before another action.";
        else if (!changed) mutation.message = "Supplied evidence recorded.";
      } catch (error) {
        const checkHistory = dispatched && typeof mutationNeedsHistory === "function" && mutationNeedsHistory(error);
        if (checkHistory && typeof requireCaseHistory === "function") requireCaseHistory(session);
        mutation.checkHistory = checkHistory;
        mutation.message = checkHistory
          ? panelOwned("Confirmation is unavailable. Reload and check the history before recording another action.", PANEL_SUPPORT, "reload and check the case history before recording another action")
          : panelOwned(error.message, PANEL_SUPPORT, "correct the entries or refresh, then try again", error.status);
        mutation.focus = true;
      } finally {
        mutation.pending = false;
        mutation.update();
      }
    },
  },
  inputs.flatMap(({ labelNode, input }) => [labelNode, input]),
  status, button, h("button", { type: "reset", class: "alt" }, resetLabel || `Discard ${actionWord} draft`));
  if (typeof bindCaseMutationForm === "function" && session) {
    mutation = bindCaseMutationForm(session, key, form, button, status);
  }
  return h("details", {}, h("summary", {}, title), form);
};

function affectedChallengePanel(c, id, refresh) {
  if (!c.challenge_targets) return null;
  const targets = c.challenge_targets;
  const records = c.affected_challenges || [];
  const named = (person) => person?.name || "Unknown";
  const targetOptions = h("datalist", { id: "challenge-target-options" });
  const historyFor = (key, label, rows, render, empty, fold = false) => {
    const params = new URLSearchParams(location.hash.split("?")[1] || "");
    const lastPage = Math.max(0, Math.ceil(rows.length / 50) - 1);
    const supplied = Number(params.get(key) || 0);
    let page = Number.isSafeInteger(supplied) && supplied >= 0 ? Math.min(supplied, lastPage) : 0;
    const content = h("div", { id: `${key}-content` });
    const status = h("p", { role: "status", "aria-live": "polite", tabindex: -1 });
    const move = (delta) => {
      if (content.querySelector('form[data-unsaved="true"]')
          && !window.confirm("Discard the unsaved resolution draft on this page?")) return;
      page += delta;
      const query = new URLSearchParams(location.hash.split("?")[1] || "");
      query.set(key, String(page));
      history.replaceState(null, "", `#/case/${encodeURIComponent(id)}?${query}`);
      displayedHash = location.hash;
      caseSession?.controller?.syncLinks();
      draw();
      status.focus();
    };
    const newer = h("button", { type: "button", onclick: () => move(-1) }, `Newer ${label}`);
    const older = h("button", { type: "button", onclick: () => move(1) }, `Older ${label}`);
    const draw = () => {
      const end = Math.max(0, rows.length - page * 50);
      const start = Math.max(0, end - 50);
      const visible = rows.slice(start, end);
      content.replaceChildren(...(visible.length ? visible.map(render) : [h("p", {}, empty)]));
      if (key === "challenge-target-history") {
        targetOptions.replaceChildren(...visible.map((target) => h("option", { value: target.proposal_id })));
      }
      status.textContent = rows.length
        ? `Showing ${start + 1} to ${end} of ${rows.length} ${label}.`
        : `No ${label} recorded.`;
      newer.disabled = page === 0;
      older.disabled = page === lastPage;
    };
    draw();
    const listing = fold && rows.length
      ? h("details", { class: "history-fold" }, h("summary", {}, `Show ${label} on this page`), content) : content;
    return h("section", { id: key, "aria-label": `${label} history` }, status,
      h("div", { class: "row" }, newer, older), listing);
  };
  const formFor = (key, title, fields, build, correction = false) => nominationPanel._routeForm({
    caseId: id,
    key,
    title,
    resetLabel: "Discard challenge draft",
    actionWord: "challenge",
    refresh,
    fields: fields.map((spec) => {
      const [name, label, options, config = {}] = spec;
      const mergedConfig = name === "proposal_id"
        ? { ...config, attrs: { ...(config.attrs || {}), list: targetOptions.id, spellcheck: "false" } }
        : config;
      return [name, label, options, mergedConfig];
    }),
    build,
    confirmSubmit: correction
      ? (body) => !(body.resolution === "Correction recorded"
          && !window.confirm("Record this supplied human correction? Only suggestions and reviews that use the challenged version will need a fresh review. No works choice or safety response changes."))
      : null,
  });
  const staff = (me.staff || []).filter((person) => [
    "Resident Liaison Officer", "Retrofit Coordinator", "Retrofit Programme Manager", "Programme Support Officer"
  ].includes(person.role));
  const caseRecord = typeof c !== "undefined" && c ? c : null;
  const perms = caseRecord && caseRecord.nomination_permissions && typeof caseRecord.nomination_permissions === "object"
    ? caseRecord.nomination_permissions : null;
  const repRefs = perms && Array.isArray(perms.representative_authorities)
    ? perms.representative_authorities : [];
  return h("section", { id: "affected-challenges", class: "card" },
    h("h2", {}, "Challenge a suggestion or ask for a correction"),
    h("p", {}, "Record only what the person supplied, including digital, phone, letter or in-person requests. A person owns the response. Nothing is sent here. Ask the named officer for accessible human help without using this screen. Urgent hazard response continues separately."),
    h("p", {}, "A challenge never means consent, refusal or a sanction. It does not close another request, change priority or delay safety work. A recorded human correction makes only suggestions and reviews that used that version need a fresh review. It does not change source information or policy automatically."),
    (c.challenge_guarantees || []).length ? h("ul", { id: "challenge-guarantees", "aria-label": "What a challenge never changes" },
      c.challenge_guarantees.map((text) => h("li", {}, text))) : null,
    c.challenge_assurance && c.challenge_assurance.no_retaliation && !c.challenge_assurance.inferred_refusal && !c.challenge_assurance.hazard_response_delayed
      ? h("p", { id: "challenge-assurance", role: "note" }, `Assurance: ${c.challenge_assurance.text}`) : null,
    h("h3", {}, "Suggestion details"),
    h("p", {}, "Browse older suggestions or enter an exact recorded suggestion reference. Suggestions without a source version can still be challenged by suggestion reference."),
    historyFor("challenge-target-history", "suggestions", targets, (target) => h("details", {}, h("summary", {}, `Suggestion ${target.proposal_id}: ${target.stale ? "Needs a fresh review" : "No recorded correction"}`),
      h("p", {}, `Written by ${target.source === "ai" ? "AI" : "rules or template"}. Model: ${target.model || "Unknown"}. Prompt version: ${target.prompt_version || "Unknown"}. Source version for this case: ${target.source_version || "Unknown"}. Policy version: ${target.policy_version || "Unknown"}.`),
      h("p", {}, `Human draft decision: ${target.human_decision?.status || "Unknown"}. Recorded by ${target.human_decision?.resolved_by || "Unknown"}. ${target.review_stale ? "Historical decision only; needs a fresh review." : "Not a works, consent or safety approval."}`),
      nominationPanel._explanationView(target.plain_language_explanation, "How AI, sources and policy rules apply")),
    "No recorded priority suggestions.", true),
    targetOptions,
    targets.length ? formFor("challenge-open", "Record supplied challenge", [
      ["proposal_id", "Suggestion reference"],
      ["target_kind", "Challenged information", ["", "proposal", "source", "policy"]],
      ["channel", "Supplied challenge channel", [
        ["", ""],
        ["digital", "Digital route"],
        ["staff_recorded_non_digital", "Staff-recorded non-digital route"],
        "Digital",
        "Phone",
        "Letter",
        "In person",
      ]],
      ["assisted_channel", "Assisted non-digital medium", [
        ["", "Select assisted non-digital medium"],
        ["phone", "Phone"],
        ["paper", "Paper"],
        ["letter", "Letter"],
        ["in_person", "In person"],
      ], {
        showWhen: (v) => v.channel === "staff_recorded_non_digital",
        requiredWhen: (v) => v.channel === "staff_recorded_non_digital",
      }],
      ["raised_by", "Who raised the challenge", [
        ["Officer", "Officer"],
        ["Resident", "Resident"],
        ...(repRefs.length ? [["Representative", "Representative"]] : []),
      ], { initial: "Officer" }],
      ...(repRefs.length ? [[
        "representative_ref",
        "Confirmed representative reference",
        [["", "Select confirmed representative"], ...repRefs.map((ref) => [ref, ref])],
        {
          showWhen: (v) => v.raised_by === "Representative",
          requiredWhen: (v) => v.raised_by === "Representative",
        },
      ]] : []),
      ["source", "Supplied challenge evidence reference"], ["request", "The person's supplied request"],
      ["explanation", "Permitted plain-language explanation"], ["owner", "Named challenge owner", ["", ...staff.map((person) => person.email)]],
      ["non_digital_route", "Accessible phone, letter or in-person route"],
      ["hazard_concern", "Safety concern mentioned in this request", ["No", "Yes - route urgent safety check separately now"]],
      ["next_update", "Challenge next update date"]
    ], (body) => {
      const target = targets.find((item) => item.proposal_id === body.proposal_id);
      if (!target) throw new Error("Enter an exact recorded suggestion reference from the suggestion history.");
      const payload = {
        action: "challenge_open",
        proposal_id: body.proposal_id,
        proposal_version: target.proposal_version,
        decision_version: target.decision_version,
        target_kind: body.target_kind,
        channel: body.channel,
        source: body.source,
        request: body.request,
        explanation: body.explanation,
        owner: body.owner,
        non_digital_route: body.non_digital_route,
        next_update: body.next_update,
        raised_by: body.raised_by || "Officer",
      };
      if (body.channel === "staff_recorded_non_digital") {
        payload.assisted_channel = body.assisted_channel;
      }
      if (body.raised_by === "Representative" && body.representative_ref) {
        payload.representative_ref = body.representative_ref;
      }
      return payload;
    }) : h("p", {}, "No recorded priority suggestion for this case. Ordinary human review and complaints remain available through the named officer."),
    h("h3", {}, "Recorded challenges and resolutions"),
    historyFor("challenge-record-history", "challenges", records, (record) => h("div", {},
      h("p", {}, `${record.id}: ${record.status}. ${record.assisted_channel ? `${record.channel} (${record.assisted_channel.replaceAll("_", " ")})` : record.channel}. ${record.request}`),
      h("p", {}, `Explanation: ${record.explanation}. Owner: ${named(record.owner)}. Manual route: ${record.non_digital_route}. Next update: ${fmtDate(record.next_update)}.`),
      h("p", {}, `Challenged ${record.target.kind}: ${record.target.id}, version ${record.target.version}. Supplied reference: ${record.source}. Human draft decision at opening: ${record.human_decision?.status || "Unknown"}.`),
      nominationPanel._explanationView(record.plain_language_explanation, "How AI and human ownership apply"),
      record.resolution ? h("p", {}, `${record.resolution.outcome}: ${record.resolution.explanation}. Evidence: ${record.resolution.reference}. Recorded by ${named(record.resolution.recorded_by)}. Next update: ${fmtDate(record.resolution.next_update)}.`)
        : formFor(`challenge-resolve-${record.id}`, `Record supplied resolution for ${record.id}`, [
          ["resolution", "Supplied human resolution", ["", "Explanation recorded", "Correction recorded"]],
          ["resolution_ref", "Human resolution evidence reference"], ["explanation", "Permitted resolution explanation"],
          ["next_update", "Resolution next update date"]
        ], (body) => ({ action: "challenge_resolve", ...body, id: record.id, expected_version: record.version }), true)
    ), "No challenges recorded."));
}

function exposureNotice(x) {
  const LIMIT_STATUS_WORDS = { Held: "Paused" };
  const plainLimitText = (text) => String(text || "").replace(/\benvelope\b/gi, "investment limit");
  if (!x) return h("section", { "aria-labelledby": "exposure-h" }, h("h2", { id: "exposure-h" }, "Investment limits"),
    h("p", { role: "status" }, "Limit check unavailable. Treat acceleration as paused until a person checks the Board limits by hand. Owner: the finance lead. Next action: check the Board limits by hand and tell application support if the check stays unavailable."));
  const rows = (x.findings || []).map((f) => h("li", {}, f.state === "Unknown" ? `${plainLimitText(f.limit)}: not known` : `${plainLimitText(f.limit)}: ${f.state}, ${f.observed} of ${f.maximum}${f.unit ? " " + f.unit : ""}`));
  return h("section", { "aria-labelledby": "exposure-h" }, h("h2", { id: "exposure-h" }, "Investment limits"),
    h("p", { role: "status" }, `${x.signal}. ${LIMIT_STATUS_WORDS[x.status] || x.status}. ${plainLimitText(x.reason)}`), rows.length ? h("ul", {}, rows) : null,
    x.action ? h("p", {}, x.action) : null, h("p", { class: "muted" }, x.notice || ""));
}

async function financeQueueView() {
  let rows;
  try { rows = await api("/api/finance"); } catch (e) { if (e.name === "AbortError" || !me) return; return show(h("h1", {}, "Finance queue"), h("p", {}, panelOwned(e.message, PANEL_SUPPORT, "refresh to try again, then tell application support if it continues", e.status))); }
  let exposure = null;
  try { exposure = await api("/api/finance/exposure"); } catch (e) { if (e.name === "AbortError" || !me) return; }
  show(h("h1", {}, "Finance queue"),
    exposureNotice(exposure),
    h("p", { class: "muted" }, "Invoices with exceptions, paused payments or no check yet. A person decides each one. Nothing is paid from here."),
    h("p", {}, h("a", { class: "btn alt", href: "/api/finance.csv", download: "finance-queue.csv" }, "Download for Excel"), " The file is a read-only copy; changes in it are not imported back."),
    rows.length ? h("div", { class: "table-scroll", role: "region", tabindex: 0, "aria-label": "Invoices waiting for a decision table" },
      h("table", {}, h("caption", { class: "sr-only" }, "Invoices waiting for a decision"), h("thead", {}, h("tr", {}, ["Home", "Invoice", "Supplier", "Status", "Exceptions", "Total"].map((x) => h("th", { scope: "col" }, x)))),
        h("tbody", {}, rows.map((r) => h("tr", {}, h("th", { scope: "row" }, h("a", { href: `#/case/${encodeURIComponent(r.case_id)}` }, r.address)), h("td", {}, `${r.invoice} ${r.ref}`),
          h("td", {}, r.supplier), h("td", {}, r.on_hold ? `${r.status}, payment paused` : r.status), h("td", {}, r.exceptions), h("td", {}, money(r.total))))))) : h("p", {}, "Nothing is waiting."));
}
