"use strict";

window.ChatWidget = (() => {
  function node(tag, text, attrs = {}) {
    const element = document.createElement(tag);
    if (text) element.textContent = text;
    for (const [name, value] of Object.entries(attrs)) element.setAttribute(name, value);
    return element;
  }
  function decorateLauncher(launcher) {
    launcher.className = "chat-widget-launcher";
    launcher.setAttribute("aria-label", "Chat");
    launcher.setAttribute("aria-haspopup", "dialog");
    launcher.setAttribute("aria-expanded", "false");
    launcher.replaceChildren();
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "0 0 24 24");
    icon.setAttribute("width", "24");
    icon.setAttribute("height", "24");
    icon.setAttribute("aria-hidden", "true");
    const path = document.createElementNS(icon.namespaceURI, "path");
    path.setAttribute("d", "M4 3h16v13H9l-5 5V3zm4 5h8M8 12h6");
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "currentColor");
    path.setAttribute("stroke-width", "2");
    icon.append(path);
    launcher.append(icon);
  }
  function create({ id, title, launcher, questionLabel, skillLabel, maxLength = 1000, resizable = false, stayOpen = false, size = {}, visibleLabels = false }) {
    let active = true, timer = null;
    launcher ||= node("button", "", { type: "button" });
    decorateLauncher(launcher);
    launcher.setAttribute("aria-controls", id);
    const root = node("section", "", { id, class: "chat-widget", role: "dialog", "aria-labelledby": `${id}-title` });
    root.hidden = true;
    const heading = node("h2", title, { id: `${id}-title`, tabindex: "-1" });
    const close = node("button", "", { type: "button", class: "chat-widget-close-icon", "aria-label": "Close chat", title: "Close chat" });
    const closeIcon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    closeIcon.setAttribute("viewBox", "0 0 16 16");
    closeIcon.setAttribute("width", "16");
    closeIcon.setAttribute("height", "16");
    closeIcon.setAttribute("aria-hidden", "true");
    closeIcon.setAttribute("focusable", "false");
    const closePath = document.createElementNS(closeIcon.namespaceURI, "path");
    closePath.setAttribute("d", "M3 3l10 10M13 3L3 13");
    closePath.setAttribute("fill", "none");
    closePath.setAttribute("stroke", "currentColor");
    closePath.setAttribute("stroke-width", "2");
    closePath.setAttribute("stroke-linecap", "round");
    closeIcon.append(closePath);
    close.append(closeIcon);
    const header = node("div", "", { class: "chat-widget-header" });
    const toolbar = node("div", "", { class: "chat-widget-toolbar" });
    header.append(heading, toolbar);
    const intro = node("details", "", { class: "chat-widget-intro chat-widget-panel" });
    intro.append(node("summary", "About this chat"));
    toolbar.append(intro);
    const log = node("div", "", { class: "chat-widget-log", role: "log", "aria-live": "polite", "aria-relevant": "additions", "aria-label": `${title} conversation`, tabindex: "0" });
    const form = node("form", "", { class: "chat-widget-composer" });
    const beforeInput = node("div");
    const input = node("textarea", "", { id: `${id}-question`, name: "question", autocomplete: "off", rows: "2", maxlength: String(maxLength), "aria-label": questionLabel, "aria-describedby": `${id}-keys` });
    const keys = node("small", "Press Enter to send. Press Shift and Enter for a new line. Press Escape to close the chat.", { id: `${id}-keys`, class: "chat-widget-meta" });
    const select = node("select", "", { id: `${id}-skill`, name: "skill", autocomplete: "off", "aria-label": skillLabel });
    const tools = node("div", "", { class: "chat-widget-tools" });
    const reason = node("small", "Attachments and voice input are not supported in this chat. Use the existing document or contact routes.", { id: `${id}-unsupported`, class: "chat-widget-meta" });
    const attach = node("button", "Attach", { type: "button", disabled: "", "aria-describedby": reason.id });
    const voice = node("button", "Voice", { type: "button", disabled: "", "aria-describedby": reason.id });
    const send = node("button", "Send", { type: "submit" });
    tools.append(select, attach, voice, send);
    const status = node("p", "", { role: "status", "aria-live": "polite", "aria-atomic": "true", class: "chat-widget-status" });
    const loading = node("span", "Working...", { class: "chat-widget-loading", "aria-hidden": "true" });
    loading.hidden = true;
    const error = node("p", "", { id: `${id}-error`, role: "alert", "aria-live": "polite", "aria-atomic": "true", class: "chat-widget-error", tabindex: "-1" });
    error.hidden = true;
    const entry = node("div", "", { class: "chat-widget-entry" });
    entry.append(beforeInput, input, keys, reason);
    form.append(entry, tools);
    if (visibleLabels) {
      // The visible text is the same as each aria-label, so what a person reads is what assistive technology announces.
      entry.insertBefore(node("label", questionLabel, { for: input.id, class: "chat-widget-label" }), input);
      tools.insertBefore(node("label", skillLabel, { for: select.id, class: "chat-widget-label" }), select);
    }
    toolbar.append(close);
    root.append(header, log, status, loading, error, form);
    document.body.append(launcher, root);
    let docked = false, sizes = null;
    if (resizable) {
      root.classList.add("chat-widget-resizable");
      if (stayOpen) root.classList.add("chat-widget-roomy");
      const dock = node("button", "Dock to right edge", { type: "button", "aria-pressed": "false", class: "chat-widget-close" });
      sizes = node("details", "", { class: "chat-widget-size chat-widget-panel" });
      sizes.append(node("summary", "Chat size"));
      sizes.append(node("p", "Adjust the width and height. Docking uses the full screen height. Sizes stay within the screen and keep a minimum reading area."));
      sizes.append(dock);
      const controls = {};
      for (const [dimension, value] of [["width", size.width || 35], ["height", size.height || 70]]) {
        const label = node("label", `Preferred ${dimension} (% of screen)`, { for: `${id}-${dimension}` });
        const range = node("input", "", { type: "range", id: `${id}-${dimension}`, name: dimension, autocomplete: "off", min: "20", max: "100", step: "1", value: String(value) });
        const output = node("output", `${value}%`, { for: range.id, "aria-hidden": "true" });
        label.append(output);
        sizes.append(label, range);
        controls[dimension] = range;
        range.addEventListener("input", () => {
          resize(() => {
            root.style.setProperty(`--chat-${dimension}`, `${range.value}${dimension === "width" ? "vw" : "dvh"}`);
            output.textContent = `${range.value}%`;
          });
        });
      }
      dock.addEventListener("click", () => {
        resize(() => {
          docked = !docked;
          root.classList.toggle("chat-widget-docked", docked);
          dock.setAttribute("aria-pressed", String(docked));
          controls.height.disabled = docked;
          launcher.hidden = docked;
        });
      });
      toolbar.insertBefore(sizes, close);
    }
    const panels = sizes ? [intro, sizes] : [intro];
    for (const panel of panels) {
      panel.addEventListener?.("toggle", () => {
        if (panel.open) for (const other of panels) if (other !== panel) other.open = false;
      });
    }
    function resize(change) {
      const follow = following();
      const top = log.getBoundingClientRect().top;
      const anchor = [...log.children].find(item => item.getBoundingClientRect().bottom > top);
      const box = anchor?.getBoundingClientRect();
      const fraction = box ? (top - box.top) / box.height : 0;
      change();
      if (follow) bottom();
      else if (anchor) {
        const after = anchor.getBoundingClientRect();
        log.scrollTop += after.top - log.getBoundingClientRect().top + fraction * after.height;
      }
    }
    function hide(returnFocus = true) {
      root.hidden = true;
      launcher.hidden = false;
      launcher.setAttribute("aria-expanded", "false");
      if (returnFocus && active) launcher.focus();
    }
    function open() {
      if (!active) return;
      root.hidden = false;
      launcher.hidden = docked;
      launcher.setAttribute("aria-expanded", "true");
      heading.focus();
      bottom();
    }
    function bottom() { log.scrollTop = log.scrollHeight; }
    function following() {
      return log.scrollHeight - log.clientHeight - log.scrollTop <= 1
        && !log.contains(document.activeElement);
    }
    function preserveBottom(change) {
      const follow = following();
      change();
      if (follow) bottom();
    }
    function setStatus(text) {
      preserveBottom(() => { status.textContent = text; });
    }
    function busy(value) {
      clearTimeout(timer);
      preserveBottom(() => { loading.hidden = true; });
      if (value && document.activeElement === send && !root.hidden) input.focus();
      send.disabled = value;
      select.disabled = value;
      form.setAttribute("aria-busy", String(value));
      if (value) timer = setTimeout(() => {
        if (active) preserveBottom(() => { loading.hidden = false; });
      }, 200);
    }
    function message(role, text, { label = "", sources = [], detail = "", outcome = "", routing = "" } = {}) {
      const follow = following();
      const item = node("article", "", { class: `chat-widget-message chat-widget-${role}` });
      item.append(node("strong", role === "user" ? "You" : "Assistant"));
      if (outcome) item.append(node("small", `Outcome: ${outcome}`, { class: "chat-widget-meta chat-widget-outcome" }));
      if (routing) item.append(node("small", routing, { class: "chat-widget-meta chat-widget-routing" }));
      if (label) item.append(node("small", label, { class: "chat-widget-meta" }));
      item.append(node("p", text));
      if (detail) item.append(node("small", detail, { class: "chat-widget-meta" }));
      if (role !== "user") {
        const details = node("details");
        details.append(node("summary", `Sources (${sources.length})`));
        const list = node("ul");
        for (const source of sources) {
          const entry = typeof source === "string" ? { text: source } : source;
          const li = node("li", entry.label || entry.text);
          const open = entry.reference && window.GroundingReader ? window.GroundingReader.button(`reference/${entry.reference}`) : null;
          if (open) li.append(" ", open);
          if (entry.label && entry.text) {
            const full = node("details", "", { class: "chat-widget-source-full" });
            full.append(node("summary", "Full reference text"), node("p", entry.text));
            li.append(full);
          }
          list.append(li);
        }
        details.append(list);
        if (!sources.length) details.append(node("p", "No supporting source was provided. Check with a person before relying on this reply."));
        item.append(details);
      }
      log.append(item);
      if (follow) bottom();
      return item;
    }
    let observer = null, reserve = null, disposed = false;
    if (stayOpen && typeof ResizeObserver === "function") {
      reserve = () => {
        if (disposed) return;
        const style = document.body.style;
        const rect = root.hidden ? null : root.getBoundingClientRect();
        style.paddingBottom = rect && !docked ? `${Math.ceil(rect.height + 96)}px` : "";
        style.paddingRight = rect && docked ? `${Math.ceil(rect.width)}px` : "";
      };
      observer = new ResizeObserver(reserve);
      observer.observe(root);
      reserve();
    }
    launcher.onclick = () => root.hidden ? open() : hide();
    close.onclick = () => hide();
    root.addEventListener("keydown", event => {
      if (event.key === "Escape") {
        event.preventDefault();
        const openPanel = panels.find(panel => panel.open);
        if (openPanel) { openPanel.open = false; openPanel.querySelector("summary").focus(); return; }
        hide();
      }
    });
    function revealBeside(target) {
      const panel = root.getBoundingClientRect();
      const box = target.getBoundingClientRect();
      const margin = 16;
      if (box.right < panel.left - margin || box.left > panel.right + margin || box.bottom < panel.top - margin || box.top > panel.bottom + margin) return;
      if (docked) {
        window.scrollBy?.({ left: box.right + margin - panel.left, behavior: "auto" });
        return;
      }
      window.scrollBy?.({ top: box.bottom + margin - panel.top, behavior: "auto" });
    }
    function externalFocus(event) {
      if (root.hidden || root.contains(event.target) || launcher.contains(event.target) || event.target?.closest?.(".grounding-reader")) return;
      if (!stayOpen) hide(false);
      else if (typeof event.target?.getBoundingClientRect === "function") revealBeside(event.target);
    }
    document.addEventListener("focusin", externalFocus);
    input.addEventListener("keydown", event => {
      if (event.key === "Enter" && !event.shiftKey && !event.isComposing && event.keyCode !== 229) {
        event.preventDefault();
        if (!send.disabled) form.requestSubmit();
      }
    });
    return {
      root, launcher, heading, intro, log, form, beforeInput, input, select, send, status, error,
      node, open, hide, busy, message, setStatus,
      fail(text) {
        preserveBottom(() => {
          error.textContent = text; error.hidden = false; status.textContent = "";
        });
      },
      clearError() {
        preserveBottom(() => { error.textContent = ""; error.hidden = true; });
      },
      focusInput() { if (active && !root.hidden) input.focus(); },
      dispose() {
        active = false;
        clearTimeout(timer);
        document.removeEventListener("focusin", externalFocus);
        disposed = true;
        observer?.disconnect();
        root.remove();
        if (observer) { document.body.style.paddingBottom = ""; document.body.style.paddingRight = ""; }
        launcher.hidden = false;
        launcher.setAttribute("aria-expanded", "false");
      },
    };
  }
  return { create, decorateLauncher };
})();
