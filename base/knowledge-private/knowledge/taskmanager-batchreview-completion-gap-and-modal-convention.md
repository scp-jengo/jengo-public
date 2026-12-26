---
title: TaskManager BatchReview has no "batch finished" state; repo's reusable in-pane modal convention is the right fit for it
source: JengoWork task 43 refinement (board 3, "batch finished ... message ... close button")
type: pattern
date_integrated: 2026-08-09
tags: [taskmanager, jengowork, frontend, batch-review, modal-convention]
relevance_to_jengo: Narrows the general modal-convention knowledge for this repo (see connections) to the one screen most likely to need a completion/empty state next, and records the exact code gap so the TODO-dispatch agent doesn't have to re-derive it.
---

# TaskManager BatchReview completion gap + which modal convention fits

## Core Claims

1. `frontend/src/BatchReview.tsx` (`C:\projects\taskmanager`, repo `<github-org>/taskmanager`,
   branch `main`) is the fullscreen "Start review batch" screen (button in
   `TasksView.tsx:98-100`). Its `transition()` handler (~line 101-111) advances to the next
   unhandled task, but when there is none left (`nextUnhandled < 0`) it just reloads the
   current (already-handled) task's detail — there is no "batch complete" branch and no
   completion UI at all today.
2. The repo already has a consistent, reusable modal convention (no `<Modal>` component,
   just shared CSS): `.modal-backdrop` (+ `.in-pane` variant for overlays scoped to the main
   content pane instead of the full viewport) + `.modal` + `.modal-actions`, used identically
   by `TaskModal.tsx`, `RoleSettings.tsx`, `LaneSettings.tsx`, `ApiKeysModal.tsx`. Since
   `BatchReview` already renders inside the main pane (`App.tsx`), `.modal-backdrop.in-pane`
   is the correct variant to reuse for a centered "batch complete" message, not a full-page
   modal or a new component.
3. No toast/ephemeral-notification component exists anywhere in this repo. The only two
   "action complete" feedback patterns today are inline banners (`.presence-banner` variants
   inside `BatchReview.tsx` itself) and full modal dialogs. A "batch complete" state should
   be one or the other, not a third new pattern.

## Implications for Jengo

- Any future TaskManager frontend ticket needing a centered confirmation/empty-state should
  default to `.modal-backdrop.in-pane` + `.modal` + `.modal-actions` — check `App.css:101-140`
  and the four existing consumers before inventing new modal markup/CSS.
- `batch.handledIds.length === batch.itemIds.length` is the correct client-side "finished"
  check (no backend batch concept exists — the whole `ReviewBatch` lives in `localStorage`
  via `batch.ts`).

## Connections to Existing Knowledge

- `taskmanager-github-repo-exists-<github-org>-869e-task39.md` — repo location, `gh auth`
  recovery pattern (`unset GH_TOKEN GITHUB_TOKEN && gh auth switch -u <ci-account> && gh auth
  setup-git`), and the "commit direct to `main`, no PR ceremony" workflow already established
  for this specific repo; this doc adds the BatchReview-specific code gap on top of that.
- `ai-programmeerteam-client-board-internal-taskmanager-sso-gap.md` — separate finding about
  this repo's auth boundary, unrelated to this UI gap.
- `bash-run-in-background-trailing-commands-kills-child.md` — the Bash-backgrounding gotcha
  hit while spinning up the local `dotnet run` + `vite` dev servers to verify this exact fix.
- `taskmanager-jengowork-deploy-permission-gate-inconsistency.md` — this implementation round
  deliberately did NOT deploy to `tasks.a client project.com` (held back per the orchestration
  no-autonomous-redeploy hard rule), diverging from the prior task-39 sessions' precedent of
  always deploying as part of "done" — see that doc for the open policy question.

## Outcome (implementation, same day)

Implemented exactly as scoped above: `isComplete = batch.handledIds.length ===
batch.itemIds.length` gates a new `.batch-complete-pane` (`.modal-backdrop.in-pane` +
`.modal` + `.modal-actions`, matching claim 2) that replaces `.batch-body`/`.batch-header`'s
sibling content while the header itself is untouched. `transition()`'s old "reload the last
task" branch was removed (no longer reachable — the completion pane takes over instead), and
the detail-load/presence-viewing effects are now skipped once `isComplete`, so "Resume batch"
on an already-finished batch shows the completion message on the very first render with no
fetch/flash of the last task's data. Verified with a real Playwright run (seeded a board + 3
tasks via the app's own authenticated `fetch`, stepped through the whole batch, screenshotted
the completion state and the resumed-batch state) against both the pre-merge code and again
after merging in a same-day sibling commit (task 44, board-access control) that landed on
`origin/main` between implementation and push — no conflict in `BatchReview.tsx`/`App.css`,
only an append-only `AGENT_PROGRESS.md` conflict. Commit `9db24ca`, pushed straight to `main`
per the established convention. Confirms the refinement-time analysis above was accurate
enough to implement against verbatim — no plan revision was needed mid-implementation.
