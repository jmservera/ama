---
title: Research for issue 2831 (demo map marker picker, count agreement, saved-document dialog)
date: 2026-12-04
---

## Opening state (2026-12-04 11:42 UTC)

Scope: rehearsal sections P1 (map marker hides Kevin Bell's flat) and P2 (Read saved document dialog). Research disposition: executing. Findings follow below as they are recorded.

## Findings (live reads at 2026-12-04 ~12:00 UTC, signed in with the owner's test user, GET only)

Research disposition: executed. Planning Readiness: Ready.

### Acceptance criteria (issue 2831)

1. Browser check reaches ZF-2025-0031 from the map with Waiting 60+ days on in 5 clicks or fewer.
2. Map count equals list count, or the difference is labelled.
3. Read saved document dialog closes on navigation.

### Count disagreement (criterion 2)

* `GET /api/map?flag=long&area=Newcastle upon Tyne` returns total 46, shown 46. `GET /api/cases?view=all&flag=long&area=Newcastle upon Tyne` returns total 46. The population and filter agree (443 open, 71 Waiting 60+ days, 46 in Newcastle upon Tyne).
* The rehearsal's 14 and 12 are the viewport counts. `map_view` in `src/core/.../insights.py` applies `bbox` before counting, `total` becomes the in-view count, and `app.js` `renderView` prints `${d.total} homes shown` with no mention of the selection size. The list link opens the whole selection (46). So the difference is real but unlabelled.
* Fix: `map_view` also returns `selected` (matches before the viewport cut); the info line keeps the exact `N homes shown` text when the view holds the whole selection (existing browser checks assert that text) and otherwise says how many of the selection are out of view and that Show these as a list opens all of them.

### Marker hiding (criterion 1)

* At zoom 18 the 46 Newcastle homes include groups with identical coordinates (7, 7, 6 homes). ZF-2025-0031, ZF-2025-0041 and ZF-2026-0748 appear in them; Leaflet stacks identical markers so only the top one can be clicked.
* Fix (client only): `renderView` groups points that share coordinates. A grouped marker shows its count; selecting it opens a picker in the home card area listing every flat as a button, and choosing one runs the existing `showHome`. Route: Waiting 60+ days tile (1), area select (2), grouped marker (3), Kevin's flat (4), Open home (5).

### Dialog (criterion 3)

* `src/api/src/zava_forward/api/web/grounding-reader.js` builds one `dialog` appended to `document.body`, closed only by Close, Escape or cancel. `app.js` routes on `hashchange` and never touches it, so it survives navigation. Fix: close it on `hashchange` in the reader.
* The cited passage relevance (WHSHF page 3 allocation method) is a content matter: not changed; a SAY line in the runbook explains it.

### Constraints

* Demo host runs the deployed image; local edits cannot show on live until the coordinator deploys. The live baseline check therefore reports the current deployed behaviour (expected FAIL before deploy) and the unit tests prove the source.
* No limit raise or role assignment is needed or applied.
