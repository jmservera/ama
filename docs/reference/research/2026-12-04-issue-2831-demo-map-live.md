---
title: Issue 2831 demo map, count agreement and saved-document dialog (live and local proof)
description: Evidence for the three acceptance criteria of issue 2831 from the 4 December 2026 rehearsal
ms.date: 2026-12-04
ms.topic: reference
---

## Scope

Sections P1 (map marker hides Kevin Bell's flat) and P2 (Read saved document) of the 4 December 2026 rehearsal prompt. Synthetic data only, GET reads on `ca-cutover-test-demo-api` with the owner's test user (credentials read at run time, not printed). No Azure change, limit raise or role assignment. The deployed image predates the fix, so live "after" results need a deployment by the coordinator.

## Findings

* Waiting 60+ days in Newcastle upon Tyne: `/api/map` total 46, `/api/cases` total 46 (443 open, 71 waiting). Population and filter agree. The rehearsal's 14 and 12 were viewport counts that the map showed without saying so; the list opens the whole selection.
* At map zoom 18 the 46 homes include shared positions of 7, 7 and 6 homes; ZF-2025-0031 shares its position with 3 others (4 homes). Leaflet stacks identical markers, so only the top one is clickable.
* The Read saved document dialog is a native modal appended to the body and was closed only by its own controls, so a route change left it open.

## Changes

* `map_view` returns `selected` (every home matching the filters). The map count reads "N homes shown in this view. M homes match these filters; Show these as a list opens all M." when the view holds fewer; the exact "N homes shown" text stays when it holds all.
* Homes sharing a position get one numbered marker that opens a list of every flat; choosing one opens the usual home card.
* The reader closes its dialog on `hashchange`.
* Runbook map route and count note, funding-annex SAY line, and a map/list rule in the baseline spec.

## Evidence

| Check | Before (live, deployed image, 2026-12-04) | After |
| --- | --- | --- |
| `check_demo_baseline.py` map count, full view | PASS (46 = 46, fallback) | not live yet |
| map count, one-flat viewport | FAIL: map in view 5, list 46, no `selected` | unit test passes with `selected`; live after deployment |
| route to ZF-2025-0031 | FAIL: no grouped marker | local Playwright run: tile, area, group marker, flat, Open home = 5 clicks, URL `#/case/ZF-2025-0031` |
| dialog closes on navigation | source check fails without the listener (unit test) | local Playwright run: dialog open before, closed after `location.hash` change |

Local run used the repository's synthetic data harness (`checks.design_system_browser_check.main`) with four cases in Newcastle upon Tyne, three sharing one position. Unit tests: `scripts/demo/test_check_demo_baseline.py` (17 plus 4 new), `src/api/tests` map, grounding, UI-support, accessibility-baseline and content-standard suites pass.

## Per-criterion result

| Criterion | Status | Basis |
| --- | --- | --- |
| Browser check reaches ZF-2025-0031 from the map with Waiting 60+ days on in 5 clicks or fewer | Proven locally; unproven live | 5 clicks on the local build. The live image has no picker (check reports FAIL) until deployed |
| Map count equals list count, or the difference is labelled | Proven locally and by unit test; unproven live | Live reads show 46 = 46 for the selection; the viewport difference is labelled in the new build only |
| Dialog closes on navigation | Proven locally; unproven live | Local browser run; live image predates the fix |

## Limits

The route check locates the shared-position marker by trying each numbered marker until the picker lists ZF-2025-0031; a person sees the address first. A session cookie was printed once into this session's terminal by an error trace during an early probe; it belongs to the test user's short-lived demo session and is not recorded here.
