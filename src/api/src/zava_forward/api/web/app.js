"use strict";
const app = document.getElementById("app");
let me = null;
const microsoftSignIn = document.body.dataset.authProvider === "trusted-proxy";
let photoUrl = null;
let photoFailed = false;
let photoServiceCheckedAt = 0;
const PHOTO_RECHECK_MS = 60000;
const PHOTO_UNAVAILABLE = "Microsoft profile photo is not available until token-store setup is complete. Your initials are shown instead and the rest of the workspace still works.";
let routeController = new AbortController();
let searchTimer = 0;
let queueOrigin = "mine";
let coordinatorOrigin = null;
let resetFocus = false;
const workspaceStatus = document.getElementById("workspace-status");
let displayedHash = location.hash || "#/";
let caseSession = null;
let disposeMapPanel = null;
let renderedContext = null;

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2),
      ["onclick", "onsubmit", "onchange"].includes(k) && typeof AsyncAction !== "undefined" && AsyncAction
        && typeof AsyncAction.handler === "function"
        ? AsyncAction.handler(v) : v);
    else if (v !== false && v != null) el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

const SUPPORT_OWNER = "Owner: application support.";
// Keeps a server message that already names an owner; otherwise adds the owner and next action.
function ownedNotice(reason, nextAction) {
  const text = String(reason || "").trim();
  if (/\bOwner:/.test(text)) return text;
  return `${text}${/[.!?]$/.test(text) ? "" : "."} ${SUPPORT_OWNER} Next action: ${nextAction}`;
}
// Names only the briefing control that is on screen in the current state.
function briefingRetryAction(painted, hidden) {
  const button = painted ? "Refresh briefing" : "Try loading briefing again";
  return hidden ? `choose Show briefing, then use ${button}` : `use ${button}`;
}
function startupRetryAction(error) {
  return error.reloadWorkspace ? "choose Reload workspace" : "choose Try again";
}
function mutationNeedsHistory(error) {
  return error.outcome === "committed" || error.outcome === "uncertain" || !error.status;
}

function requireCaseHistory(session) {
  if (session) session.historyBarrier = session.historyGeneration = {};
}

const pendingMutations = new Set();

function mutationKey(path, body) {
  return JSON.stringify([path, body.action || body.task || (path.endsWith("/draft") ? body.kind : "") || "",
    ...["id", "index", "key", "measure", "case_id", "package", "capability", "turn"]
      .map(key => body[key] ?? null)]);
}

const GENERIC_CHANGE_ERROR = "We cannot show whether this change was saved. Owner: application support. Next action: check the recorded history before repeating a change, then contact application support if it continues.";
const GENERIC_READ_ERROR = "This could not load and the cause is not known. Owner: application support. Next action: refresh to try again, then contact application support if it continues.";
let signedInBefore = false;
async function api(path, body, signal) {
  const progress = typeof AsyncAction !== "undefined"
    ? AsyncAction.feedback("Loading workspace data") : null;
  try {
  signal = signal || routeController.signal;
  const key = body === undefined ? null : mutationKey(path, body);
  if (key && pendingMutations.has(key)) {
    const error = new Error("This action is still pending. Wait for its result and check the history before trying again.");
    error.status = 409;
    throw error;
  }
  if (key) pendingMutations.add(key);
  try {
    const res = body === undefined ? await fetchReadRetrying(path, { signal }) : await (path === "/api/chat/threads" ? postThreadRetryingBusy : fetch)(path, {
      method: "POST", headers: { "Content-Type": "application/json", "X-ZF-CSRF": "1" }, body: JSON.stringify(body), signal,
    });
    const data = await res.json().catch(error => {
      if (key && (res.ok || !path.startsWith("/api/chat/"))) throw error;
      return {};
    });
    signal.throwIfAborted();
    if (res.status === 401 && path !== "/api/login") {
      // A first visit has no session to end, so its sign-in card carries no error.
      const hadSession = me !== null || signedInBefore;
      me = null; login(hadSession ? "Your session has ended. Sign in again." : "");
      const error = new Error("Your session has ended. Sign in again."); error.status = 401; throw error;
    }
    if (!res.ok) { const e = new Error(data.error || (body === undefined ? GENERIC_READ_ERROR : GENERIC_CHANGE_ERROR)); e.generic = !data.error; e.reasons = data.reasons; e.status = res.status; e.outcome = data.outcome; e.errors = data.errors; e.gateway = body === undefined && !data.error && startupFailure(res); throw e; }
    return data;
  } finally {
    if (key) pendingMutations.delete(key);
  }
  } finally { progress?.finish(); }
}

const fmtDate = (s) => {
  if (!s) return "None";
  const d = new Date(s);
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
};
const ago = (s) => {
  if (!s) return "No contact yet";
  const days = Math.floor((Date.now() - new Date(s)) / 864e5);
  return days <= 0 ? "Today" : days === 1 ? "Yesterday" : `${days} days ago`;
};
const SITE_TITLE = "Zava Forward | Zava North Homes";
const SIGN_IN_TITLE = "Sign in | Zava Forward";
const SIGN_IN_ABOUT = "Zava Forward is the staff workbench for the retrofit programme. This is a demonstration with synthetic data.";
// The tab title repeats the page heading, so a person with several tabs open can tell the screens apart.
// A status flag in the heading is not part of the name, so the title leaves it out.
const pageTitle = () => {
  const heading = app.querySelector("h1")?.cloneNode(true);
  heading?.querySelectorAll(".flag").forEach((flag) => flag.remove());
  const text = heading?.textContent.trim();
  return text ? `${text} | Zava Forward` : SITE_TITLE;
};
const show = (...nodes) => {
  const focused = document.activeElement;
  const path = (location.hash || "#/").split("?")[0];
  const sameContext = me && renderedContext?.session === me && renderedContext.path === path;
  const preserveFocus = focused?.closest(".chat-widget:not([hidden])")
    || (sameContext && focused !== document.body && focused !== document.documentElement
      && !app.contains(focused));
  app.replaceChildren(...nodes.flat().filter((n) => n && n.nodeType));
  renderedContext = { session: me, path };
  document.title = pageTitle();
  if (!preserveFocus || !focused?.isConnected) app.focus();
};

function workspaceReady() {
  document.getElementById("startup")?.remove();
  document.dispatchEvent(new Event("workspace-ready"));
}

function login(msg) {
  disposeMapPanel?.();
  workspaceReady();
  aiMode.workflow = false;
  caseSession?.controller?.dispose();
  caseSession = null;
  if (typeof employeeChat !== "undefined") employeeChat.reset(true);
  for (const id of Object.keys(fundingAi)) delete fundingAi[id];
  workspaceStatus.textContent = "";
  document.getElementById("nav").hidden = true;
  document.getElementById("account").hidden = true;
  clearPhoto();
  if (microsoftSignIn) {
    // The way in is neutral guidance; only a message about what went wrong takes the error style.
    show(h("section", { class: "card login" }, h("h1", {}, "Sign in to Zava Forward"),
      h("p", {}, SIGN_IN_ABOUT),
      h("p", {}, "Use your authorised Microsoft work account."),
      h("p", { class: "err", role: "alert" }, msg || ""),
      h("a", { class: "btn", href: "/sign-in" }, "Sign in with Microsoft"),
      h("p", {}, h("a", { href: "/" }, "Back to the welcome page"))));
    document.title = SIGN_IN_TITLE;
    return;
  }
  const email = h("input", { id: "email", type: "email", autocomplete: "username", required: true });
  const pass = h("input", { id: "pw", type: "password", autocomplete: "current-password", required: true });
  const err = h("p", { class: "err", role: "alert" }, msg || "");
  const form = h("form", { class: "card login", onsubmit: async (e) => {
    e.preventDefault();
    try { await api("/api/login", { email: email.value, password: pass.value }); await start(); }
    catch (x) { err.textContent = x.message; }
  } },
    h("h1", {}, "Sign in"),
    h("p", {}, SIGN_IN_ABOUT),
    h("label", { for: "email" }, "Work email"), email,
    h("label", { for: "pw" }, "Password"), pass, err,
    h("button", { type: "submit" }, "Sign in"),
    h("p", {}, h("a", { href: "/" }, "Back to the welcome page")));
  show(form);
  document.title = SIGN_IN_TITLE;
}

async function start() {
  const session = me;
  const refreshed = await api("/api/me");
  if (me !== session) return;
  signedInBefore = true;
  if (session && JSON.stringify(session.user) === JSON.stringify(refreshed.user)
      && JSON.stringify(session.account) === JSON.stringify(refreshed.account)) {
    Object.assign(session, refreshed);
  } else {
    if (typeof employeeChat !== "undefined") employeeChat.reset(true);
    me = refreshed;
  }
  caseSession?.controller?.dispose();
  caseSession = null;
  Object.assign(listState, defaultListState());
  queueOrigin = "mine";
  briefingBox = null;
  document.getElementById("who").textContent = `${me.user.name}, ${me.user.role}`;
  showAccount();
  const nav = document.getElementById("nav");
  nav.replaceChildren(...me.navigation.map((item) => h("a", { href: item.href }, item.label)));
  nav.hidden = false;
  workspaceReady();
  await route();
}

function clearPhoto() {
  if (photoUrl) URL.revokeObjectURL(photoUrl);
  photoUrl = null;
  const picture = document.getElementById("account-photo");
  picture.hidden = true;
  picture.removeAttribute("src");
  document.getElementById("account-initials").hidden = false;
}

function showAccount() {
  clearPhoto();
  const account = me.account || { name: me.user.name, email: "" };
  document.getElementById("account-name").textContent = account.name;
  const short = account.name.split(/\s+/)[0] || "Account";
  document.getElementById("account-short").textContent = short;
  document.querySelector("#account > summary").setAttribute("aria-label", `${short}, your account`);
  document.getElementById("account-email").textContent = account.email;
  document.getElementById("who").textContent = me.user.role;
  document.getElementById("account-initials").textContent = account.name.trim().split(/\s+/).slice(0, 2).map((n) => n[0]).join("").toUpperCase();
  document.getElementById("switch-account").hidden = !microsoftSignIn;
  document.getElementById("account-error").textContent = "";
  document.getElementById("ai-observability-entry").hidden = me.services?.assistants !== true;
  document.getElementById("account").hidden = false;
  const status = document.getElementById("photo-status");
  status.textContent = microsoftSignIn ? "Loading Microsoft profile photo..." : "Local development account";
  if (microsoftSignIn) loadPhoto(account);
}

async function loadPhoto(account) {
  const status = document.getElementById("photo-status");
  if (me?.services?.photo === false) {
    status.textContent = PHOTO_UNAVAILABLE;
    return;
  }
  photoFailed = false;
  try {
    let res = await fetchReadRetrying("/api/account/photo");
    if (res.status === 401) {
      const refresh = await fetch("/.auth/refresh");
      if (!refresh.ok) throw new Error("Microsoft photo access has expired. Sign in again.");
      res = await fetchReadRetrying("/api/account/photo");
    }
    if (res.status === 503 || res.status === 403) {
      // A predictable denial: stop asking until the next availability re-check says otherwise.
      if (me && me.account === account) {
        me.services = { ...me.services, photo: false };
        photoFailed = true;
        status.textContent = PHOTO_UNAVAILABLE;
      }
      return;
    }
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.error || "Microsoft profile photo is unavailable. The rest of the workspace still works.");
    }
    const blob = await res.blob();
    if (!me || me.account !== account) return;
    photoUrl = URL.createObjectURL(blob);
    const picture = document.getElementById("account-photo");
    picture.src = photoUrl;
    picture.hidden = false;
    document.getElementById("account-initials").hidden = true;
    status.textContent = "Microsoft profile photo";
  } catch (e) {
    if (me && me.account === account) {
      photoFailed = true;
      status.textContent = e.message;
    }
  }
}

// Re-evaluate photo availability on return to the tab, at most once a minute and without a reload.
async function recheckPhotoService() {
  if (!microsoftSignIn || !me?.account || photoUrl) return;
  if (Date.now() - photoServiceCheckedAt < PHOTO_RECHECK_MS) return;
  photoServiceCheckedAt = Date.now();
  const session = me;
  let fresh;
  try {
    const res = await fetch("/api/me");
    if (!res.ok) return;
    fresh = await res.json();
  } catch (e) {
    return;
  }
  if (me !== session || photoUrl) return;
  const was = session.services?.photo;
  session.services = { ...session.services, ...fresh.services };
  if (session.services.photo === true && (was !== true || photoFailed)) {
    document.getElementById("photo-status").textContent = "Loading Microsoft profile photo...";
    loadPhoto(session.account);
  } else if (session.services.photo === false) {
    document.getElementById("photo-status").textContent = PHOTO_UNAVAILABLE;
  }
}

document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") recheckPhotoService();
});

const STARTUP_RETRY_DELAYS = [500, 1500, 3000];
const NETWORK_RETRY_DELAYS = [400, 1200];
const MAP_AUTO_RETRY_DELAYS = [4000];
const SCRIPT_RETRY_DELAYS = [250, 500, 1500];
const STARTUP_RETRY_MESSAGE = "The service is still starting. Trying again, this can take a few seconds.";
const NETWORK_RETRY_MESSAGE = "The connection dropped. Trying again.";

// A cold start can answer the first reads with a gateway failure: 500/502/503/504 that is not our JSON error.
function startupFailure(res) {
  if (![500, 502, 503, 504].includes(res.status)) return false;
  if (!res.headers) return false;
  return !(res.headers.get("content-type") || "").includes("json");
}

const BUSY_RETRY_MESSAGE = "The service is busy saving other work. Trying again, this can take a few seconds.";
const BUSY_RETRY_MAX_MS = 5000;

// Chat thread creation is one insert and commit, so the server answers a write-lock timeout with a handled 503 that leaves nothing saved. Only a 503 carrying Retry-After is the handled busy answer; repeating the POST once is safe for that path only.
async function postThreadRetryingBusy(path, options) {
  const res = await fetch(path, options);
  if (res.status !== 503 || !(res.headers?.get("content-type") || "").includes("json")) return res;
  const seconds = Number(res.headers.get("retry-after"));
  if (!Number.isFinite(seconds) || seconds <= 0) return res;
  const delay = Math.min(seconds * 1000, BUSY_RETRY_MAX_MS);
  const previous = workspaceStatus.textContent;
  workspaceStatus.textContent = BUSY_RETRY_MESSAGE;
  try {
    await new Promise((resolve) => setTimeout(resolve, delay));
    options.signal?.throwIfAborted();
    return await fetch(path, options);
  } finally {
    if (workspaceStatus.textContent === BUSY_RETRY_MESSAGE) workspaceStatus.textContent = previous;
  }
}

async function fetchReadRetrying(path, options = {}) {
  let previous = null;
  const wait = async (message, delay) => {
    if (previous === null && workspaceStatus.textContent !== message) previous = workspaceStatus.textContent;
    workspaceStatus.textContent = message;
    await new Promise((resolve) => setTimeout(resolve, delay));
    options.signal?.throwIfAborted();
  };
  try {
    for (let attempt = 0, dropped = 0; ; attempt++) {
      let res;
      try {
        res = await fetch(path, options);
      } catch (dropped_error) {
        // A reset connection, for example from a replica leaving the pool, is safe to repeat for a read; an abort is not.
        if (options.signal?.aborted || dropped >= NETWORK_RETRY_DELAYS.length) throw dropped_error;
        await wait(NETWORK_RETRY_MESSAGE, NETWORK_RETRY_DELAYS[dropped++]);
        continue;
      }
      if (!startupFailure(res) || attempt >= STARTUP_RETRY_DELAYS.length) return res;
      await wait(STARTUP_RETRY_MESSAGE, STARTUP_RETRY_DELAYS[attempt]);
    }
  } finally {
    // Restore the status this retry replaced, whether the read succeeds, fails or is aborted.
    if (previous !== null && [STARTUP_RETRY_MESSAGE, NETWORK_RETRY_MESSAGE].includes(workspaceStatus.textContent)) workspaceStatus.textContent = previous;
  }
}

const workspaceScriptLoads = new Map();

function retryWorkspaceScript(path) {
  if (!workspaceScriptLoads.has(path)) {
    workspaceScriptLoads.set(path, (async () => {
      for (let attempt = 1; attempt <= SCRIPT_RETRY_DELAYS.length; attempt++) {
        await new Promise((resolve) => setTimeout(resolve, SCRIPT_RETRY_DELAYS[attempt - 1]));
        const outcome = await new Promise((resolve) => {
          const script = document.createElement("script");
          const finish = (result) => {
            clearTimeout(timer);
            script.onload = script.onerror = null;
            script.remove();
            resolve(result);
          };
          const timer = setTimeout(() => finish("timeout"), 5000);
          script.onload = () => finish("load");
          script.onerror = () => finish("error");
          const original = [...document.querySelectorAll("script[src]")].find(
            element => element.getAttribute("src").split("?")[0] === path);
          script.src = original ? original.getAttribute("src") : path;
          document.head.append(script);
        });
        // A timed-out or evaluated script may still install lexical declarations.
        if (outcome !== "error") break;
      }
    })());
  }
  return workspaceScriptLoads.get(path);
}

function missingWorkspaceScripts(hash, caseRoute) {
  const destination = hash.split("?")[0];
  const screensRoute = isRoleScreensDestination(destination);
  const contractor = me?.user.role === "Contractor";
  const staffCase = Boolean(me) && caseRoute && !contractor;
  const staffDestination = Boolean(me) && !contractor && !caseRoute;
  return [
    ["/async-action.js", true, typeof AsyncAction !== "undefined" && AsyncAction
      && ["handler", "run", "feedback"].every(method => typeof AsyncAction[method] === "function")],
    ["/ops.js", staffCase || (staffDestination && hash === "#/capacity") || (contractor && !caseRoute && !screensRoute), typeof qualityPanel === "function"],
    ["/panels.js", staffCase || (staffDestination && hash === "#/finance"), typeof financePanel === "function"],
    ["/assistants.js", staffCase || (staffDestination && (hash === "#/assistants" || hash === "#/ai-observability")), typeof assistantCasePanel === "function"],
    ["/chat.js", Boolean(me) && !contractor, typeof chatCasePanel === "function" && typeof employeeChat !== "undefined"],
    ["/aftercare.js", staffDestination && destination === "#/aftercare", typeof aftercareWorkspaceView === "function"],
    ["/timecapture.js", staffDestination && hash === "#/time", typeof timeView === "function"],
    ["/role-screens.js", Boolean(me) && screensRoute, typeof roleScreensView === "function"],
    ["/simulator-control.js", Boolean(me) && destination === "#/simulator", typeof simulatorControlView === "function"],
    ["/progress.js", staffDestination && ["#/progress", "#/closed"].includes(destination), typeof ProgressViews === "object"],
    ["/vendor/leaflet.js", staffDestination && (hash === "#/overview" || destination === "#/coordinator"), typeof L === "object"],
  ].filter(([, needed, loaded]) => needed && !loaded).map(([path]) => path);
}

function isRoleScreensDestination(destination) {
  const target = String(destination || "").split("?")[0];
  return target === "#/screens"
    || target === "#/role/building_safety_lead"
    || target === "#/role/repairs"
    || target === "#/role/housing_officer"
    || target === "#/role/contact_centre"
    || target === "#/role/resident_engagement"
    || target === "#/role/procurement"
    || target === "#/role/contractor"
    || target === "#/role/programme_manager"
    || target === "#/role/retrofit_coordinator";
}

async function requireWorkspaceScripts(hash, caseRoute) {
  const session = me;
  let missing = missingWorkspaceScripts(hash, caseRoute);
  if (missing.length) {
    workspaceStatus.textContent = "Loading workspace files. Please wait.";
    await Promise.all(missing.map(retryWorkspaceScript));
    if (me !== session) return;
    missing = missingWorkspaceScripts(hash, caseRoute);
  }
  if (missing.length) {
    const error = new Error(`Required workspace files did not load: ${missing.join(", ")}. Reload this page to try again. If this continues, ask application support to check these files.`);
    error.reloadWorkspace = true;
    throw error;
  }
}

function hasUnsavedChanges() {
  if (caseSession) rememberCaseFields(caseSession);
  return Boolean(document.querySelector('form[data-unsaved="true"], [data-case-dirty="true"]')
    || caseSession?.pendingFields.size);
}

