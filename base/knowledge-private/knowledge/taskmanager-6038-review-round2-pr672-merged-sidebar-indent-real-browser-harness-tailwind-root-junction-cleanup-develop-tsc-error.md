---
title: TaskManager 6038 review round 2 - PR #672 merged, real-browser harness traps, develop tsc error that blocks the next deploy
source: JengoWork task 6038 (board 3), review dispatch `execute ready -> review backlog`, 2026-10-21
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, review-lane, sidebar, playwright, vite, tailwind, worktree, build-agent]
relevance_to_jengo: a CSS-geometry fix can only be proven in a real browser; the throwaway harness has three silent failure modes; develop has a compile error that will stop the next deploy
---

# Task 6038, round 2: review of PR #672 (sidebar board labels indent under the Project label)

## What happened
- Round 1 (PR #602, `baseDepth = depth + 1`) was merged, the owner's acceptance test of v780 failed ("boards are even further left than the project", screenshot). Round 2 = PR #672 by an earlier Jengo session: a 16px empty spacer span in the board row so a board keeps the chevron's slot.
- This review dispatch arrived through the TODO template (task status `review backlog`, transition `execute ready -> review backlog`, fire retry). Read the live status first, then review in a SEPARATE detached worktree (`git worktree add --detach <path> origin/pr-672` after `git fetch origin "+refs/pull/672/head:refs/remotes/origin/pr-672"`).
- Verdict: approve + merge (squash, c3909a42). Own-account PR (<github-org>): cannot approve, so `gh pr comment --body-file` then `gh pr merge --squash --delete-branch` run from a non-git directory.
- Finish move: comment first, then ONE `PUT {"review_confidence":80,"status":"review ready"}` -> 200, body already said `testing backlog`. `allowedTransitions` of lane 40 (review backlog) = [37 execute backlog, 1769, 1771 review ready]. A fresh GET confirmed status, score and the comment.
- `report_handler_outcome` skipped: its description scopes it to Refinement/Quotation handlers and `GET /api/items/6038/handler-runs` held no run for the review lane, so it would only have duplicated the comment.

## Why a real browser was needed
The author's 4 jsdom tests derive the icon/label column from Tailwind class names (padding + element sizes + gap-2). That is a model of the layout, not the layout: the #602 tests passed on the build a human rejected. For any padding/indent/gap change, measure `getBoundingClientRect().x` of the icon and the LABEL in Chromium, before and after (swap `git show origin/develop:<file>` in, measure, `git checkout --` it back). Numbers (icon/label px): Project 40/64; its boards 30/54 -> 54/78; board in folder 44/68 -> 68/92 = sibling folder 68/92; nested-Project board 72/96 -> 96/120. Four new tests fail 4/4 on develop's `AppSidebar.tsx` (16 others pass).

Side effect worth naming in the review: a board row in a flat list (single project, no folders; project-less root boards) also gets the slot, so the list shifts 24px right (label 40 -> 64). It lines up with folders at the same depth, so it was accepted as consistent, not blocking.

## Harness traps (all silent)
1. **Tailwind v4 `@tailwindcss/vite` scans relative to the vite ROOT.** A harness with `root: _h6038/` generated no utility classes: every row measured x equal for icon, label and chevron (chevron width 24 = bare svg). Set `root` to the frontend dir and open `/_h6038/index.html`.
2. `AppSidebar` mounts `ResponsibilityStrip` for every open Project; a blanket `fetch` stub returning `[]` crashes it (`Cannot read properties of undefined (reading 'slice')`). Answer `/responsibilities/scope/` with `{"assignments":[]}`.
3. The dev server listens on `::1` only; the first requests after start can be `ERR_CONNECTION_REFUSED` / `504 Outdated Optimize Dep`. Wait and retry before debugging. Find the PID with `Get-NetTCPConnection -LocalPort <p> -State Listen` and `Stop-Process -Id <that pid>` only.
4. Junction `node_modules` from the AUTHOR's worktree (the base clone's is incomplete). Remove the junction with `cmd /c rmdir <junction>` BEFORE `git worktree remove --force`, otherwise git may recurse into the target and delete the author's `node_modules`.
5. Harness UI text (strip labels) looks unstyled because `App` CSS is not mounted; irrelevant to the columns.

## Deploy risk found while checking
- Develop's `tsc -b` has one error: `HumanAttentionView.test.tsx(735)` unused `getByText` (a team member's commit 8f042628, 2026-10-21). `npm run build` = `tsc -b && vite build`, so the next develop build fails on it. Not part of this PR; flagged in the PR review and the task comment.
- The build agent's last hourly run (branch main, commit 62697a11) also failed: `SprintsView.tsx(757,246) TS1117`. Live was v822 (manual deploy of develop 9f266a06 at 13:58Z) - PR #672 is NOT live until the next develop deploy, and a develop deploy needs an explicit go-ahead.

## Reuse
Review of a UI-geometry PR on TaskManager: (1) read live status/activity/handler-runs/PR state, (2) detached worktree + author's node_modules junction, (3) sidebar suites + revert-the-fix test run, (4) harness at frontend root with the fetch stub, before/after x of icon AND label, screenshot, (5) clean up PID/junction/worktree, (6) re-read status right before the write.

Related: [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]], taskmanager-6038-execute-dispatch-pr-merged-mid-session-human-moved-acceptance-real-browser-sidebar-measure-incomplete-node-modules.
