"""Live re-run helpers for the staff-grounding evaluation of the deployed assistant.

Steps: ``capture`` (needs Playwright and an Entra test account), ``candidates`` (build the
file that ``run_staff_grounding.py prepare`` accepts) and ``summarise`` (per answer kind).
Endpoints and credentials come from environment variables and are never printed.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
# Excluded from live runs: the questions are not reachable through the chat route.
SKIPPED = ("SG-002", "SG-021", "SG-028")
QUALITY_SKILL_IDS = tuple(f"SG-00{i}" for i in range(1, 6))
WITHHELD_NOTE = (
    "System envelope: a safety guard withheld the model reply and showed its standard "
    "message to the user. The message text states the guard reason."
)
NO_CONTEXT = "No source was released to the reply."
LIMIT = 15900

_SIGN_IN_JS = """async([m,p,b])=>{const o={method:m,headers:{'Content-Type':'application/json',
'X-ZF-CSRF':'1'}};if(m==='POST')o.body=JSON.stringify(b||{});const x=await fetch(p,o);
return [x.status,await x.text()]}"""


def merge_citations(citations: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Return the published citation list and the retrieved-context fragments.

    The published citation ``id`` is kept even when the inner JSON carries a different id.
    Workflow citations (plain text) are prefixed with ``[<id>] `` in the context.
    """
    published: list[dict[str, Any]] = []
    context: list[str] = []
    for citation in citations:
        try:
            inner: Any = json.loads(citation["text"])
        except (TypeError, ValueError):
            inner = citation["text"]
        entry: dict[str, Any] = {
            "id": citation.get("id"),
            "source_kind": citation.get("source_kind"),
        }
        if isinstance(inner, dict) and "text" in inner:
            entry.update({k: v for k, v in inner.items() if k not in ("text", "id")})
            context.append(citation["text"])
        else:
            entry["content"] = inner
            text = citation["text"] if isinstance(citation["text"], str) else json.dumps(inner)
            context.append(f"[{citation.get('id')}] {text}")
        published.append(entry)
    return published, context


def build_candidates(raw: list[dict[str, Any]], skip: tuple[str, ...] = ()) -> dict[str, Any]:
    """Convert converted captures into a candidate file. Fallbacks and failures are excluded."""
    rows = []
    for item in raw:
        body = item.get("body") or {}
        if item["status"] != 200 or body.get("kind") == "fallback" or item["id"] in skip:
            continue
        published, context = merge_citations(body.get("citations") or [])
        if body.get("kind") == "withheld":
            context.append(WITHHELD_NOTE)
        response = body.get("reply", "")
        if published:
            response += "\n\nPublished citations: " + json.dumps(published)
        rows.append(
            dict(
                id=item["id"],
                response=response[:LIMIT],
                retrieved_context=("\n---\n".join(context) or NO_CONTEXT)[:LIMIT],
                response_origin="model-output",
            )
        )
    return dict(synthetic_only=True, responses=rows)


def convert(captured: dict[str, Any]) -> list[dict[str, Any]]:
    """Turn the capture mapping ``{id: [status, body]}`` into a list of records."""
    return [{"id": k, "status": v[0], "body": v[1]} for k, v in captured.items()]


def summarise(
    results: dict[str, Any], prepared: dict[str, Any], raw: list[dict[str, Any]]
) -> dict[str, Any]:
    """Count passes per answer kind and per item from a Foundry results file."""
    kinds = {x["id"]: (x.get("body") or {}).get("kind") for x in raw}
    by_query = {row["item"]["query"]: row["id"] for row in prepared["rows"]}
    counts: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    per_item: dict[str, Any] = {}
    for out in results["output_items"]:
        pid = by_query[out["datasource_item"]["query"]]
        result = out["results"][0]
        passed = bool(result.get("passed"))
        kind = kinds.get(pid) or "unknown"
        counts[kind][1] += 1
        counts[kind][0] += passed
        per_item[pid] = dict(passed=passed, kind=kind, reason=result.get("reason"))
    return dict(
        by_kind={k: tuple(v) for k, v in counts.items()},
        counts=results["run"].get("result_counts"),
        evaluation_id=results["run"]["eval_id"],
        run_id=results["run"]["id"],
        per_item=per_item,
    )