async function route() {
  const session = me;
  if (!session) return;
  const nextHash = location.hash || "#/";
  if (nextHash !== displayedHash && caseSession?.controller
      && nextHash.split("?")[0] === displayedHash.split("?")[0]
      && nextHash.split("?")[0] === `#/case/${encodeURIComponent(caseSession.id)}`) {
    const before = new URLSearchParams(displayedHash.split("?")[1] || "");
    const after = new URLSearchParams(nextHash.split("?")[1] || "");
    before.delete("tab"); after.delete("tab");
    if (before.toString() === after.toString()) {
      caseSession.controller.select(new URLSearchParams(nextHash.split("?")[1] || "").get("tab"));
      displayedHash = nextHash;
      return;
    }
  }
  if (nextHash !== displayedHash && hasUnsavedChanges()) {
    if (!window.confirm("Leave this screen and discard unsaved changes?")) {
      history.replaceState(null, "", displayedHash);
      return;
    }
  }
  if (nextHash !== displayedHash) delete me.assistantQueueDrafts;
  if (nextHash.split("?")[0] !== displayedHash.split("?")[0]
      && typeof employeeChat !== "undefined") employeeChat.reset();
  displayedHash = nextHash;
  if (caseSession && nextHash.split("?")[0] !== `#/case/${encodeURIComponent(caseSession.id)}`) {
    caseSession.controller?.dispose();
    delete fundingAi[caseSession.id];
    caseSession = null;
  }
  routeController.abort();
  routeController = new AbortController();
  clearTimeout(searchTimer);
  const signal = routeController.signal;
  const hash = location.hash || "#/";
  const baseHash = hash.split("?")[0];
  const m = location.hash.match(/^#\/case\/([^?]+)(?:\?.*)?$/);
  const active = m ? (coordinatorOrigin ? "#/overview" : queueOrigin === "all" ? "#/all" : "#/") : hash.startsWith("#/coordinator") ? "#/overview" : isRoleScreensDestination(baseHash) ? "#/screens" : baseHash;
  document.querySelectorAll("#nav a").forEach((link) => {
    if (link.getAttribute("href") === active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  const destination = me.navigation.find((item) => item.href === active);
  const routeScope = hash === "#/handoff-waiting" ? "Handoff waiting times"
    : baseHash === "#/exceptions" ? "Data steward and operator exception queue"
    : baseHash === "#/import" ? "Spreadsheet check"
    : baseHash === "#/coordinator" ? "Coordinator flow"
    : baseHash.startsWith("#/building/") ? "Shared building context"
    : baseHash.startsWith("#/case-home/") ? "Versioned home case"
    : "Case workspace";
  const routeStatus = `${me.user.role}. ${destination?.scope || routeScope}.`;
  workspaceStatus.textContent = routeStatus;
  try {
  await requireWorkspaceScripts(hash, Boolean(m));
  signal.throwIfAborted();
  if (me !== session) return;
  if (typeof employeeChat !== "undefined") employeeChat.install();
  workspaceStatus.textContent = routeStatus;
  if (isRoleScreensDestination(baseHash)) return await roleScreensView();
  if (baseHash === "#/simulator") return await simulatorControlView();
  if (me.user.role === "Contractor") return await (m ? contractorCaseView(decodeURIComponent(m[1])) : contractorListView());
  if (me.services?.cases === false && hash !== "#/assistants" && hash !== "#/ai-observability" && hash !== "#/import") {
    return show(h("h1", {}, "No case work for this account"),
      h("p", { role: "status" }, "This account manages the application and has no case access. Case lists are not shown and nothing is waiting on you here. Ask a programme owner if you need case access."));
  }
  if (m) return await caseView(decodeURIComponent(m[1]));
  const homeCase = location.hash.match(/^#\/case-home\/(.+)$/);
  if (homeCase) return await homeCaseView(decodeURIComponent(homeCase[1]));
  const building = location.hash.match(/^#\/building\/(.+)$/);
  if (building) return await buildingView(decodeURIComponent(building[1]));
  if (hash === "#/handoff-waiting") return await handoffWaitingView();
  if (hash === "#/assistants") return await assistantQueueView();
  if (hash === "#/ai-observability") return await aiObservabilityView();
  if (hash === "#/time") return await timeView();
  if (hash === "#/aftercare") return await aftercareWorkspaceView();
  if (hash.split("?")[0] === "#/closed") return await ProgressViews.closed();
  if (hash.split("?")[0] === "#/progress") return await ProgressViews.dashboard();
  if (hash === "#/capacity") return await capacityView();
  if (hash === "#/import") return await importView();
  if (baseHash === "#/exceptions") return await exceptionsView();
  if (hash === "#/overview") return await overviewView();
  if (hash.split("?")[0] === "#/coordinator") return await coordinatorView();
  if (hash === "#/visits") return await visitsView();
  if (hash === "#/funding") return await fundingView();
  if (hash === "#/finance") return await financeQueueView();
  return await listView(hash === "#/all" ? "all" : "mine");
  } catch (error) {
    if (signal.aborted || me !== session) return;
    workspaceStatus.textContent = `Workspace unavailable: ${error.message}`;
    show(h("h1", {}, "Workspace unavailable"), h("p", { class: "err", role: "alert" }, error.message),
      error.reloadWorkspace
        ? h("button", { type: "button", onclick: () => location.reload() }, "Reload workspace")
        : h("button", { type: "button", onclick: route }, "Try again"),
      m && h("a", { href: queueHref() }, "Back to the list"));
  }
}

const defaultListState = () => {
  const { view, ...filters } = me.work_queues?.default || {};
  return filters;
};
const listState = {};
function queueEmptyExplanation({ view, filtered, rowsLength }) {
  if (rowsLength > 0) return null;
  if (filtered) {
    return { state: "no-match", text: "No cases match these filters. This is a search result, not a statement about scenario coverage. Reset my queue to try again." };
  }
  if (view !== "mine") return { state: "empty-all", text: "No permitted open cases are available." };
  return { state: "coverage-unknown", text: "No open cases are assigned to you. This does not mean the programme has no work. Whether a demonstration scenario exists for this perspective is unknown: no verified coverage declaration is available." };
}
const queueHref = () => coordinatorOrigin || (queueOrigin === "all" ? "#/all" : "#/");
const qs = (o) => Object.entries(o).filter(([, v]) => v).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join("&");
const isManager = () => ["Retrofit Programme Manager", "Programme Support Officer"].includes(me.user.role);
const FLAGS = [
  ["hazard", "Safety issue open", "At least one recorded safety issue has not been released. The independent safety service still owns its response."],
  ["support", "Needs extra support", "The resident's recorded support status is Yes. Missing support information remains unknown, not No."],
  ["long", "Waiting 60+ days", "The case has spent at least 60 days in its current stage. This is a review signal, not a statutory deadline."],
  ["nodecision", "No resident decision yet", "The recorded resident decision is neither Accepted nor Declined. This does not imply consent or refusal."],
  ["funding", "Funding not confirmed", "The recorded funding status is not Confirmed. This signal does not approve funding or spending."],
];

// Workflow-only mode: the person can choose rules and templates instead of AI. It is recorded with each output.
const aiMode = { workflow: false };
const modeBody = (o) => (aiMode.workflow ? { ...o, mode: "workflow" } : o);

// Sources, approval state and the review buttons shown beside every AI-drafted output.
function aiNotes(d, onDone, getText) {
  if (!d) return null;
  const kids = [];
  if (d.reason) kids.push(h("p", { class: "muted", role: "status" }, d.reason));
  if (d.verified === false || d.validated === false) kids.push(h("p", { class: "flag danger", role: "status" }, "Unverified: its sources do not match the case record. Check it before use."));
  const cites = d.citations || [];
  kids.push(h("p", { class: "muted" }, "Sources: " + (cites.join("; ") || "Not provided. Check the record before use.")));
  kids.push(h("p", { class: "muted" }, "Confidence: not provided. Confidence is not accuracy."));
  if (d.dropped_uncited) kids.push(h("p", { class: "muted" }, `${d.dropped_uncited} uncited statement(s) removed.`));
  kids.push(h("p", { class: "muted" }, d.approval === "Not reviewed"
    ? `${d.source === "ai" ? "AI suggestion, not approved" : "Template draft, not approved"}. Not an instruction. Not reviewed by a person yet.`
    : ["Accepted", "Edited", "Rejected"].includes(d.approval)
      ? `${d.approval} as a draft by a person. Not an instruction. This is not an approval, consent or safety decision.`
      : `${d.approval || "Review unavailable"}. Not reviewed by a person. Not an instruction. Request fresh evidence; ordinary case work stays available.`));
  if (d.record_id && d.approval === "Not reviewed") {
    const why = h("textarea", { id: `ai-reason-${d.record_id}`, name: "review-reason", autocomplete: "off", rows: 4, maxlength: 300 });
    const editing = !getText && typeof d.text === "string" ? h("textarea", { id: `ai-edit-${d.record_id}`, name: "edited-draft", autocomplete: "off", rows: 8 }, d.text) : null;
    const error = h("p", { id: `ai-error-${d.record_id}`, class: "field-error", role: "status" });
    const result = h("p", { role: "status" });
    const invalid = text => {
      error.textContent = text; why.setAttribute("aria-invalid", "true");
      why.setAttribute("aria-describedby", error.id);
      if (reasonBox.hidden) { error.tabIndex = -1; error.focus(); } else why.focus();
    };
    let pending = false, checkHistory = false;
    const go = (action) => async () => {
      if (pending || checkHistory || d.approval !== "Not reviewed") return;
      error.textContent = "";
      why.removeAttribute("aria-invalid");
      why.removeAttribute("aria-describedby");
      if (action !== "accept" && !why.value.trim()) { invalid("Enter a reason to edit or reject this draft."); return; }
      const reason = action === "accept" ? "" : why.value;
      const text = action === "edit" ? getText ? getText() : editing?.value : undefined;
      const sent = snapshotCaseFields([...(action === "accept" ? [] : [why]), ...(action === "edit" && editing ? [editing] : [])]);
      const buttons = [...box.querySelectorAll("button")].map(button => ({ button, disabled: button.disabled }));
      pending = true;
      meta.dataset.reviewPending = "pending";
      buttons.forEach(({ button }) => { button.disabled = true; });
      result.textContent = "Recording your review...";
      try {
        await api(`/api/ai/review/${d.record_id}/${action}`, { reason, text });
        d.approval = REVIEWED[action];
        meta.dataset.reviewState = d.approval;
        result.textContent = `${d.approval} as a draft by a person. This is not an approval, consent or safety decision. Reason: ${reason || "Not supplied"}. Recorded in the audit log.`;
        reconcileCaseSubmission(sent);
        const later = [why, editing].filter(field => field?.dataset.caseDirty);
        box.hidden = !later.length;
        if (later.length) {
          box.querySelector("legend").textContent = `Unsubmitted edits for reviewed record ${d.record_id}`;
          box.prepend(h("p", { role: "status" }, "These later edits were not submitted. Copy what you need before discarding them. This review is complete; request fresh evidence for another review."));
          reasonBox.hidden = !why.dataset.caseDirty;
          editBox.hidden = !editing?.dataset.caseDirty;
          [why, editing].filter(Boolean).forEach(field => { field.readOnly = true; });
        }
        app.dispatchEvent(new Event("ai-review-change"));
        if (onDone) onDone(action, text);
      } catch (e) {
        checkHistory = mutationNeedsHistory(e);
        if (checkHistory) meta.dataset.reviewPending = "check-history";
        if (d.approval === "Not reviewed" && !checkHistory) {
          buttons.forEach(({ button, disabled }) => { button.disabled = disabled; });
        }
        result.textContent = checkHistory
          ? `Confirmation needs checking. Reload the workspace and check the review history before another action. ${e.message}` : e.message;
      } finally {
        pending = false;
        if (!checkHistory) meta.removeAttribute("data-review-pending");
      }
    };
    const unavailable = d.stale || d.verified === false || d.validated === false;
    const editBox = h("div", { hidden: true },
      editing && h("label", { for: editing.id }, "Edited draft"), editing,
      getText && h("p", {}, "Change the draft in the text box above, then record why you changed it."));
    let selected = null, reviewChoice = null;
    const reasonBox = h("div", { hidden: true }, h("label", { for: why.id }, "Reason"), why);
    const submit = h("button", { type: "button", hidden: true, onclick: () => go(selected)() });
    const cancel = h("button", { type: "button", class: "alt", hidden: true, onclick: () => {
      selected = null; editBox.hidden = reasonBox.hidden = submit.hidden = cancel.hidden = true;
      error.textContent = ""; reviewChoice?.focus();
    } }, "Cancel review");
    const choose = (action, choice) => {
      reviewChoice = choice;
      selected = action; editBox.hidden = action !== "edit"; reasonBox.hidden = false;
      submit.hidden = cancel.hidden = false;
      submit.textContent = action === "edit" ? "Save edited draft review" : "Record rejection";
      if (action === "edit" && editing) editing.focus(); else why.focus();
    };
    const chooseEdit = h("button", { class: "alt", type: "button", disabled: unavailable || (!getText && !editing), onclick: event => choose("edit", event.currentTarget) }, "Edit this draft");
    const box = h("fieldset", {}, h("legend", {}, "Review this draft"),
      h("p", {}, "Use records only after checking them. Using a draft records your review only; it does not approve works, contact a resident or change any case."),
      error,
      unavailable && h("p", {}, "Accept unavailable: check the stale or unverified sources and request a fresh draft."),
      h("div", { class: "row review-choices" }, h("button", { class: "alt", type: "button", disabled: unavailable, onclick: go("accept") }, "Use this draft"),
        chooseEdit, h("button", { class: "alt", type: "button", onclick: event => choose("reject", event.currentTarget) }, "Do not use this draft")),
      editBox, reasonBox, h("div", { class: "row" }, submit, cancel));
    why.addEventListener("input", () => {
      why.dataset.caseDirty = "true";
      error.textContent = ""; why.removeAttribute("aria-invalid"); why.removeAttribute("aria-describedby");
    });
    editing?.addEventListener("input", () => { editing.dataset.caseDirty = "true"; });
    kids.push(box, result);
  }
  const meta = h("div", { class: "aimeta ai-suggestion", "data-record-id": d.record_id, "data-review-state": d.approval }, kids);
  return meta;
}
const REVIEWED = { accept: "Accepted", edit: "Edited", reject: "Rejected" };

function aiBox() {
  const number = new Intl.NumberFormat("en-GB");
  const box = h("section", { class: "card ai briefing" }, h("h2", {}, "Today's briefing"));
  const content = h("div", { class: "briefing-content" });
  const status = h("p", { role: "status", "aria-live": "polite", class: "briefing-status" });
  const toggle = h("select", { id: "wf-mode", name: "assistance-mode", onchange: () => load() },
    h("option", { value: "ai" }, "Allow AI suggestions"),
    h("option", { value: "workflow" }, "Use rules and templates, without AI"));
  toggle.value = aiMode.workflow ? "workflow" : "ai";
  const mode = h("div", {}, h("label", { for: "wf-mode" }, "How to prepare briefings and draft requests"), toggle,
    h("p", { class: "muted" }, "This choice applies to your briefing and draft requests until you sign out or reload. Rules and templates never call AI. Ordinary case work stays available."));
  const dismiss = h("button", { type: "button", class: "alt", onclick: () => {
    const hidden = !content.hidden; content.hidden = mode.hidden = hidden;
    dismiss.textContent = hidden ? "Show briefing" : "Hide briefing";
    status.textContent = hidden ? "Briefing hidden. No review or case record changed. Choose Show briefing to undo." : "Briefing shown.";
  } }, "Hide briefing");
  const source = (cite, caseIds) => {
    const prefix = cite.split(": ")[0];
    const id = caseIds.includes(prefix) ? prefix : caseIds.length === 1 ? caseIds[0] : null;
    return id
      ? h("a", { href: `#/case/${encodeURIComponent(id)}` }, cite) : cite;
  };
  let painted = false;
  const paint = b => {
    const ai = b.source === "ai";
    const refreshed = b.generated_at ? new Date(b.generated_at) : null;
    content.replaceChildren(h("h3", {}, b.scope_label),
      h("p", { class: "muted" }, `${number.format(b.case_count)} permitted open ${b.case_count === 1 ? "case" : "cases"}. ${number.format(b.summary_count)} included in this summary (up to 8).`),
      h("p", { class: "ai-label" }, ai ? "AI suggestion, not approved. Not an instruction." : "Summary by rules. Not an instruction."),
      h("p", {}, "Why these cases: the fixed case ranking selects the first permitted open cases, with safety first. This briefing does not change that order. Check the linked records before using the text."),
      h("dl", { class: "briefing-basis" },
        h("dt", {}, "Priority"), h("dd", {}, "Set by fixed rules, not by AI."),
        h("dt", {}, "Wording"), h("dd", {}, ai ? "Summarised by AI. Check it against the sources." : "Written by rules and templates. No AI was used."),
        h("dt", {}, "Your control"), h("dd", {}, "Open any case from the list or the sources below. Use rules and templates, without AI, to turn AI off.")),
      h("p", { class: "muted" }, "Prepared at: ", refreshed && !Number.isNaN(refreshed.valueOf())
        ? h("time", { datetime: b.generated_at }, new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "long" }).format(refreshed))
        : "Not provided. Refresh to request current records."),
      h("h3", {}, ai ? "Generated briefing and its sources" : "Rules-derived summary and its sources"),
      ai && !(b.statements || []).length
        ? h("p", { class: "err", "data-briefing-empty": "" }, "No statement named a case with a checked source, so none is listed. Choose Use rules and templates, without AI, or open a case from the list.")
        : h("ol", { class: "briefing-statements" }, (b.statements || [{ text: b.text, citations: [], unresolved: [] }]).map(statement => h("li", {},
          h("p", {}, statement.text),
          h("p", { class: "muted", "data-statement-basis": "" }, `Why listed: one of the first permitted open cases in the fixed ranking. ${ai ? "Wording by AI." : "Wording by rules."}`),
          statement.case_refs?.length ? h("p", { "data-statement-cases": "" }, statement.case_refs.length === 1 ? "Open case: " : "Open cases: ",
            statement.case_refs.flatMap((id, i) => [i ? ", " : "", h("a", { href: `#/case/${encodeURIComponent(id)}` }, id)])) : null,
          h("details", {}, h("summary", {}, `Sources used (${statement.citations.length})`),
            statement.citation_basis === "record_match" ? h("p", { class: "muted", "data-record-matched": "" }, "The AI did not cite these. They are record facts this statement repeats. A match does not show the statement is correct.") : null,
            statement.citations.length ? h("ul", {}, statement.citations.map(cite => h("li", {}, source(cite, b.source_case_ids || [])))) : h("p", {}, statement.case_refs?.length ? "The wording did not cite a checked source. Check the case record." : "No statement references were provided. Check the case record."),
            statement.matched_sources?.length && statement.citation_basis !== "record_match" ? h("div", { "data-matched-sources": "" }, h("p", { class: "muted" }, "Found in the case record, not cited by the AI. A match does not show the statement is correct."), h("ul", {}, statement.matched_sources.map(cite => h("li", {}, source(cite, b.source_case_ids || []))))) : null,
            statement.unresolved?.length ? h("p", { class: "err" }, `These references do not match the record: ${statement.unresolved.join("; ")}. Do not rely on this statement.`) : null)))),
      h("p", {}, "References show what was cited, not whether the statement is correct. Correct the draft or explain why you will not use it below. Recorded reviews cannot be undone."),
      h("div", { class: "muted", "data-briefing-feedback": "" },
        h("p", {}, "Something wrong or missing? If review controls are shown, choose Edit this draft to correct it, or Do not use this draft and give a reason. Your reason is kept in the audit log as feedback."),
        h("details", {}, h("summary", {}, "If those controls are missing"),
          h("p", {}, "If Edit this draft is unavailable, or the review is already recorded, Refresh briefing may reuse the cached draft for an unverified briefing with unchanged records. If the sources still do not match, choose Use rules and templates, without AI, or continue with ordinary case work."))),
      aiNotes(b), h("button", { type: "button", class: "alt", onclick: () => load() }, "Refresh briefing"));
    painted = true;
  };
  let sequence = 0, loading = false;
  const load = async () => {
    if (loading) return;
    if (content.querySelector("[data-review-pending]")) {
      toggle.value = aiMode.workflow ? "workflow" : "ai";
      status.textContent = "Finish the pending review first. If confirmation needs checking, reload the workspace and check review history before requesting a fresh briefing.";
      return;
    }
    if (content.querySelector('[data-case-dirty="true"]')
        && !window.confirm("Replace this briefing and discard its unsubmitted review edits? Copy anything you need first.")) {
      toggle.value = aiMode.workflow ? "workflow" : "ai";
      return;
    }
    aiMode.workflow = toggle.value === "workflow";
    loading = true;
    toggle.disabled = true;
    content.inert = true;
    const own = ++sequence;
    const signal = routeController.signal;
    const cancel = () => { if (briefingBox === box) briefingBox = null; };
    signal.addEventListener("abort", cancel, { once: true });
    content.setAttribute("aria-busy", "true");
    status.replaceChildren(
      h("span", {}, "Reading case summaries..."),
      " ",
      h("span", {}, painted
        ? "Refreshing today's briefing. The current text stays visible until the new one is ready."
        : "Your case list is still available."),
    );
    try {
      const b = await api(`/api/briefing${aiMode.workflow ? "?mode=workflow" : ""}`, undefined, signal);
      if (signal.aborted || own !== sequence) return;
      paint(b); status.textContent = "Briefing ready. Check the sources, then choose how to review the draft.";
    } catch (error) {
      if (signal.aborted || own !== sequence) return;
      status.textContent = ownedNotice(`Briefing unavailable: ${error.message}`, `${briefingRetryAction(painted, content.hidden)}, then contact application support if it continues.`);
      if (!painted) {
        content.replaceChildren(h("button", { type: "button", onclick: () => load() }, "Try loading briefing again"));
      }
    } finally {
      signal.removeEventListener("abort", cancel);
      if (own === sequence) {
        content.removeAttribute("aria-busy");
        content.inert = false;
        toggle.disabled = false;
        loading = false;
      }
    }
  };
  box.append(status, dismiss, mode, content);
  load();
  return box;
}

function priorityPanel() {
  const box = h("section", { class: "card ai", "aria-label": "AI priority suggestion" });
  let pending = false, checkHistory = false;
  const rowsOf = (items, withReason) => h("ol", {}, items.map((i) => h("li", {},
    h("a", { href: `#/case/${encodeURIComponent(i.case_id)}` }, `${i.resident}, ${i.address}`), ` (rank ${i.rank})`,
    withReason && i.reason ? h("div", { class: "muted" }, i.reason, i.cites && i.cites.length ? ` Sources: ${i.cites.join("; ")}.` : "") : null)));
  const holdNote = () => h("p", { role: "status" }, "Reload the workspace and check priority review history before requesting another suggestion.");
  const paint = (rec, msg) => {
    const kids = [h("h2", {}, "Which cases first? A second opinion"),
      h("p", { class: "muted" }, "The rule-based order below is the list order. The AI suggestion, not approved, is advice only: it never changes the ranking, owners, stages or queues.")];
    if (msg) kids.push(h("p", { role: "alert" }, msg));
    if (rec && rec.release_denied) kids.push(h("p", { role: "status" }, "This suggestion's release is no longer valid. Use the ordinary case controls or request a new suggestion. The release owner must review the missing evidence."));
    if (rec?.stale) kids.push(h("p", { role: "status" }, "A supplied human correction affects this suggestion. It and any recorded draft review need a fresh review. Use ordinary case work or request a new suggestion."));
    if (!rec) {
      kids.push(checkHistory ? holdNote() : h("p", {}, h("button", { class: "alt", onclick: ask }, "Suggest my top 5")));
    } else {
      kids.push(h("div", { class: "grid" },
        h("div", {}, h("h3", {}, `Rule-based order (policy ${rec.policy_version})`), rowsOf(rec.deterministic, false)),
        h("div", {}, h("h3", {}, `Suggestion: ${rec.label}`), rowsOf(rec.items, true),
          h("p", { class: "muted" }, `${rec.source === "ai" ? "Written by AI" : `Written by rules: ${rec.fallback_reason || "AI not available"}`}. ${rec.validated === false ? "Unverified. " : ""}${rec.overlap} of ${rec.items.length} match the rule-based top ${rec.n}.`))));
      if (rec?.order_note) kids.push(h("p", { class: "flag danger", role: "status" }, rec.order_note));
      if (rec.status === "Proposed") {
        const why = h("input", { id: "pri-why", type: "text", placeholder: "Reason (needed to edit or reject)", maxlength: 300 });
        const keep = rec.items.map((i) => h("input", { type: "checkbox", checked: true, "aria-label": `Keep ${i.resident}` }));
        const reviewStatus = h("p", { role: "status", "aria-live": "polite" });
        const act = (action) => async () => {
          if (pending || checkHistory) return;
          const items = rec.items.filter((_, n) => keep[n].checked).map((i) => ({ case_id: i.case_id, reason: i.reason }));
          pending = true;
          const buttons = [...box.querySelectorAll("button")].map(button => ({ button, disabled: button.disabled }));
          buttons.forEach(({ button }) => { button.disabled = true; });
          reviewStatus.textContent = "Recording your draft review. You can keep using your case list.";
          try {
            const ack = await api(`/api/ai/priority/${rec.id}/${action}`, {
              reason: why.value, items, response: "acknowledgement",
            });
            const expected = { accept: "Accepted", edit: "Edited", reject: "Rejected" }[action];
            if (ack.id !== rec.id || ack.status !== expected || ack.recorded !== true) {
              checkHistory = true;
              throw new Error("The confirmation could not be checked. Reload the workspace and check priority review history.");
            }
            paint(null);
            const confirmed = h("p", { role: "status", "aria-live": "polite", tabindex: "-1" },
              `${ack.status} as a draft. Recorded in the audit log. This is not an approval, consent or safety decision.`);
            box.append(confirmed);
            if (box.isConnected) confirmed.focus();
          }
          catch (e) {
            checkHistory ||= mutationNeedsHistory(e);
            reviewStatus.textContent = "";
            if (!checkHistory) buttons.forEach(({ button, disabled }) => { button.disabled = disabled; });
            box.append(h("p", { role: "status" }, checkHistory
              ? `Reload the workspace and check priority review history before another action. ${e.message}` : e.message));
          } finally { pending = false; }
        };
        kids.push(h("div", { class: "row" }, h("label", { for: "pri-why" }, "Your reason"), why),
          h("div", { class: "row" }, h("span", { class: "muted" }, "To edit, untick cases to drop:"), rec.items.map((i, n) => h("label", {}, keep[n], ` ${i.resident}`))),
          reviewStatus,
          h("div", { class: "row" }, h("button", { disabled: checkHistory || rec.actionable === false, onclick: act("accept") }, "Accept"), h("button", { class: "alt", disabled: checkHistory || rec.actionable === false, onclick: act("edit") }, "Edit"),
            h("button", { class: "alt", disabled: checkHistory, onclick: act("reject") }, "Reject")));
      } else {
        kids.push(h("p", {}, `${rec.status}${rec.reason ? `: ${rec.reason}` : ""}. Recorded in the audit log.`),
          checkHistory ? holdNote() : h("p", {}, h("button", { class: "alt", onclick: ask }, "Suggest again")));
      }
    }
    box.replaceChildren(...kids);
  };
  const ask = async () => {
    if (pending || checkHistory) return;
    pending = true;
    box.setAttribute("aria-busy", "true");
    try { paint(await api("/api/ai/priority", modeBody({ n: 5 }))); }
    catch (e) { checkHistory = mutationNeedsHistory(e); paint(null, e.message); }
    finally { pending = false; box.removeAttribute("aria-busy"); }
  };
  box.append(h("p", { role: "status" }, "Loading priority suggestions..."));
  api("/api/ai/priority").then((d) => paint(d.recommendation && (d.recommendation.status === "Proposed" || d.recommendation.order_note) ? d.recommendation : null)).catch(error => {
    if (error.name !== "AbortError") paint(null, ownedNotice(`Priority suggestions unavailable: ${error.message}`, "request a suggestion again, then contact application support if it continues."));
  });
  return box;
}

const HANDOFF_READ_ERROR = "The handoffs waiting for you could not load, so we cannot tell whether any are waiting. Owner: application support. Next action: refresh to try again, then contact application support if it continues.";
const HANDOFF_DENIED = "Your account cannot see the handoffs waiting for you, so we cannot tell whether any are waiting. Refreshing will not change this. Owner: your Retrofit Programme Manager or Programme Support Officer. Next action: ask them to check your role. Until then, ask the sender or open a case you already know, because the case list may not show every handoff waiting for you.";
const MANAGER_TARGET = "a Retrofit Programme Manager or Programme Support Officer";
// Plain-language state for an unaccepted handoff; the words carry the meaning, not colour.
function handoffAttention(hd, now = Date.now()) {
  const waited = Number.isFinite(Date.parse(hd.offered_at)) ? Math.max(0, Math.round((now - Date.parse(hd.offered_at)) / 36e5)) : null;
  const elapsed = waited === null ? "Waiting time unknown" : `Waiting ${waited} ${waited === 1 ? "hour" : "hours"}`;
  const target = `${hd.proposed_receiver || hd.to_name || "a receiver not yet named"} (${hd.destination || hd.to_role || "role unknown"})`;
  if (hd.state === "Escalated") return `State: Escalated: unaccepted handoff. ${elapsed}. Waiting for ${target}. Escalated to ${hd.escalation_owner || "a named manager"}.`;
  const due = Date.parse(hd.due_at);
  const overdue = Number.isFinite(due) && due < now;
  return `State: Action needed. ${elapsed}. Waiting for ${target}. Due: ${hd.due_at || "no due time set"}${overdue ? " (overdue)" : ""}.${overdue ? ` Escalation target: ${MANAGER_TARGET}.` : ""}`;
}
function pendingHandoffs() {
  const box = h("section", { class: "card", "aria-label": "Handoffs waiting for you" },
    h("p", { role: "status" }, "Loading handoffs..."));
  const fail = (message) => { box.hidden = false; box.replaceChildren(h("p", { role: "alert" }, message)); };
  api("/api/handoffs").then((rows) => {
    if (!Array.isArray(rows)) return fail(HANDOFF_READ_ERROR);
    if (!rows.length) { box.hidden = true; return; }
    box.hidden = false;
    box.replaceChildren(h("h2", {}, "Handoffs waiting for you"), h("a", { class: "btn alt", href: "/api/handoffs.csv", download: "handoffs.csv" }, "Download for Excel"),
      h("p", {}, h("a", { class: "btn alt", href: "/api/handoffs/unaccepted.csv", download: "unaccepted-handoffs.csv" }, "Download handoff waiting times for Excel"),
        " This file is not the list on this card. It has every handoff you can see that has not been accepted yet, with how long each has waited. It has no resident contact details. It is a read-only copy; changes in it are not imported back. No waiting-time limit is set for the whole queue, so a handoff is marked as needing escalation only when its own due time has passed. An empty file has no column names."),
      h("ul", { class: "list" }, rows.map((x) => h("li", {},
      h("a", { href: `#/case/${encodeURIComponent(x.case_id)}` }, `${x.resident}, ${x.address}`),
      h("div", {}, handoffAttention(x)),
      h("div", { class: "muted" }, `${x.status}. Current owner: ${x.accountable_owner}; proposed receiver: ${x.proposed_receiver || "No one named yet. Next action: ask the case lead to name one"}; confirmed receiver: ${x.confirmed_receiver || "Unconfirmed"}; destination: ${x.destination || "Unknown"}; chase: ${x.chase_owner || "No one named yet. Next action: ask the case lead to name one"}.`),
      h("div", { class: "muted" }, `Urgency: ${x.urgency || "Unknown"}; due: ${x.due_at || "Unknown"}; next action: ${x.next_action || "Unknown"}. Resident update: ${x.resident_update_owner || "No one named yet. Next action: ask the case lead to name one"}, ${x.resident_update_due_at || "Unknown"}.`),
      h("div", {}, x.to_code === me.user.code ? "Open to record receipt, accept or decline." : "Open to chase, escalate or withdraw.")))));
  }).catch((e) => {
    if (e.name === "AbortError") return;
    fail(e.status === 401 ? `Could not load handoffs: ${e.message}` : e.status === 403 ? HANDOFF_DENIED : HANDOFF_READ_ERROR);
  });
  return box;
}

let briefingBox = null;
// On a case tab the source and routing lines sit in a closed details element; owner, reason, next action and clocks stay visible.
function workSummary(work, fold = false) {
  const record = [
    h("p", { class: "muted" }, `Source: ${work.source}; evidence: ${work.evidence}; version: ${work.version}; recorded: ${work.recorded_at}; recorded as of: ${work.as_of}.`),
    work.handoff && h("p", {}, `Destination: ${work.handoff.destination}; proposed receiver: ${work.handoff.proposed_receiver}; confirmed receiver: ${work.handoff.confirmed_receiver}; chase owner: ${work.handoff.chase_owner}; resident-update owner: ${work.handoff.resident_update_owner}.`),
  ];
  return h("div", { class: "work-context" },
    h("p", {}, `Current owner: ${work.owner}. Reason: ${String(work.reason).replace(/\.$/, "")}.`),
    h("p", { class: "next-action" }, `Next action: ${work.next_action}`),
    fold ? h("details", { class: "work-record" }, h("summary", {}, "Record details (source, version, dates)"), record) : record,
    (work.hazard_clocks || []).map((clock) => {
      const clockSummary = clockStatusText(clock);
      const ownerSummary = clock.named_owner
        ? ` Accountable owner: ${clock.named_owner} (${clock.owner_role || "Building Safety Liaison"}, ID ${clock.owner_id || "recorded"})${clock.unassigned ? ` [Unassigned item; escalation owner: ${clock.escalation_owner || clock.named_owner}]` : ""}.`
        : "";
      return h("p", { class: "safety-clock" },
        `${clock.clock_text || "Safety clock: elapsed time and target window not supplied."} Accountable owner: ${clock.accountable_owner || "Building Safety lead (escalation owner)"}. Safety clock in this recorded view: ${clock.elapsed_hours === null ? "Unknown" : `${clock.elapsed_hours} elapsed hours`}; awareness: ${clock.aware_at}; named follow-up owner: ${clock.owner}; service response due: ${clock.response_due_at}; resident update due: ${clock.resident_update_due_at}. ${clock.authority} owns timing. ${clock.owner_status} Service response: ${clock.response_state}; resident update: ${clock.resident_update_state}.${clockSummary}${ownerSummary}`);
    }),
    (work.safeguarding_clocks || []).map((clock) => h("p", { class: "safeguarding-clock" },
      `Safeguarding clock in this recorded view: ${clock.elapsed_hours === null ? "Unknown" : `${clock.elapsed_hours} elapsed hours`}; referred: ${clock.referred_at}; named accountable owner: ${clock.owner} (${clock.owner_role}); response due: ${clock.response_due_at}. ${clock.authority} owns timing. ${clock.owner_status} Response: ${clock.response_state}.${clockStatusText(clock)}`)));
}

// Plain wording; status is always text, never colour alone. A missing awareness time is stated, not guessed.
function clockStatusText(clock) {
  if (!clock.clock_label) return "";
  const hours = (value) => `${Math.abs(Math.round(Number(value)))} ${Math.abs(Math.round(Number(value))) === 1 ? "hour" : "hours"}`;
  const state = clock.clock_status === "fail_closed_missing_timestamp"
    ? "Time remaining unknown: the time the team became aware is not recorded. Next action: record it so the clock can run"
    : clock.clock_status === "completed"
      ? `Completed${clock.clock_deadline_utc ? `; target was ${clock.clock_deadline_utc}` : ""}`
      : clock.clock_status === "overdue"
        ? `Overdue by ${hours(clock.clock_remaining_hours)}; target was ${clock.clock_deadline_utc}`
        : `${hours(clock.clock_remaining_hours)} remaining until the target ${clock.clock_deadline_utc}`;
  return ` Clock: ${clock.clock_label}. ${state}.`;
}

function workSteps(work) {
  return h("section", { class: "card", "aria-label": "Recorded task context" },
    h("h2", {}, "Recorded task context"), workSummary(work, true),
    work.blockers.length ? h("details", {}, h("summary", {}, "Blocked steps and prerequisites"),
      h("ul", {}, work.blockers.map((step) => h("li", {},
        `${step.step} (${step.current_stop ? "current stop" : "final-check prerequisite"}): ${step.reason} Named owner: ${step.owner}. Responsible role: ${step.responsible_role}. Next action: ${step.next_action}`,
        h("p", { class: "muted" }, `Source: ${step.source}; version: ${step.version}.`))))) : h("p", {}, "No recorded blockers."),
    work.overdue.length > 0 && h("ul", {}, work.overdue.map((task) => h("li", {},
      `${task.task}: due ${task.due_at}; owner: ${task.owner}; completion: ${task.completion}.`))),
    h("details", {}, h("summary", {}, "Task sources"),
      h("p", {}, `Case ${work.case_id}; definition ${work.definition_version}; recorded as of ${work.as_of}. Missing evidence stays Unknown; freshness does not establish validity.`),
      h("ul", {}, work.evidence_freshness.map((item) => h("li", {},
        `${item.kind}: ${item.status}; record date: ${item.recorded_at}; evidence: ${item.evidence}; source: ${item.source}; version: ${item.version}.`)))));
}

const WAITING_READ_ERROR = "Handoff waiting times could not load, so we cannot tell which handoffs are waiting. Owner: application support. Next action: check again, then contact application support if it continues.";
const WAITING_DENIED = "This account cannot view handoff waiting times. Owner: a programme owner. Next action: ask a programme owner if you need access.";
function waitingRows(data) {
  const text = (v) => typeof v === "string" && v !== "";
  const textOrNull = (v) => v === null || typeof v === "string";
  if (!Array.isArray(data)) return null;
  const valid = data.every((x) => x && typeof x === "object" && text(x.case_id) && text(x.status)
    && text(x.as_of) && !Number.isNaN(Date.parse(x.as_of)) && (x.age_hours === null || Number.isFinite(x.age_hours))
    && textOrNull(x.due_at) && textOrNull(x.chase_owner) && textOrNull(x.proposed_receiver)
    && typeof x.escalated === "boolean" && typeof x.needs_escalation === "boolean"
    && Array.isArray(x.reasons) && x.reasons.every(text) && x.approved_limit_hours === null);
  return valid ? data : null;
}

const waitingTime = (s) => {
  if (s == null) return "Unknown";
  const d = new Date(s);
  return Number.isNaN(d.getTime()) ? String(s)
    : `${d.toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" })} UTC`;
};

// The server truncates timestamps to the minute, so a just-offered handoff can read slightly below zero.
const waitingHours = (n) => `${Math.max(0, n).toLocaleString("en-GB", { maximumFractionDigits: 2 })} ${n === 1 ? "hour" : "hours"}`;

async function handoffWaitingView() {
  const back = h("a", { class: "back", href: queueHref() }, "Back to the list");
  const title = h("h1", {}, "Handoff waiting times");
  show(back, title, h("p", { role: "status" }, "Loading handoff waiting times..."));
  let rows = null;
  let message = WAITING_READ_ERROR;
  try { rows = waitingRows(await api("/api/handoffs/unaccepted")); }
  catch (e) {
    if (e.name === "AbortError" || e.status === 401) return;
    if (e.status === 403) message = WAITING_DENIED;
  }
  const recheck = h("p", {}, h("button", { type: "button", class: "alt", onclick: () => handoffWaitingView() }, "Check again"));
  if (!rows) return show(back, title, h("p", { role: "alert", class: "err" }, message), recheck);
  const scope = h("section", { class: "card", "aria-label": "Scope of this screen" },
    h("p", {}, "This screen lists every handoff that has not been accepted yet and that your role can see. It is not the list called Handoffs waiting for you. It is read-only: nothing here changes a handoff."),
    h("p", {}, "No approved waiting-time limit is set for the whole queue (OD-09 is not decided). A long wait alone does not mean a handoff is late, and nothing is escalated automatically. A handoff is marked as needing escalation only when its own due time has passed. Open the case to chase, escalate or withdraw."),
    h("p", {}, "For conflicting source values, failed imports, failed model calls and stranded tasks, open the ",
      h("a", { href: "#/exceptions" }, "data steward and operator exception queue"), "."));
  if (!rows.length) return show(back, title, scope,
    h("p", { role: "status" }, "No unaccepted handoffs are visible to your role."), recheck);
  const heads = ["Case", "State", "Status", "Waiting", "Due", "Chase owner", "Proposed receiver", "Escalation"];
  const escalation = (x) => [x.escalated ? "Already escalated." : x.needs_escalation ? "Needs escalation." : "No escalation reason recorded.",
    x.reasons.length ? ` Reason: ${x.reasons.join("; ")}.` : ""].join("");
  show(back, title, scope,
    h("p", { class: "muted" }, `Recorded as of ${waitingTime(rows[0].as_of)}. Longest wait first.`),
    h("section", { class: "card", "aria-label": "Unaccepted handoffs" },
      h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "Unaccepted handoffs table" },
        h("table", {}, h("caption", { class: "sr-only" }, "Unaccepted handoffs and how long each has waited"),
          h("thead", {}, h("tr", {}, heads.map((x) => h("th", { scope: "col" }, x)))),
          h("tbody", {}, rows.map((x) => h("tr", {},
            h("th", { scope: "row" }, h("a", { href: `#/case/${encodeURIComponent(x.case_id)}` }, x.case_id)),
            h("td", {}, x.escalated ? "Escalated: unaccepted handoff" : "Action needed"),
            h("td", {}, x.status),
            h("td", {}, x.age_hours === null ? "Unknown. The offered time has no recorded timezone." : waitingHours(x.age_hours)),
            h("td", {}, waitingTime(x.due_at)),
            h("td", {}, x.chase_owner || "No one named yet. Next action: ask the case lead to name one"),
            h("td", {}, x.proposed_receiver || "No one named yet. Next action: ask the case lead to name one"),
            h("td", {}, escalation(x)))))))),
    recheck);
}

async function listView(view) {
  coordinatorOrigin = null;
  queueOrigin = view;
  const signal = routeController.signal;
  const fx = await api("/api/facets");
  if (!briefingBox) briefingBox = aiBox();
  const results = h("div", { "aria-live": "polite" });
  const title = h("h1", {}, view === "mine" ? "My cases today" : "All open cases");
  const csv = h("a", { class: "btn alt", download: "cases.csv" }, "Download for Excel");
  let seq = 0;
  let rows = [], total = 0, policy = "", cursor = null;
  const PAGE = 50;
  const render = () => {
    workspaceStatus.textContent = `Perspective: ${me.user.role}. ${view === "mine" ? "My assigned cases" : "All permitted open cases"}. ${total} ${total === 1 ? "case" : "cases"}. Workflow stage: ${listState.stage || "any"}. Search: ${listState.q || "none"}. All-cases scope: ${view === "all" ? "on (permitted cases only)" : "off (my assigned cases)"}. Workflow stage narrows this perspective's own/all scope; it never changes your role or access. Area: ${listState.area || "any"}. Wave: ${listState.wave || "any"}. Owner: ${listState.owner || "any"}. Show only: ${listState.flag || "any"}. Work queue: ${listState.queue || "any"}. Order: ${fx.sorts[listState.sort]}. Default: ${me.work_queues.version}; selection: none.`;
    results.replaceChildren(...[
      h("p", { class: "muted" }, `${total} ${total === 1 ? "case" : "cases"}${listState.sort === "urgent" ? `. Ranked by policy version ${policy}, a fixed rule order (safety first). The order is the same every time.` : ""}`),
      h("ul", { class: "list" }, rows.length ? rows.map((r) => withSpecialistView(h("li", {},
        h("a", { class: "item", href: `#/case/${encodeURIComponent(r.id)}` },
          h("div", {}, h("span", { class: "name" }, r.resident),
            r.hazard && h("span", { class: "flag danger" }, "Safety issue open"),
            r.support && h("span", { class: "flag" }, "Needs extra support"),
            h("div", {}, `${r.address}, ${r.town} ${r.postcode}`),
            h("div", { class: "status" }, r.status),
            workSummary(r.work),
            h("div", { class: "muted" }, `Queue reasons: ${r.work.queues.map((key) => me.work_queues.definitions.find((d) => d.id === key).label).join(", ") || "None under these definitions"}`),
            h("div", { class: "muted" }, `Rank ${r.rank}: ${r.reasons.slice(0, 3).join("; ")}`),
            view === "all" && h("div", { class: "muted" }, `Owner: ${r.owner}`),
            r.focus && h("dl", { class: "focus" }, r.focus.flatMap(([k, v]) => [h("dt", {}, k), h("dd", {}, /^\d{4}-\d\d-\d\d$/.test(v) ? fmtDate(v) : v)]))),
          h("div", { class: "meta" }, h("div", {}, r.stage), h("div", {}, `${r.days} days in this stage`), h("div", {}, `Last contact: ${ago(r.last_contact)}`),
            r.next_visit && h("div", {}, `Visit: ${fmtDate(r.next_visit)}`)))), r.id)) : h("li", { class: "empty" }, queueEmptyExplanation({ view, filtered: Object.entries(listState).some(([key, value]) => key !== "sort" && value), rowsLength: rows.length }).text)),
      rows.length < total ? h("p", {}, h("button", { class: "alt", onclick: () => load(true) }, `Show more (${rows.length} of ${total} shown)`)) : null].filter(Boolean));
  };
  const load = async (more) => {
    const my = ++seq;
    const paging = more && cursor ? `after=${encodeURIComponent(cursor)}` : `offset=${more ? rows.length : 0}`;
    let d;
    try { d = await api(`/api/cases?view=${view}&${qs(listState)}&limit=${PAGE}&${paging}`, undefined, signal); }
    catch (error) {
      if (signal.aborted || my !== seq || !me) return;
      workspaceStatus.textContent = ownedNotice(`Cases unavailable: ${error.message}`, "choose Try loading cases again, then contact application support if it continues.");
      results.replaceChildren(h("p", { class: "err", role: "alert" }, ownedNotice(error.message, "choose Try loading cases again, then contact application support if it continues.")),
        h("button", { onclick: () => load(false) }, "Try loading cases again"));
      return;
    }
    if (signal.aborted || my !== seq) return;
    cursor = d.next_cursor || null;
    csv.href = `/api/cases.csv?view=${view}&${qs(listState)}`;
    rows = more ? rows.concat(d.items) : d.items;
    total = d.total;
    policy = d.policy_version;
    render();
    if (resetFocus) { resetFocus = false; document.getElementById("reset-queue").focus(); }
  };
  const field = (label, key, opts) => {
    const el = h("select", { id: `f-${key}` }, h("option", { value: "" }, "Any"), opts.map(([v, t]) => h("option", { value: v }, t)));
    el.value = listState[key];
    el.addEventListener("change", AsyncAction.handler(() => { listState[key] = el.value; return load(); }));
    return [h("label", { for: `f-${key}` }, label), el];
  };
  const search = h("input", { id: "f-q", name: "q", type: "search", autocomplete: "off", placeholder: "Name, address or postcode" });
  search.value = listState.q;
  search.addEventListener("input", () => { listState.q = search.value; clearTimeout(searchTimer); searchTimer = setTimeout(() => AsyncAction.run(null, () => load(), "Finding cases", side), 250); });
  const sort = h("select", { id: "f-sort" }, Object.entries(fx.sorts).map(([k, t]) => h("option", { value: k }, t)));
  sort.value = listState.sort;
  sort.addEventListener("change", AsyncAction.handler(() => { listState.sort = sort.value; return load(); }));
  const side = h("aside", { class: "side", "aria-label": "Filters" }, h("h2", {}, "Filter"),
    h("label", { for: "f-q" }, "Find"), search,
    field("Stage", "stage", fx.stages.map((x) => [x, x])),
    field("Local authority", "area", fx.areas.map((x) => [x, x])),
    field("Wave", "wave", fx.waves.map((x) => [x, x])),
    view === "all" && field("Owner", "owner", me.staff.map((x) => [x.code, x.name])),
    field("Work queue", "queue", me.work_queues.definitions.map((d) => [d.id, d.label])),
    field("Show only", "flag", FLAGS),
    h("label", { for: "f-sort" }, "Sort by"), sort,
    h("p", {}, h("button", { id: "reset-queue", class: "alt", onclick: () => {
      clearTimeout(searchTimer);
      Object.assign(listState, defaultListState());
      resetFocus = true;
      const target = me.work_queues.default.view === "all" ? "#/all" : "#/";
      if (location.hash !== target) location.hash = target;
      else return route();
    } }, "Reset my queue")),
    h("p", { class: "muted" }, `Default ${me.work_queues.version}: returns to ${me.work_queues.default.view === "all" ? "all permitted open cases" : "your assigned cases"}, ${fx.sorts[me.work_queues.default.sort]}, first page and no case selection. No records change.`),
    h("details", {}, h("summary", {}, "Queue definitions"),
      h("p", {}, me.work_queues.status), h("p", {}, me.work_queues.clock),
      h("p", {}, "Your authenticated role determines access. Work queue, search and other filters narrow the chosen own/all scope together; they never change your role."),
      h("dl", {}, me.work_queues.definitions.flatMap((d) => [
        h("dt", {}, d.label), h("dd", {}, d.definition, d.limitation ? ` Unavailable: ${d.limitation}` : "")
      ])),
      h("h3", {}, "Show only signals"),
      h("dl", {}, FLAGS.flatMap(([, label, definition]) => [
        h("dt", {}, label), h("dd", {}, definition)
      ]))));
  show(h("div", { class: "row between" }, title, h("div", { class: "row" },
    h("a", { class: "btn alt", href: view === "mine" ? "#/all" : "#/" }, view === "mine" ? "See all cases" : "See my cases"),
    h("a", { class: "btn alt", href: "#/handoff-waiting" }, "Handoff waiting times"),
    h("a", { class: "btn alt", href: "#/import" }, "Check a spreadsheet"), csv)),
  h("div", { class: "layout" }, side, h("div", { class: "main" },
    briefingBox,
    view === "mine" && pendingHandoffs(),
    view === "mine" && priorityPanel(),
    h("h2", {}, view === "mine" ? "My open cases" : "All open cases"),
    results)));
  await load();
}

const withSpecialistView = (li, caseId) => {
  const link = specialistViewLink(caseId, "btn alt screen-case-action");
  if (link) li.append(link);
  return li;
};

async function caseView(id) {
  if (!caseSession || caseSession.id !== id) caseSession = {
    id, draftBox: h("div", { id: "resident-draft-output" }),
    documentBox: h("div", { role: "status" }), pendingFields: new Map(),
  };
  const session = caseSession;
  const sameCase = app.querySelector("[data-case-workspace]")?.dataset.caseWorkspace === id;
  const firstLoad = !sameCase;
  if (firstLoad) show(h("a", { href: queueHref() }, "Back to the list"),
    h("section", { "aria-label": "Case summary", "aria-busy": "true", class: "card" }, "Loading case (loading)"));
  const recoveryGeneration = session.historyGeneration;
  const c = await api(`/api/cases/${encodeURIComponent(id)}`);
  if (caseSession !== session) return;
  if (session.historyGeneration !== recoveryGeneration) return;
  delete session.historyBarrier;
  session.assistantRequests?.forEach((state, key) => {
    if (state === "check-history") session.assistantRequests.delete(key);
  });
  session.pendingSubmissions?.forEach((state, key) => {
    if (state === "check-history") session.pendingSubmissions.delete(key);
  });
  const savedFields = sameCase ? rememberCaseFields(session) : [];
  session.controller?.dispose();
  const assistantPanel = assistantCasePanel(id, session);
  const r = c.resident, hm = c.home;
  const openHaz = [
    ...(c.hazards || []),
    ...(c.safeguarding_items || []).filter(
      (s) => !(c.hazards || []).some((x) => x.standalone_safeguarding && x.id === s.id)
    )
  ].filter((x) => !x.released);
  const msg = h("div", { role: "status" });
  const refresh = async (fn, submitted = []) => {
    const sent = snapshotCaseFields(submitted);
    const key = sent.length ? JSON.stringify(sent.map(item => item.key)) : null;
    session.pendingSubmissions ||= new Map();
    if (session.historyBarrier || (key && session.pendingSubmissions.has(key))) {
      workspaceStatus.textContent = "This action is pending or needs a history check. Refresh before another submission.";
      return "check-history";
    }
    if (key) session.pendingSubmissions.set(key, "pending");
    let recorded = false;
    let checkHistory = false;
    try {
      await fn();
      recorded = true;
      if (caseSession !== session) return;
      reconcileCaseSubmission(sent);
      briefingBox = null; await caseView(id);
      return true;
    } catch (e) {
      if (caseSession !== session) return;
      const uncertain = !recorded && mutationNeedsHistory(e);
      checkHistory = recorded || uncertain;
      if (checkHistory) requireCaseHistory(session);
      msg.replaceChildren(h("p", { class: "err" }, recorded
        ? `Your change was recorded, but the case could not reload. Refresh the case before another action. ${e.message}`
        : uncertain ? `Confirmation is unavailable. Refresh and check the history before another action. ${e.message}` : e.message),
      ...(e.reasons || []).map((x) => h("p", {}, x)));
      if (!msg.isConnected) workspaceStatus.textContent = msg.textContent;
      return recorded || uncertain ? "check-history" : false;
    } finally {
      if (key) {
        if (checkHistory) session.pendingSubmissions.set(key, "check-history");
        else session.pendingSubmissions.delete(key);
      }
    }
  };
  const outcome = h("input", { id: "outcome", placeholder: "For example: spoke to resident, visit agreed" });
  const note = h("textarea", { id: "note", "aria-label": "Notes" });
  const channel = h("select", { "aria-label": "How you spoke" }, ["Phone", "Text message", "Email", "Visit"].map((x) => h("option", {}, x)));
  const draftBox = session.draftBox;
  const kind = async (k) => {
    try {
      const d = await api(`/api/cases/${encodeURIComponent(id)}/draft`, { kind: k });
      if (!confirmCaseDraftReplacement(draftBox)) return;
      draftBox.replaceChildren(h("p", { class: "muted" }, d.note), h("textarea", { "aria-label": "Draft message", name: "resident-template", autocomplete: "off" }, d.text));
      const tpl = draftBox.querySelector("textarea");
      tpl.value = d.text;
      draftBox.append(emailDraftControls(c, () => tpl.value));
    } catch (error) {
      draftBox.append(h("p", { class: "err", role: "alert" }, error.message));
    }
  };
  const aiRun = async (task) => {
    if (!confirmCaseDraftReplacement(draftBox)) return;
    draftBox.replaceChildren(h("p", { class: "muted" }, "Working on it..."));
    try {
      const d = await api(`/api/cases/${encodeURIComponent(id)}/ai`, modeBody({ task }));
      const ta = h("textarea", { "aria-label": "Draft", name: "resident-ai-draft", autocomplete: "off", rows: 9 });
      ta.value = d.text;
      if (!confirmCaseDraftReplacement(draftBox)) return;
      draftBox.replaceChildren(h("p", { class: "muted" }, `${d.label}. Nothing is sent. Change it as you like.`), ta, aiNotes(d, null, () => ta.value),
        task === "message" && emailDraftControls(c, () => ta.value));
      app.dispatchEvent(new Event("ai-review-change"));
    } catch (e) {
      const error = h("p", { class: "err", role: "alert" }, e.message);
      if (draftBox.querySelector('[data-case-dirty="true"]')) draftBox.append(error);
      else draftBox.replaceChildren(error);
    }
  };
  const challengeDrafts = captureChallengeDrafts(id);
  const cost = c.cost_allocation && h("section", { class: "card" }, h("h2", {}, "This home's cost allocation"),
      h("p", {}, "Recorded allocations only, not additional building costs or payment approval."),
      h("ul", {}, c.cost_allocation.map((x) => h("li", {}, `${x.shared_cost_id}: GBP ${x.amount_gbp}. Source: ${x.source}`))));
  const contact = h("section", { class: "card" }, h("h2", {}, "Contact"),
        h("div", { class: "big" }, h("a", { href: `tel:${r.phone.replace(/\s/g, "")}` }, r.phone)),
        r.email && h("div", {}, r.email),
        h("dl", {},
          h("dt", {}, "Address"), h("dd", {}, `${hm.address}, ${hm.town} ${hm.postcode}`),
          h("dt", {}, "Prefers"), h("dd", {}, r.preferred),
          h("dt", {}, "Not available"), h("dd", {}, r.unavailable || "No restrictions recorded"),
          h("dt", {}, "Support needs"), h("dd", {}, c.support_status === "Unknown" ? "Unknown" : r.adjustment === "None" ? "None recorded" : r.adjustment),
          h("dt", {}, "Support flag coverage"), h("dd", {}, c.support_coverage),
          r.priority_support === true && [h("dt", {}, "Flag"), h("dd", {}, "Needs extra support")],
          r.representative && [h("dt", {}, "Acts for them"), h("dd", {}, `${r.representative.name} (${r.representative.relationship}), ${r.representative.phone}`)],
          h("dt", {}, "Last contact"), h("dd", {}, ago(c.contacts[0] && c.contacts[0].at))));
  const progress = h("section", { class: "card" }, h("h2", {}, "Where it is up to"),
        h("dl", {},
          h("dt", {}, "Stage"), h("dd", {}, c.stage),
          h("dt", {}, "In this stage"), h("dd", {}, `${c.days_in_stage} days`),
          h("dt", {}, "Case owner"), h("dd", {}, `${c.owner}, ${c.owner_role}`),
          h("dt", {}, "Works"), h("dd", {}, c.measures),
          h("dt", {}, "Home"), h("dd", {}, `${hm.type}, built ${hm.built}, EPC ${hm.epc}, ${hm.tenure}`),
          h("dt", {}, "Historical case-wide answer (not scope consent)"), h("dd", {}, `${c.decision.status}${c.decision.by ? ` (recorded by ${c.decision.by})` : ""}`)));
  const call = h("section", { class: "card" }, h("h2", {}, "Log a call"),
      h("label", { for: "outcome" }, "What happened"), outcome,
      h("label", {}, "How you spoke", channel),
      h("label", { for: "note" }, "Notes"), note,
      h("p", {}, h("button", { onclick: () => refresh(() => api(`/api/cases/${encodeURIComponent(id)}/call`, { outcome: outcome.value, note: note.value, channel: channel.value }), [outcome, note, channel]) }, "Save")));
  const finalChecks = c.can_advance && h("section", { class: "card" }, h("h2", {}, "Final checks"),
      c.gate.length ? [h("p", {}, "This case cannot move on yet:"), h("ul", {}, c.gate.map((x) => h("li", {}, x)))] : h("p", {}, "Everything is in place."),
      h("button", { onclick: () => refresh(() => api(`/api/cases/${encodeURIComponent(id)}/advance`, {})) }, "Ready to book the installation"));
  const write = h("section", { class: "card" }, h("h2", {}, "Draft a message for review"),
      h("p", { class: "muted" }, "Draft only. Nothing is sent here. A named human must review the exact wording before any resident use. Reviewing a draft is not approval of works, resident consent or a safety decision."),
      h("div", { class: "row" }, h("button", { onclick: () => aiRun("message") }, "Draft with AI"),
        h("button", { class: "alt", onclick: () => aiRun("summary") }, "Catch me up on this case"),
        h("button", { class: "alt", onclick: () => kind("visit") }, "Plain visit template"),
        h("button", { class: "alt", onclick: () => kind("update") }, "Plain update template")), draftBox);
  const historyPanel = h("section", { class: "card" }, h("h2", {}, "History"),
      h("p", {}, "Current task context below; event-time owners and reasons in the history remain unchanged."),
      workSummary(c.work, true),
      c.contacts.length ? h("ul", { class: "tl" }, c.contacts.slice(0, 15).map((k) => h("li", {},
        h("strong", {}, `${fmtDate(k.at)} ${k.channel}: ${k.outcome}`), h("div", { class: "muted" }, `${k.by}${k.note ? `. ${k.note}` : ""}`)))) : h("p", {}, "No contact recorded yet."));
  const safety = safetyPanel(c, id, refresh);
  safety.id = "case-safety";
  if (openHaz.length) safety.classList.add("blocked");
  const returned = returnPanel(c, id, refresh);
  const signals = [
    [c.work.evidence_freshness.some(item => item.status === "Stale"), "Stale evidence"],
    [c.work.owner === "Unknown" || c.work.blockers.some(item => item.owner === "Unknown")
      || (c.work.handoff && ["Offered", "Received", "Escalated"].includes(c.work.handoff.state)), "Unclear owner"],
    [c.funding.status !== "Confirmed", "Funding not confirmed"],
    [!["Accepted", "Declined"].includes(c.decision.status), "No resident decision yet"],
    [Boolean(c.returns?.length) || c.stage === "Design being corrected", "Rework recorded"],
  ].filter(([present]) => present).map(([, label]) => label);
  const chatPanel = session.chatPanel ||= chatCasePanel(id);
  const definitions = [
    ["overview", "Overview", [c.closed && returned, workSummary(c.work, true), progress, contact, cost, finalChecks]],
    ["blockers", `Blockers and safety (${c.work.blockers.length})`, [
      h("section", { class: "card" }, h("h2", {}, "Review signals"),
        h("p", {}, "These signals do not stop unrelated work or make an approval."),
        signals.length ? h("ul", { class: "row list" }, signals.map(label => h("li", { class: "flag" }, label))) : h("p", {}, "No recorded review signals.")),
      workSteps(c.work), openHaz.length ? h("p", {}, h("a", { href: "#case-safety", onclick: event => { event.preventDefault(); safety.querySelector("h2").tabIndex = -1; safety.querySelector("h2").focus(); } }, "Review the safety actions above the journey")) : safety,
      regulatoryAlertsPanel(id), !c.closed && returned, stockPanel(c)]],
    ["survey", "Survey and assessment", [technicalPanel(c, id, refresh), documentsPanel(c, id, refresh)]],
    ["funding", "Funding", [fundingPanel(c, id, refresh, savedFields, session), financePanel(c, id, refresh), grantPanel(c, id, refresh)]],
    ["resident", "Resident", [residentPanel(c, id, refresh), nominationPanel(c, id, refresh), call, write, affectedChallengePanel(c, id, refresh)]],
    ["contractor", "Contractor and works", [h("section", { class: "card" }, h("h2", {}, "Contractor and appointments"),
      h("p", {}, `${c.contractor.name}, ${c.contractor.contact}, ${c.contractor.phone}`),
      h("p", {}, `Next visit: ${fmtDate((c.appointments.find(a => a.outcome === "Booked") || {}).date)}`),
      c.appointments.length ? h("ul", {}, c.appointments.map(a => h("li", {}, `${fmtDate(a.date)}: ${a.type}, ${a.slot}, ${a.who}. ${a.outcome}`))) : h("p", {}, "No appointments recorded. Ask the case owner to record the next visit."))]],
    ["quality", "Quality and handover", [sensorPointer(session), qualityPanel(c, id, refresh, savedFields, session), handoffPanel(c, id, refresh)]],
    ["sensors", "Home sensors", [sensorPanel(id)]],
    ["ai", "AI assistance", [assistantPanel, simulationPanel(), chatPanel,
      h("p", {}, "Resident message and summary drafts stay with the resident record.",
        h("button", { class: "alt", onclick: () => session.controller ? session.controller.select("resident", true, true) : document.getElementById("case-panel-resident").scrollIntoView() }, "Review resident drafts")),
      h("p", {}, "Funding drafts stay with the funding record.",
        h("button", { class: "alt", onclick: () => session.controller ? session.controller.select("funding", true, true) : document.getElementById("case-panel-funding").scrollIntoView() }, "Review funding drafts"))]],
    ["history", "History", [historyPanel]],
  ].map(([tab, label, nodes]) => ({ id: tab, label,
    panel: h("section", { id: `case-panel-${tab}`, class: "case-tab-panel" }, h("h2", { class: "case-section-title" }, label), nodes) }));
  const workspace = h("div", { "data-case-workspace": id }, definitions.map(tab => tab.panel), msg);
  let top = openHaz.length ? [safety] : [];
  if (typeof CaseWorkspace !== "undefined") {
    try {
      session.controller = CaseWorkspace.enhance(c, definitions, openHaz.length ? safety : null, assistantPanel, draftBox);
      workspace.prepend(session.controller.tabs);
      workspace.classList.add("case-sections");
      top = session.controller.top;
    } catch (error) {
      session.controller = null;
      workspace.querySelector(".case-tabs")?.remove();
      workspace.classList.remove("case-sections");
      definitions.forEach(tab => {
        tab.panel.hidden = false;
        ["role", "aria-labelledby", "tabindex"].forEach(name => tab.panel.removeAttribute(name));
      });
      top.push(h("p", { class: "err", role: "alert" }, `Tab navigation unavailable: ${error.message}. Case sections are listed below; ordinary work continues.`));
    }
  } else top.push(h("p", { role: "status" }, "Tab navigation unavailable. Case sections are listed below; ordinary work continues."));
  show(h("ul", { class: "case-links" },
    h("li", {}, h("a", { href: queueHref() }, "Back to the list")),
    specialistViewHref(c.id) ? h("li", {}, h("a", { href: specialistViewHref(c.id), "data-specialist-view": c.id }, "Go to specialist view")) : null,
    h("li", {}, h("a", { href: `#/case-home/${encodeURIComponent(c.id)}` }, "Versioned home case")),
    c.building_id ? h("li", {}, h("a", { href: `#/building/${encodeURIComponent(c.building_id)}` }, `Shared building context: ${c.building_id}`)) : null),
    c.building_id ? null : h("p", { class: "muted" }, "Building link not recorded; shared context is unknown."),
    h("div", { class: "row between" }, h("h1", {}, r.name,
      openHaz.length > 0 && h("span", { class: "flag danger" }, "Safety issue open")),
    h("span", { class: "muted" }, `Reference ${c.id}`)), top, workspace);
  restoreChallengeDrafts(challengeDrafts);
  restoreCaseFields([...session.pendingFields.values()]);
  restoreBoundFields(savedFields, app, "form", session);
  session.controller?.counts();
}

function caseFieldEntries(root = app, deduplicate = true) {
  const seen = new Map();
  const entries = [...root.querySelectorAll("input, textarea, select")].filter(field =>
    !field.closest("[data-challenge-case], #resident-draft-output")).map(field => {
    if (field.preservedCaseField) return { ...field.preservedCaseField, field };
    const proposal = field.closest("[data-proposal-id]");
    const prefix = proposal ? `${proposal.dataset.proposalId}:${proposal.dataset.proposalRevision}:` : "";
    const label = prefix + (field.id || `${field.closest("[id]")?.id}:${field.name || field.getAttribute("aria-label") || field.type}`);
    const index = seen.get(label) || 0;
    seen.set(label, index + 1);
    return { field, key: field.dataset.caseFieldKey || `${label}:${index}`, binding: field.caseBinding,
      proposal: proposal && { id: proposal.dataset.proposalId, revision: proposal.dataset.proposalRevision } };
  });
  if (!deduplicate) return entries;
  const byKey = new Map();
  entries.forEach(entry => {
    if (!byKey.has(entry.key) || !entry.field.preservedCaseField) byKey.set(entry.key, entry);
  });
  return [...byKey.values()];
}
function snapshotCaseFields(fields, session = caseSession) {
  const entries = new Map(caseFieldEntries(app, false).map(item => [item.field, item]));
  return fields.map(item => item.field ? item : { field: item, key: entries.get(item)?.key,
    session, value: item.value, checked: item.checked,
    files: item.files && [...item.files] });
}
function caseFieldUnchanged({ field, value, checked, files }) {
  const recovered = field.preservedCaseField;
  const selectedFiles = recovered?.fileNode?.files || field.files;
  return (recovered?.type === "checkbox" ? recovered.value : field.value) === value
    && (recovered ? recovered.checked : field.checked) === checked
    && (!files || (selectedFiles && files.length === selectedFiles.length
      && files.every((file, i) => selectedFiles[i] === file)));
}
function reconcileCaseSubmission(sent, session = caseSession) {
  const current = caseFieldEntries(app, false);
  const forms = new Set();
  sent.forEach(item => {
    const sameSession = item.session === session;
    const cached = sameSession && item.key && item.session?.pendingFields.get(item.key);
    const consumedCache = cached && cached.value === item.value && cached.checked === item.checked
      && (!cached.fileNode || caseFieldUnchanged({ ...item, field: cached.fileNode }));
    const fields = new Set([item.field, ...(sameSession && item.key
      ? current.filter(entry => entry.key === item.key).map(entry => entry.field) : [])]);
    [...fields].filter(field => caseFieldUnchanged({ ...item, field })).forEach(field => {
      const form = field.closest("form");
      if (form) forms.add(form);
      field.removeAttribute("data-case-dirty");
      if (field.preservedCaseField) field.parentElement.remove();
      else if (field.type === "checkbox") field.checked = false;
      else if (field.tagName !== "SELECT") field.value = "";
    });
    forms.forEach(form => {
      if (!form.querySelector('[data-case-dirty="true"]')) delete form.dataset.unsaved;
    });
    if (consumedCache) {
      item.session.pendingFields.delete(item.key);
    }
  });
  app.querySelectorAll("[data-case-recovery]").forEach(node => {
    if (!node.querySelector("textarea")) node.remove();
  });
}
function captureCaseFields() {
  return caseFieldEntries().filter(({ field }) => field.dataset.caseDirty)
    .map(({ field, key, proposal, binding }) => {
      const record = field.closest("[data-record-id]");
      const label = field.getAttribute("aria-label") || field.name || field.id;
      return { key, value: field.preservedCaseField?.type === "checkbox"
        ? field.preservedCaseField.value : field.value,
        checked: field.preservedCaseField?.checked ?? field.checked, proposal, binding,
        label: field.preservedCaseField?.label || `${label}${record ? ` for record ${record.dataset.recordId}` : ""}`,
        type: field.preservedCaseField?.type || field.type,
        fileNode: field.preservedCaseField?.fileNode || (field.type === "file" ? field : undefined) };
    });
}
function rememberCaseFields(session) {
  caseFieldEntries().forEach(({ key, field }) => {
    if (!field.dataset.caseDirty) session.pendingFields.delete(key);
  });
  const saved = captureCaseFields();
  saved.forEach(item => session.pendingFields.set(item.key, item));
  return [...session.pendingFields.values()];
}
const OUTLOOK_COMPOSE = "https://outlook.cloud.microsoft.com/mail/deeplink/compose";
const OUTLOOK_URL_LIMIT = 7500;
function outlookComposeUrl(to, subject, body) {
  const parts = [["to", to], ["subject", subject], ["body", body]].filter(([, v]) => v)
    .map(([k, v]) => `${k}=${encodeURIComponent(v)}`);
  return `${OUTLOOK_COMPOSE}?${parts.join("&")}`;
}
function emailDraftControls(c, getText) {
  const status = h("p", { class: "muted", role: "status", "aria-live": "polite" });
  const send = h("button", { type: "button", class: "alt", onclick: () => {
    const text = getText().trim();
    if (!text) { status.textContent = "Write or generate a draft first, then choose Send Email."; return; }
    const url = outlookComposeUrl((c.resident.email || "").trim(),
      `Zava North Homes: next steps for your home improvement works (${c.id})`, text);
    if (url.length > OUTLOOK_URL_LIMIT) {
      status.textContent = "This draft is too long for an Outlook link. Shorten it or copy it into a new email.";
      return;
    }
    window.open(url, "_blank", "noopener,noreferrer");
    status.textContent = "Outlook opened in a new window with this draft. Nothing is sent until you press Send there. If no window appeared, allow pop-ups and try again.";
  } }, "Send Email");
  return h("div", { class: "row", "data-email-draft": "" }, send, status);
}
function confirmCaseDraftReplacement(root) {
  if (root.querySelector('[data-case-dirty="true"]')
      && !window.confirm("Replace this draft and discard its unsubmitted edits? Copy anything you need first.")) return false;
  caseFieldEntries(root).forEach(({ key }) => caseSession?.pendingFields.delete(key));
  return true;
}
function restoreCaseFields(saved, root = app) {
  const fields = new Map(caseFieldEntries(root).map(({ key, field }) => [key, field]));
  saved.forEach(({ key, value, checked, fileNode }) => {
    const field = fields.get(key);
    if (field) {
      if (fileNode) {
        if (field !== fileNode) field.replaceWith(fileNode);
        return;
      }
      field.value = value; field.checked = checked; field.dataset.caseDirty = "true";
      for (let parent = field.parentElement; parent && parent.getAttribute("role") !== "tabpanel"; parent = parent.parentElement) {
        if (parent.tagName === "DETAILS") parent.open = true;
        if (parent.hasAttribute("data-proposal-edit")) parent.hidden = false;
      }
    }
  });
}
function restoreBoundFields(saved, panel, kind, session) {
  saved = [...session.pendingFields.values()];
  panel.querySelectorAll(`[data-case-recovery="${kind}"]`).forEach(node => node.remove());
  restoreCaseFields(saved, panel);
  const keys = new Set(caseFieldEntries(panel).map(({ key }) => key));
  const missing = saved.filter(item => (kind === "proposal" ? item.proposal
    : kind === "form" ? !item.proposal && !item.binding : item.binding?.kind === kind) && !keys.has(item.key));
  if (!missing.length) return;
  const recovery = h("details", { "data-case-recovery": kind }, h("summary", {}, "Unsubmitted review edits from earlier evidence"),
    h("p", { role: "status" }, "The evidence identity or version changed or is no longer available. These edits were not applied to different evidence. Copy what you need and check the current sources again."));
  missing.forEach(item => {
    const copy = h("textarea", { readonly: true, name: "earlier-draft", autocomplete: "off", "aria-label": `Earlier ${item.label}`,
      "data-case-dirty": "true" });
    copy.preservedCaseField = item;
    copy.value = item.type === "checkbox" ? String(item.checked) : item.value;
    const identity = item.proposal ? `${item.proposal.id}, revision ${item.proposal.revision}` : item.binding?.id || "Earlier form";
    recovery.append(h("div", {}, h("p", {}, `${identity}: ${item.label}`), copy));
  });
  recovery.append(h("button", { type: "button", class: "alt", onclick: () => {
    missing.forEach(item => session.pendingFields.delete(item.key));
    recovery.remove();
  } }, "Discard earlier review edits"));
  panel.append(recovery);
}
app.addEventListener("input", event => {
  if ((caseSession || event.target.closest("[data-assistant-queue]"))
      && event.target.matches("input, textarea, select")
      && !event.target.hasAttribute("data-case-navigation")
      && !event.target.closest("[data-challenge-case]")) event.target.dataset.caseDirty = "true";
});

async function homeCaseView(id) {
  const back = h("a", { class: "back", href: `#/case/${encodeURIComponent(id)}` }, "Back to the case");
  try {
    const v = await api(`/api/cases/${encodeURIComponent(id)}/home-case`);
    const l = v.links, home = v.home, b = v.building;
    const list = (items, render, none) => items == null ? h("p", {}, "Unknown: no source-backed records supplied.") :
      items.length === 0 ? h("p", {}, none) : h("ul", {}, items.map(render));
    const scope = (ids) => ids === null ? "Unknown" : ids.join(", ") || "None";
    const shared = (key, title) => h("section", {}, h("h3", {}, title),
      !b || b[key] === undefined ? h("p", {}, "Unknown: no shared building record is linked.") :
        list(b[key], (x) => h("li", {}, `${x.id}: ${x.label}`, x.status ? `. Recorded status: ${x.status}.` : "", x.case_ids !== undefined ? ` Recorded scope. Homes: ${scope(x.case_ids)}. Packages: ${scope(x.package_ids)}.` : "", ` Source: ${x.source}`), "Source records explicitly list none."));
    show(back,
      h("h1", {}, `Home case ${v.case_id}`),
      h("p", { role: "status" }, `${v.version_status}.${v.changed_since_version ? " Linked records have changed since the last version." : ""}`),
      h("p", {}, v.notice),
      h("section", { class: "card", "aria-labelledby": "hc-links" }, h("h2", { id: "hc-links" }, "Links"),
        h("dl", {},
          h("dt", {}, "Building"), h("dd", {}, l.building_id || "Not recorded"),
          h("dt", {}, "Scheme"), h("dd", {}, l.scheme_id ? `${l.scheme_id}: ${v.scheme.name || ""}` : "Unknown: not recorded"),
          h("dt", {}, "Work packages"), h("dd", {}, (l.work_packages || []).map((w) => `${w.package_id} (work order ${w.work_order_id})`).join(", ") || "None recorded"))),
      h("section", { class: "card", "aria-labelledby": "hc-home" }, h("h2", { id: "hc-home" }, "This home only: evidence, decision, cost allocation and outcome"),
        h("p", {}, `Stage: ${home.stage}. ${home.closed ? "Closed" : "Open"}. Funding confirmed: ${home.funding_confirmed ? "yes" : "no"}.`),
        h("p", {}, `Decision: ${typeof home.decision === "object" && home.decision ? (home.decision.status || "None recorded") : String(home.decision)}`),
        h("h3", {}, "Evidence documents"),
        list(home.documents, (d) => h("li", {}, `${d.name} (${d.kind})`), "None recorded."),
        h("h3", {}, "Quality outcomes"),
        list(home.quality, (q) => h("li", {}, `${q.measure}: ${q.state}`), "None recorded."),
        h("h3", {}, "Cost allocation"),
        home.cost_allocation_restricted ? h("p", {}, "Restricted to authorised Finance roles.") :
          list(home.cost_allocation, (x) => h("li", {}, `This home's share of shared cost ${x.shared_cost_id}: GBP ${x.amount_gbp}. Source: ${x.source}`), "None recorded.")),
      h("section", { class: "card", "aria-labelledby": "hc-building" }, h("h2", { id: "hc-building" }, "Shared at building level, not this home's evidence"),
        b ? h("p", {}, `${b.name || b.id}${b.version ? `, version ${b.version}` : ""}. `, h("a", { href: `#/building/${encodeURIComponent(b.id)}` }, "Open full building context")) : h("p", {}, "Building link not recorded; shared context is unknown."),
        shared("systems", "Shared systems"), shared("dependencies", "Dependencies"),
        shared("holds", "Work stopped pending review"), shared("works", "Shared works"),
        h("p", { class: "muted" }, "Recorded scopes are copied from the source records. They do not establish eligibility, approval or coverage of any home for any package."),
        h("h3", {}, "Shared building costs"),
        !b || b.costs_restricted ? h("p", {}, "Restricted to authorised Finance roles, or unknown.") :
          list(b.costs, (x) => h("li", {}, `${x.id}: GBP ${x.amount_gbp}. Source: ${x.source}`), "No shared costs recorded.")),
      h("section", { class: "card", "aria-labelledby": "hc-versions" }, h("h2", { id: "hc-versions" }, "Retained versions"),
        list(v.versions, (x) => h("li", {}, `Version ${x.version}: ${x.at || ""} ${x.reason || ""}`), "No version recorded yet.")),
      h("p", { class: "muted" }, "Recording a new version is a staff action through the API; the existing case and building screens remain the manual path."));
  } catch (e) {
    if (e.name === "AbortError" || !me) return;
    show(back, h("h1", {}, "Home case view unavailable"),
      h("p", { class: "err", role: "alert" }, `${ownedNotice(e.message, "contact application support if it continues.")} Use the case and building screens instead.`));
  }
}

async function buildingView(id) {
  try {
    const b = await api(`/api/buildings/${encodeURIComponent(id)}`);
    const category = (key, title) => h("section", { class: "card" }, h("h2", {}, title),
      b[key] == null ? h("p", {}, "Unknown: no source-backed records supplied.") :
        b[key].length === 0 ? h("p", {}, "Source records explicitly list none.") :
          h("ul", {}, b[key].map((x) => h("li", {},
            h("strong", {}, `${x.id}: ${x.label}`),
            x.status && h("p", {}, `Recorded status: ${x.status}. Owner: ${x.owner}`),
            x.case_ids !== undefined && h("p", {}, `Affected homes: ${x.case_ids === null ? "Unknown" : x.case_ids.join(", ") || "None"}. Packages: ${x.package_ids === null ? "Unknown" : x.package_ids.join(", ") || "None"}.`),
            h("p", { class: "muted" }, `Source: ${x.source}`)))));
    show(h("a", { class: "back", href: "#/" }, "Back to the list"),
      h("h1", {}, `${b.name} (${b.id})`),
      h("p", {}, `Version ${b.version}. Source: ${b.source}`),
      h("p", { role: "status" }, b.notice),
      category("systems", "Shared systems"), category("dependencies", "Dependencies"),
      category("holds", "Work stopped pending review"), category("works", "Shared works"),
      h("section", { class: "card" }, h("h2", {}, "Shared building costs"),
        b.costs_restricted ? h("p", {}, "Restricted to authorised Finance roles.") :
          b.costs === null ? h("p", {}, "Unknown: costs have not been supplied.") :
            b.costs.length === 0 ? h("p", {}, "No shared costs recorded.") :
              h("ul", {}, b.costs.map((x) => h("li", {}, `${x.id}: GBP ${x.amount_gbp}, shared work ${x.work_id}. Source: ${x.source}`))),
        h("p", {}, "Home allocations are retained on each home, not added to these shared costs. These are recorded costs, not spending or payment approval.")),
      h("section", { class: "card" }, h("h2", {}, "Linked home cases"),
        h("p", {}, "A link does not prove shared-work applicability or transfer an approval."),
        b.homes.length ? h("ul", {}, b.homes.map((c) => h("li", {},
          h("a", { href: `#/case/${encodeURIComponent(c.id)}` }, c.id),
          `: ${c.stage}; ${c.closed ? "closed" : "open"}. Review this home's own checks.`))) :
          h("p", {}, "No home links recorded.")));
  } catch (e) {
    if (e.name === "AbortError" || !me) return;
    show(h("a", { class: "back", href: "#/" }, "Back to the list"),
      h("h1", {}, "Shared building context unavailable"),
      h("p", { class: "err", role: "alert" }, ownedNotice(e.message, "go back to the list and open the case, then contact application support if it continues.")));
  }
}

const STAGES_ORDER = ["Home identified", "Checking lease", "Rescheduled", "Contacting resident", "Contact paused", "Survey being booked", "Survey booked", "Survey write-up", "Design starting", "Design in progress", "Design awaiting approval", "Design being corrected", "Waiting on other works", "Waiting for resident decision", "Resident paused works", "Funding check", "Final checks before ordering", "Waiting for block programme", "With contractor", "Install booked", "Works under way", "Handover to arrange", "Quality check", "Closing down", "Aftercare issue"];
const SAFETY_ROLES = ["Building Safety Liaison", "Retrofit Programme Manager", "Programme Support Officer"];
const HAZ_CATEGORIES = ["Damp and mould", "Structural", "Electrical", "Safeguarding", "Other"];
const HAZ_PRIORITIES = ["Emergency", "Significant", "Routine"];
const post = (id, act, body) => api(`/api/cases/${encodeURIComponent(id)}/${act}`, body);

function returnPanel(c, id, refresh) {
  const why = h("input", { id: "ret-why", type: "text", maxlength: 300, required: true });
  const source = h("input", { id: "ret-source", type: "text", maxlength: 300, required: true });
  const next = h("input", { id: "ret-next", type: "text", maxlength: 300, required: true });
  const metadata = () => ({ reason: why.value, source: source.value, next_action: next.value });
  const fields = () => [h("label", { for: "ret-source" }, "Source reference (human-recorded, not verified automatically)"), source,
    h("label", { for: "ret-next" }, "Next action"), next,
    h("p", { class: "muted" }, `Receiving owner: ${c.owner}. Return or reopen does not transfer ownership. Use a handoff for another colleague.`)];
  const history = c.returns && c.returns.length ? h("ul", { class: "tl" }, c.returns.slice(-5).reverse().map((x) => h("li", {},
    h("strong", {}, `${fmtDate(x.at)} ${x.reopened ? "Reopened" : "Returned"}: ${x.from_stage} to ${x.to_stage}`),
    h("div", { class: "muted" }, `${x.by}. ${x.reason}. Source: ${x.source || "Unknown"}; authority: ${x.initiating_authority?.role || "Unknown"}; receiving owner: ${x.receiving_owner?.name || "Unknown"}; next action: ${x.next_action || "Unknown"}.`)))) : null;
  if (c.closed) {
    if (!isManager()) return h("section", { class: "card" }, h("h2", {}, "Closed case"), h("p", {}, "This case is closed. A manager can reopen it."), history);
    return h("section", { class: "card" }, h("h2", {}, "Reopen this case"),
      h("p", { class: "muted" }, "Only a manager can reopen a closed case. Your reason is kept in the audit log."),
      h("label", { for: "ret-why" }, "Why it is being reopened"), why,
      ...fields(),
      h("p", {}, h("button", { onclick: () => refresh(() => post(id, "reopen", metadata()), [why, source, next]) }, "Reopen case")), history);
  }
  const earlier = STAGES_ORDER.slice(0, Math.max(0, STAGES_ORDER.indexOf(c.stage)));
  if (!earlier.length) return history ? h("section", { class: "card" }, h("h2", {}, "Return and reopen history"), history) : null;
  const to = h("select", { id: "ret-to" }, earlier.map((x) => h("option", { value: x, selected: x === earlier[earlier.length - 1] }, x)));
  return h("section", { class: "card" }, h("h2", {}, "Send this case back"),
    h("p", { class: "muted" }, "Use this when something earlier needs redoing. A case can only go back to an earlier stage, and the reason is kept in the audit log."),
    h("label", { for: "ret-to" }, "Back to which stage"), to,
    h("label", { for: "ret-why" }, "Why it is going back"), why,
    ...fields(),
    h("p", {}, h("button", { class: "alt", onclick: () => refresh(() => post(id, "return", { ...metadata(), to_stage: to.value }), [why, source, next, to]) }, "Send back")), history);
}

// A missing required field gets one short sentence beside it: the reason and the fix together. The hint under the field stays.
const RECORDED_MISSING = {
  source: "Say where this change came from.",
  source_version: "Enter the version or date of that source.",
  reason: "Say why you are making this change.",
};

// Without `labelled` the three record fields keep their plain labels and the browser's own required-field prompt.
// With it ({ legend, hints, extra, cancel, within }) they become labelled fields in a fieldset, each with its own message;
// `within` puts the buttons inside that fieldset instead of after it.
function recordedChangeForm(prefix, label, fields, submit, labelled) {
  const status = h("div", { role: "status", "aria-live": "polite", id: `${prefix}-status` });
  const inputs = [
    ["source", "Source reference", 200],
    ["source_version", "Source version", 100],
    ["reason", "Reason for this change", 300, "Reason"]
  ].map(([name, title, limit, short = title]) => {
    const input = h("input", { id: `${prefix}-${name}`, name, type: "text", required: true,
      maxlength: limit, autocomplete: "off", "aria-describedby": `${prefix}-help ${prefix}-status` });
    if (!labelled) return { name, input, node: h("div", {}, h("label", { for: input.id }, title), input) };
    const field = Fields.fieldBlock({ id: input.id, label: short, hint: labelled.hints[name], required: true, control: input });
    return { name, input, field, node: field.block };
  });
  const button = h("button", { type: "submit" }, label);
  const actions = labelled && h("div", { class: "handoff-actions" }, button, labelled.cancel);
  const form = h("form", { novalidate: Boolean(labelled), oninput: () => { form.dataset.unsaved = "true"; },
    onsubmit: async (e) => {
      e.preventDefault();
      if (button.disabled) return;
      if (labelled) {
        const missing = [...(labelled.extra || []), ...inputs.map(({ name, input, field }) => ({ field,
          valid: () => input.value.trim() !== "", message: RECORDED_MISSING[name] }))]
          .filter(({ field, valid }) => { field.clear(); return !valid(); });
        // Failing from the last field to the first leaves focus on the first one.
        if (missing.length) { missing.reverse().forEach(({ field, message }) => field.fail(message)); return; }
      } else {
        for (const { input } of inputs) {
          input.setCustomValidity(input.value.trim() ? "" : "Enter this change detail.");
          if (!input.reportValidity()) { input.focus(); return; }
        }
      }
      button.disabled = true;
      button.textContent = "Saving...";
      status.textContent = "Saving the recorded change...";
      let checkHistory = false;
      try {
        const sent = snapshotCaseFields([...form.querySelectorAll("input, textarea, select")]);
        const outcome = await submit(Object.fromEntries(inputs.map(({ name, input }) => [name, input.value.trim()])), sent);
        checkHistory = outcome === "check-history";
        if (outcome !== false && !checkHistory && sent.every(caseFieldUnchanged)) delete form.dataset.unsaved;
      } catch (error) {
        status.replaceChildren(h("p", { class: "err" }, error.message));
        status.setAttribute("tabindex", "-1");
        status.focus();
      } finally {
        button.disabled = checkHistory;
        button.textContent = label;
      }
    } },
  ...fields,
  ...(labelled ? [
    h("fieldset", { class: "handoff-record" }, h("legend", {}, labelled.legend),
      h("p", { id: `${prefix}-help`, class: "muted" }, "These details are kept with your name and the change. They do not approve any work."),
      ...inputs.map(({ node }) => node), labelled.within && actions),
    !labelled.within && actions
  ] : [
    h("p", { id: `${prefix}-help`, class: "muted" }, "Enter the source you checked, its version and why you are making this change. These details are kept with your name and the change. They do not approve any work."),
    ...inputs.map(({ node }) => node), button
  ]), status);
  inputs.forEach(({ input, field }) => input.addEventListener("input", () => {
    if (field) field.clear();
    else input.setCustomValidity("");
  }));
  return form;
}

window.addEventListener("beforeunload", (event) => {
  if (hasUnsavedChanges()) { event.preventDefault(); event.returnValue = ""; }
});

// ---- Hand this case to a colleague: status, the viewer's actions, who could take the case, and its history.
const HANDOFF_OPEN_STATES = ["Offered", "Received", "Escalated"];
const HANDOFF_NO_ONE = "No one named yet. Next action: ask the case lead to name one.";
const OFFER_HINTS = {
  source: "What you checked or agreed. For example: Capacity check on 14 Oct.",
  source_version: "Its version or date. For example: 1.",
  reason: "Why you are offering the case. For example: I am on leave from Monday.",
};
const ACCEPT_HINTS = {
  source: "Where the handover was agreed. For example: Programme meeting 14 Oct.",
  source_version: "The version or date of that source. For example: 1.",
  reason: "Why you are taking the case. For example: I have capacity this week.",
};

const handoffStamp = (value) => {
  const date = value ? new Date(value) : null;
  return date && !Number.isNaN(date.getTime())
    ? new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" }).format(date) : "Unknown";
};
function handoffWaiting(since, now = Date.now()) {
  const start = Date.parse(since);
  if (!Number.isFinite(start)) return "waiting time unknown";
  const hours = Math.max(0, Math.round((now - start) / 36e5));
  if (hours < 1) return "waiting less than an hour";
  return hours < 48 ? `waiting ${hours} ${hours === 1 ? "hour" : "hours"}` : `waiting ${Math.round(hours / 24)} days`;
}
// The person an offer is made to reads it as written to them, not about a third person.
const handoffToYou = (hd, viewer) => Boolean(viewer) && hd.to_code === viewer;

function handoffStatus(hd, viewer) {
  const to = hd.to_name;
  return {
    Offered: handoffToYou(hd, viewer) ? "Offered to you, waiting for your answer" : `Offered to ${to}, waiting for an answer`,
    Received: `${to} has seen the offer, not accepted yet`,
    Escalated: `Escalated to ${hd.escalation_owner || "a manager"}`,
    Accepted: `Accepted by ${to}. The handover is not complete yet.`,
    Declined: `Last offer: declined by ${to}`,
    Withdrawn: `Last offer to ${to}: withdrawn`,
    Completed: `Handover to ${to} is complete`,
  }[hd.state] || hd.status || hd.state;
}

function handoffRows(hd, c, viewer) {
  const from = hd.from_name, to = hd.to_name;
  const waiting = HANDOFF_OPEN_STATES.includes(hd.state);
  const held = (text) => Fields.heldBack(text, from, "what they want you to do");
  const detail = (text) => Fields.heldBack(text, from, "for this detail") || "Not recorded";
  const offeredBy = `${hd.offered_by}, ${handoffStamp(hd.offered_at)}`;
  const due = hd.due_at ? `${handoffStamp(hd.due_at)}${waiting && Date.parse(hd.due_at) < Date.now() ? " (overdue)" : ""}` : "Not set";
  const update = `${hd.resident_update_owner ? `${hd.resident_update_owner}.` : HANDOFF_NO_ONE}${hd.resident_update_due_at ? ` Update due ${handoffStamp(hd.resident_update_due_at)}.` : ""} No message is sent automatically.`;
  const next = hd.state === "Escalated"
    ? `${hd.escalation_owner || "A manager"}: chase ${to}, or withdraw the offer and offer the case to someone else`
    : hd.state === "Accepted" ? `${to}: record that the handover is complete` : `${to}: accept or decline`;
  const asked = [handoffToYou(hd, viewer) ? "What you are asked to do" : "What they are asked to do", hd.next_action ? held(hd.next_action) : `Not recorded. Owner: ${from}. Next action: add it in a note.`];
  const request = [asked, ["How urgent", hd.urgency || "Not set"], ["Due", due], [`Note from ${from}`, held(hd.note) || "None"]];
  const chase = [["Chase owner", hd.chase_owner || HANDOFF_NO_ONE], ["Resident update owner", update]];
  if (waiting) return [["Case stays with", `${from} until the offer is accepted`], ["Who must act next", next],
    ["Offered by", `${offeredBy} (${handoffWaiting(hd.offered_at)})`], ...request,
    ...(hd.state === "Escalated" ? [["Why it was escalated", detail(hd.answer_note)]] : []), ...chase];
  if (hd.state === "Accepted") return [["Who must act next", next], ["Offered by", offeredBy], ...request, ...chase];
  return [["Case stays with", c.owner], ["Offered by", offeredBy],
    ...(hd.state === "Declined" ? [["Reason for declining", detail(hd.answer_note)]] : []),
    ...(hd.state === "Completed" ? [["Completed action", detail(hd.completion_note)]] : [])];
}

function handoffEventText(x) {
  const kind = x.event_type || `handoff_${String(x.state || "").toLowerCase()}`;
  const answered = ["handoff_accepted", "handoff_declined", "handoff_received"].includes(kind);
  const actor = x.actor?.name || (answered ? x.to_name : x.offered_by) || "Someone";
  const to = x.to_name || "a colleague";
  return {
    handoff_offered: `${actor} offered the case to ${to}.`,
    handoff_received: `${actor} recorded receipt of the offer. The case did not move.`,
    handoff_accepted: `${actor} accepted the case from ${x.from_name}.`,
    handoff_declined: `${actor} declined the case.`,
    handoff_withdrawn: `${actor} withdrew the offer to ${to}.`,
    handoff_escalated: `${actor} escalated the offer to ${x.escalation_owner || "a manager"}.`,
    handoff_completed: `${actor} recorded that the handover is complete.`,
  }[kind] || `${actor} changed the handover: ${x.status || x.state || "unknown"}.`;
}

function handoffHistory(c) {
  const events = c.handoff_history || c.handoff_log;
  if (!events || !events.length) return [];
  return [h("h3", {}, "History of this handover"), h("ul", { class: "tl" }, events.slice(-8).reverse().map((x) => {
    const owner = x.actor?.name || x.from_name;
    const held = (value) => Fields.heldBack(value, owner, "for this detail");
    // Offers and acceptances carry a source, a version and a reason typed by a person; the other answers carry a note.
    const typed = x.reason !== undefined || !x.event_type;
    const note = { handoff_declined: ["Reason for declining", x.answer_note], handoff_escalated: ["Reason for escalating", x.answer_note],
      handoff_completed: ["Completed action", x.completion_note] }[x.event_type];
    const rows = [...(typed ? [["Source", held(x.source) || "Unknown (legacy)"], ["Source version", held(x.source_version) || "Unknown (legacy)"],
      ["Reason", held(x.reason) || "Unknown (legacy)"]] : []),
    ...(note ? [[note[0], held(note[1]) || "Not recorded"]] : []),
    ["Change number", String(x.version || "Unknown")], ["Recorded by", x.actor?.name || x.by || "Unknown"]];
    return h("li", {}, `${handoffStamp(x.at || x.answered_at)}: ${handoffEventText(x)}`,
      h("details", {}, h("summary", {}, "Record of this change"),
        h("dl", {}, rows.flatMap(([label, value]) => [h("dt", {}, label), h("dd", {}, value)]))));
  }))];
}

// A link that opens another tab of this case without reloading it, and falls back to the address when tabs are off.
const handoffTabLink = ({ id, session }, tab, text) => h("a", { href: `#/case/${encodeURIComponent(id)}?tab=${tab}`,
  onclick: (event) => {
    if (!session?.controller) return;
    event.preventDefault();
    session.controller.select(tab, true, true);
  } }, text);

// The one reason offering is not possible for this viewer, with who owns the next step. Null when offering is allowed.
function handoffNotice({ c, hd, open, accepted, canWithdraw, completes, mayOffer }) {
  if (c.closed) return { text: "This case is closed, so it cannot be offered. Owner: a manager. Next action: ask a manager to reopen it.",
    tab: "overview", link: "Go to the Overview tab" };
  if (open) return { text: canWithdraw
    ? `You cannot offer this case yet. An offer to ${hd.to_name} is waiting for an answer. Owner: ${hd.to_name} to answer, or you to withdraw it. Next action: withdraw the offer first, then offer the case to someone else.`
    : `You cannot offer this case. Only ${hd.from_name} or a manager can offer or withdraw it. Owner: ${hd.from_name}. Next action: ask ${hd.from_name} or a manager.` };
  if (accepted) return { text: completes
    ? "You cannot offer this case yet. You accepted it and the handover is not marked complete. Owner: you. Next action: record that the handover is complete."
    : `You cannot offer this case yet. ${hd.to_name} accepted it and the handover is not marked complete. Owner: ${hd.to_name}. Next action: ask ${hd.to_name} to record that the handover is complete.` };
  if (!mayOffer) return { text: `Only the case owner, ${c.owner}, or a manager can offer this case. Owner: ${c.owner}. Next action: ask ${c.owner} or a manager to offer it.` };
  return null;
}

// A small form of required fields with a native fieldset, for the answers that need only a reason or a name.
function handoffActionForm(legend, checks, label, run, primary = false) {
  checks.forEach(({ field }) => field.control.addEventListener("input", () => field.clear()));
  return h("form", { novalidate: true, onsubmit: (event) => {
    event.preventDefault();
    const missing = checks.filter(({ field, valid }) => { field.clear(); return !valid(); });
    // Failing from the last field to the first leaves focus on the first one.
    if (missing.length) { missing.reverse().forEach(({ field, message }) => field.fail(message)); return; }
    return run();
  } }, h("fieldset", { class: "handoff-record" }, h("legend", {}, legend), ...checks.map(({ field }) => field.block),
  h("div", { class: "handoff-actions" }, h("button", { type: "submit", class: primary ? "" : "alt" }, label))));
}

// The optional parts of an offer, shared by the form under each person and the form for someone not listed.
function handoffOfferDetails(ids, first, c) {
  const next = Fields.fieldBlock({ id: ids.next, name: "next_action", label: `What do you want ${first} to do?`,
    hint: "For example: agree an access date with the resident.", optional: true,
    control: h("input", { type: "text", maxlength: 300, autocomplete: "off" }) });
  const urgency = Fields.fieldBlock({ id: ids.urgency, name: "urgency", label: "How urgent", hint: "Leave it as Not set to record no urgency.",
    optional: true, control: h("select", { autocomplete: "off" }, [["", "Not set"], ["Routine", "Routine"], ["Urgent", "Urgent"]]
      .map(([value, text]) => h("option", { value }, text))) });
  const due = Fields.fieldBlock({ id: ids.due, name: "due_at", label: "Due date", hint: "A date you choose. It is not an agreed deadline.",
    optional: true, control: h("input", { type: "datetime-local", autocomplete: "off" }) });
  const note = Fields.fieldBlock({ id: ids.note, name: "note", label: `Note for ${first}`, optional: true,
    control: h("input", { type: "text", maxlength: 300, autocomplete: "off" }) });
  return {
    nodes: [next.block, h("div", { class: "field-row" }, urgency.block, due.block), note.block,
      h("p", {}, c.resident_update ? "The existing resident-update commitment is preserved." : "Record a complete resident-update commitment in the resident panel. A handoff never creates or clears it.")],
    read: () => ({ note: note.control.value, next_action: next.control.value, urgency: urgency.control.value,
      due_at: due.control.value ? new Date(due.control.value).toISOString() : null }),
  };
}

// One suggested person: their reasons and, when this viewer may offer, a button that opens that person's offer form.
function handoffOfferRow(person, index, ctx) {
  const first = person.name.split(" ")[0];
  const box = h("div", { class: "handoff-offer", hidden: true });
  const button = h("button", { type: "button", class: "alt", onclick: () => reveal() }, `Offer this case to ${person.name}`);
  const self = {
    dirty: () => [...box.querySelectorAll("input, select, textarea")].some((field) => field.dataset.caseDirty),
    close: (refocus = true) => {
      caseFieldEntries(box).forEach(({ key }) => ctx.session?.pendingFields.delete(key));
      box.replaceChildren();
      box.hidden = true;
      if (refocus) button.focus();
    },
  };
  ctx.offers.push(self);
  const prefix = `ho-offer-${index}`;
  const build = () => {
    const details = handoffOfferDetails({ next: `${prefix}-next`, urgency: `${prefix}-urgency`, due: `${prefix}-due`, note: `${prefix}-note` }, first, ctx.c);
    const cancel = h("button", { type: "button", class: "alt", onclick: () => self.close() }, "Cancel");
    box.replaceChildren(h("h4", { tabindex: "-1" }, `Offer this case to ${person.name}`),
      h("p", {}, `The case stays with ${ctx.stays} until ${first} accepts. You can withdraw the offer before then.`),
      recordedChangeForm(prefix, `Send offer to ${person.name}`, details.nodes, async (metadata, submitted) => {
        await ctx.attempt("offer-handoff", { ...metadata, handoff_version: ctx.version, to: person.email, ...details.read() },
          { text: `Offer sent to ${person.name}. The case stays with ${ctx.stays} until ${first} accepts.`, undo: true }, submitted);
      }, { legend: "Record of this change", hints: OFFER_HINTS, cancel }));
    box.hidden = false;
  };
  const reveal = () => {
    if (box.hidden) {
      ctx.offers.filter((other) => other !== self && !other.dirty()).forEach((other) => other.close(false));
      build();
    }
    box.querySelector("h4").focus();
  };
  // Typing kept across a reload of the case goes back into this person's form instead of a recovery list.
  if (ctx.canOffer && [...(ctx.session?.pendingFields.keys() || [])].some((key) => key.startsWith(`${prefix}-`))) build();
  box.addEventListener("keydown", (event) => { if (event.key === "Escape") self.close(); });
  return h("li", { class: "handoff-candidate" },
    h("div", {}, h("strong", {}, `${person.name}, ${person.role}`), h("div", { class: "muted" }, person.reasons.join(". ")),
      ctx.open && ctx.hd.to_name === person.name && h("span", { class: "flag" }, "Offer waiting for an answer")),
    ctx.canOffer && [button, box]);
}

// The offer form for someone the suggestions do not list. Nobody is preselected.
function handoffElsewhere(ctx) {
  const people = me.staff.filter((s) => s.code !== ctx.c.owner_code && s.role !== "Contractor");
  const to = h("select", { autocomplete: "off" }, [h("option", { value: "", disabled: true, selected: true }, "Choose a colleague"),
    ...people.map((s) => h("option", { value: s.email }, `${s.name} (${s.role})`))]);
  const chosen = Fields.fieldBlock({ id: "ho-to", name: "to", label: "Offer to", required: true, control: to });
  to.addEventListener("input", () => chosen.clear());
  const details = handoffOfferDetails({ next: "ho-next", urgency: "ho-urgency", due: "ho-due", note: "ho-note" }, "them", ctx.c);
  return h("details", { class: "handoff-more" }, h("summary", {}, "Offer to someone who is not listed"),
    recordedChangeForm("ho-offer", "Offer the case", [h("p", { class: "muted" }, "Offer the case. It only moves when the other person accepts."),
      chosen.block, ...details.nodes], async (metadata, submitted) => {
      const name = people.find((s) => s.email === to.value)?.name || "your colleague";
      await ctx.attempt("offer-handoff", { ...metadata, handoff_version: ctx.version, to: to.value, ...details.read() },
        { text: `Offer sent to ${name}. The case stays with ${ctx.stays} until they accept.`, undo: true }, submitted);
    }, { legend: "Record of this change", hints: OFFER_HINTS,
      extra: [{ field: chosen, valid: () => Boolean(to.value), message: "Choose who should take the case." }] }));
}

function handoffCandidates(ctx) {
  const people = ctx.c.suggestions || [];
  const notice = handoffNotice(ctx);
  return [h("h3", {}, "Who could take this on"),
    h("p", { class: "muted" }, "Suggested by role and workload rules. You decide."),
    notice && h("p", { class: "notice" }, notice.text, notice.tab && [" ", handoffTabLink(ctx, notice.tab, notice.link)]),
    h("p", {}, "These are proposed reviewers, not confirmed receiving owners. The recorded blocked steps and prerequisites are on the ", handoffTabLink(ctx, "blockers", "Blockers and safety tab"), "."),
    !people.length && h("p", {}, "Proposed owner: Unknown. No reviewer is supplied for this case. The current owner keeps responsibility."),
    people.length > 0 && h("ul", { class: "list handoff-candidates" }, people.map((person, index) => handoffOfferRow(person, index, ctx))),
    ctx.canOffer && handoffElsewhere(ctx)];
}

// What the person the case was offered to can do.
function handoffAnswer({ hd, version, attempt }) {
  const why = Fields.fieldBlock({ id: "ho-why", label: "Reason if you cannot take it", required: true,
    control: h("input", { type: "text", maxlength: 300, autocomplete: "off" }) });
  return [h("h3", {}, "Your answer"),
    h("p", {}, `If you accept, you become the owner of this case and ${hd.from_name} stops being the owner.`),
    hd.state === "Offered" && h("div", { class: "handoff-actions" }, h("button", { type: "button", class: "alt",
      onclick: () => attempt("receive-handoff", {}, { text: "Receipt recorded. The case has not moved. Next action: accept or decline it." }) }, "Record receipt (not acceptance)")),
    recordedChangeForm("ho-accept", "Accept this case", [], async (metadata, submitted) => {
      await attempt("accept-handoff", { ...metadata, handoff_version: version },
        { text: `You are now the owner of this case. ${hd.from_name} is no longer the owner.` }, submitted);
    }, { legend: "Accept this case", hints: ACCEPT_HINTS, within: true }),
    handoffActionForm("Decline this case", [{ field: why, valid: () => why.control.value.trim() !== "",
      message: "Say why you cannot take the case." }], "Decline this case",
    () => attempt("decline-handoff", { reason: why.control.value }, { text: `Offer declined. The case stays with ${hd.from_name}.` }, [why.control]))];
}

// What the sender, or a manager, can do while the offer waits.
function handoffChange({ hd, attempt }, withdraw) {
  const managers = me.staff.filter((s) => ["Retrofit Programme Manager", "Programme Support Officer"].includes(s.role));
  const target = h("select", { autocomplete: "off" }, [h("option", { value: "", disabled: true, selected: true }, "Choose a manager"),
    ...managers.map((s) => h("option", { value: s.email }, s.name))]);
  const to = Fields.fieldBlock({ id: "ho-escalate-to", label: "Escalate to", required: true, control: target });
  const why = Fields.fieldBlock({ id: "ho-escalate-why", label: "Why you are escalating", required: true,
    control: h("input", { type: "text", maxlength: 300, autocomplete: "off" }) });
  return [h("h3", {}, "Change this offer"),
    withdraw && h("div", { class: "handoff-actions" }, withdraw),
    hd.state !== "Escalated" && h("details", { class: "handoff-more" }, h("summary", {}, "Escalate to a manager"),
      handoffActionForm("Escalate this offer", [
        { field: to, valid: () => Boolean(target.value), message: "Choose who should chase or take over the offer." },
        { field: why, valid: () => why.control.value.trim() !== "", message: "Say why you are escalating." },
      ], "Record manual escalation", () => attempt("escalate-handoff", { to: target.value, reason: why.control.value },
        { text: `Offer escalated to ${managers.find((s) => s.email === target.value)?.name || "a manager"}. The case stays with ${hd.from_name} until it is accepted.` },
        [target, why.control])))];
}

// What the new owner does after accepting.
function handoffComplete({ attempt }) {
  const done = Fields.fieldBlock({ id: "ho-done", label: "Completed action", required: true,
    control: h("input", { type: "text", maxlength: 300, autocomplete: "off" }) });
  return [h("h3", {}, "Complete the handover"),
    h("p", {}, "You accepted this case. Record the action that completes the handover."),
    handoffActionForm("Record the completed action", [{ field: done, valid: () => done.control.value.trim() !== "",
      message: "Say what you did to complete the handover." }], "Complete the handover",
    () => attempt("complete-handoff", { note: done.control.value }, { text: "Handover recorded as complete." }, [done.control]), true)];
}

// Content above the card (readings, checklists) can finish loading after the case reloads and push the status line
// and its confirmation out of view. Keep both on screen while the status line still has focus, for a few seconds.
function handoffKeepInView(status, confirmation) {
  const panel = status.closest(".case-tab-panel");
  if (!panel || typeof ResizeObserver !== "function") return;
  const reveal = () => { status.scrollIntoView({ block: "nearest" }); confirmation.scrollIntoView({ block: "nearest" }); };
  let card = status;
  while (card.parentElement !== panel) card = card.parentElement;
  const observer = new ResizeObserver(reveal);
  [...panel.children].slice(0, [...panel.children].indexOf(card)).forEach((above) => observer.observe(above));
  const stop = () => { observer.disconnect(); clearTimeout(timer); };
  const timer = setTimeout(stop, 3000);
  status.addEventListener("blur", stop);
  reveal();
}

function handoffPanel(c, id, refresh) {
  const session = caseSession;
  // A handoff recorded without names still reads as words, never as "undefined".
  const hd = c.handoff && { ...c.handoff, offered_by: c.handoff.offered_by || "Unknown",
    to_name: c.handoff.to_name || c.handoff.proposed_receiver || c.handoff.to_role || "a colleague",
    from_name: c.handoff.from_name || c.handoff.accountable_owner || c.owner };
  const mine = me.user.code;
  const open = Boolean(hd) && HANDOFF_OPEN_STATES.includes(hd.state);
  const accepted = Boolean(hd) && hd.state === "Accepted";
  const canWithdraw = open && (hd.from_code === mine || isManager());
  const mayOffer = c.owner_code === mine || isManager();
  const ctx = { c, hd, id, session, open, accepted, canWithdraw, mayOffer, offers: [],
    canOffer: !c.closed && mayOffer && !open && !accepted,
    completes: accepted && hd.to_code === mine && c.owner_code === mine,
    version: (c.handoff_history || []).length,
    stays: c.owner_code === mine ? "you" : c.owner };
  // The message for the action that just reloaded this case; it is shown once, inside this card.
  const shown = session?.handoffResult;
  if (session) delete session.handoffResult;
  // Every action goes through here: the shared reload, then a message in this card. A refusal is thrown back to the
  // form or button that asked, which shows it beside itself; the shared reload also writes it below the tabs.
  ctx.attempt = async (action, body, message, submitted = []) => {
    let failure = null;
    const outcome = await refresh(async () => {
      try { await post(id, action, body); } catch (error) { failure = error; throw error; }
      if (session) session.handoffResult = message;
    }, submitted);
    if (failure && outcome === false) throw failure;
    return outcome;
  };
  const withdraw = canWithdraw && h("button", { type: "button", class: "alt",
    onclick: () => ctx.attempt("withdraw-handoff", {}, { text: `Offer withdrawn. The case stays with ${hd.from_name}.` }) },
  `Withdraw the offer to ${hd.to_name}`);
  const undo = Boolean(withdraw && shown?.undo);
  const status = hd && h("p", { class: `status-line${open || accepted ? " wait" : hd.state === "Completed" ? " ok" : ""}`, tabindex: "-1" }, handoffStatus(hd, mine));
  const confirmation = shown && h("div", { class: "handoff-result" }, h("p", { class: "status-line ok" }, shown.text), undo && withdraw);
  if (confirmation && status) queueMicrotask(() => {
    if (!status.isConnected) return;
    status.focus();
    handoffKeepInView(status, confirmation);
  });
  return h("section", { class: "card" }, h("h2", {}, "Hand this case to a colleague"),
    hd ? [status, confirmation, h("dl", {}, handoffRows(hd, c, mine).flatMap(([label, value]) => [h("dt", {}, label), h("dd", {}, value)]))]
      : h("p", { class: "muted" }, c.closed ? `No offer is open. The case stays with ${c.owner}.`
        : `No one has been offered this case yet. It stays with ${c.owner} until another person accepts an offer.`),
    open && hd.to_code === mine && handoffAnswer(ctx),
    canWithdraw && handoffChange(ctx, undo ? null : withdraw),
    ctx.completes && handoffComplete(ctx),
    handoffCandidates(ctx), handoffHistory(c));
}

function hazardState(x) {
  if (x.released) return "Retrofit work restriction lifted";
  if (x.repaired && x.repair_evidence && x.accepted_at) return "Repair evidenced; retrofit work still stopped";
  if (x.repaired) return "Older tracker shows a repair; verification not recorded here";
  return x.state || "Legacy evidence needed";
}

function safetyPanel(c, id, refresh) {
  const canAct = SAFETY_ROLES.includes(me.user.role);
  const liaison = "Building Safety Liaison";
  const safeStaff = me.staff.filter((s) => SAFETY_ROLES.includes(s.role))
    .sort((a, b) => (b.role === liaison) - (a.role === liaison));
  const iso = (v) => v ? new Date(v).toISOString() : "";
  const lower = (v) => typeof v === "string" ? v.trim().toLowerCase() : "";
  const timingLabels = {
    response_due_at: ["Service response due", "When service response is due (local date and time)"],
    responded_at: ["Service responded", "When service responded (local date and time, not in the future)"],
    resident_update_due_at: ["Service resident update due", "When service resident update is due (local date and time)"],
    resident_updated_at: ["Service resident updated", "When service updated the resident (local date and time, not in the future)"]
  };
  const field = (fid, label, hint, control) => {
    control.setAttribute("aria-describedby", `${fid}-hint`);
    return h("div", {}, h("label", { for: fid }, label), h("p", { id: `${fid}-hint`, class: "field-hint muted" }, hint), control);
  };
  const textInput = (fid, required, value = "") => {
    const input = h("input", { id: fid, type: "text", maxlength: 300, required, autocomplete: "off" });
    input.value = value;
    input.addEventListener("input", () => input.setCustomValidity(""));
    return input;
  };
  const step = (legend, primary, controls, label, send, submitted, required, button = "alt") => h("form", {
    onsubmit: async (e) => {
      e.preventDefault();
      for (const input of required) {
        input.setCustomValidity(input.value.trim() ? "" : "Enter this detail.");
        if (!input.reportValidity()) { input.focus(); return; }
      }
      return refresh(send, submitted);
    }
  }, h("fieldset", { class: `safety-step${primary ? " primary-step" : ""}` }, h("legend", {}, legend), controls,
    h("button", { type: "submit", class: button === "alt" ? "alt" : "" }, label)));
  const sameAs = (record) => {
    const keys = ["email", "code", "oid"];
    if (keys.some((k) => lower(record[k]) && lower(record[k]) === lower(me.user[k]))) return true;
    return !keys.some((k) => record[k]) && Boolean(lower(record.name)) && lower(record.name) === lower(me.user.name);
  };
  const recordedBy = (x, prefix, action) => {
    const found = x[`${prefix}_identity`] || ((x.history || []).find((e) => e.action === action) || {}).actor || {};
    return { ...found, email: "email" in found ? found.email : x[`${prefix}_by_email`], name: "name" in found ? found.name : x[`${prefix}_by`] };
  };
  const cleanPersonName = (val) => {
    if (!val) return null;
    const raw = typeof val === "object" ? val.name : val;
    if (typeof raw !== "string") return null;
    const trimmed = raw.trim();
    if (!trimmed || ["unknown", "anonymous", "unassigned", "none", "tbd", "to be named", "not assigned"].includes(trimmed.toLowerCase())) return null;
    return trimmed;
  };
  const resolvePerson = (cand, fallbackRole, prefix) => {
    const name = cleanPersonName(cand);
    if (!name) return null;
    const match = (me.staff || []).find((s) => lower(s.name) === lower(name) || (cand && typeof cand === "object" && ((cand.code && s.code === cand.code) || (cand.email && lower(s.email) === lower(cand.email)))));
    const role = (cand && typeof cand === "object" && cleanPersonName(cand.role)) || (match && match.role) || fallbackRole;
    const personId = (cand && typeof cand === "object" && (cand.code || cand.id || cand.oid || cand.email)) || (match && (match.code || match.oid || match.email)) || `${prefix}:${name.toUpperCase().replace(/\s+/g, "-")}`;
    return { name, role, id: personId };
  };
  const describeClockAndOwner = (x, defaultKind = "hazard") => {
    const isSg = defaultKind === "safeguarding" || lower(x.item_kind || x.kind) === "safeguarding" || lower(x.category).startsWith("safeguard");
    const defaultRole = (x.hold && x.hold.accountable_role) || liaison;
    let clockLabel = x.clock_label;
    let clockStatus = x.clock_status;
    let clockRemaining = x.clock_remaining_hours;
    let clockDeadline = x.clock_deadline_utc;
    if (!clockLabel || !clockStatus) {
      const pri = lower(x.priority);
      const hours = isSg
        ? (["emergency", "immediate", "urgent", "p1"].includes(pri) ? 24 : 48)
        : (["emergency", "p1"].includes(pri) ? 24 : (pri === "routine" || (pri === "significant" && Boolean(x.accepted_at)) ? 336 : 168));
      clockLabel = isSg
        ? (hours === 24 ? "Safeguarding 24h emergency response clock" : "Safeguarding 48h referral response clock")
        : (hours === 24 ? "Awaab's Law 24h emergency action clock (recorded reference)"
          : hours === 336 ? "Operational 14d work-start clock (recorded reference)"
            : "Operational 7d hazard investigation clock (recorded reference)");
      const parseUtc = (v) => {
        if (typeof v !== "string" || !v.trim()) return null;
        const raw = v.trim().length === 10 ? `${v.trim()}T00:00:00Z` : (/[zZ]|[+-]\d\d:\d\d$/.test(v.trim()) ? v.trim() : "");
        if (!raw) return null;
        const ms = Date.parse(raw);
        return Number.isNaN(ms) ? null : ms;
      };
      const doneMs = parseUtc(x.responded_at || x.completed_at);
      const dueMs = parseUtc(x.response_due_at || x.due_at);
      const awareMs = parseUtc(x.aware_at || x.raised_at || x.reported_at);
      const targetMs = dueMs !== null ? dueMs : (awareMs !== null ? awareMs + hours * 3600 * 1000 : null);
      const nowMs = (c.work && parseUtc(c.work.as_of)) || Date.now();
      if (doneMs !== null && doneMs <= nowMs) {
        clockStatus = "completed";
        clockDeadline = targetMs !== null ? new Date(targetMs).toISOString().replace(".000Z", "Z") : null;
        clockRemaining = targetMs !== null ? 0 : null;
      } else if (targetMs === null) {
        clockStatus = "fail_closed_missing_timestamp";
        clockDeadline = null;
        clockRemaining = null;
      } else {
        clockDeadline = new Date(targetMs).toISOString().replace(".000Z", "Z");
        clockRemaining = Math.round(((targetMs - nowMs) / 3600000) * 10) / 10;
        clockStatus = targetMs < nowMs ? "overdue" : "running";
      }
    }
    let namedOwner = cleanPersonName(x.named_owner || x.accountable_owner);
    let ownerRole = x.owner_role;
    let ownerId = x.owner_id;
    let unassigned = typeof x.unassigned === "boolean" ? x.unassigned : null;
    let escalationOwner = cleanPersonName(x.escalation_owner);
    if (!namedOwner || unassigned === null || !escalationOwner) {
      const directCands = [
        x.accepted_by,
        ...(x.accepted_at ? [x.destination] : []),
        x.sender,
        x.follow_up,
        x.owner
      ];
      let direct = null;
      for (const cand of directCands) {
        direct = resolvePerson(cand, defaultRole, "OWNER");
        if (direct) break;
      }
      const esc = (!x.accepted_at && resolvePerson(x.destination, defaultRole, "ESC"))
        || resolvePerson(c.owner ? { name: c.owner, code: c.owner_code, role: c.owner_role } : null, "Resident Liaison Officer", "CASE-OWNER")
        || (safeStaff[0] && resolvePerson(safeStaff[0], safeStaff[0].role, "ESC"))
        || { name: isSg ? "Safeguarding duty lead" : "Building Safety Liaison duty lead", role: liaison, id: isSg ? "ESC-SG-DUTY" : "ESC-BSL-DUTY" };
      unassigned = !direct;
      const chosen = direct || esc;
      namedOwner = chosen.name;
      ownerRole = ownerRole || chosen.role;
      ownerId = ownerId || chosen.id;
      escalationOwner = escalationOwner || esc.name;
    }
    const hoursText = (value) => `${Math.abs(Math.round(Number(value)))} hours`;
    const clockText = clockStatus === "fail_closed_missing_timestamp"
      ? `${clockLabel}: time remaining unknown, the time the team became aware is not recorded. Next action: record it so the clock can run`
      : clockStatus === "completed"
        ? `${clockLabel}: completed${clockDeadline ? ` (target ${clockDeadline})` : ""}`
        : clockStatus === "overdue"
          ? `${clockLabel}: overdue by ${hoursText(clockRemaining)} (target was ${clockDeadline})`
          : `${clockLabel}: ${hoursText(clockRemaining)} remaining until the target ${clockDeadline}`;
    const ownerText = `Accountable owner: ${namedOwner} (${ownerRole || defaultRole}, ID ${ownerId || "recorded"})${unassigned ? ` — Unassigned item; escalation owner: ${escalationOwner}` : ""}`;
    return h("p", { class: "safety-clock-owner" }, `Clock: ${clockText}. ${ownerText}.`);
  };
  const hazardRows = (c.hazards || []).filter((x) => !x.standalone_safeguarding);
  const items = hazardRows.map((x, i) => {
    const p = `hz-${i}`;
    const caseRef = x.job || "reference not recorded";
    const referred = Boolean(x.referral_version);
    const legacy = !referred && Boolean(x.referred || x.repaired);
    const readyToRestart = Boolean(x.repaired && x.repair_evidence && x.accepted_at) && !x.released;
    const receiver = Boolean(x.destination && x.destination.code === me.user.code && canAct);
    const coordinator = x.destination ? `${x.destination.name} (${x.destination.role})` : null;
    const waitingOn = coordinator || "the assigned Zava safety coordinator";
    const evidenceStep = (key, legend, label, hint, button, action, guidance) => {
      const evidence = textInput(`${p}-${key}-evidence`, true);
      return [guidance, step(legend, false, field(evidence.id, label, hint, evidence), button,
        () => post(id, action, { index: i, evidence: evidence.value }), [evidence], [evidence])];
    };
    let guidance = null;
    let controls = null;
    let after = null;
    if (!x.released && readyToRestart) {
      const requiredRole = !x.hold.legacy && x.hold.accountable_role ? x.hold.accountable_role : null;
      const hasRole = canAct && (!requiredRole || me.user.role === requiredRole);
      const conflicted = sameAs(recordedBy(x, "raised", "safety_raised")) || sameAs(recordedBy(x, "repaired", "safety_repaired"));
      const owner = requiredRole || "Building Safety Liaison or programme manager";
      if (conflicted) {
        guidance = `External repair evidence is recorded, so this home is ready for an independent restart decision. You cannot approve the restart yourself because you recorded the original safety observation or the repair evidence. Owner: another ${owner}. Next action: ask a different ${requiredRole || "authorised safety reviewer"} to check case ${x.job || x.hold.case_id} and record the restart decision.`;
      } else if (!hasRole) {
        guidance = `External repair evidence is recorded, and retrofit work is waiting for an independent safety review. Owner: ${owner}. Next action: ask an independent ${owner} (not the reporter or repair recorder) to review the repair evidence and restart retrofit work.`;
      } else {
        guidance = `Repair completion is evidenced on external case ${x.job || x.hold.case_id}. As an independent ${me.user.role}, verify the external clearance evidence and record your decision below to allow retrofit work on home ${x.hold.case_id} to restart.`;
        const evidence = textInput(`${p}-release-evidence`, true);
        const note = textInput(`${p}-release-note`, true);
        controls = step("Decision to restart retrofit work (independent reviewer)", true, [
          h("p", { class: "muted" }, "Approving restart lifts the restriction on this home's retrofit work only. The external hazard and repairs service still owns closure of its own case."),
          field(evidence.id, "External evidence reference supporting restart (required)",
            `Cite the signed-off repair certificate, post-works inspection or clearance note you verified (up to 300 characters). Example: Verified damp clearance certificate DM-9921 and dry-out readings on ${x.job || "RJ-700047"}.`, evidence),
          field(note.id, "Reason retrofit work can safely restart (required)",
            "Explain why planned retrofit works on this home are now safe to proceed (up to 300 characters). Example: Leak fixed, extractor fan installed and wall moisture normal, so loft and cavity insulation can proceed safely.", note)
        ], "Allow home retrofit work to restart (independent reviewer)",
        () => post(id, "hazard-release", { index: i, evidence: evidence.value, note: note.value }), [evidence, note], [evidence, note], "primary");
      }
    } else if (!x.released && !referred) {
      const to = h("select", { id: `${p}-refer-to` }, safeStaff.map((s) => h("option", { value: s.email }, `${s.name} (${s.role})`)));
      const job = textInput(`${p}-refer-job`, true, x.job);
      job.setAttribute("maxlength", "40");
      const evidence = textInput(`${p}-refer-evidence`, true);
      guidance = legacy
        ? `This safety issue was imported from an older tracker${x.job ? ` under external case ${x.job}` : ""} without verified evidence. Any staff member can assign a Zava safety coordinator below to verify the external case, record confirmed receipt, acceptance and repair evidence, and prepare it for an independent restart review.`
        : "Report this concern to the hazard and repairs service first if you have not already done so. Any staff member can then record the external case reference below and assign a Zava safety coordinator to track it.";
      controls = step(legacy ? "Step 1: Assign a Zava coordinator to track this older referral" : "Step 1: Record referral to the hazard service and assign a Zava coordinator", false, [
        field(to.id, "Zava safety coordinator to track this case (required)",
          "Choose the Building Safety Liaison or manager who will check updates from the hazard and repairs service. Selecting a name here does not send a message.", to),
        field(job.id, "External hazard or repairs case reference (required)", x.job
          ? `Pre-filled from the existing record (${x.job}). Check it matches the repairs or hazard system before saving.`
          : "Enter the job or case number from the repairs or hazard system (up to 40 characters), for example RJ-700047.", job),
        field(evidence.id, "External evidence reference for this referral (required)",
          "Write where the referral can be checked outside this workbench (up to 300 characters). Example: Repairs portal job RJ-700047 verified on 13 Nov 2026, or email sent to hazard triage desk at 09:15.", evidence)
      ], legacy ? "Assign coordinator and record referral" : "Record referral sent",
      () => post(id, "hazard-refer", { index: i, to: to.value, job: job.value, evidence: evidence.value }), [to, job, evidence], [job, evidence]);
      if (x.repaired) after = h("p", { class: "muted" }, `Why retrofit work cannot restart yet: an independent reviewer (${x.hold.accountable_role || "Building Safety Liaison or manager"}) can only restart retrofit work after a Zava safety coordinator records confirmed receipt, acceptance and completed repair evidence from the hazard service.`);
    } else if (!x.released && !x.received_at) {
      guidance = receiver
        ? `You are the assigned safety coordinator for external case ${caseRef}. Check that the hazard or repairs service received the referral, then record the receipt reference below. Receipt confirms arrival only, not service acceptance.`
        : `Waiting on ${waitingOn} to confirm that the external hazard or repairs service received case ${caseRef}. You do not need to enter anything for this step.`;
      if (receiver) [guidance, controls] = evidenceStep("receive", "Step 2: Confirm the hazard service received this referral", "External evidence reference for receipt (required)",
        `Enter the acknowledgement reference or timestamp from the hazard or repairs service. Example: Repairs portal receipt ACK-8841 on job ${x.job || "RJ-700047"} at 10:05.`, "Record receipt evidence", "hazard-receive", guidance);
    } else if (!x.released && !x.accepted_at) {
      guidance = receiver
        ? `Confirm that the hazard or repairs service has triaged and accepted external case ${caseRef}, then record the acceptance reference below.`
        : `Referral receipt is recorded. Waiting on ${waitingOn} to record evidence that the hazard or repairs service accepted responsibility for case ${caseRef}.`;
      if (receiver) [guidance, controls] = evidenceStep("accept", "Step 3: Confirm the hazard service accepted this case", "External evidence reference for acceptance (required)",
        `Enter proof that the external service accepted the case for inspection or repair. Example: Accepted by repairs officer C. Patel on ${x.job || "RJ-700047"}, significant damp inspection booked.`, "Record acceptance evidence", "hazard-accept", guidance);
    } else if (!x.released && !x.repaired) {
      guidance = receiver
        ? `Once the hazard or repairs service completes make-safe or repair works on ${caseRef}, record their completion reference below. Recording repair evidence keeps retrofit work stopped until a different safety reviewer approves restart.`
        : `The hazard service accepted case ${caseRef}. Retrofit work stays stopped while external repairs take place. Waiting on ${waitingOn} to record completed repair or make-safe evidence once the external service finishes.`;
      if (receiver) [guidance, controls] = evidenceStep("repair", "Step 4: Record external repair or make-safe completion", "External evidence reference for completed repair (required)",
        `Enter the completion certificate, post-inspection sign-off or closed works order reference. Example: Mould wash, plaster repair and extractor fan signed off on ${x.job || "RJ-700047"}, cert DM-9921.`, "Record completed repair evidence", "hazard-repaired", guidance);
    }
    const times = Object.entries(timingLabels).filter(([key]) => !x[key]).map(([key, [, label]]) => [key, h("input", { id: `${p}-time-${key}`, type: "datetime-local" }), label]);
    let timing = null;
    if (receiver && x.accepted_at && times.length > 0) {
      const evidence = textInput(`${p}-times-evidence`, true);
      timing = h("details", { class: "safety-optional" },
        h("summary", {}, `Optional: Record target or actual dates from the hazard service (${times.length} unrecorded)`),
        step("External hazard-service dates (optional)", false, [
          h("p", { id: `${p}-times-intro`, class: "field-hint muted" }, "Fill in only the dates supplied by the external hazard or repairs service. Actual response and resident-update times cannot be in the future or earlier than first awareness, and saved dates cannot be overwritten here."),
          ...times.map(([key, input, label]) => {
            input.setAttribute("aria-describedby", `${p}-times-intro`);
            return h("div", {}, h("label", { for: input.id }, label), input);
          }),
          field(evidence.id, "External evidence reference for these dates (required to save dates)",
            `Where you checked these dates, for example: SLA screen on job ${x.job || "RJ-700047"} checked 14 Nov 2026.`, evidence)
        ], "Save external service dates", () => post(id, "hazard-times", {
          index: i, evidence: evidence.value, ...Object.fromEntries(times.map(([key, input]) => [key, iso(input.value)]))
        }), [evidence, ...times.map(([, input]) => input)], [evidence]));
    }
    const statusClass = x.released ? "ok" : readyToRestart ? "wait" : "danger";
    const status = x.released ? `Retrofit work restriction lifted on home ${x.hold.case_id}.`
      : readyToRestart ? "Repair evidence recorded. Retrofit work is still stopped until an independent reviewer approves restart."
        : x.repaired ? `Retrofit work stopped on home ${x.hold.case_id}. Older tracker shows a repair, but verification evidence is not recorded here yet.`
          : `Retrofit work stopped on home ${x.hold.case_id} (${hazardState(x)}).`;
    const progress = !referred
      ? (x.referred || x.repaired ? "Imported from an older tracker without verified referral, receipt, acceptance or repair references."
        : "Observation logged; referral to the hazard service not yet recorded here.")
      : `Referred (${x.sent_at}), then receipt: ${x.received_at || "waiting"}, then acceptance: ${x.accepted_at || "waiting"}, then repair: ${x.repair_evidence ? "recorded" : "waiting"}`;
    const decision = x.hold.decision;
    return h("li", { class: "safety-item" },
      h("h3", {}, `Reported safety concern: ${x.category} (${x.priority || "urgency not recorded"})`),
      h("div", { class: `status-line ${statusClass}` }, status),
      describeClockAndOwner(x, "hazard"),
      h("dl", { class: "safety-facts" },
        h("dt", {}, "External case"), h("dd", {}, x.job || "Not recorded yet"),
        h("dt", {}, "Zava coordinator"), h("dd", {}, coordinator || "Not assigned yet"),
        h("dt", {}, "Safety clock"), h("dd", {}, x.clock_text || x.escalation_clock || "Safety clock: elapsed time and target window not supplied."),
        h("dt", {}, "Accountable owner"), h("dd", {}, x.accountable_owner || "Building Safety lead (escalation owner)"),
        h("dt", {}, "Evidence progress"), h("dd", {}, progress),
        h("dt", {}, "Restart decision"), h("dd", {}, decision
          ? `Restarted by ${decision.actor.name} (${decision.actor.role}). Reason: ${decision.reason}. Evidence: ${decision.evidence}`
          : "Not recorded (retrofit work remains stopped)")),
      guidance && h("div", { class: "notice safety-next" }, h("h4", {}, "What humans need to do next"), h("p", {}, guidance)),
      controls, after, timing,
      h("details", { class: "safety-details" },
        h("summary", {}, "View full recorded evidence and external service dates"),
        h("ul", {},
          h("li", {}, `Source: ${x.source || "Unknown (older record)"}`),
          h("li", {}, `First aware: ${x.aware_at || "Unknown (older record)"}`),
          h("li", {}, `Accountable role: ${x.hold.accountable_role || "Not recorded (older record)"}`),
          h("li", {}, `Follow-up: ${x.follow_up ? x.follow_up.name : "Not recorded"}`),
          h("li", {}, `Sent: ${x.sent_at || "Not recorded"}; receipt: ${x.received_at || "Not evidenced"}; acceptance: ${x.accepted_at || "Not evidenced"}`),
          h("li", {}, `Sending evidence: ${x.sent_evidence || "Not recorded"}`),
          h("li", {}, `Receipt evidence: ${x.receipt_evidence || "Not recorded"}`),
          h("li", {}, `Acceptance evidence: ${x.acceptance_evidence || "Not recorded"}`),
          h("li", {}, `Repair evidence: ${x.repair_evidence || "Not recorded"}`),
          Object.entries(timingLabels).map(([key, [label]]) => h("li", {}, `${label}: ${x[key] || "Unknown (external service owns timing)"}`))))
    );
  });
  const sgRows = (c.safeguarding_items && c.safeguarding_items.length)
    ? c.safeguarding_items
    : (c.hazards || []).filter((x) => x.standalone_safeguarding);
  const sgItems = sgRows.map((x) => {
    const sgStatusClass = x.released ? "ok" : "danger";
    const sgStatus = x.released
      ? `Safeguarding restriction lifted on home ${id}.`
      : `Retrofit work stopped on home ${id} for safeguarding review (${x.state || "Active"}).`;
    return h("li", { class: "safeguarding-item" },
      h("h3", {}, `Recorded safeguarding concern: ${x.category || "Safeguarding"} (${x.priority || "Significant"})`),
      h("div", { class: `status-line ${sgStatusClass}` }, sgStatus),
      describeClockAndOwner(x, "safeguarding"),
      h("p", { class: "muted" }, `${x.service_authority || "Designated safeguarding lead and statutory safeguarding route"} owns statutory safeguarding triage and response.`));
  });
  const cat = h("select", { id: "hz-cat", "aria-describedby": "hz-cat-hint" }, HAZ_CATEGORIES.map((x) => h("option", {}, x)));
  const pri = h("select", { id: "hz-pri", "aria-describedby": "hz-pri-hint" }, HAZ_PRIORITIES.map((x) => h("option", {}, x)));
  pri.value = "Significant";
  const note = h("input", { id: "hz-note", type: "text", maxlength: 300, autocomplete: "off", "aria-describedby": "hz-note-hint" });
  const source = h("input", { id: "hz-source", type: "text", maxlength: 300, required: true, autocomplete: "off", "aria-describedby": "hz-source-hint" });
  const aware = h("input", { id: "hz-aware", type: "datetime-local", required: true, "aria-describedby": "hz-aware-hint" });
  const hint = (fid, text) => h("p", { id: `${fid}-hint`, class: "field-hint muted" }, text);
  source.addEventListener("input", () => source.setCustomValidity(""));
  const raise = h("form", {
    onsubmit: async (e) => {
      e.preventDefault();
      source.setCustomValidity(source.value.trim() ? "" : "Enter how the concern was reported.");
      for (const input of [source, aware]) if (!input.reportValidity()) { input.focus(); return; }
      return refresh(() => post(id, "hazard-raise", {
        category: cat.value, priority: pri.value, note: note.value, source: source.value, aware_at: iso(aware.value)
      }), [cat, pri, note, source, aware]);
    }
  }, h("fieldset", { class: "safety-step", "aria-describedby": "hz-raise-intro" }, h("legend", { class: "sr-only" }, "Raise a safety observation"),
    h("label", { for: "hz-cat" }, "Type of safety concern observed (required)"),
    hint("hz-cat", "Choose what was seen or reported. The hazard and repairs service decides the official category."), cat,
    h("label", { for: "hz-pri" }, "How urgent it appears (required)"),
    hint("hz-pri", "Emergency means immediate danger: phone emergency repairs first. Significant needs prompt action; Routine can wait. The service sets the official priority."), pri,
    h("label", { for: "hz-note" }, "What you saw or were told (optional)"),
    hint("hz-note", "Say where in the home and what is visible, in plain words (up to 300 characters). Avoid personal or medical details. Example: Black mould around the main bedroom window."), note,
    h("label", { for: "hz-source" }, "How it was reported and source reference (required)"),
    hint("hz-source", "Who raised it, how we received it, and any call or ticket reference (up to 300 characters). Example: Resident phone call to RLO on 13 Nov 2026, repairs ticket RJ-700118."), source,
    h("label", { for: "hz-aware" }, "When Zava North Homes first became aware (required, local date and time)"),
    hint("hz-aware", "The earliest date and time any of our staff or contractors saw or was told about it (not in the future). Example: Resident phoned the repairs desk at 09:15 on 13 Nov 2026."), aware,
    h("p", {}, h("button", { type: "submit", class: "alt" }, "Record safety observation and stop retrofit work"))));
  return h("section", { class: "card" }, h("h2", {}, "Safety referrals and stopped retrofit work"),
    h("p", { class: "muted" }, "The hazard and repairs service owns categorisation, clocks, resident updates and closure. Reports here are unverified and no message is sent. For anything urgent, use that service first; AI and stopped retrofit work must not delay it."),
    items.length || sgItems.length ? [
      items.length > 0 && h("ul", { class: "list" }, items),
      sgItems.length > 0 && h("ul", { class: "list safeguarding-items" }, sgItems)
    ] : h("p", {}, "No safety issues recorded."),
    h("div", {}, h("h3", {}, "Raise a safety observation (also available after retrofit closure)"),
      h("p", { id: "hz-raise-intro", class: "muted" }, "Use this when anyone reports a possible hazard at this home, even after works close. Saving stops retrofit work here until repair and safety clearance are evidenced. For urgent concerns, contact the hazard and repairs service immediately by phone first: this form sends no alert and creates no repairs job."),
      raise));
}

async function contractorListView() {
  const PAGE = 50;
  let rows = [], total = 0;
  const out = h("div", { "aria-live": "polite" });
  const render = () => out.replaceChildren(...[
    h("p", { class: "muted" }, `${total} ${total === 1 ? "job" : "jobs"}`),
    h("ul", { class: "list" }, rows.length ? rows.map((r) => h("li", {}, h("a", { class: "item", href: `#/case/${encodeURIComponent(r.id)}` },
      h("div", {}, h("span", { class: "name" }, `${r.address}, ${r.town} ${r.postcode}`),
        h("div", { class: "status" }, h("span", { class: "flag", "data-state-cue": "Case status" }, `Status: ${r.status || "Unknown"}`)),
        contractorVisitNoticeBadge(r.needs_notice),
        h("div", {}, `Named contact: ${r.named_contact}`)),
      h("div", { class: "meta" }, h("div", {}, r.stage), r.next_visit && h("div", {}, `Visit: ${fmtDate(r.next_visit)}`))),
      specialistViewLink(r.id))) : h("li", { class: "card" }, "No jobs assigned to you.")),
    rows.length < total ? h("p", {}, h("button", { class: "alt", onclick: () => load(true) }, `Show more (${rows.length} of ${total} shown)`)) : null].filter(Boolean));
  const load = async (more) => {
    const d = await api(`/api/cases?limit=${PAGE}&offset=${more ? rows.length : 0}`);
    rows = more ? rows.concat(d.items) : d.items;
    total = d.total;
    render();
  };
  const jobsSection = h("section", { class: "card", id: "contractor-assigned-jobs", "aria-labelledby": "contractor-assigned-jobs-heading" },
    h("h2", { id: "contractor-assigned-jobs-heading", tabindex: "-1" }, "Assigned jobs"),
    out);
  show(h("h1", {}, "Your jobs"),
    contractorJumpLinks([["contractor-assigned-jobs-heading", "Assigned jobs"], ["contractor-work-orders-heading", "Your work orders"]], "Sections of your jobs"),
    h("p", { class: "muted" }, "You see the address, the works and a named contact. Where a resident needs notice before a visit it says so; the reason is not shared with contractors."),
    jobsSection);
  await load();
  jobsSection.after(await contractorOrders());
}

async function contractorCaseView(id) {
  let c;
  try { c = await api(`/api/cases/${encodeURIComponent(id)}`); } catch (e) { if (e.name === "AbortError" || !me) return; return show(h("a", { class: "back", href: "#/" }, "Back to your jobs"), h("p", { class: "err" }, e.message)); }
  show(h("a", { class: "back", href: "#/" }, "Back to your jobs"),
    h("h1", {}, `${c.home.address}, ${c.home.town} ${c.home.postcode}`),
    h("div", { class: "status-line", role: "status", "data-state-cue": "Case status" }, `Status: ${c.status || "Unknown"}`),
    specialistViewLink(c.id),
    contractorJumpLinks([["regulatory-supplier-heading", "Requirements and doubt route"], ["contractor-before-visit-heading", "Before you visit"],
      ["contractor-job-details-heading", "The job"], ["contractor-visits-heading", "Visits"]], "Sections of this job"),
    h("section", { class: "card regulatory", id: "regulatory-supplier", "aria-labelledby": "regulatory-supplier-heading" },
      h("h2", { id: "regulatory-supplier-heading", tabindex: "-1" }, "Requirements and doubt route"),
      h("p", {}, "Suppliers: follow the agreed contract and scheme requirements, not a chat interpretation of law. Contract and TrustMark terms are not held here. Obtain them from your named contact or contracts manager before relying on a requirement."),
      h("p", {}, `In doubt, contact ${c.named_contact}. For a possible emergency or hazard use the existing human emergency or hazard service immediately; do not wait for this application. No consent, safety approval or financial commitment is inferred.`),
      h("p", {}, "Share only necessary resident information. This view grants no access to staff regulatory chat or alerts.")),
    h("section", { class: `card${c.needs_notice ? " ai" : ""}`, id: "contractor-before-visit", "aria-labelledby": "contractor-before-visit-heading" },
      h("h2", { id: "contractor-before-visit-heading", tabindex: "-1" }, "Before you visit"),
      h("p", { class: "big" }, contractorVisitNoticeBadge(c.needs_notice)),
      h("p", {}, `Named contact: ${c.named_contact}`),
      h("p", { class: "muted" }, "The reason for any notice is not shared with contractors.")),
    h("section", { class: "card", id: "contractor-job-details", "aria-labelledby": "contractor-job-details-heading" },
      h("h2", { id: "contractor-job-details-heading", tabindex: "-1" }, "The job"),
      h("dl", {}, h("dt", {}, "Works"), h("dd", {}, c.measures), h("dt", {}, "Stage"), h("dd", {}, c.stage),
        h("dt", {}, "Home"), h("dd", {}, c.home.type), h("dt", {}, "Your contact"), h("dd", {}, `${c.contractor.name}, ${c.contractor.contact}`))),
    h("section", { class: "card", id: "contractor-visits", "aria-labelledby": "contractor-visits-heading" },
      h("h2", { id: "contractor-visits-heading", tabindex: "-1" }, "Visits"),
      c.appointments.length ? h("ul", { class: "list" }, c.appointments.map((a) => h("li", {}, `${fmtDate(a.date)} ${a.slot}: ${a.type} (Outcome: ${a.outcome || "Not recorded"})`))) : h("p", {}, "No visits booked.")));
}

function contractorJumpLinks(targets, label) {
  return h("nav", { role: "navigation", "aria-label": label, class: "screen-links" },
    targets.map(([targetId, title]) => h("a", { href: `#${targetId}`, "data-jump": targetId, "data-jump-target": targetId }, `Go to ${title}`)));
}

function contractorVisitNoticeBadge(needsNotice) {
  return needsNotice
    ? h("span", { class: "flag danger", "data-state-cue": "Visit notice required" }, "Visit notice required: Needs notice")
    : h("span", { class: "flag", "data-state-cue": "Standard visit" }, "Standard visit: No extra notice needed");
}

function documentsPanel(c, id, refresh) {
  const kinds = ["EPC", "Survey", "Design", "Consent", "Funding evidence", "Photo", "Other"];
  const kind = h("select", { name: "kind", "aria-label": "Type of document" }, kinds.map((k) => h("option", {}, k)));
  const file = h("input", { name: "document", type: "file", required: true, "aria-label": "Choose a file", accept: ".pdf,.png,.jpg,.jpeg,.docx,.xlsx,.csv,.txt" });
  const out = caseSession?.id === id ? caseSession.documentBox : h("div", { role: "status" });
  const upload = async (metadata, submitted) => {
    const f = submitted.find(({ field }) => field.type === "file")?.field.files[0];
    const documentKind = kind.value;
    if (!f) throw new Error("Choose a file first.");
    const data = await new Promise((resolve, reject) => {
      const rd = new FileReader();
      rd.onload = () => resolve(String(rd.result).split(",")[1]);
      rd.onerror = () => reject(new Error("The file could not be read. Choose the file again."));
      rd.readAsDataURL(f);
    });
    return refresh(() => api(`/api/cases/${encodeURIComponent(id)}/upload`, { ...metadata, name: f.name, kind: documentKind, data }), submitted);
  };
  const showOut = (row) => {
    out.dataset.documentId = row.dataset.documentId;
    row.append(out);
  };
  const reveal = () => {
    out.setAttribute("tabindex", "-1");
    out.setAttribute("aria-live", "polite");
    out.focus();
    out.scrollIntoView({ block: "nearest" });
  };
  const withLabel = (button, label) => { button?.setAttribute("aria-label", label); return button; };
  const referenceLinks = (refs, kind) => {
    const sources = refs?.sources || [];
    if (!sources.length) return h("p", { class: "muted", "data-reference-links": "" }, `No saved official reference for ${kind} is available. Ask the named owner.`);
    return h("div", { "data-reference-links": "" },
      h("p", { class: "muted" }, `Official references for ${kind}:`),
      h("ul", { class: "list" }, sources.map((r) => h("li", {}, `${r.title}. `,
        withLabel(window.GroundingReader?.button(r.citation), `Read saved document: ${r.title}, for ${kind}`),
        r.official_url ? h("a", { href: r.official_url, rel: "noopener" }, " Official source") : null))),
      h("p", { class: "muted" }, refs.notice));
  };
  const read = async (d, row) => {
    if (!confirmCaseDraftReplacement(out)) return;
    showOut(row);
    out.replaceChildren(h("p", { class: "muted" }, "Reading..."));
    app.dispatchEvent(new Event("ai-review-change"));
    try {
      const r = await api(`/api/cases/${encodeURIComponent(id)}/read-doc`, modeBody({ id: d.id }));
      const text = h("p", { class: "pre", "data-document-text": "" }, r.text);
      if (!confirmCaseDraftReplacement(out)) return;
      out.replaceChildren(h("p", { class: "muted" }, r.source === "ai" ? "AI-read, please check:" : "Note:"), text,
        aiNotes(r, (action, replacement) => {
          if (action === "edit") {
            text.textContent = replacement;
            text.setAttribute("aria-label", "Reviewed replacement document text");
          }
        }), referenceLinks(r.references, d.kind));
      app.dispatchEvent(new Event("ai-review-change"));
      reveal();
    } catch (e) {
      const error = h("p", { class: "err", role: "alert" }, e.message);
      if (out.querySelector('[data-case-dirty="true"]')) out.append(error);
      else out.replaceChildren(error);
      reveal();
    }
  };
  const gapOut = h("div", { role: "status", "aria-live": "polite", "data-gap-check": "" });
  const gapCheck = async () => {
    gapOut.replaceChildren(h("p", { class: "muted" }, "Checking…"));
    try {
      const r = await api(`/api/cases/${encodeURIComponent(id)}/gap-check`, {});
      const rows = r.items.map((i) => h("li", {},
        `${i.kind}: ${i.status}${i.probability === null ? "" : ` (chance present ${Math.round(i.probability * 100)}%)`}. `,
        i.source ? h("a", { href: i.source.url }, `Source: ${i.source.name}`) : `${i.note || "No source document."} A person checks.`,
        referenceLinks(i.references, i.kind)));
      gapOut.replaceChildren(
        h("p", { class: "muted" }, r.source === "decision"
          ? `Source: Microsoft Decision model (${r.model}). Model calls: ${r.model_calls}. This is an AI estimate and a suggestion. A person has not approved it. The case and its documents are unchanged. Next: check each item against its document, then add or request any document that is missing.`
          : `Source: no model answer (${r.reason}). Model calls: ${r.model_calls}. The case and its documents are unchanged. ${r.manual_route}`),
        h("ul", { class: "list" }, rows));
    } catch (e) {
      gapOut.replaceChildren(h("p", { class: "err", role: "alert" }, `${e.message} Use the checklist above and read the documents.`));
    }
  };
  const analysisOut = h("div", { role: "status", "aria-live": "polite", "aria-atomic": "false", "data-doc-analysis": "" });
  const analysisPending = (rows) => rows.some((r) => r.state === "queued" || r.state === "running");
  const analysisRow = (r) => {
    const name = r.name || "Document";
    if (r.state === "queued" || r.state === "running") {
      return h("li", { "data-analysis-state": r.state }, `Checking ${name}: reading it and looking for gaps…`);
    }
    if (r.state !== "done") {
      return h("li", { "data-analysis-state": r.state }, `${name}: ${r.message || "The automatic check could not finish."}`);
    }
    const gap = r.gap;
    const items = gap && gap.outcome === "proposed"
      ? h("ul", { class: "list" }, gap.items.map((i) => h("li", {}, `${i.kind}: ${i.status}${i.probability === null ? "" : ` (chance present ${Math.round(i.probability * 100)}%)`}`)))
      : h("p", { class: "muted" }, "No gap result from the model. Use the checklist above and read the documents.");
    return h("li", { "data-analysis-state": "done" }, h("strong", {}, name),
      h("p", {}, r.summary ? `Summary: ${r.summary}` : "No summary was produced. Read the document."),
      items);
  };
  const renderAnalysis = (rows) => {
    if (!rows.length) { analysisOut.replaceChildren(); return; }
    const waiting = analysisPending(rows);
    analysisOut.replaceChildren(
      h("p", { class: "muted" }, waiting
        ? "Checking the uploaded documents. This page updates by itself when the checks finish."
        : "Automatic checks finished. These are AI suggestions that a person has not approved. Check each item against its document."),
      h("ul", { class: "list" }, rows.map(analysisRow)));
  };
  const pollAnalysis = async () => {
    if (!analysisOut.isConnected) return;
    let rows;
    try {
      const res = await fetch(`/api/cases/${encodeURIComponent(id)}/doc-analysis`, { signal: routeController.signal });
      if (!res.ok) throw new Error("not ok");
      rows = (await res.json()).documents;
    } catch (e) {
      if (e.name !== "AbortError") analysisOut.replaceChildren(h("p", { class: "err" }, "The automatic check result could not be loaded. Use Read with AI or Check Documents for Gaps."));
      return;
    }
    renderAnalysis(rows);
    if (analysisPending(rows)) setTimeout(pollAnalysis, 3000);
  };
  if (c.documents.some((d) => d.analysis)) setTimeout(pollAnalysis, 250);
  return h("section", { class: "card" }, h("h2", {}, "Documents"),
    h("p", {}, c.checklist.map((x) => h("span", { class: `flag${x.present ? "" : " danger"}` }, `${x.present ? "Have" : "Need"}: ${x.kind}`))),
    c.documents.length ? h("ul", { class: "list" }, c.documents.map((d) => { const row = h("li", { "data-document-id": d.id },
      h("div", { class: "row between" },
      h("span", {}, h("a", { href: `/api/docs/${encodeURIComponent(id)}/${d.id}` }, d.name), ` ${d.kind}, ${fmtDate(d.at)}, ${d.by}`,
        h("span", { class: "muted" }, ` Source: ${d.source || "Unknown (legacy)"}; source version: ${d.source_version || "Unknown (legacy)"}; reason: ${d.reason || "Unknown (legacy)"}.`)),
      !d.generated && h("button", { class: "alt", onclick: () => read(d, row) }, "Read with AI")));
      if (out.dataset.documentId === String(d.id)) row.append(out);
      return row; })) : h("p", {}, "No documents yet."),
    h("div", { class: "row" }, h("button", { class: "alt", onclick: gapCheck }, "Check Documents for Gaps")),
    gapOut,
    analysisOut,
    recordedChangeForm("doc-upload", "Add document", [h("div", { class: "row" }, kind, file)], upload), c.documents.some((d) => String(d.id) === out.dataset.documentId) ? null : out);
}

const fundingAi = {};
function fundingPanel(c, id, refresh, savedFields = [], session = caseSession) {
  const f = c.funding;
  const canAct = ["Grants and Evidence Officer", "Retrofit Programme Manager", "Programme Support Officer"].includes(me.user.role);
  const ta = h("textarea", { name: "funding-draft", autocomplete: "off", "aria-label": "Funding application draft", rows: 10 });
  const identity = fundingAi[id]?.record_id || "manual";
  ta.dataset.caseFieldKey = JSON.stringify(["funding", identity]);
  ta.caseBinding = { kind: "funding", id: identity };
  ta.value = f.draft || "";
  const fundNote = h("div", {}, fundingAi[id] ? [h("p", { class: "muted" }, fundingAi[id].label), aiNotes(fundingAi[id], null, () => ta.value)] : null);
  const ref = h("input", { "aria-label": "Application event evidence reference", name: "application-evidence", autocomplete: "off", spellcheck: "false" });
  const step = (action, text) => refresh(() => api(`/api/cases/${encodeURIComponent(id)}/funding`, { action, text }), [action === "save_draft" ? ta : ref]);
  if (f.status === "Confirmed") {
    const panel = h("section", { class: "card" }, h("h2", {}, "Funding application"), h("p", {}, `Application confirmation recorded. Route: ${f.route}${f.reference ? `, reference ${f.reference}` : ""}.`),
      h("p", { class: "muted" }, "Application status is not a grant award or cash receipt. See the separate grant evidence."));
    restoreBoundFields(savedFields, panel, "funding", session);
    return panel;
  }
  const need = c.checklist.filter((x) => !x.present).map((x) => x.kind);
  const panel = h("section", { class: "card" }, h("h2", {}, "Funding application"),
    h("p", {}, `Route: ${f.route}. Status: ${f.status}.${need.length ? ` Still needed: ${need.join(", ")}.` : " All evidence is in."}`),
    h("p", { class: "muted" }, "AI drafts the wording. A person approves it and submits it to the funder. The system never submits."),
    h("div", { class: "row" }, h("button", { onclick: () => refresh(async () => { fundingAi[id] = (await api(`/api/cases/${encodeURIComponent(id)}/funding-draft`, modeBody({}))).ai; }) }, "Draft application with AI")),
    fundNote,
    ta,
    canAct ? h("div", { class: "row" },
      h("button", { class: "alt", onclick: () => step("save_draft", ta.value) }, "Save my changes"),
      ["Draft ready", "Approved", "Submitted"].includes(f.status) && h("label", {}, "Application event evidence reference", ref),
      f.status === "Draft ready" && h("button", { onclick: () => step("approve", ref.value) }, `Approve as ${me.user.name}`),
      f.status === "Approved" && h("button", { onclick: () => step("submit", ref.value) }, "Record that I submitted it"),
      f.status === "Submitted" && h("button", { onclick: () => step("confirm", ref.value) }, "Record application confirmation"))
      : h("p", { class: "muted" }, "Only a designated human financial authority can approve or record submission and confirmation."),
    f.approved_by && h("p", { class: "muted" }, `Approved by ${f.approved_by}.`));
  restoreBoundFields(savedFields, panel, "funding", session);
  return panel;
}

const IMPORT_FIELD_LABELS = { reference: "Reference", address: "Address", postcode: "Postcode", stage: "Stage", status: "Status", owner: "Owner" };
const IMPORT_MATCH_LABELS = { exact: "Matched by name", alias: "Matched by a similar name", unmapped: "Not found" };
const IMPORT_XLSX_LIMIT = 5 * 1024 * 1024;

function bytesToBase64(buffer) {
  const bytes = new Uint8Array(buffer);
  let binary = "";
  for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(binary);
}

function importWorkbookResult(r) {
  const fields = Object.keys(IMPORT_FIELD_LABELS);
  const shown = r.rows.length;
  return h("div", {},
    h("p", { class: "notice" }, r.message),
    h("p", {}, `Sheet "${r.sheet}": ${r.ready} rows are ready to bring in and ${r.to_fix_count} need fixing. ${r.matched_existing} match a home we already have a record for.`),
    h("h2", {}, "How we matched your columns"),
    h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "How we matched your columns" },
      h("table", {}, h("caption", { class: "sr-only" }, "Your columns and the details they were matched to"),
        h("thead", {}, h("tr", {}, ["Detail we need", "Your column", "How we matched it"].map((x) => h("th", { scope: "col" }, x)))),
        h("tbody", {}, r.columns.map((c) => h("tr", {}, h("td", {}, IMPORT_FIELD_LABELS[c.field] || c.field), h("td", {}, c.header || "Not found"), h("td", {}, IMPORT_MATCH_LABELS[c.how] || c.how)))))),
    r.unmapped_headers.length ? h("p", {}, `Columns we did not use: ${r.unmapped_headers.join(", ")}.`) : null,
    h("h2", {}, "Conflicts to resolve"),
    r.conflicts.length ? h("ul", {}, r.conflicts.map((x) => h("li", {}, x))) : h("p", {}, "No conflicts found."),
    h("h2", {}, "Row by row"),
    h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "Row by row" },
      h("table", {}, h("caption", { class: "sr-only" }, "Each row of your spreadsheet with what we found"),
        h("thead", {}, h("tr", {}, [h("th", { scope: "col" }, "Row"), ...fields.map((f) => h("th", { scope: "col" }, IMPORT_FIELD_LABELS[f])), h("th", { scope: "col" }, "Result")])),
        h("tbody", {}, r.rows.map((x) => h("tr", {}, h("td", {}, String(x.row)), ...fields.map((f) => h("td", {}, x.values[f] || "")), h("td", {}, x.ready ? "Ready" : `To fix: ${x.problems.join("; ")}`)))))),
    r.rows_total > shown ? h("p", { class: "muted" }, `Showing the first ${shown} of ${r.rows_total} rows.`) : null);
}

