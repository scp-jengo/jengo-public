---
title: TaskManager 5411 Phases view review - a one-shot "open in mode X" hint kept in parent state leaks into every later mount, a verification script that reloads between steps cannot see it, and a REVIEW dispatch can arrive on a task already in deployment with a self-merged PR
source: JengoWork task 5411 (board 3), REVIEW dispatch 2026-10-14, merged PR #342, follow-up PR #343 (a925466)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, review, spa-state, react, playwright, verification, deployment-lane, review-dispatch, jengowork-503]
relevance_to_jengo: any review or implementation that passes an "initial view / initial tab / initial filter" from a parent's state into a child's useState initializer, and any reviewer picking up a REVIEW dispatch whose live status is already past review.
---

# What happened

PR #342 added a Phases tab to the full board. The Jengo strip's "Expand full workflow" must open the full board IN Phases;
every other entrance must open the plain lane board. The implementer did it with `fullViewMode` in `App` state passed as
`initialViewMode` to `BoardView` (read once in `useState(initialViewMode ?? 'board')`). The state was reset only by the header's
"switch to full view" and by a popstate restore - never after the board consumed it.

## Core Claims
1. **A one-shot hint held in a parent's state is a permanent setting until something clears it.** After one strip click, a card
   opened from the human view (`openTaskByPublicId` -> `setView('board')`) mounted `BoardView` with the stale `'phases'` hint, so
   closing the task editor landed on Phases, not the plain board. Reproduced live: probe exit 3 on the merged build, 0 after the fix.
2. **A Playwright script that `page.goto()`s between steps cannot see SPA-state leaks.** The implementer's 14/14 script reloaded the
   page before each retarget check, which rebuilds `App` state from scratch. The regression check has to navigate by clicks only
   (strip -> Phases -> "Needs human attention" tab -> open card -> close editor). Added as H1 in `scripts/verify-5411-phases-view.py`.
3. **Fix with the consumed-callback pattern, not an effect that sets state.** `BoardView` got `onInitialViewModeConsumed` (same shape
   as `onInitialTaskConsumed` / `onInitialLaneConsumed`); `App` resets the hint in that callback. A first attempt, `useEffect(() =>
   { if (view !== 'board') setFullViewMode('board') }, [view])`, worked but added an oxlint `react(set-state-in-effect)` warning.
4. **The live-status guard in the REVIEW prompt does not enumerate `deployment`.** The task was in `deployment` (implementer had
   squash-merged its own PR #342 and moved it on, `review_confidence` still null). Right handling: no status move backward, do the
   independent review on the merged commit (detached worktree at the merge sha), supply `review_confidence` (the score gate would
   422 the later `testing` move without it), `test_confidence` only because a real browser ran against a local scratch instance,
   small defects through a follow-up PR, and leave the status for the deploy gate / orchestrator.
5. **JengoWork answered 503 for roughly 30 seconds right after my develop merge**; the score PUT and the comment POST are safe to
   retry (idempotent value, one comment). Retry with a short loop on a cheap GET, never assume the earlier call landed.

## How it was verified (reusable)
- Detached worktree `git worktree add --detach <path> <merge-sha>`, `npm ci`, `tsc -b`, targeted vitest, `dotnet build --no-incremental`
  on the test project, then the implementer's own script on my own scratch instance (build frontend into `TaskManager.Api/wwwroot`
  with `vite build`, start the DLL with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS`, `ConnectionStrings__Default`,
  record the PID from `Start-Process -PassThru`, kill only that PID).
- Default-board lane facts that matter for this view: `busy` is human-mode (not Automated) so the Phases view ranks it with the
  human lanes; `todo`/`review`/`testing` are automatic; `deployment` is not Automated by default.

## Connections
[[taskmanager-5509-review-of-no-pr-duplicate-of-5374-develop-live-bundle-mutation-browser-and-three-session-traps]] (develop now opens a board on the attention view - scratch scripts must click "switch to full view"),
[[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]],
[[taskmanager-e2e-pipeline-4490-confidence-autoadvance-drops-review-evidence-and-deployment-lane-let-agents-skip-testing]] (deployment lane + score gate order).

## Actionable Takeaways
- Whenever a PR passes `initialX` from parent state to a child, ask "who clears it?" and grep every other `setView('board')`-style entrance.
- A verification script's reloads are part of what it proves; list which SPA state each reload throws away before trusting "N/N passed".
- On a REVIEW dispatch with live status `deployment`: review the merged commit, set the missing score, fix small defects in a follow-up PR, do not move the status.
