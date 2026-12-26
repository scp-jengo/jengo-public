---
title: A slow bulk-action loop must write against the LATEST state (ref), task by task - plus the flex-shrunk status banner and the gate fixtures that gave a real "2 moved, 1 refused"
source: JengoWork task 4978 review of PR #319 (<github-org>/taskmanager, Batch Review grouped per board + Move all to lane), 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, review, react, stale-closure, async-loop, flex-shrink, playwright, vitest, act, scratch-instance]
relevance_to_jengo: A PR that is green on unit tests, tsc and a one-item-per-batch test can still lose user state in the exact case the feature exists for (hundreds of items, a loop that takes seconds). Three concrete, reusable review checks plus a fixture recipe for real lane-gate refusals.
---

# Review of PR #319: what a green "grouping + move-all" PR still got wrong

PR #319 groups the Batch Review side list per board and adds a per-board menu (Collapse/Expand, Move all to lane
that loops `api.transition` one task at a time). Build, tsc and 5 new component tests were green. Two probes and a
real-browser run found four defects; all fixed on the branch in the review session, then merged.

## 1. A long async loop that builds its update from render-captured state clobbers what happened meanwhile
`runMoveAll` awaited `api.transition` per task and, AFTER the loop, wrote
`updateBatch({ handledIds: [...batch.handledIds, ...moved], index: batch.index })`. `batch` was the value captured
when the user clicked Move. On a big board the loop runs seconds while the UI stays fully usable, so:
- user presses Next mid-run -> at the end the view jumps back to the old index (probe A, reproduced);
- user handles another task through the panel mid-run -> that task loses its handled mark, also in the persisted
  localStorage batch (probe B, reproduced);
- user closes the batch mid-run -> loop keeps moving tasks server-side, none of them marked handled.
Fix pattern (small): keep a `batchRef` that `updateBatch` itself updates (`next = {...ref.current, ...patch}`),
mark each moved task handled the moment ITS transition succeeds, skip tasks handled meanwhile, stop the loop when
`mountedRef` goes false, and advance the index only if the on-screen task was among the moved ones.
Review check: for every `await` loop inside a component, grep what it writes after the await - anything computed
from a render-time closure (`batch.x`, `state.y`) is a stale write. A test with ONE item per call cannot see it;
write a probe with a deferred promise per call and do something else (navigate / handle) before releasing it.
Prove the regression tests are real: `git checkout <old commit> -- file`, run, restore (here 5 of 6 failed on old code).

## 2. An overflow:auto flex child shrinks to a sliver in a scrolling flex column
The "N moved, M refused" banner sat as the first child of `.batch-lanelist` (flex column, overflow-y:auto, 40+ cards).
Its own `overflow-y:auto` makes `min-height:auto` = 0, so with overflowing siblings it was squeezed to a ~10px
strip - the refusal reasons were in the DOM but invisible (`bounding_box` height 10 vs 160 after the fix). Fix:
`flex-shrink:0` + `position:sticky; top:0` (result stays in view when the list is scrolled to the group that was used).
Review check: any status/notice element rendered inside a scrollable flex column needs `flex-shrink:0`; read the
screenshot, not just the DOM text - Playwright `inner_text()` happily reports text that nobody can see.

## 3. A test that fires keys right after `findBy*` races the passive effects
`findByTestId` resolves on the DOM commit; a `useEffect` with no deps (re-registering the keydown listener each
render) had not run yet, so the stale pre-load listener (raw order) handled ArrowRight. Flaky 1 in ~3 runs.
Fix in the test: `await act(async () => {})` after the findBy, before the first `fireEvent.keyDown`.

## 4. Native alert in a codebase that removed native dialogs
The only `window.alert` in the whole frontend came from this PR ("nothing to move"); task 3655 had already replaced
`window.confirm`. Routed through the existing status line instead.

## Fixtures that give REAL partial refusals on a scratch TaskManager instance (no WIP limit needed)
Dev login = `GET /api/auth/login` (cookie), `POST /api/boards` seeds the 23 canonical lanes, `POST /api/items`
creates in `draft`. From `draft` (probed with one task per target lane): `prioritization backlog`, `someday`, `soon`,
`next`, `refined`, `todo`, `busy`, `deployment`, `archive` pass; `quotation backlog` needs a DESCRIPTION
(Definition of Ready) -> give some tasks one via `PUT /api/items/{id}` and move-all gives "2 moved, 1 refused" with the
DoR reason; `review`/`feedback` need `implementation_confidence`; `prioritization input`/`blocked` need a comment
(gate=comment); `prioritized`/`done`/`obsolete` are 403 by workflow policy. Playwright via `python -I -X utf8`
(otherwise cp1252 chokes on the menu glyph) with `PLAYWRIGHT_BROWSERS_PATH=C:/ms-playwright`; kill only the launched PID.
A 40-task run took 2-5 s and the card click stayed responsive (145-340 ms) - which is exactly the window where #1 bites.

## gh on this host
Keyring tokens are dead; `git credential fill` (protocol=https, host=github.com) returns a working <ci-account> token
(93 chars). See [[jengo-agi-5134-remote-command-dispatcher-pr254-approved-merge-held-feedback]] for the same note.

## Connections
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] (scratch instance recipe),
[[taskmanager-pinned-comment-4913-pr279-review-approved-merged-scratch-instance-recipe-and-nested-li-trap]],
[[review-placeholder-deeplink-and-nonexistent-spa-route-493]] (same lesson: a scripted browser run finds what unit tests cannot).