function importView() {
  const out = h("div", {});
  const file = h("input", { type: "file", accept: ".csv,text/csv,.xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", id: "f" });
  file.addEventListener("change", AsyncAction.handler(async () => {
    if (!file.files.length) return;
    try {
      const chosen = file.files[0];
      if (/\.xlsx$/i.test(chosen.name)) {
        if (chosen.size > IMPORT_XLSX_LIMIT) throw new Error("That workbook is larger than 5 MB. Save a smaller copy and try again.");
        const r = await api("/api/import-check", { name: chosen.name, xlsx_base64: bytesToBase64(await chosen.arrayBuffer()) });
        out.replaceChildren(importWorkbookResult(r));
        return;
      }
      const text = await chosen.text();
      const r = await api("/api/import-check", { text });
      out.replaceChildren(
        h("p", { class: "notice" }, r.message),
        h("p", {}, `${r.ready} rows are ready to bring in. ${r.matched_existing} match a home we already have a record for.`),
        h("p", {}, "We found these columns: ", Object.entries(r.columns).map(([k, v]) => `${k}: ${v || "not found"}`).join("; ")),
        r.to_fix.length ? h("div", {}, h("h2", {}, "Rows to fix"), h("ul", {}, r.to_fix.map((x) => h("li", {}, `Row ${x.row}: ${x.problem}`)))) : h("p", {}, "No rows need fixing."));
    } catch (e) { out.replaceChildren(h("p", { class: "err" }, e.message)); }
  }));
  show(h("a", { class: "back", href: "#/" }, "Back to the list"), h("h1", {}, "Check a spreadsheet"),
    h("p", {}, "Choose a spreadsheet saved as CSV or Excel (.xlsx). We match the columns for you, show any conflicts and list each row with anything to fix. Your file is never changed."),
    h("p", {}, "Rejected import batches, failed model calls, stranded tasks and conflicting source values are tracked in the ",
      h("a", { href: "#/exceptions" }, "data steward and operator exception queue"), "."),
    h("label", { for: "f" }, "Spreadsheet (CSV or Excel .xlsx)"), file, out);
}

