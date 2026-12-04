"use strict";

// In-page reader for the whole saved document behind a reference. Source text only ever reaches the
// page through createElement and textContent, so saved Markdown cannot add script, forms or media.
(function (root) {
  const ID = /^[a-z0-9-]+@v\d+#\d{4,}$/;
  const LINK_HOSTS = ["www.gov.uk", "www.legislation.gov.uk", "www.bsigroup.com", "assets.publishing.service.gov.uk"];
  const MAX_DEPTH = 4;

  function referenceId(citation) {
    const match = /^reference\/(.+)$/.exec(String(citation || ""));
    return match && ID.test(match[1]) ? match[1] : null;
  }

  function safeUrl(value) {
    try {
      const url = new URL(String(value));
      if (url.protocol !== "https:" || url.username || url.password || !LINK_HOSTS.includes(url.hostname)) return null;
      return url.href;
    } catch (error) {
      return null;
    }
  }

  function matchLink(s, open) {
    let depth = 0, i = open;
    for (; i < s.length; i++) {
      if (s[i] === "\\") { i++; continue; }
      if (s[i] === "[") depth++;
      else if (s[i] === "]" && --depth === 0) break;
    }
    if (i >= s.length || s[i + 1] !== "(") return null;
    let parens = 0, j = i + 1;
    for (; j < s.length; j++) {
      if (s[j] === "(") parens++;
      else if (s[j] === ")" && --parens === 0) break;
    }
    if (j >= s.length) return null;
    return { text: s.slice(open + 1, i), url: s.slice(i + 2, j).trim().split(/\s+/)[0] || "", end: j + 1 };
  }

  function parseInline(s, depth = 0) {
    const out = [];
    let buf = "", i = 0;
    const flush = () => { if (buf) { out.push({ t: "text", v: buf }); buf = ""; } };
    while (i < s.length) {
      const c = s[i];
      if (c === "\\" && i + 1 < s.length && /[\\`*_{}[\]()#+\-.!|<>~]/.test(s[i + 1])) { buf += s[i + 1]; i += 2; continue; }
      if (c === "`") {
        const j = s.indexOf("`", i + 1);
        if (j > i) { flush(); out.push({ t: "code", v: s.slice(i + 1, j) }); i = j + 1; continue; }
      }
      if (c === "[" || (c === "!" && s[i + 1] === "[")) {
        const image = c === "!";
        const m = matchLink(s, image ? i + 1 : i);
        if (m) {
          flush();
          const href = image ? null : safeUrl(m.url);
          if (image) out.push({ t: "text", v: m.text });
          else if (href) out.push({ t: "link", href, c: depth < MAX_DEPTH ? parseInline(m.text, depth + 1) : [{ t: "text", v: m.text }] });
          else out.push({ t: "text", v: m.url ? `${m.text} (${m.url})` : m.text });
          i = m.end;
          continue;
        }
      }
      if ((c === "*" || (c === "_" && !/\w/.test(s[i - 1] || " "))) && depth < MAX_DEPTH) {
        const mark = s.startsWith(c + c, i) ? c + c : c;
        const j = s.indexOf(mark, i + mark.length);
        if (j > i + mark.length) {
          flush();
          out.push({ t: mark.length === 2 ? "strong" : "em", c: parseInline(s.slice(i + mark.length, j), depth + 1) });
          i = j + mark.length;
          continue;
        }
      }
      buf += c;
      i++;
    }
    flush();
    return out;
  }

  const HEADING = /^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$/;
  const RULE = /^ {0,3}([-*_])(\s*\1){2,}\s*$/;
  const FENCE = /^\s*(```|~~~)/;
  const LIST = /^(\s*)([-*+]|\d+[.)])\s+(.*)$/;
  const TABLE_RULE = /^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$/;

  const splitRow = (line) => line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim());
  const startsBlock = (line, next) => HEADING.test(line) || RULE.test(line) || FENCE.test(line) || LIST.test(line)
    || /^\s*>/.test(line) || (line.includes("|") && next !== undefined && TABLE_RULE.test(next) && next.includes("-"));

  // Blocks carry their source line range so the cited passage can be matched to rendered content.
  function parseBlocks(text, base = 0, depth = 0) {
    const lines = String(text).split("\n");
    const blocks = [];
    let i = 0;
    if (depth === 0 && lines[0] && lines[0].trim() === "---") {
      const end = lines.findIndex((line, index) => index > 0 && line.trim() === "---");
      if (end > 0) {
        blocks.push({ type: "frontmatter", text: lines.slice(0, end + 1).join("\n"), start: base, end: base + end });
        i = end + 1;
      }
    }
    while (i < lines.length) {
      const line = lines[i];
      if (!line.trim()) { i++; continue; }
      const start = i;
      let m;
      if ((m = FENCE.exec(line))) {
        const body = [];
        i++;
        while (i < lines.length && !lines[i].trim().startsWith(m[1])) body.push(lines[i++]);
        if (i < lines.length) i++;
        blocks.push({ type: "code", text: body.join("\n"), start: base + start, end: base + i - 1 });
      } else if ((m = HEADING.exec(line))) {
        blocks.push({ type: "heading", level: m[1].length, inline: parseInline(m[2]), start: base + i, end: base + i });
        i++;
      } else if (RULE.test(line)) {
        blocks.push({ type: "rule", start: base + i, end: base + i });
        i++;
      } else if (line.includes("|") && i + 1 < lines.length && TABLE_RULE.test(lines[i + 1]) && lines[i + 1].includes("-")) {
        const head = splitRow(line).map((cell) => parseInline(cell));
        const rows = [];
        i += 2;
        while (i < lines.length && lines[i].trim() && lines[i].includes("|")) rows.push(splitRow(lines[i++]).map((cell) => parseInline(cell)));
        blocks.push({ type: "table", head, rows, start: base + start, end: base + i - 1 });
      } else if (/^\s*>/.test(line)) {
        const inner = [];
        while (i < lines.length && /^\s*>/.test(lines[i])) inner.push(lines[i++].replace(/^\s*> ?/, ""));
        blocks.push({ type: "quote", blocks: depth < MAX_DEPTH ? parseBlocks(inner.join("\n"), base + start, depth + 1) : [{ type: "paragraph", inline: [{ t: "text", v: inner.join(" ") }], start: base + start, end: base + i - 1 }], start: base + start, end: base + i - 1 });
      } else if (LIST.test(line)) {
        const items = [];
        while (i < lines.length) {
          const item = LIST.exec(lines[i]);
          if (item) {
            items.push({ depth: Math.min(Math.floor(item[1].replace(/\t/g, "  ").length / 2), 3), ordered: /\d/.test(item[2]), text: item[3] });
            i++;
          } else if (lines[i].trim() && /^\s+\S/.test(lines[i]) && !FENCE.test(lines[i]) && items.length) {
            items[items.length - 1].text += " " + lines[i].trim();
            i++;
          } else break;
        }
        blocks.push({ type: "list", items: items.map((item) => ({ depth: item.depth, ordered: item.ordered, inline: parseInline(item.text) })), start: base + start, end: base + i - 1 });
      } else {
        const para = [];
        while (i < lines.length && lines[i].trim() && (para.length === 0 || !startsBlock(lines[i], lines[i + 1]))) para.push(lines[i++].trim());
        blocks.push({ type: "paragraph", inline: parseInline(para.join(" ")), start: base + start, end: base + i - 1 });
      }
    }
    return blocks;
  }

  // The marker is accepted only when whole top-level blocks start and end inside the verified range.
  function matchCited(blocks, cited) {
    const fail = (reason) => ({ ok: false, reason });
    if (!cited || !Number.isInteger(cited.start_line) || !Number.isInteger(cited.end_line)) return fail("No verified location was returned for the cited passage.");
    const inside = blocks.map((block, index) => ({ block, index })).filter(({ block }) => block.end >= cited.start_line && block.start <= cited.end_line);
    if (!inside.length) return fail("The cited passage has no formatted content to mark.");
    const first = inside[0], last = inside[inside.length - 1];
    const headed = cited.heading_path !== "Introduction";
    if (first.block.start < cited.start_line || (headed && (first.block.type !== "heading" || first.block.start !== cited.start_line))) {
      return fail("The cited passage starts inside another block of the document, so its location could not be marked exactly.");
    }
    if (last.block.end > cited.end_line) return fail("The cited passage ends inside another block of the document, so its location could not be marked exactly.");
    return { ok: true, first: first.index, last: last.index };
  }

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs || {})) if (value !== null && value !== undefined && value !== false) node.setAttribute(key, value === true ? "" : value);
    for (const child of children.flat()) if (child !== null && child !== undefined && child !== false) node.append(child);
    return node;
  }

  function inlineNodes(parts) {
    return parts.map((part) => {
      if (part.t === "text") return document.createTextNode(part.v);
      if (part.t === "code") return el("code", {}, part.v);
      if (part.t === "strong") return el("strong", {}, inlineNodes(part.c));
      if (part.t === "em") return el("em", {}, inlineNodes(part.c));
      return el("a", { href: part.href, target: "_blank", rel: "noopener noreferrer" }, inlineNodes(part.c), " (opens new tab)");
    });
  }

  function buildList(block) {
    const top = el(block.items[0].ordered ? "ol" : "ul", {});
    const stack = [{ list: top, depth: block.items[0].depth, last: null }];
    for (const item of block.items) {
      let level = stack[stack.length - 1];
      while (stack.length > 1 && item.depth < level.depth) { stack.pop(); level = stack[stack.length - 1]; }
      if (item.depth > level.depth && level.last) {
        const nested = el(item.ordered ? "ol" : "ul", {});
        level.last.append(nested);
        level = { list: nested, depth: item.depth, last: null };
        stack.push(level);
      }
      const li = el("li", {}, inlineNodes(item.inline));
      level.list.append(li);
      level.last = li;
    }
    return top;
  }

  function buildBlock(block) {
    if (block.type === "heading") return el(`h${Math.min(block.level + 2, 6)}`, { class: "grounding-heading" }, inlineNodes(block.inline));
    if (block.type === "paragraph") return el("p", {}, inlineNodes(block.inline));
    if (block.type === "frontmatter") return el("pre", { class: "grounding-frontmatter", tabindex: "0", "aria-label": "Saved document front matter" }, el("code", {}, block.text));
    if (block.type === "code") return el("pre", { tabindex: "0", "aria-label": "Code block from the saved document" }, el("code", {}, block.text));
    if (block.type === "rule") return el("hr", {});
    if (block.type === "quote") return el("blockquote", {}, block.blocks.map(buildBlock));
    if (block.type === "list") return buildList(block);
    const cells = (row, tag) => row.map((cell) => el(tag, tag === "th" ? { scope: "col" } : {}, inlineNodes(cell)));
    return el("div", { class: "grounding-table-scroll", tabindex: "0", role: "region", "aria-label": "Table from the saved document" },
      el("table", {}, el("caption", { class: "grounding-sr" }, "Table from the saved document"), el("thead", {}, el("tr", {}, cells(block.head, "th"))),
        el("tbody", {}, block.rows.map((row) => el("tr", {}, cells(row, "td"))))));
  }

  function renderDocument(text, cited) {
    const blocks = parseBlocks(text);
    const match = matchCited(blocks, cited);
    const fragment = document.createDocumentFragment();
    let section = null;
    blocks.forEach((block, index) => {
      if (match.ok && index === match.first) {
        section = el("section", { class: "grounding-cited", id: "grounding-cited-passage", tabindex: "-1", "aria-label": "Cited passage" },
          el("p", { class: "grounding-cited-label" }, "Cited passage"));
        fragment.append(section);
      }
      (section || fragment).append(buildBlock(block));
      if (match.ok && index === match.last) section = null;
    });
    return { fragment, mapped: match.ok, reason: match.ok ? "" : match.reason };
  }

  function copyText(doc) {
    const lines = [doc.title, `Saved version: ${doc.version}`, `Reference: ${doc.id}`, `Effective: ${doc.effective || "not recorded"}`, `Retrieved: ${doc.retrieved || "not recorded"}`,
      `Completeness: ${doc.completeness || "not recorded"}`, `Review state: ${doc.review_status || "not recorded"}`, `Content hash: ${doc.content_hash}`,
      ...(doc.caveats || []).map((caveat) => `Caveat: ${caveat}`), `Notice: ${doc.notice}`, "", doc.text];
    return lines.join("\n");
  }

  const api = { referenceId, safeUrl, parseInline, parseBlocks, matchCited, copyText, LINK_HOSTS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof document === "undefined") return;

  const scrollBodyTo = (target) => { const body = target.closest(".grounding-body"); if (body) body.scrollTop = target.getBoundingClientRect().top - body.getBoundingClientRect().top + body.scrollTop - 8; };
  let dialog = null, parts = null, controller = null, sequence = 0, opener = null, current = null;
  const fetchRead = (path, signal) => (typeof root.api === "function" ? root.api(path, undefined, signal) : fetch(path, { signal, credentials: "same-origin" }).then(async (res) => {
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const error = new Error(data.error || "The request failed."); error.status = res.status; throw error; }
    return data;
  }));

  function build() {
    const title = el("h2", { id: "grounding-reader-title" }, "Saved document");
    const close = el("button", { type: "button", class: "alt grounding-close" }, "Close");
    const status = el("p", { class: "grounding-status", role: "status", "aria-live": "polite", "aria-atomic": "true" });
    const notices = el("div", { class: "grounding-notices" });
    const summary = el("dl", { class: "grounding-summary" });
    const copy = el("button", { type: "button", class: "alt", hidden: true }, "Copy document");
    const back = el("button", { type: "button", class: "alt", hidden: true }, "Return to cited passage");
    const retry = el("button", { type: "button", class: "alt", hidden: true }, "Retry");
    const official = el("a", { class: "btn alt", target: "_blank", rel: "noopener noreferrer", hidden: true }, "Open official source (new tab)");
    const actions = el("div", { class: "grounding-actions" }, copy, back, retry, official);
    const body = el("div", { class: "grounding-body", tabindex: "0", role: "region", "aria-label": "Whole saved document" });
    const details = el("details", { class: "grounding-details", hidden: true }, el("summary", {}, "Source details"), el("dl", { class: "grounding-summary" }));
    dialog = el("dialog", { class: "grounding-reader", "aria-labelledby": "grounding-reader-title" },
      el("header", { class: "grounding-header" }, title, close), status, notices, summary, actions, body, details);
    parts = { title, close, status, notices, summary, copy, back, retry, official, body, details };
    close.addEventListener("click", () => dialog.close());
    dialog.addEventListener("keydown", (event) => {
      if (event.key === "Escape") { event.preventDefault(); event.stopPropagation(); dialog.close(); }
    });
    dialog.addEventListener("cancel", (event) => { event.preventDefault(); dialog.close(); });
    dialog.addEventListener("close", onClose);
    copy.addEventListener("click", async () => {
      if (!current) return;
      try {
        if (!navigator.clipboard || typeof navigator.clipboard.writeText !== "function") throw new Error("no clipboard");
        await navigator.clipboard.writeText(copyText(current));
        parts.status.textContent = "Document copied, with its source details and limits. The reader is still open at the same place.";
      } catch (error) {
        parts.status.textContent = "Copy failed. Select the text and use your usual copy command, or choose Copy document to try again. Owner: you, the signed-in employee.";
      }
    });
    back.addEventListener("click", () => {
      const target = parts.body.querySelector("#grounding-cited-passage");
      if (!target) return;
      scrollBodyTo(target);
      target.focus({ preventScroll: true });
    });
    retry.addEventListener("click", () => load(parts.retry.dataset.id));
    document.body.append(dialog);
  }

  function onClose() {
    sequence++;
    controller?.abort();
    controller = null;
    current = null;
    const target = opener;
    opener = null;
    if (target && target.isConnected && !target.disabled) target.focus();
    if (!target || document.activeElement !== target) document.getElementById("app")?.focus();
  }

  function row(list, label, value) {
    list.append(el("dt", {}, label), el("dd", {}, value));
  }

  function reset(id) {
    parts.title.textContent = "Loading saved document…";
    parts.status.textContent = "Loading saved document…";
    parts.notices.replaceChildren();
    parts.summary.replaceChildren();
    parts.body.replaceChildren();
    parts.details.hidden = true;
    for (const button of [parts.copy, parts.back, parts.retry]) button.hidden = true;
    parts.official.hidden = true;
    parts.retry.dataset.id = id;
    current = null;
  }

  async function load(id) {
    const mine = ++sequence;
    controller?.abort();
    controller = new AbortController();
    reset(id);
    try {
      const doc = await fetchRead(`/api/law/documents/${encodeURIComponent(id)}`, controller.signal);
      if (mine !== sequence || !dialog.open) return;
      show(doc);
    } catch (error) {
      if (mine !== sequence || !dialog.open || error.name === "AbortError") return;
      parts.title.textContent = "Saved document unavailable";
      parts.status.textContent = "";
      parts.notices.replaceChildren(el("p", { class: "grounding-limit", role: "alert" },
        `This saved document could not be opened. ${error.message || ""} No other version was shown instead.`.replace(/\s+/g, " ")));
      parts.retry.hidden = Boolean(error.status) && ![502, 503, 504].includes(error.status);
    }
  }

  function show(doc) {
    current = doc;
    parts.title.textContent = doc.title;
    const limits = [];
    parts.summary.replaceChildren();
    row(parts.summary, "Saved version", `${doc.version}${doc.latest_version > doc.version ? ` (a newer version, ${doc.latest_version}, exists; this is the version the answer cited)` : ""}`);
    row(parts.summary, "Retrieved", doc.retrieved || "not recorded");
    row(parts.summary, "Completeness", doc.completeness === "full" ? "Complete saved copy" : "Partial source copy");
    if (doc.completeness !== "full") limits.push("This is a partial source copy. Missing parts are not shown.");
    parts.notices.replaceChildren(el("p", { class: "grounding-notice" }, "Saved reference copy. Current legal applicability has not been verified."),
      ...(doc.caveats || []).map((caveat) => el("p", { class: "grounding-notice" }, caveat)));
    let rendered;
    try {
      rendered = renderDocument(doc.text, doc.cited);
      parts.body.replaceChildren(rendered.fragment);
    } catch (error) {
      rendered = { mapped: false, reason: "Formatting failed, so the saved text is shown without formatting." };
      parts.body.replaceChildren(el("pre", { class: "grounding-plain" }, doc.text));
    }
    if (!rendered.mapped) limits.push(`${doc.cited ? "" : (doc.cited_reason || "") + " "}${rendered.reason} The whole saved copy is shown without a cited passage marker.`.trim());
    parts.notices.append(...limits.map((text) => el("p", { class: "grounding-limit", "data-limit": "" }, text)));
    const details = parts.details.querySelector("dl");
    details.replaceChildren();
    row(details, "Source title", doc.title);
    row(details, "Reference", doc.id);
    row(details, "Effective", doc.effective || "not recorded");
    row(details, "Review state", doc.review_status || "not recorded");
    row(details, "Completeness", doc.completeness || "not recorded");
    row(details, "Content hash", doc.content_hash);
    parts.details.hidden = false;
    parts.copy.hidden = false;
    parts.back.hidden = !rendered.mapped;
    const url = doc.official_url ? safeUrl(doc.official_url) : null;
    parts.official.hidden = !url;
    if (url) parts.official.setAttribute("href", url);
    parts.status.textContent = rendered.mapped ? "Saved document ready, opened at the cited passage." : "Saved document ready, with a limit noted above.";
    const target = parts.body.querySelector("#grounding-cited-passage");
    if (target) scrollBodyTo(target);
  }

  function open(id, from) {
    if (!ID.test(String(id))) return;
    if (!dialog) build();
    opener = from || document.activeElement;
    if (!dialog.open) dialog.showModal();
    load(id);
  }

  function button(citation) {
    const id = referenceId(citation);
    if (!id) return null;
    const node = el("button", { type: "button", class: "alt grounding-open", "aria-label": `Read saved document for ${id}` }, "Read saved document");
    node.addEventListener("click", () => open(id, node));
    return node;
  }

  // The modal belongs to the page it was opened on; a route change must not leave it over another case.
  root.addEventListener("hashchange", () => { if (dialog?.open) dialog.close(); });

  Object.assign(api, { open, button });
  root.GroundingReader = api;
})(typeof window !== "undefined" ? window : globalThis);
