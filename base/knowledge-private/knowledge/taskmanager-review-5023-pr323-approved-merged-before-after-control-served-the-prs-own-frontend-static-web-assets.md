---
title: TaskManager review 5023 (PR #323, approved + merged) - a "develop control" started from another worktree's DLL serves THAT worktree's frontend; the control must fail
source: JengoWork task 5023 (board 3, TaskManager), REVIEW dispatch 2026-10-13, PR <github-org>/taskmanager#323 (squash d032c95)
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, review, playwright, control-experiment, static-web-assets, scratch-instance, css-review, merged-in-sha]
relevance_to_jengo: any before/after browser comparison of a TaskManager frontend change; the false "develop is fine" result looks exactly like a real one
---

# 5023 review: the control that passed 84/84 was not develop

Builds on [[taskmanager-responsive-board-5023-sticky-always-traps-descendants-toolbar-menus-and-dialog-stacking]] (rounds 1 and 2)
and the recipe in [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]].

## Outcome
PR #323 (task editor one-scroller + drag-zone grid for compact screens) approved and merged, task to `testing`,
review_confidence 80 / test_confidence 74. Independent evidence: tsc clean; full vitest 429 pass + the same 34 failures on a clean
`origin/develop` worktree (33 AppSidebar + 1 TaskDetailPanel Auto-fill); my own 84-check Playwright script on a scratch build of the head.

## Core claims
1. **In the Development environment the static files do not come from the process working directory.** `dotnet <A>/bin/Debug/.../TaskManager.Api.dll`
   started with `WorkingDirectory=<B>/TaskManager.Api` still serves **A's** `wwwroot`: the static-web-assets runtime manifest next to the DLL
   points at the project directory it was built from. I built develop's frontend in worktree B (`vite build`), started the PR's DLL from B's
   directory on a second port, and the "develop control" passed 84/84 - the same as the PR. A control that passes everything the change was
   written to fix is either a non-discriminating script or not the base. **Tell:** the sidebar footer prints the build (`v445 - 94d62b2`);
   the control still said the PR's commit. **Fix:** `dotnet build` inside B as well (about 10 s) and start B's own DLL; the rerun failed 28/84.
2. **What the real control showed (clean develop, same script):** 1280x650 editor pane 464px with the sticky header and the comment list as
   scrollers nested inside the detail scroller; 1024x700 pane 208px; 820x1180 tablet pane 40px; chat expanded and lane list shown at
   1024px; Move-to row not pinned; phone drop-zone bar 689px (390x800) and 705px with its top at -81px (360x640), so Prioritize/Schedule/Refine
   were off screen. The PR passes all of it. Batch Review shares `TaskDetailPanel` and the same CSS, and also went from nested scrollers
   and an unpinned row to one scroller and a pinned row.
3. **Acceptance numbers for a "one scroller" claim** (script in `C:\temp\r5023\review.py`, args `<port> <tag>`, ephemeral): a census of every element
   that DRAWS a bar (gutter > 0, launch Chromium with `ignore_default_args=['--hide-scrollbars']`) with a "sits inside another drawing scroller"
   flag; pane width >= 360px and >= half the overlay; no sideways bar; last comment reachable after `scrollTop = 1e6`; pinned row `top` equals pane
   `top` after scrolling; zone bar rect inside the viewport during a real mouse drag; a real drop on the Prioritize zone opens its dialog.
4. **Batch Review can be opened without clicking through the UI:** put `{id, createdAt, label, itemIds, handledIds, index}` into
   `localStorage['taskmanager.reviewBatch']`, then `goto /batch/<id>`.
5. **Noise that is not the PR:** a 403 on `GET /api/approvals` for the scratch dev user (non-admin); Batch Review's header clips "Next" at 390px
   on develop too.
6. **JengoWork bookkeeping:** `merged_in_sha` is a settable field (PUT, ClickUpV2Controller). The automated "AI Test Score 34" comment had
   penalised its absence and the confidence monitor had already bounced this task once ([[taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121]]);
   setting it with `review_confidence`, `test_confidence` and `status=testing` in ONE PUT worked and echoed back (no `err` key).
7. **gh on this host:** every keyring account is dead; the <ci-account> PAT from vault works (see [[ci-account-github-token-in-vault]]),
   `gh pr comment` instead of `gh pr review --approve` on a PR opened by the same account.

## Implications
- Before trusting any "base is fine" browser run, check which commit the running instance reports (the sidebar footer) and rerun the
  script once expecting failures. Expected-to-fail must actually fail.
- When the instance must differ per worktree, build (`dotnet build`) and run from that worktree; copying only the frontend is not enough.
- Clean up by PID (scratch servers on 5491/5492 were stopped by recorded PID) and `rmdir` a `node_modules` junction before `git worktree remove`.