const EXCEPTIONS_READ_ERROR = "The exception queue could not load, so conflicting source values and operational failures cannot be verified right now. Owner: application support. Next action: choose Check again, then contact application support if it continues.";
const EXCEPTIONS_DENIED = "Access to the exception queue is restricted to named data stewards and digital operators (or a programme manager before roles are named). Owner: the programme owner. Next action: ask the programme owner to name a data steward and a digital operator before opening this queue.";

function exceptionActionLabel(action) {
  if (action === "request_rerun") return "Request human re-run";
  if (action === "resolve_by_owner") return "Record owner resolution";
  return "Keep on hold";
}

function exceptionStatusLabel(status) {
  if (status === "held") return "Paused for human review";
  if (status === "rerun_requested") return "Human re-run requested";
  if (status === "closed") return "Closed by named owner";
  return "Open for review";
}

function exceptionKindLabel(item) {
  const kind = typeof item === "string" ? item : (item.failure_category || item.kind);
  if (kind === "source_conflict") return "Conflicting source values";
  if (kind === "identity_conflict") return "Identity conflict";
  if (kind === "failed_import") return "Failed import";
  if (kind === "failed_ai_run") return "Failed model call";
  if (kind === "failed_integration") return "Failed integration";
  if (kind === "stranded_task") return "Stranded task";
  return String(kind || "Exception");
}

