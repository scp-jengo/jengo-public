---
title: TaskManager 5993 - failed-review rework: adopting an abandoned WIP over a 79-commit-drifted develop, a sibling landing mid-session, and the merges git does not flag
source: JengoWork task 5993 (board 3, execute backlog after a failed review of PR #684), 2026-10-21
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, board3, execute-lane, merge, abandoned-wip, semantic-merge, tsc, baseline, worktree-junction]
relevance_to_jengo: A rework dispatch ("the better version is uncommitted in an old worktree, merge develop, re-verify") looks like 20 minutes and is 2 hours of merge traps; the recipe and the traps are not written down elsewhere.
---

# Reworking a changes-requested PR from an older uncommitted version, against a moving develop

The review of the first PR (#684, Draft built into the shared `ColumnOf`) said: adopt the separate-predicate version that an earlier
session left uncommitted in `C:/projects/taskmanager-5993` (444 lines, 8 files, based on develop `28aa8a2a`), merge develop, re-run, close the
duplicate draft PR (#569). By then develop was 79 commits ahead, and a sibling PR (6092, "6-column layout") landed in the middle of the session.

## Recipe that worked
1. **Live-vs-stale first**: file mtimes were 28 h old, `git status` hash identical across checks, no build process on those paths -> safe to adopt.
2. **Checkpoint the WIP as a local commit** in its own worktree (`git add -A && git commit`), so the patch is `git diff <plan-commit> <wip-commit>`.
3. **Fresh worktree on the PR branch** (`git worktree add -b task/5993 <path> origin/task/5993`), then `git merge --no-commit origin/develop`.
4. **Do not resolve the PR's own conflicts.** `git checkout origin/develop -- <the PR's files>` (develop's pure version), then
   `git apply --3way --index wip.patch`. Conflicts are now only between the WIP and develop's drift, in a coherent frame. Commit as the merge commit; the PR diff vs develop
   is exactly the adopted version and the old first-version commit is overridden, with no force-push.
5. Resolve each block with a small python script that matches `<<<<<<< ... ======= ... >>>>>>>` (diff3 style, one block per replacement) and writes the whole intended hunk.

## Traps (none flagged by git)
- **Semantic merge conflict, no textual conflict.** The WIP changed `Card(Row r)` to `Card(Row r, Classified cls)` because a draft row has `Class == null`. Develop's task 6022 had meanwhile added
  `r.Class.Kind is "approval" or "decision"` inside `Card`; it merged cleanly and would throw a NullReferenceException on every draft card. After any merge touching the same method, grep the method for the
  old accessor (`r.Class`) and run the new code path, not just the build.
- **A sibling widening a shared type breaks `tsc -b` in tests, not vitest.** 6092 made `review`/`blocked` required on `HumanView.columns`; ~55 test object literals no longer type-check, while vitest (no type check) stays green. `npm run build` is `tsc -b && vite build`, so a green vitest proves nothing about the build. Run `npx tsc -b` after every merge; fix with a regex over the literal shapes (one-line and multi-line), then recount.
- **Count/list assertions pin the sibling's world.** "N columns" summary text and the column-order / filter-option lists had to move from 5 to 7 after the second merge.
- **Develop moved twice during the session** (04f31136 -> 1ef7023c). Merge once to get a working base, verify, then `git fetch` + `git log HEAD..origin/develop` right before the final push; expect a second merge.
- **Baseline before blaming.** The full suites were red (frontend 93/96 failures in 18 files, backend 24) with `tsc` errors on develop itself. Prove "not mine" by running the SAME failing names on a pristine develop worktree (`FullyQualifiedName=...|...` filter for xunit; `comm -13` of the two FAIL lists for vitest): 24/24 failed on develop too, PR failures were a subset of develop's.
- **node_modules junction**: a throwaway develop worktree can share the PR worktree's `node_modules` via `cmd /c mklink /J` (same lockfile). Remove the junction with `rmdir` BEFORE `git worktree remove --force`; Git Bash lists it as a symlink and the target survived here, but do not rely on that.
- **Scratch API for the browser check**: `ASPNETCORE_ENVIRONMENT=Development`, a `Data Source=C:/temp/<id>.db`, start the DLL with PowerShell `Start-Process -PassThru`, write the PID to a file, `Stop-Process -Id` only that PID. Creating a task into a later lane is score-gated (422 `gate: scores`): create in `draft`, then `UPDATE WorkItems SET SwimlaneId=?` in the scratch DB (same as `verify-5412-human-view.py`). The app shell polls `/api/approvals` and gets 403 for the dev user: allow exactly that failure in a "no failing request" check.
- **Board 3 finish**: `PUT {"implementation_confidence":80,"status":"execute ready"}` from `execute backlog` -> 200, landed in `review backlog`; the reviewer's own score (30) was lower, so raising it was allowed (no human-set cap here).
- Attach screenshots with `POST /api/items/{id}/attachments` (multipart `file=`) before the move; it returned 200 with the version record.

## Connections
[[taskmanager-board3-failed-review-back-step-needs-in-call-comment-no-todo-status-5993]], [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]], [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]], [[worktree-pending-diff-prior-session]], [[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]]