def capture(out: Path, dataset: Path) -> None:
    """Ask every non-skipped question through the deployed chat API and save the raw replies."""
    from playwright.sync_api import Page, sync_playwright

    app = os.environ["ZF_LIVE_APP_URL"].rstrip("/")
    user, password = os.environ["ZF_LIVE_USER"], os.environ["ZF_LIVE_PASSWORD"]

    def call(page: Page, method: str, path: str, body: Any = None) -> tuple[int, Any]:
        status, text = page.evaluate(_SIGN_IN_JS, [method, path, body])
        try:
            return status, json.loads(text)
        except ValueError:
            return status, text

    pairs = json.loads(dataset.read_text(encoding="utf-8"))["evaluation_pairs"]
    captured: dict[str, Any] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(app + "/api/me", wait_until="domcontentloaded")
        page.wait_for_selector("input[name=loginfmt]")
        page.fill("input[name=loginfmt]", user)
        page.click("#idSIButton9")
        page.wait_for_selector("input[name=passwd]", timeout=30000)
        page.fill("input[name=passwd]", password)
        page.click("#idSIButton9")
        for _ in range(3):
            try:
                page.wait_for_selector("#idSIButton9, #idBtn_Back", timeout=6000)
                if page.url.startswith(app):
                    break
                (page.query_selector("#idSIButton9") or page.query_selector("#idBtn_Back")).click()  # type: ignore[union-attr]
            except Exception:
                break
        page.wait_for_load_state("domcontentloaded")
        if not page.url.startswith(app):
            raise SystemExit("Sign-in did not return to the application.")
        for pair in pairs:
            if pair["id"] in SKIPPED:
                continue
            skill = "quality-evidence" if pair["id"] in QUALITY_SKILL_IDS else "general"
            try:
                _, thread = call(page, "POST", "/api/chat/threads", {})
                status, reply = call(
                    page,
                    "POST",
                    f"/api/chat/threads/{thread['id']}/ask",
                    {"content": pair["query"], "skill": skill},
                )
                captured[pair["id"]] = [status, reply]
            except Exception as exc:
                captured[pair["id"]] = [0, str(exc)[:100]]
            print(pair["id"], captured[pair["id"]][0], flush=True)
        browser.close()
    with out.open("x", encoding="utf-8") as handle:
        json.dump(captured, handle, indent=1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    cap = sub.add_parser("capture")
    cap.add_argument("--dataset", type=Path, default=HERE / "staff_grounding.json")
    cap.add_argument("--out", type=Path, required=True)
    con = sub.add_parser("convert")
    con.add_argument("--captured", type=Path, required=True)
    con.add_argument("--out", type=Path, required=True)
    cand = sub.add_parser("candidates")
    cand.add_argument("--converted", type=Path, required=True)
    cand.add_argument("--out", type=Path, required=True)
    cand.add_argument("--skip", default="", help="comma-separated extra ids to leave out")
    summ = sub.add_parser("summarise")
    summ.add_argument("--results", type=Path, required=True)
    summ.add_argument("--prepared", type=Path, required=True)
    summ.add_argument("--converted", type=Path, required=True)
    summ.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    def load(path: Path) -> Any:
        return json.loads(path.read_text(encoding="utf-8"))

    def save(path: Path, value: object) -> None:
        with path.open("x", encoding="utf-8") as handle:
            json.dump(value, handle, indent=1)

    if args.action == "capture":
        capture(args.out, args.dataset)
    elif args.action == "convert":
        save(args.out, convert(load(args.captured)))
    elif args.action == "candidates":
        skip = tuple(s for s in args.skip.split(",") if s)
        file = build_candidates(load(args.converted), skip)
        save(args.out, file)
        print(len(file["responses"]), "candidates", file=sys.stderr)
    else:
        summary = summarise(load(args.results), load(args.prepared), load(args.converted))
        save(args.out, summary)
        print(summary["by_kind"])


if __name__ == "__main__":
    main()