function exceptionRoleLabel(code) {
  if (code === "data_steward") return "Data steward (source conflicts, identity conflicts and failed imports)";
  if (code === "digital_operator") return "Digital operator (failed model calls, failed integrations and stranded tasks)";
  return String(code || "Unassigned");
}

function exceptionTime(value) {
  if (value == null || value === "") return "Unknown";
  const text = String(value);
  if (/^\d{4}-\d{2}-\d{2}$/.test(text)) {
    const day = new Date(`${text}T00:00:00Z`);
    return Number.isNaN(day.getTime()) ? text
      : `${new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeZone: "UTC" }).format(day)} (${text})`;
  }
  const parsed = new Date(text);
  return Number.isNaN(parsed.getTime()) ? text
    : `${new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" }).format(parsed)} UTC`;
}

function exceptionOriginalSummary(orig) {
  if (!orig || typeof orig !== "object") return "Preserved as recorded";
  const parts = [];
  if (orig.case_id) parts.push(`case ${orig.case_id}`);
  if (orig.id) parts.push(`record ${orig.id}`);
  if (orig.batch_id) parts.push(`batch ${orig.batch_id}`);
  if (orig.source_name) parts.push(`file ${orig.source_name}`);
  if (orig.source_sha256) parts.push(`sha256 ${String(orig.source_sha256).slice(0, 12)}`);
  if (orig.at) parts.push(`recorded ${exceptionTime(orig.at)}`);
  return parts.length ? `Preserved without overwrite (${parts.join(", ")})` : "Preserved without overwrite";
}

function validExceptionQueuePayload(data) {
  return Boolean(data && typeof data === "object"
    && (data.state === "ok" || data.state === "roles_not_named")
    && data.banner && typeof data.banner === "object"
    && typeof data.banner.state === "string"
    && typeof data.banner.text === "string"
    && Array.isArray(data.items)
    && Array.isArray(data.sources)
    && Array.isArray(data.unrouted)
    && data.access && typeof data.access === "object");
}

function renderExceptionOutageSection(banner, sources, unrouted) {
  const detected = banner.state === "outage";
  const clear = banner.state === "no_known_outage";
  const tone = detected ? "danger" : clear ? "ok" : "wait";
  const prefix = detected ? "Outage detected" : clear ? "No outage recorded" : "Service health unverified";
  const components = banner.components && typeof banner.components === "object"
    ? Object.entries(banner.components) : [];
  const nextSteps = Array.isArray(banner.next_steps) ? banner.next_steps : [];
  const sourceList = Array.isArray(sources) ? sources : [];
  const unroutedList = Array.isArray(unrouted) ? unrouted : [];
  return h("section", { class: "card screen-evidence", "aria-label": "Service and outage status" },
    h("h2", {}, "Service and outage status"),
    h("p", { class: `status-line ${tone}`, role: "status" }, `${prefix}: ${banner.text}`),
    components.length ? h("div", {},
      h("h3", {}, "Affected services"),
      h("ul", {}, components.map(([name, info]) => h("li", {},
        h("code", { translate: "no" }, name),
        `: ${info && info.note ? info.note : "Suspended"}`,
        info && info.since ? ` (since ${exceptionTime(info.since)})` : "")))) : null,
    nextSteps.length ? h("div", {},
      h("h3", {}, "What staff should do now"),
      h("ul", {}, nextSteps.map((step) => h("li", {}, String(step))))) : null,
    sourceList.length ? h("div", {},
      h("h3", {}, "Feed connection status"),
      h("ul", {}, sourceList.map((line) => h("li", {}, String(line))))) : null,
    unroutedList.length ? h("div", {},
      h("h3", {}, "Unrouted records requiring attention"),
      h("ul", {}, unroutedList.map((line) => h("li", {}, String(line))))) : null);
}

function renderExceptionRecoveryForm(item, index, reload) {
  const trail = Array.isArray(item.audit_trail) ? item.audit_trail : [];
  const trailBlock = [
    h("h4", {}, "Recorded recovery audit trail"),
    trail.length
      ? h("ol", {}, trail.map((entry) => h("li", {},
        `${exceptionActionLabel(entry.action)} by ${entry.by || "Unknown"} (${exceptionTime(entry.at)}): ${entry.reason || "No reason recorded"}. Replayed: ${entry.replayed ? "Yes" : "No"}. Released: ${entry.released ? "Yes" : "No"}.`)))
      : h("p", { class: "muted" }, "No recovery decisions recorded yet."),
  ];
  if (item.status === "closed" || !item.recovery_key) {
    return h("div", {},
      h("p", { class: "muted", role: "status" },
        item.status === "closed"
          ? "Closed by the named owner. No further recovery action can be recorded on this item."
          : "This item has no stable recovery key and must be inspected directly in its source record."),
      ...trailBlock);
  }
  const actionId = `ex-action-${index}`;
  const reasonId = `ex-reason-${index}`;
  const hintId = `ex-hint-${index}`;
  const errId = `ex-err-${index}`;
  const policyActions = item.recovery_policy?.allowed_actions || item.recovery_context?.allowed_actions;
  const actions = Array.isArray(policyActions) && policyActions.length
    ? policyActions
    : ["request_rerun", "resolve_by_owner"];
  const actionSelect = h("select", { id: actionId, name: "action", autocomplete: "off" },
    actions.map((act) => h("option", { value: act }, exceptionActionLabel(act))));
  const errNode = h("p", { id: errId, class: "field-error", role: "alert", hidden: true });
  const statusNode = h("p", { class: "muted", role: "status", "aria-live": "polite" });
  const reasonInput = h("textarea", {
    id: reasonId, name: "reason", rows: "2", maxlength: "400", autocomplete: "off",
    "aria-describedby": `${hintId} ${errId}`,
    placeholder: "Example: Checked source file against supplier log; keeping paused until named owner confirms.",
  });
  const submitBtn = h("button", { type: "submit" }, "Record controlled recovery decision");
  const form = h("form", { class: "safety-step", onsubmit: async (event) => {
    event.preventDefault();
    const reason = reasonInput.value.trim();
    if (!reason) {
      reasonInput.setAttribute("aria-invalid", "true");
      errNode.hidden = false;
      errNode.textContent = "Enter the audit reason before recording a recovery decision. Owner: you, as the signed-in steward or operator. Next action: explain what you checked and why this decision applies.";
      reasonInput.focus();
      return;
    }
    reasonInput.removeAttribute("aria-invalid");
    errNode.hidden = true;
    errNode.textContent = "";
    submitBtn.disabled = true;
    submitBtn.setAttribute("aria-busy", "true");
    statusNode.textContent = "Recording controlled recovery decision.";
    try {
      await api("/api/exceptions/recovery", { key: item.recovery_key, action: actionSelect.value, reason });
      form.dataset.unsaved = "";
      await reload(`Recorded ${exceptionActionLabel(actionSelect.value).toLowerCase()} for ${item.id}. No automatic replay or external release was performed.`);
    } catch (error) {
      submitBtn.disabled = false;
      submitBtn.removeAttribute("aria-busy");
      statusNode.textContent = "";
      if (!error || error.name === "AbortError" || error.status === 401) return;
      errNode.hidden = false;
      errNode.textContent = ownedNotice(error.message, "check the audit reason and recorded recovery history before trying again.");
      reasonInput.focus();
    }
  } },
  h("label", { for: actionId }, "Controlled recovery action"),
  actionSelect,
  h("label", { for: reasonId }, "Audit reason (required, recorded in the audit log)"),
  reasonInput,
  h("p", { id: hintId, class: "field-hint muted" },
    "Recording a decision appends an audited human request only. Nothing replays a model call, re-imports a batch, overwrites an original source value or contacts a resident."),
  errNode, statusNode, submitBtn);
  reasonInput.addEventListener("input", () => {
    form.dataset.unsaved = reasonInput.value.trim() ? "true" : "";
    if (reasonInput.value.trim()) {
      reasonInput.removeAttribute("aria-invalid");
      errNode.hidden = true;
      errNode.textContent = "";
    }
  });
  return h("div", {}, form, ...trailBlock);
}

async function exceptionsView(savedNotice = "") {
  const back = h("a", { class: "back", href: typeof queueHref === "function" ? queueHref() : "#/" }, "Back to the list");
  const title = h("h1", {}, "Data steward and digital operator exception queue");
  show(back, title, h("p", { role: "status", "aria-live": "polite" }, "Loading exception queue."));
  let data = null;
  let message = EXCEPTIONS_READ_ERROR;
  try {
    const raw = await api("/api/exceptions");
    if (validExceptionQueuePayload(raw)) data = raw;
  } catch (error) {
    if (error && (error.name === "AbortError" || error.status === 401)) return;
    if (error && error.status === 403) message = EXCEPTIONS_DENIED;
  }
  const recheck = h("p", {}, h("button", { type: "button", class: "alt", onclick: () => exceptionsView() }, "Check again"));
  if (!data) {
    return show(back, title, h("p", { role: "alert", class: "err" }, message), recheck);
  }
  const noticeBanner = savedNotice
    ? h("p", { class: "status-line ok", role: "status", "aria-live": "polite" }, savedNotice)
    : null;
  const roleMap = data.access.roles && typeof data.access.roles === "object" ? data.access.roles : {};
  const viewerEmail = Object.keys(roleMap)[0] || (typeof me === "object" && me?.user?.email) || "Signed-in staff";
  if (data.state === "roles_not_named") {
    return show(back, title, noticeBanner,
      h("section", { class: "card blocked", "aria-label": "Operator access and scope" },
        h("h2", { class: "blocked-title" }, "Operator access and scope: roles not yet named"),
        h("p", {}, data.unrouted[0] || "No data steward or digital operator is named yet."),
        h("p", { class: "muted" }, data.note || ""),
        h("dl", {},
          h("dt", {}, "Signed-in viewer"), h("dd", {}, h("code", { translate: "no" }, viewerEmail)),
          h("dt", {}, "Named roles"), h("dd", {}, "None named yet (no data steward and no digital operator)"),
          h("dt", {}, "Owner"), h("dd", {}, "Programme owner"),
          h("dt", {}, "Next action"), h("dd", {}, "Ask the programme owner to name a data steward and a digital operator before opening exception items."))),
      renderExceptionOutageSection(data.banner, data.sources, data.unrouted.slice(1)),
      recheck);
  }
  const rawHash = typeof location !== "undefined" && typeof location.hash === "string" ? location.hash : "#/exceptions";
  const params = new URLSearchParams(rawHash.split("?")[1] || "");
  const selectedKind = params.get("kind") || "";
  const selectedStatus = params.get("status") || "";
  const viewerRoles = Array.isArray(data.access.viewer_roles) ? data.access.viewer_roles : (roleMap[viewerEmail] || []);
  const allowedKinds = Array.isArray(data.access.allowed_kinds) ? data.access.allowed_kinds : [];
  const isConflict = (item) => item.kind === "source_conflict" || item.kind === "identity_conflict";
  const filtered = data.items.filter((item) => {
    const itemCategory = isConflict(item) ? item.kind : (item.failure_category || item.kind);
    if (selectedKind && itemCategory !== selectedKind) return false;
    if (selectedStatus && item.status !== selectedStatus) return false;
    return true;
  });
  const conflicts = filtered.filter(isConflict);
  const failures = filtered.filter((item) => !isConflict(item));
  const showConflicts = allowedKinds.some((k) => k === "source_conflict" || k === "identity_conflict") || conflicts.length > 0;
  const showFailures = allowedKinds.some((k) => k !== "source_conflict" && k !== "identity_conflict") || failures.length > 0;

  const kindSelect = h("select", { id: "ex-filter-kind", name: "kind", autocomplete: "off" },
    h("option", { value: "" }, "All permitted categories"),
    [["source_conflict", "Conflicting source values"], ["identity_conflict", "Identity conflicts"],
      ["failed_import", "Failed imports"], ["failed_ai_run", "Failed model calls"],
      ["stranded_task", "Stranded tasks"]]
      .map(([val, text]) => h("option", { value: val }, text)));
  kindSelect.value = selectedKind;
  const statusSelect = h("select", { id: "ex-filter-status", name: "status", autocomplete: "off" },
    h("option", { value: "" }, "All recovery states"),
    [["open", "Open for review"], ["held", "Paused for human review"],
      ["rerun_requested", "Human re-run requested"], ["closed", "Closed by named owner"]]
      .map(([val, text]) => h("option", { value: val }, text)));
  statusSelect.value = selectedStatus;
  const filterForm = h("form", { class: "card", onsubmit: (event) => {
    event.preventDefault();
    const next = new URLSearchParams();
    if (kindSelect.value) next.set("kind", kindSelect.value);
    if (statusSelect.value) next.set("status", statusSelect.value);
    const query = next.toString();
    if (typeof location !== "undefined") location.hash = query ? `#/exceptions?${query}` : "#/exceptions";
  } },
  h("h2", {}, "Filter visible exceptions"),
  h("div", { class: "row" },
    h("div", {}, h("label", { for: "ex-filter-kind" }, "Exception category"), kindSelect),
    h("div", {}, h("label", { for: "ex-filter-status" }, "Recovery state"), statusSelect)),
  h("p", { class: "row" },
    h("button", { type: "submit" }, "Apply queue filters"),
    (selectedKind || selectedStatus) ? h("a", { class: "btn alt", href: "#/exceptions" }, "Show all permitted items") : null));

  let formIndex = 0;
  const reload = (msg) => exceptionsView(msg);
  const conflictCards = conflicts.map((item) => {
    const idx = ++formIndex;
    const caseId = item.original_source?.case_id || null;
    const values = Array.isArray(item.values) ? item.values : [];
    return h("article", { class: "card screen-record" },
      h("div", { class: "row between" },
        h("h3", {}, `${exceptionKindLabel(item)}: ${item.summary || item.id}`),
        h("span", { class: "flag" }, exceptionStatusLabel(item.status))),
      h("dl", {},
        h("dt", {}, "Record"), h("dd", {},
          caseId ? h("a", { href: `#/case/${encodeURIComponent(caseId)}` }, caseId) : null,
          caseId ? " " : null,
          h("code", { translate: "no" }, item.id)),
        h("dt", {}, "Recovery key"), h("dd", {}, h("code", { translate: "no" }, item.recovery_key || item.ref || item.id)),
        h("dt", {}, "Correlation ID"), h("dd", {}, h("code", { translate: "no" }, item.correlation_id || "Unknown")),
        h("dt", {}, "Resolution owner"), h("dd", {}, h("code", { translate: "no" }, item.resolution_owner || item.owner || "Data steward")),
        h("dt", {}, "Eligibility"), h("dd", {},
          `${item.eligibility || "Unknown"} (${item.unresolved_eligibility ? "unresolved eligibility preserved; no winning source is selected automatically" : "recorded"})`),
        h("dt", {}, "Original source"), h("dd", {}, exceptionOriginalSummary(item.original_source)),
        h("dt", {}, "Recovery guidance"), h("dd", {}, item.recovery_context?.runbook || item.runbook || "Compare both source values with the named resolution owner.")),
      h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": `Competing source values for ${item.id}` },
        h("table", {},
          h("caption", { class: "sr-only" }, `Competing source values for ${item.id} with source, date and version`),
          h("thead", {}, h("tr", {},
            ["Value", "Source", "Date", "Version"].map((col) => h("th", { scope: "col" }, col)))),
          h("tbody", {}, values.map((val) => h("tr", {},
            h("th", { scope: "row" }, val.value == null ? "Unknown" : String(val.value)),
            h("td", {}, val.source || "Unknown"),
            h("td", {}, exceptionTime(val.date)),
            h("td", {}, h("code", { translate: "no" }, val.version || "unversioned"))))))),
      renderExceptionRecoveryForm(item, idx, reload));
  });

  const failureCards = failures.map((item) => {
    const idx = ++formIndex;
    const caseId = item.original_source?.case_id || null;
    const sourceRef = item.recovery_context?.ref || item.ref || item.id;
    return h("article", { class: "card screen-record" },
      h("div", { class: "row between" },
        h("h3", {}, `${exceptionKindLabel(item)}: ${item.summary || item.id}`),
        h("span", { class: "flag" }, exceptionStatusLabel(item.status))),
      h("dl", {},
        h("dt", {}, "Failure category"), h("dd", {},
          `${exceptionKindLabel(item)} (`, h("code", { translate: "no" }, item.failure_category || item.kind), ")"),
        h("dt", {}, "Failure detail"), h("dd", {}, item.error || "Recorded failure"),
        h("dt", {}, "Owner"), h("dd", {},
          h("code", { translate: "no" }, item.owner || "Unassigned"),
          item.owner_role ? ` (${item.owner_role})` : ""),
        h("dt", {}, "Recovery key"), h("dd", {}, h("code", { translate: "no" }, item.recovery_key || sourceRef)),
        h("dt", {}, "Correlation ID"), h("dd", {}, h("code", { translate: "no" }, item.correlation_id || "Unknown")),
        h("dt", {}, "Source reference"), h("dd", {},
          caseId ? h("a", { href: `#/case/${encodeURIComponent(caseId)}` }, caseId) : null,
          caseId ? " " : null,
          h("code", { translate: "no" }, sourceRef)),
        h("dt", {}, "Eligibility"), h("dd", {},
          `${item.eligibility || "Unknown"} (${item.unresolved_eligibility ? "unresolved eligibility preserved without silent overwrite" : "recorded"})`),
        h("dt", {}, "Original source"), h("dd", {}, exceptionOriginalSummary(item.original_source)),
        h("dt", {}, "Recovery guidance"), h("dd", {}, item.recovery_context?.runbook || item.runbook || "Investigate the failure before recording a controlled recovery action.")),
      renderExceptionRecoveryForm(item, idx, reload));
  });

  show(back, title, noticeBanner,
    h("section", { class: "card screen-evidence", "aria-label": "Operator access and scope" },
      h("h2", {}, "Operator access and scope"),
      h("p", {}, data.note || "Viewing changes nothing. Recovery is a recorded, audited human request; nothing is replayed, corrected, re-sent or released automatically."),
      h("dl", {},
        h("dt", {}, "Signed-in viewer"), h("dd", {}, h("code", { translate: "no" }, viewerEmail)),
        h("dt", {}, "Scoped queue roles"), h("dd", {}, viewerRoles.length ? viewerRoles.map(exceptionRoleLabel).join("; ") : "Scoped read access"),
        h("dt", {}, "Permitted item kinds"), h("dd", {}, allowedKinds.length ? allowedKinds.join(", ") : "None"),
        h("dt", {}, "Category ownership"), h("dd", {},
          data.access.scope && typeof data.access.scope === "object"
            ? Object.entries(data.access.scope).map(([k, r]) => `${k}: ${r}`).join("; ")
            : "Scoped by role"))),
    renderExceptionOutageSection(data.banner, data.sources, data.unrouted),
    filterForm,
    showConflicts ? h("section", { class: "screen-evidence", "aria-label": "Conflicting source values" },
      h("h2", {}, `Conflicting source values (${conflicts.length})`),
      conflictCards.length ? conflictCards
        : h("p", { class: "empty" }, "No conflicting source values match this view. Disconnected feeds in the service status above remain unverified, not clear.")) : null,
    showFailures ? h("section", { class: "screen-evidence", "aria-label": "Operational failures and stranded tasks" },
      h("h2", {}, `Failed imports, failed model calls and stranded tasks (${failures.length})`),
      failureCards.length ? failureCards
        : h("p", { class: "empty" }, "No failed imports, failed model calls or stranded tasks match this view. Disconnected feeds in the service status above remain unverified, not clear.")) : null,
    recheck);
}

async function signOut(switchAccount) {
  try {
    const r = await api("/api/logout", { switchAccount });
    me = null; briefingBox = null; clearPhoto();
    if (typeof aftercareScreens !== "undefined") aftercareScreens.reset();
    if (typeof employeeChat !== "undefined") employeeChat.reset(true);
    if (r && r.redirect) { location.href = r.redirect; return; }
    location.href = "/";
  } catch (e) { document.getElementById("account-error").textContent = e.message; }
}
async function bootstrapWorkspace() {
  await requireWorkspaceScripts("", false);
  workspaceStatus.textContent = "";
  document.getElementById("signout").addEventListener("click", AsyncAction.handler(() => signOut(false)));
  document.getElementById("switch-account").addEventListener("click", AsyncAction.handler(() => signOut(true)));
  await start();
}
document.querySelector(".skip-link").addEventListener("click", (event) => { event.preventDefault(); app.focus(); });
document.addEventListener("keydown", (e) => {
  const menu = document.getElementById("account");
  if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
});
document.addEventListener("click", (e) => {
  const menu = document.getElementById("account");
  if (menu && !menu.contains(e.target)) menu.open = false;
  if (e.defaultPrevented) return;
  const jump = e.target?.closest?.("a[data-jump]");
  if (!jump) return;
  e.preventDefault();
  const target = document.getElementById(jump.getAttribute("data-jump"));
  target?.focus?.();
  target?.scrollIntoView?.({ block: "start" });
});
window.addEventListener("hashchange", () => me && route());
function startupFailed(error) {
  if (error.status === 401) return;
  workspaceStatus.textContent = `Workspace unavailable: ${error.message}`;
  show(h("h1", {}, "Workspace unavailable"),
    h("p", { class: "err", role: "alert" }, ownedNotice(`Could not start the workspace: ${error.message}`, `${startupRetryAction(error)}, then contact application support if it continues.`)),
    error.reloadWorkspace
      ? h("button", { type: "button", onclick: () => location.reload() }, "Reload workspace")
      : h("button", { type: "button", onclick: () => start().catch(startupFailed) }, "Try again"));
  workspaceReady();
}
bootstrapWorkspace().catch(startupFailed);

// ---- Overview, Visits, Funding screens
const NS = "http://www.w3.org/2000/svg";
const svg = (tag, attrs, ...kids) => {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) el.setAttribute(k, v);
  kids.flat().forEach((k) => k && el.append(k.nodeType ? k : document.createTextNode(k)));
  return el;
};

function bars(title, data, link) {
  const max = Math.max(1, ...data.map((d) => d.n));
  const rowH = 24;
  const g = svg("svg", { viewBox: `0 0 480 ${data.length * rowH + 4}`, class: "chart", role: "img", "aria-label": title },
    data.map((d, i) => {
      const bar = svg("g", {}, svg("text", { x: 0, y: i * rowH + 16, class: "lbl" }, d.label),
        svg("rect", { x: 190, y: i * rowH + 4, width: Math.max(2, (d.n / max) * 240), height: 16, class: "bar" }),
        svg("text", { x: 190 + (d.n / max) * 240 + 6, y: i * rowH + 16, class: "lbl" }, String(d.n)));
      return bar;
    }));
  const table = h("details", { class: "chart-data" },
    h("summary", {}, "Show this chart as a table", h("span", { class: "sr-only" }, `: ${title}`)),
    h("div", { class: "table-scroll", role: "region", tabindex: "0", "aria-label": `${title} table` },
      h("table", {}, h("caption", { class: "sr-only" }, title), h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Group"), h("th", { scope: "col" }, "Cases"))),
        h("tbody", {}, data.length ? data.map((d) => h("tr", {}, h("th", { scope: "row" }, d.label), h("td", {}, String(d.n))))
          : h("tr", {}, h("td", { colspan: "2" }, "No cases recorded."))))));
  return h("section", { class: "card" }, h("h2", {}, title), g, table, link);
}

const OV_TILES = [["", "Open cases"], ["hazard", "Safety issues open"], ["long", "Waiting 60+ days"], ["nodecision", "Awaiting resident decision"], ["fundingprog", "Funding in progress"], ["support", "Residents needing extra support"]];
const ovState = { flag: "", area: "" };
const MAP_SIGNALS = {
  normal: { label: "Normal", code: "O" },
  long: { label: "Waiting 60+ days", code: "W" },
  hazard: { label: "Safety issue open", code: "!" },
};

const SENSOR_STATES = {
  fresh: { short: "Sensor recent", mark: "\u2713" },
  stale: { short: "Sensor reading out of date", mark: "!" },
  offline: { short: "Sensor offline", mark: "!" },
  "no-readings": { short: "No sensor readings", mark: "\u2013" },
  "consent-withheld": { short: "Sensor readings withheld", mark: "\u2013" },
  unavailable: { short: "Sensor readings unavailable", mark: "?" },
  restricted: { short: "Sensor readings not shown for your role", mark: "\u2013" },
  "not-connected": { short: "Sensors not connected", mark: "\u2013" },
  "not-loaded": { short: "Sensor status not loaded", mark: "\u2013" },
  "future-dated": { short: "Sensor time unclear", mark: "?" },
};
const sensorInfo = (p) => SENSOR_STATES[p.sensor?.state] || { short: "Sensor status unknown", mark: "?" };
const sensorAlert = (p) => Boolean(p.sensor?.alert);
const sensorReading = (sensor) => {
  const parts = [];
  if (typeof sensor?.temperature_c === "number") parts.push(`${sensor.temperature_c} \u00b0C`);
  if (typeof sensor?.humidity_pct === "number") parts.push(`${sensor.humidity_pct}% relative humidity`);
  return parts.join(", ");
};
const MAP_GAUGES = [["temperature_c", "Temperature", "degC", 0, 40], ["humidity_pct", "Relative humidity", "%RH", 0, 100]];
// Gauges repeat the text values; each carries its number as text, so no meaning relies on the bar.
const sensorGauges = (sensor) => {
  const items = MAP_GAUGES.filter(([key]) => typeof sensor?.[key] === "number").map(([key, name, unit, min, max]) => {
    const value = sensor[key];
    const id = `map-gauge-${key}`;
    return h("div", { class: "map-gauge" }, h("label", { for: id }, `${name}: ${value} ${unit}`),
      h("meter", { id, min, max, value: Math.min(max, Math.max(min, value)), "aria-label": `${name} ${value} ${unit}, scale ${min} to ${max}` }, `${value} ${unit}`),
      h("span", { class: "map-gauge-scale", "aria-hidden": "true" }, `${min}`, h("span", {}, `${max} ${unit}`)));
  });
  const old = ["stale", "offline"].includes(sensor?.state);
  return h("div", { class: `map-gauges${old ? " out-of-date" : ""}`, hidden: !items.length }, items,
    old && items.length ? h("p", { class: "muted" }, "Out of date: last values received.") : null);
};
const sensorBadge = (p) => h("span", { class: `sensor-badge${sensorAlert(p) ? " alert" : ""}` },
  h("span", { "aria-hidden": "true" }, sensorInfo(p).mark), ` ${sensorInfo(p).short}`);
const sensorLine = (p) => [sensorInfo(p).short, sensorReading(p.sensor)].filter(Boolean).join(", ");
const withSensor = (base, p) => p.sensor ? `${base}. ${sensorLine(p)}` : base;
const sensorTimeText = (sensor) => {
  if (!sensor?.observed_at) return "No reading time recorded";
  const when = new Date(sensor.observed_at);
  const age = Math.max(0, Math.round((sensor.age_seconds || 0) / 60));
  return `${when.toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "Europe/London" })} (UK time), ${age < 120 ? `${age} minutes` : age < 2880 ? `${Math.round(age / 60)} hours` : `${Math.round(age / 1440)} days`} ago`;
};

function mapSymbol(kind) {
  const shape = kind === "hazard" ? svg("path", { d: "M14 2 L26 26 H2 Z" })
    : kind === "long" ? svg("rect", { x: 2, y: 2, width: 24, height: 24 })
      : svg("circle", { cx: 14, cy: 14, r: 12 });
  return h("span", { class: `map-symbol ${kind}`, "aria-hidden": "true" },
    svg("svg", { viewBox: "0 0 28 28", focusable: "false" }, shape),
    h("span", { class: "marker-code" }, MAP_SIGNALS[kind].code));
}

function mapAction(marker, action) {
  // Leaflet forwards keys but does not activate custom markers without a popup.
  marker.on("click", action);
  marker.on("keydown", (event) => {
    if (event.originalEvent.key === "Enter" || event.originalEvent.key === " ") {
      event.originalEvent.preventDefault();
      action();
    }
  });
}

function mapPanel(coordinator = null, filters = null) {
  disposeMapPanel?.();
  const signal = routeController.signal;
  const el = h("div", { id: "leaflet", class: "leafmap", role: "region", tabindex: "0", "aria-label": "Map of open cases. Zoom with the buttons, mouse wheel or pinch." });
  const info = h("p", { class: "muted", role: "status", "aria-live": "polite" });
  const tileNote = h("p", { class: "muted", role: "status", "aria-live": "polite" });
  let retryFit = false, autoRetries = 0, retryTimer = null;
  const retry = h("button", { type: "button", class: "alt", hidden: true, onclick: () => {
    autoRetries = 0;
    draw(retryFit);
  } }, "Try the map again");
  const open = coordinator
    ? h("button", { type: "button", class: "alt", onclick: () => {
      collapse(false);
      document.getElementById("coordinator-records").focus();
    } }, "Show these as a list")
    : h("a", { href: "#/all" }, "Show these as a list");
  let map = null, layer = null;
  let selectedId = null;
  let sensorRequest = null, sensorSeq = 0;
  const markers = new Map();
  const title = h("h3", { id: "map-home-title", tabindex: "-1" });
  const address = h("p");
  const caseId = h("dd");
  const stage = h("dd");
  const status = h("dd");
  const sensorState = h("dd");
  const sensorValues = h("dd");
  const sensorWhen = h("dd");
  const sensorSource = h("dd");
  const sensorFeedback = h("p", { class: "muted", role: "status", "aria-live": "polite" });
  const sensorGaugeBox = h("div", { class: "map-gauge-box" });
  const sensorBox = h("div", { class: "map-sensor-box" }, h("h4", {}, "Indoor sensor"),
    h("dl", { class: "map-sensor-list" }, h("dt", {}, "Sensor status"), sensorState, h("dt", {}, "Latest reading"), sensorValues),
    sensorGaugeBox,
    h("dl", { class: "map-sensor-list" }, h("dt", {}, "Last reading time"), sensorWhen, h("dt", {}, "Source"), sensorSource),
    sensorFeedback);
  const cancelSensor = () => {
    sensorSeq++;
    sensorRequest?.abort();
    sensorRequest = null;
  };
  const renderSensor = (sensor) => {
    sensorBox.hidden = false;
    sensorState.replaceChildren(sensorBadge({ sensor }), h("span", { class: "sr-only" }, `. ${sensor?.label || ""}`));
    sensorValues.textContent = sensorReading(sensor) || "No values shown";
    sensorWhen.textContent = sensorTimeText(sensor);
    sensorGaugeBox.replaceChildren(sensorGauges(sensor));
    sensorSource.textContent = sensor?.source || "No synthetic reading shown for this home.";
    sensorFeedback.textContent = sensor?.state === "unavailable"
      ? ownedNotice("Sensor readings unavailable", "select this home again to retry, or open the home and use the ordinary quality check.") : "";
  };
  const loadSensor = async (point) => {
    cancelSensor();
    const my = sensorSeq;
    const request = sensorRequest = new AbortController();
    renderSensor(null);
    sensorState.textContent = "Loading sensor readings\u2026";
    sensorBox.setAttribute("aria-busy", "true");
    sensorFeedback.textContent = "Loading sensor readings\u2026";
    try {
      const sensor = await api(`/api/cases/${encodeURIComponent(point.id)}/sensor-summary`, undefined, request.signal);
      if (signal.aborted || request.signal.aborted || my !== sensorSeq || selectedId !== point.id) return;
      if (!sensor || !Object.hasOwn(SENSOR_STATES, sensor.state)) throw new Error("Invalid sensor summary.");
      renderSensor(sensor);
    } catch (error) {
      if (signal.aborted || request.signal.aborted || my !== sensorSeq || selectedId !== point.id) return;
      renderSensor({ state: error.status === 403 ? "restricted" : "unavailable" });
    } finally {
      if (my === sensorSeq) {
        sensorRequest = null;
        sensorBox.removeAttribute("aria-busy");
      }
    }
  };
  const navigate = h("a", { class: "btn" }, "Open home");
  const specialist = h("a", { class: "btn alt", "data-specialist-view": "", hidden: true }, "Go to specialist view");
  const restoreMarker = (id) => {
    const target = markers.get(id)?.getElement();
    (target?.isConnected ? target : el).focus({ preventScroll: true });
  };
  const closeHome = (restore = true) => {
    if (selectedId === null) return;
    const id = selectedId;
    selectedId = null;
    cancelSensor();
    sensorBox.removeAttribute("aria-busy");
    homeCard.hidden = true;
    if (restore) restoreMarker(id);
  };
  const homeCard = h("section", { class: "map-home-card", hidden: true, "aria-labelledby": "map-home-title" },
    h("div", { class: "map-home-header" }, title,
      h("button", { type: "button", class: "alt map-home-close", "aria-label": "Close home summary",
        onclick: () => closeHome() }, h("span", { "aria-hidden": "true" }, "\u00d7"))),
    address, h("dl", {}, h("dt", {}, "Case"), caseId, h("dt", {}, "Current stage"), stage,
      h("dt", {}, "Map status"), status),
    sensorBox, navigate, specialist);
  const coordKey = (p) => `${p.lat},${p.lon}`;
  const pickerTitle = h("h3", { id: "map-picker-title", tabindex: "-1" });
  const pickerList = h("ul", { class: "plainlist map-picker-list" });
  let pickerOwner = null;
  const closePicker = (restore = true) => {
    if (picker.hidden) return;
    picker.hidden = true;
    pickerList.replaceChildren();
    if (restore && pickerOwner) restoreMarker(pickerOwner);
    pickerOwner = null;
  };
  const picker = h("section", { class: "map-home-card map-picker", hidden: true, "aria-labelledby": "map-picker-title" },
    h("div", { class: "map-home-header" }, pickerTitle,
      h("button", { type: "button", class: "alt map-home-close", "aria-label": "Close home list",
        onclick: () => closePicker() }, h("span", { "aria-hidden": "true" }, "\u00d7"))),
    pickerList);
  const showPicker = (group) => {
    closeHome(false);
    pickerOwner = group[0].id;
    pickerTitle.textContent = `${group.length} homes share this location`;
    pickerList.replaceChildren(...group.map((q) => h("li", {},
      h("button", { type: "button", class: "linkbtn", onclick: () => { closePicker(false); showHome(q); } },
        withSensor(`${q.name}, ${q.id}, ${q.address}, ${MAP_SIGNALS[q.kind].label}`, q)))));
    picker.hidden = false;
    pickerTitle.focus();
  };
  const showHome = (point, focus = true) => {
    closePicker(false);
    const changed = selectedId !== point.id;
    selectedId = point.id;
    title.textContent = point.name || point.id;
    address.textContent = point.address || "Address not included in this map. Open home for permitted details.";
    caseId.textContent = point.id;
    stage.textContent = point.stage || "Unknown";
    status.replaceChildren(mapSymbol(point.kind), MAP_SIGNALS[point.kind].label);
    if (changed || focus || alertsOnly) {
      if (alertsOnly && point.sensor && !["not-loaded", "unavailable"].includes(point.sensor.state)) {
        cancelSensor();
        sensorBox.removeAttribute("aria-busy");
        renderSensor(point.sensor);
      } else loadSensor(point);
    }
    navigate.href = `#/case/${encodeURIComponent(point.id)}`;
    const specialistHref = specialistViewHref(point.id);
    specialist.hidden = !specialistHref;
    if (specialistHref) {
      specialist.href = specialistHref;
      specialist.dataset.specialistView = point.id;
    }
    homeCard.hidden = false;
    if (focus) title.focus();
  };
  const listHead = h("summary", { id: "maplist-h" }, "Show the map areas as a list (keyboard and screen reader friendly)");
  const listEmpty = h("p", { class: "muted", "data-maplist-empty": "", hidden: true }, "No mapped homes in this view. Choose Show these as a list for all selected cases.");
  const listUl = h("ul", { "aria-labelledby": "maplist-h", class: "plainlist" });
  const listBox = h("details", { class: "maplist" }, listHead, listEmpty, listUl);
  let alertsOnly = false;
  const sensorFilterInput = h("input", { type: "checkbox", id: "map-sensor-alerts",
    onchange: () => { alertsOnly = sensorFilterInput.checked; draw(false); } });
  const sensorFilterNote = h("p", { class: "muted", "aria-live": "polite" });
  const sensorFilterRow = Fields.checkRow({ id: "map-sensor-alerts", label: "Show only homes with stale or offline sensors",
    hint: "Applies to individual homes. Zoom in until homes are shown one by one.", control: sensorFilterInput });
  const sensorFilter = h("div", { class: "map-sensor-filter", hidden: Boolean(coordinator) }, sensorFilterRow.block, sensorFilterNote);
  const sidebar = h("aside", { class: "map-info", "aria-label": "Map information and home summary" },
    h("p", {}, "Select a home for a summary, then choose Open home. Escape closes the summary first."),
    h("p", {}, Object.entries(MAP_SIGNALS).map(([kind, signal]) => h("span", { class: `key ${kind}` }, mapSymbol(kind), signal.label))),
    sensorFilter, info, retry, tileNote, listBox, open);
  const mapStage = h("div", { class: "map-stage" }, el, homeCard, picker);
  const filterSlot = filters ? h("div", { class: "map-filter-slot" }, filters) : null;
  const dialog = h("dialog", { class: "map-dialog", "aria-labelledby": "map-title",
    oncancel: (event) => { event.preventDefault(); collapse(); } });
  const toggle = h("button", { type: "button", class: "alt", "aria-expanded": "false",
    onclick: () => dialog.open ? collapse() : expand() }, "Expand map");
  const workspace = h("div", { class: "map-workspace" }, sidebar, mapStage);
  const box = h("section", { class: "card map-panel", "aria-labelledby": "map-title", onkeydown: (event) => {
    if (event.key === "Escape" && !picker.hidden) {
      event.preventDefault();
      event.stopPropagation();
      closePicker();
    } else if (event.key === "Escape" && selectedId !== null) {
      event.preventDefault();
      event.stopPropagation();
      closeHome();
    }
  } }, h("div", { class: "row between" }, h("h2", { id: "map-title", tabindex: "-1" }, "Map of open cases"), toggle),
  workspace);
  const slot = h("div", { class: "map-slot" }, box);
  const resize = () => map?.invalidateSize({ pan: true, animate: false });
  function expand() {
    if (slot.inert) return;
    sidebar.prepend(homeCard, picker);
    if (filters) box.insertBefore(filters, workspace);
    dialog.append(box);
    document.body.append(dialog);
    document.body.classList.add("map-expanded");
    toggle.textContent = "Exit expanded map";
    toggle.setAttribute("aria-expanded", "true");
    dialog.showModal();
    resize();
    toggle.focus({ preventScroll: true });
  }
  function collapse(restore = true) {
    if (!dialog.open) return;
    dialog.close();
    slot.append(box);
    if (filters) filterSlot.append(filters);
    mapStage.append(homeCard, picker);
    dialog.remove();
    document.body.classList.remove("map-expanded");
    toggle.textContent = "Expand map";
    toggle.setAttribute("aria-expanded", "false");
    resize();
    if (restore) toggle.focus({ preventScroll: true });
  }
  const dispose = () => {
    slot.inert = true;
    toggle.disabled = true;
    collapse(false);
    seq++;
    cancelSensor();
    clearTimeout(retryTimer);
    dialog.remove();
    slot.remove();
    map?.remove();
    map = null;
    if (disposeMapPanel === dispose) disposeMapPanel = null;
    signal.removeEventListener("abort", dispose);
  };
  disposeMapPanel = dispose;
  signal.addEventListener("abort", dispose, { once: true });
  const renderList = (d, items = d.items) => {
    const empty = !items.length;
    listEmpty.hidden = !empty;
    if (empty) listEmpty.removeAttribute("hidden");
    else listEmpty.setAttribute("hidden", "");
    listUl.replaceChildren(...items.map((p) => {
      if (d.mode === "clusters") {
        const label = `${p.count} homes, ${p.hazards} with a safety issue open`;
        return h("li", {}, h("button", { type: "button", class: "linkbtn", "aria-label": `${label}. Zoom in to this area`,
          onclick: () => { map.setView([p.lat, p.lon], Math.min(map.getZoom() + 2, 18), { animate: false }); listHead.focus(); } }, label));
      }
      return withSpecialistView(h("li", {}, h("a", { href: `#/case/${encodeURIComponent(p.id)}` }, withSensor(`${p.name}, ${MAP_SIGNALS[p.kind].label}`, p))), p.id);
    }));
  };
  const markerIcon = (p) => {
    const icon = mapSymbol(p.kind);
    if (sensorAlert(p)) icon.append(h("span", { class: "sensor-flag" }, "S"));
    return icon;
  };
  // The count follows the viewport; the list below it covers the whole selection, so say so when they differ.
  const outOfView = (d) => Number.isInteger(d.selected) && d.selected > d.total
    ? ` in this view. ${d.selected} homes match these filters; Show these as a list opens all ${d.selected}.` : "";
  const renderView = (d) => {
    const points = d.mode === "points";
    const items = alertsOnly && points ? d.items.filter(sensorAlert) : d.items;
    sensorFilterNote.textContent = alertsOnly
      ? (points ? `${items.length} of ${d.items.length} homes have a stale or offline sensor.` : "Zoom in to individual homes to filter by sensor status.")
      : "";
    info.setAttribute("role", "status");
    info.textContent = coordinator
      ? `${d.total} permitted records in this selection; ${d.mapped} with coordinates; ${d.missing_geocode} with unknown or invalid coordinates. ${d.in_view} mapped records in this viewport, ${d.shown} ${d.mode === "clusters" ? "clusters" : "markers"}. The record list includes every selected case.`
      : d.mode === "clusters"
      ? `${d.total} homes in this view, grouped into ${d.shown} areas. Zoom in to see each home.${outOfView(d)}`
      : `${d.total} ${d.total === 1 ? "home" : "homes"} shown${outOfView(d)}`;
    renderList(d, items);
    const focusedMarker = [...markers].find(([, marker]) => marker.getElement() === document.activeElement)?.[0];
    const cardFocused = homeCard.contains(document.activeElement);
    const previousSelection = selectedId;
    markers.clear();
    layer.clearLayers();
    closePicker(false);
    const sharedAt = new Map();
    if (d.mode === "points") items.forEach((p) => sharedAt.set(coordKey(p), [...(sharedAt.get(coordKey(p)) || []), p]));
    items.forEach((p) => {
      if (d.mode === "clusters") {
        const label = `${p.count} homes, ${p.hazards} with a safety issue open. Zoom in to this area`;
        const icon = h("div", { class: `cluster${p.hazards ? " hazard" : ""}`, "aria-hidden": "true" },
          h("span", {}, `${p.count} homes`),
          h("span", { class: "cluster-safety" }, `Safety: ${p.hazards}`));
        const m = L.marker([p.lat, p.lon], { icon: L.divIcon({ className: "map-cluster", html: icon, iconSize: [104, 50] }),
          keyboard: true, autoPanOnFocus: false, title: label, alt: label });
        mapAction(m, () => map.setView([p.lat, p.lon], Math.min(map.getZoom() + 2, 18), { animate: false }));
        m.addTo(layer);
        return;
      }
      const shared = sharedAt.get(coordKey(p));
      if (shared.length > 1) {
        if (shared[0] !== p) return;
        const label = `${shared.length} homes share this location. Choose one from the list`;
        const icon = h("span", { class: "map-symbol map-group", "aria-hidden": "true" },
          svg("svg", { viewBox: "0 0 28 28", focusable: "false" }, svg("polygon", { points: "14,1 26,7.5 26,20.5 14,27 2,20.5 2,7.5" })),
          h("span", { class: "marker-code" }, String(shared.length)));
        const m = L.marker([p.lat, p.lon], { icon: L.divIcon({ className: "map-marker", html: icon, iconSize: [28, 28] }),
          keyboard: true, autoPanOnFocus: false, bubblingMouseEvents: false, title: label, alt: label });
        mapAction(m, () => showPicker(shared));
        m.addTo(layer);
        shared.forEach((q) => markers.set(q.id, m));
        return;
      }
      const label = withSensor(`${p.name}, ${MAP_SIGNALS[p.kind].label}`, p);
      const m = L.marker([p.lat, p.lon], { icon: L.divIcon({ className: "map-marker", html: markerIcon(p), iconSize: [28, 28] }),
        keyboard: true, autoPanOnFocus: false, bubblingMouseEvents: false, title: label, alt: label });
      mapAction(m, () => showHome(p));
      m.addTo(layer);
      markers.set(p.id, m);
    });
    const current = d.mode === "points" && items.find((point) => point.id === previousSelection);
    if (current) showHome(current, false);
    else closeHome(false);
    if (cardFocused && !current) el.focus({ preventScroll: true });
    else if (focusedMarker) restoreMarker(focusedMarker);
  };
  let fitting = false, seq = 0;
  const draw = async (fit) => {
    if (signal.aborted) return;
    const my = ++seq;
    clearTimeout(retryTimer);
    retry.hidden = true;
    info.setAttribute("role", "status");
    info.textContent = "Loading map records. The case list remains available.";
    el.setAttribute("aria-busy", "true");
    const progress = AsyncAction.feedback("Loading map records", null, box);
    if (!coordinator) open.onclick = () => {
      collapse(false);
      Object.assign(listState, { flag: ovState.flag === "fundingprog" ? "funding" : ovState.flag, area: ovState.area });
    };
    if (!map) {
      map = L.map(el, { scrollWheelZoom: true, keyboard: false, inertia: false,
        zoomAnimation: false, fadeAnimation: false, markerZoomAnimation: false }).setView([54.9, -1.6], 9);
      el.addEventListener("keydown", (event) => {
        if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey
          || event.target.closest(".leaflet-control")) return;
        const offsets = { ArrowLeft: [-80, 0], ArrowRight: [80, 0], ArrowUp: [0, -80], ArrowDown: [0, 80] };
        if (offsets[event.key]) map.panBy(offsets[event.key], { animate: false });
        else if (["+", "=", "-"].includes(event.key)) {
          map.setZoom(map.getZoom() + (event.key === "-" ? -1 : 1), { animate: false });
        } else return;
        event.preventDefault();
      });
      if (me.map && me.map.tiles) {
        const tileLayer = L.tileLayer(me.map.tiles, { maxZoom: 19, referrerPolicy: "strict-origin-when-cross-origin", attribution: me.map.attribution || "" }).addTo(map);
        const tileMessage = "The map background could not load. The homes and the list of map areas still work. Use the list, or reload the page to try the background again.";
        let tileErrors = 0;
        tileLayer.on("loading", () => { tileErrors = 0; });
        tileLayer.on("tileerror", () => {
          tileErrors += 1;
          if (tileNote.textContent !== tileMessage) tileNote.textContent = tileMessage;
        });
        tileLayer.on("load", () => {
          if (!tileErrors) tileNote.textContent = "";
        });
      }
      layer = L.layerGroup().addTo(map);
      map.on("moveend", () => { if (!fitting) draw(false); });
      map.on("click", () => closeHome());
      map.on("click", () => closePicker(false));
    }
    const b = map.getBounds();
    const view = fit ? "" : `&bbox=${[b.getSouth(), b.getWest(), b.getNorth(), b.getEast()].join(",")}`;
    let d;
    try {
      const response = await api(coordinator
        ? `/api/coordinator?${qs(coordinator.state)}&zoom=${map.getZoom()}${view}`
        : `/api/map?${qs(ovState)}&zoom=${map.getZoom()}${view}${alertsOnly ? "&sensors=1" : ""}`, undefined, signal);
      d = coordinator ? response.map : response;
    }
    catch (error) {
      if (signal.aborted || my !== seq || !me) return;
      const restore = homeCard.contains(document.activeElement) || el.contains(document.activeElement);
      markers.clear();
      layer.clearLayers();
      closeHome(false);
      if (restore) el.focus({ preventScroll: true });
      listUl.replaceChildren();
      info.setAttribute("role", "alert");
      info.textContent = ownedNotice(`Map unavailable: ${error.message}`, "choose Try the map again, or use the case list, then contact application support if it continues.");
      retryFit = fit;
      retry.hidden = false;
      // A dropped connection or a gateway page can outlast the read retries while a replica restarts; one later redraw is bounded.
      if ((!error.status || error.gateway) && autoRetries < MAP_AUTO_RETRY_DELAYS.length) {
        retryTimer = setTimeout(() => draw(retryFit), MAP_AUTO_RETRY_DELAYS[autoRetries++]);
      }
      return;
    } finally {
      progress.finish();
      if (my === seq) el.removeAttribute("aria-busy");
    }
    if (signal.aborted || my !== seq) return;
    autoRetries = 0;
    renderView(d);
    if (fit && d.bounds) {
      fitting = true;
      map.fitBounds([[d.bounds[0], d.bounds[1]], [d.bounds[2], d.bounds[3]]], {
        paddingTopLeft: [30, 30], paddingBottomRight: [30, 60], maxZoom: 15, animate: false });
      fitting = false;
      draw(false);
    }
  };
  return { box: slot, filters: filterSlot, draw, size: resize };
}

async function coordinatorView() {
  const signal = routeController.signal;
  const supplied = Object.fromEntries(new URLSearchParams(location.hash.split("?")[1] || ""));
  const state = { view: "all", as_of: new Date().toISOString(), ...supplied };
  // Map requests own their viewport; URL selection owns only the cohort and drill.
  delete state.zoom;
  delete state.bbox;
  const href = (changes = {}) => `#/coordinator?${qs({ ...state, offset: "", ...changes })}`;
  const status = h("p", { role: "status", "aria-live": "polite" }, "Loading coordinator counts...");
  show(h("h1", {}, "Coordinator flow"), status);
  const [data, fx] = await Promise.all([
    api(`/api/coordinator?${qs(state)}`, undefined, signal), api("/api/facets", undefined, signal),
  ]);
  if (signal.aborted) return;
  coordinatorOrigin = href({ offset: state.offset });
  queueOrigin = state.view;
  const number = (n) => n === null ? "Unknown" : new Intl.NumberFormat("en-GB").format(n);
  const values = {};
  const field = (label, key, options) => {
    const input = h("select", { id: `co-${key}`, name: key, autocomplete: "off" },
      h("option", { value: "" }, "Any"), options.map(([value, text]) => h("option", { value }, text)));
    input.value = state[key] || "";
    values[key] = input;
    return h("div", { class: "field" }, h("label", { for: `co-${key}` }, label), input);
  };
  const textField = (label, key, required = false) => {
    const input = h("input", { id: `co-${key}`, name: key, autocomplete: "off",
      type: key === "q" ? "search" : "text", required, spellcheck: "false" });
    input.value = state[key] || "";
    values[key] = input;
    return h("div", { class: "field" }, h("label", { for: `co-${key}` }, label), input);
  };
  const error = h("p", { id: "co-filter-error", class: "err", role: "alert" });
  const form = h("form", { class: "card coordinator-filters", "aria-labelledby": "coordinator-filters-heading", onsubmit: (event) => {
    event.preventDefault();
    const next = Object.fromEntries(Object.entries(values).map(([key, input]) => [key, input.value.trim()]));
    if (!next.view || !next.group_by) {
      error.textContent = "Choose the case scope and heatmap grouping.";
      (!next.view ? values.view : values.group_by).focus();
      return;
    }
    location.hash = `#/coordinator?${qs(next)}`;
  } },
  h("h2", { id: "coordinator-filters-heading", tabindex: "-1" }, "Choose the current case population"),
  h("div", { class: "row" },
    field("Case scope", "view", [["mine", "My assigned open cases"], ["all", "All permitted open cases"]]),
    field("Heatmap grouping", "group_by", [["area", "Local authority"], ["building", "Recorded building"], ["archetype", "Recorded home type"]]),
    field("Current stage", "stage", fx.stages.map((x) => [x, x])),
    field("Local authority", "area", fx.areas.map((x) => [x, x])),
    field("Wave", "wave", fx.waves.map((x) => [x, x])),
    field("Owner", "owner", me.staff.map((x) => [x.code, x.name])),
    field("Contractor", "contractor", fx.contractors.map((x) => [x, x])),
    field("Work queue", "queue", me.work_queues.definitions.map((x) => [x.id, x.label])),
    field("Show only", "flag", [...FLAGS, ["fundingprog", "Funding application in progress"]]),
    textField("Find by name, address, postcode or case ID", "q"),
    textField("Event cutoff (ISO date, time and timezone)", "as_of", true),
    textField("Event period start (optional ISO timestamp)", "start")),
  h("p", { id: "co-cutoff-note" }, "Dates select recorded events only. Current case membership, stages and stopped work are not reconstructed at the cutoff."),
  h("button", { type: "submit" }, "Apply coordinator filters"),
  h("a", { class: "btn alt", href: "#/coordinator" }, "Reset coordinator filters"), error);
  values.group_by.value = state.group_by || "area";
  for (const requiredSelect of [values.view, values.group_by]) {
    requiredSelect.setAttribute("aria-describedby", "co-filter-error");
    requiredSelect.addEventListener("change", () => { error.textContent = ""; });
  }
  for (const cutoffInput of [values.as_of, values.start]) {
    cutoffInput.setAttribute("aria-describedby", "co-cutoff-note");
  }
  const link = (n, changes, label) => h("a", {
    href: href(changes), "aria-label": `${number(n)} ${label}`,
  }, number(n));
  const table = (title, headers, rows, headingId) => h("section", { class: "card" },
    h("h2", { id: headingId, tabindex: "-1" }, title), h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": title },
      h("table", {}, h("caption", { class: "muted" }, title),
        h("thead", {}, h("tr", {}, headers.map((x) => h("th", { scope: "col" }, x)))),
        h("tbody", {}, rows.length ? rows : h("tr", {}, h("td", { colspan: headers.length }, "No cases match this population. Change or reset the filters."))))));
  const summary = h("section", { class: "card coordinator-summary", "aria-labelledby": "coordinator-summary-heading" },
    h("h2", { id: "coordinator-summary-heading", tabindex: "-1" }, "Denominator and coverage"),
    h("p", {}, `${number(data.cohort.selected_cases)} current cases selected from ${number(data.cohort.baseline_cases)} permitted open cases in this scope. `,
      link(data.cohort.excluded_by_filters, { metric: "filtered_out", metric_stage: "", group: "" }, "cases excluded by source filters"), " excluded by filters, not lifecycle exclusion."),
    h("p", {}, link(data.counts.stopped, { metric: "stopped", metric_stage: "", group: "" }, "currently stopped cases"), " currently cannot move on. ",
      `Priority policy ${data.priority.version}: ${data.priority.status}. `,
      data.priority.approved ? `${number(data.priority.count)} cases under approved priority.` : "Approved priority is Unknown, not zero. The current rule order is not an approval."),
    h("p", {}, `${number(data.coverage.stage_history_partial)} cases with partial observed stage evidence; `,
      link(data.coverage.stage_history_unknown, { metric: "unknown_history", metric_stage: "", group: "" }, "cases with unknown stage history"),
      " without trusted stage events in this period. Complete historical coverage: 0. ",
      link(data.coverage.missing_geocode, { metric: "missing_geocode", metric_stage: "", group: "" }, "cases with unknown or invalid coordinates"),
      " with unknown or invalid coordinates remain in the population."),
    h("p", {}, `Lifecycle exclusions: Unknown. True conversion: Unknown. Audit evidence: ${data.audit_integrity}. ${data.approval_status}.`),
    h("p", {}, `Current dataset date: ${data.current_as_of}. Event window: ${data.period_start || "all recorded history"} to ${data.as_of}, inclusive UTC.`));
  const heatState = (count) => {
    if (typeof count === "number" && Number.isFinite(count)) {
      return count > 0
        ? { cls: " heat-present", cue: "present", label: "present", badge: "Present" }
        : { cls: "", cue: "zero", label: "none recorded", badge: "None" };
    }
    return { cls: "", cue: "unknown", label: "unknown count", badge: "Unknown" };
  };
  const heatmap = table("Heatmap of current cases",
    ["Recorded group", "Current stage", "Cases / denominator", "Cannot move on", "Unknown coordinates", "Unknown stage history"],
    data.heatmap.map((cell) => {
      const hs = heatState(cell.count);
      return h("tr", {},
        h("th", { scope: "row" }, cell.group), h("td", {}, cell.stage),
        h("td", { class: `heat-count${hs.cls}`, "data-state-cue": hs.cue },
          h("span", { class: "flag", "data-state-cue": hs.cue }, hs.badge), " ",
          link(cell.count, { metric: "current", metric_stage: cell.stage, group: cell.group }, `current cases (${hs.label}) in ${cell.group}, ${cell.stage}`),
          ` / ${number(cell.denominator)}`),
        h("td", {}, number(cell.stopped)), h("td", {}, number(cell.missing_geocode)), h("td", {}, number(cell.unknown_history)));
    }), "coordinator-heatmap-heading");
  const metrics = [["current", "Current"], ["entries", "Observed entries"], ["exits", "Observed exits"],
    ["returns", "Observed returns"], ["reopens", "Observed reopens"], ["stopped", "Currently stopped"]];
  const funnel = table("Lifecycle funnel: current and observed cases",
    ["Stage", ...metrics.map(([, label]) => label), "Denominator", "Lifecycle exclusions", "True conversion"],
    data.funnel.map((row) => h("tr", {}, h("th", { scope: "row" }, row.stage),
      metrics.map(([key, label]) => h("td", {}, row[key] === null ? "Unknown" :
        link(row[key], { metric: key, metric_stage: row.stage, group: "" }, `${label.toLowerCase()} for ${row.stage}`))),
      h("td", {}, number(row.denominator)), h("td", {}, "Unknown"), h("td", {}, "Unknown"))), "coordinator-funnel-heading");
  const stopCue = (stopped) => {
    if (stopped === true) return h("span", { class: "flag danger", "data-state-cue": "stopped" }, "Action needed: Cannot move on");
    if (stopped === false) return h("span", { class: "flag", "data-state-cue": "no-stop" }, "State: No current stop recorded");
    return h("span", { class: "flag", "data-state-cue": "unknown" }, "State: Unknown (stop state not supplied)");
  };
  const records = table("Selected records", ["Case", "Current stage", "Address", "Coordinates", "Can move on"],
    data.records.items.map((row) => h("tr", {}, h("th", { scope: "row" },
      h("a", { href: `#/case/${encodeURIComponent(row.id)}` }, row.id)),
      h("td", {}, row.stage), h("td", {}, `${row.address}, ${row.postcode}`),
      h("td", {}, row.geocode), h("td", {}, stopCue(row.stopped)))), "coordinator-records-heading");
  records.querySelector(".table-scroll").id = "coordinator-records";
  const jumpNav = contractorJumpLinks([
    ["coordinator-filters-heading", "Case population filters"],
    ["coordinator-summary-heading", "Denominator and coverage"],
    ["coordinator-heatmap-heading", "Heatmap of current cases"],
    ["coordinator-funnel-heading", "Lifecycle funnel"],
    ["coordinator-selection-heading", "Record selection"],
    ["map-title", "Map of open cases"],
    ["coordinator-records-heading", "Selected records"],
  ], "Jump to a coordinator section");
  const paging = h("p", { class: "row" },
    Number(state.offset || 0) > 0 && h("a", { class: "btn alt", href: href({ offset: Math.max(0, data.records.offset - data.records.limit) }) }, "Previous records"),
    data.records.offset + data.records.limit < data.records.total && h("a", { class: "btn alt", href: href({ offset: data.records.offset + data.records.limit }) }, "Next records"));
  const mp = mapPanel({ state });
  workspaceStatus.textContent = `${me.user.role}. Coordinator current cohort ${data.cohort.selected_cases}; selected records ${data.records.total}. Filters do not change access.`;
  show(h("div", { class: "coordinator" },
    h("div", { class: "row between" }, h("h1", {}, "Coordinator flow"), h("a", { href: "#/overview" }, "Back to overview")),
    jumpNav, form, summary,
    h("details", {}, h("summary", {}, "Count definitions and limits"),
      h("dl", {}, Object.entries(data.definitions).flatMap(([key, value]) => [h("dt", {}, key.replaceAll("_", " ")), h("dd", {}, value)]))),
    heatmap, h("p", {}, "Observed counts are distinct cases, not event occurrences. A case may appear in several stages. Rows do not form an additive conversion rate. Initial entries, final exits and older history may be unknown."),
    funnel, h("section", { class: "card", role: "status", "aria-labelledby": "coordinator-selection-heading" },
      h("h2", { id: "coordinator-selection-heading", tabindex: "-1" }, "Record selection"),
      h("p", {}, `${number(data.records.total)} selected records; ${data.selection.metric.replaceAll("_", " ")}${data.selection.metric_stage ? ` for ${data.selection.metric_stage}` : ""}${data.selection.group ? ` in ${data.selection.group}` : ""}. Cohort denominator: ${number(data.cohort.selected_cases)}.`),
      h("a", { href: href({ metric: "current", metric_stage: "", group: "" }) }, "Show the full filtered population")),
    mp.box, records, paging));
  mp.size();
  await mp.draw(true);
}

// Formats the server's AI consumption economics; costs without a price source or outcome count stay Unknown, never zero.
const AI_COST_ROWS = [
  ["Token cost", "token_cost"],
  ["Total cost of AI", "total_cost_of_ai"],
  ["Token cost per accepted outcome", "token_cost_per_accepted_outcome"],
  ["Cost per accepted outcome", "cost_per_accepted_outcome"],
  ["Quality-qualified cost per accepted outcome", "quality_qualified_cost_per_accepted_outcome"],
  ["Booked value", "booked_value"],
];
const AI_PER_OUTCOME_KEYS = new Set(["token_cost_per_accepted_outcome", "cost_per_accepted_outcome", "quality_qualified_cost_per_accepted_outcome"]);
const AI_DENOMINATOR_ROWS = [
  ["AI proposals", "proposal_count"],
  ["Accepted outcomes", "accepted_outcome_count"],
  ["Metered calls", "metered_call_count"],
  ["Unmetered calls", "unmetered_call_count"],
  ["Unreviewed proposals", "unreviewed_proposal_count"],
  ["Rejected or withdrawn proposals", "rejected_or_withdrawn_count"],
];
function aiEconomicsRows(econ) {
  const available = econ && typeof econ === "object";
  const denominators = (available && econ.denominators) || {};
  const currency = available && typeof econ.currency === "string" && econ.currency !== "Unknown" ? econ.currency : "";
  const count = (value) => (Number.isFinite(value) ? new Intl.NumberFormat("en-GB").format(value) : "Unknown");
  const cost = (value) => {
    if (value === null || value === undefined || value === "" || value === "Unknown" || value === 0) return "Unknown";
    if (typeof value === "string" && /^[-+]?0*\.?0*$/.test(value.trim())) return "Unknown";
    return currency ? `${currency} ${value}` : String(value);
  };
  const unpriced = available && econ.price_source_configured === false;
  const noOutcomes = !(Number.isFinite(denominators.accepted_outcome_count) && denominators.accepted_outcome_count > 0);
  return {
    available: Boolean(available),
    denominators: AI_DENOMINATOR_ROWS.map(([label, key]) => [label, count(denominators[key])]),
    costs: AI_COST_ROWS.map(([label, key]) => [label,
      unpriced || (noOutcomes && AI_PER_OUTCOME_KEYS.has(key)) ? "Unknown" : cost(available ? econ[key] : null)]),
    priceSource: available && econ.price_source ? String(econ.price_source) : "Unknown",
    notice: (available && econ.non_benefit_notice) || "",
  };
}

function aiEconomicsCard(econ) {
  const rows = aiEconomicsRows(econ);
  return h("section", { class: "card", "aria-labelledby": "ai-economics-heading" },
    h("h2", { id: "ai-economics-heading" }, "AI consumption economics"),
    !rows.available && h("p", { role: "status" }, "AI economics could not be loaded, so every figure below is Unknown. Reload the page or contact application support."),
    h("p", { class: "muted" }, `Price source: ${rows.priceSource}. Unknown means no price source or no accepted outcome exists to divide by; it is not zero.`),
    h("dl", {}, rows.denominators.flatMap(([label, value]) => [h("dt", {}, label), h("dd", {}, value)])),
    h("h3", {}, "Cost figures"),
    h("dl", {}, rows.costs.flatMap(([label, value]) => [h("dt", {}, label), h("dd", {}, value)])),
    rows.notice && h("p", { class: "muted" }, rows.notice));
}

async function overviewView() {
  const st = await api("/api/stats");
  const k = st.kpis;
  const counts = { "": k.open, hazard: k.hazards, long: k.long, nodecision: k.nodecision, fundingprog: k.funding, support: k.support };
  const tiles = h("div", { class: "tiles", role: "group", "aria-label": "Choose what the map shows" });
  const buttons = OV_TILES.map(([f, label]) => h("button", { type: "button", class: `tile${f === "hazard" ? " danger" : ""}`,
    onclick: () => {
      if (ovState.flag === f) return;
      ovState.flag = f;
      paint();
      mp.draw(true);
    } }, h("strong", {}, String(counts[f])), h("span", {}, label), h("span", { class: "tile-selection" })));
  const paint = () => buttons.forEach((button, index) => {
    const selected = ovState.flag === OV_TILES[index][0];
    button.setAttribute("aria-pressed", String(selected));
    button.querySelector(".tile-selection").textContent = selected ? "Selected" : "Select filter";
  });
  tiles.append(...buttons, h("div", { class: "tile static" }, h("strong", {}, String(k.completed)), h("span", {}, "Completed")));
  paint();
  const area = h("select", { id: "mapArea", name: "area", autocomplete: "off",
    onchange: (e) => { ovState.area = e.target.value; mp.draw(true); } },
    h("option", { value: "" }, "All areas"), st.areas.map((a) => h("option", { value: a.label }, a.label)));
  area.value = ovState.area;
  const filters = h("div", { class: "overview-map-filters" }, tiles,
    h("div", { class: "row" }, h("label", { for: "mapArea" }, "Show map for"), area));
  const mp = mapPanel(null, filters);
  show(
    h("h1", {}, "Overview"), h("p", {}, h("a", { class: "btn alt", href: "#/coordinator" }, "Coordinator heatmap and lifecycle funnel")), mp.filters, mp.box,
    h("div", { class: "grid" }, bars("Cases by stage", st.stages), bars("Cases by local authority", st.areas)),
    h("div", { class: "grid" }, bars("How long cases have waited", st.ages), bars("Cases by wave", st.waves)),
    st.grant_blocked && h("section", { class: "card", "aria-labelledby": "grant-blocked-heading" },
      h("h2", { id: "grant-blocked-heading" }, "Grant held up by missing evidence"),
      h("p", {}, h("strong", {}, `${new Intl.NumberFormat("en-GB", { style: "currency", currency: "GBP", maximumFractionDigits: 0 }).format(st.grant_blocked.amount_gbp)} of grant blocked by ${st.grant_blocked.homes} homes`), " waiting on consent or design evidence."),
      h("p", { class: "muted" }, `${st.grant_blocked.consent} homes need consent and ${st.grant_blocked.design} need design. ${st.grant_blocked.label}`)),
    h("div", { class: "grid" }, bars("Funding status", st.funding),
      h("section", { class: "card" }, h("h2", {}, "Contractors"),
        h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "Contractors table" },
          h("table", {}, h("caption", { class: "sr-only" }, "Contractors and their open work"), h("thead", {}, h("tr", {}, ["Contractor", "Open", "On site or booked", "Stuck 60+ days"].map((x) => h("th", { scope: "col" }, x)))),
            h("tbody", {}, st.contractors.map((c) => h("tr", {}, h("th", { scope: "row" }, c.name), h("td", {}, c.open), h("td", {}, c.booked), h("td", {}, c.long)))))))),
    aiEconomicsCard(st.ai_consumption_economics),
    h("section", { class: "card" }, h("h2", {}, "Team workload"),
      h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "Team workload table" },
        h("table", {}, h("caption", { class: "sr-only" }, "Team workload by person"), h("thead", {}, h("tr", {}, ["Name", "Role", "Open cases", "With a safety issue"].map((x) => h("th", { scope: "col" }, x)))),
          h("tbody", {}, st.team.map((t) => h("tr", {}, h("th", { scope: "row" }, t.name), h("td", {}, t.role), h("td", {}, t.open), h("td", {}, t.hazards))))))));
  mp.size();
  await mp.draw(true);
}

async function visitsView() {
  const isMgr = ["Retrofit Programme Manager", "Programme Support Officer"].includes(me.user.role);
  const rows = await api("/api/visits?view=" + (isMgr ? "all" : "mine"));
  const days = {};
  rows.forEach((v) => (days[v.date] = days[v.date] || []).push(v));
  show(h("div", { class: "row between" }, h("h1", {}, "Visits coming up"),
    h("span", { class: "muted" }, isMgr ? "Everyone's visits" : "Your visits"),
    h("a", { class: "btn alt", href: "/api/visits.csv?view=" + (isMgr ? "all" : "mine"), download: "visits.csv" }, "Download for Excel")),
    rows.length ? Object.entries(days).map(([d, vs]) => h("section", { class: "card" }, h("h2", {}, fmtDate(d)),
      h("ul", { class: "list" }, vs.map((v) => h("li", {}, h("a", { href: `#/case/${encodeURIComponent(v.id)}` }, `${v.slot} ${v.resident}`),
        ` ${v.type}. ${v.address}. ${v.who}: ${v.person}.`, v.support && h("span", { class: "flag" }, "Extra support"), ` Call ${v.phone}`))))) : h("p", {}, "No booked visits."));
}

async function fundingView() {
  const rows = await api("/api/funding");
  show(h("h1", {}, "Funding applications"),
    h("p", { class: "muted" }, "Homes where funding is not yet confirmed. Open one to draft the application with AI, add evidence, and have it approved."),
    h("p", {}, h("a", { class: "btn alt", href: "/api/funding.csv", download: "funding.csv" }, "Download for Excel"), " The file is a read-only copy; changes in it are not imported back."),
    h("div", { class: "table-scroll", role: "region", tabindex: 0, "aria-label": "Homes where funding is not yet confirmed table" },
      h("table", {}, h("caption", { class: "sr-only" }, "Homes where funding is not yet confirmed"), h("thead", {}, h("tr", {}, ["Resident", "Area", "Route", "Status", "Evidence", "Owner"].map((x) => h("th", { scope: "col" }, x)))),
        h("tbody", {}, rows.slice(0, 150).map((r) => h("tr", {}, h("th", { scope: "row" }, h("a", { href: `#/case/${encodeURIComponent(r.id)}` }, r.resident)),
          h("td", {}, r.area), h("td", {}, r.route), h("td", {}, r.status), h("td", {}, `${r.have} of ${r.need}`), h("td", {}, r.owner)))))));
}
