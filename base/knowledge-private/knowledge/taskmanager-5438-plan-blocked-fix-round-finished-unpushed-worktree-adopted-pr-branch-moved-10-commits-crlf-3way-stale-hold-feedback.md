---
title: TaskManager 5438 plan blocked fix round - finished-but-unpushed work found in a dead session's worktree, shared PR branch had moved 10 commits, CRLF test file 3-way merged in LF space, stale review hold parks the round at feedback
source: JengoWork task 5438 (board 3), TODO dispatch 2026-10-14 (run-63cd1e917103), PR <github-org>/taskmanager#367 (shared with 5415/5448/4599)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, shared-pr, fix-round, adopted-worktree, merge-file, crlf, advance-hold, review-confidence, feedback, plan-blocked, scratch-instance]
relevance_to_jengo: a fix-round dispatch can arrive AFTER an earlier session already finished and committed the fix but never pushed; the recipe below turns that into a 45-minute merge + verify + push instead of a rewrite, and the stale-hold finish avoids burning moves on 403s.
---

# Situation at dispatch

- Task 5438 sat at `todo` with a CHANGES REQUESTED review (review_confidence 20) on PR #367. The task had NO comment about a fix round, but `git worktree list` showed `taskmanager-5438` on `work/5438-fix-round` with two commits (c5ad8a8 fix + a develop merge) dated ~55 min before dispatch, **clean tree, never pushed**. The PR body/comments on GitHub only held the session's "fix round started" note.
- Meanwhile the shared PR branch (`feat/5415-5438-draft-ready-plan-blocked`) had moved 10 commits: the 5415, 5448 and 4599 sessions had pushed and merged each other (c3cb488).

# Adopt-or-redo test (took 3 commands)

1. `git status -sb` in the worktree: `ahead 2, behind 10` against the PR branch upstream = finished local work + a moved base. `git merge-base --is-ancestor <fix sha> origin/<pr branch>` = NOT in the PR head.
2. Liveness: no file under the worktree newer than the last commit, no dotnet/node process whose command line names the worktree (`Get-CimInstance Win32_Process` filter), commit time ~55 min old = dead session, safe to adopt. (A dirty tree that grows between two checks would mean a live sibling - see WORKTREE_CONCURRENT_WRITE_DETECTION.)
3. Read the fix commit message + AGENT_PROGRESS entry first: it listed the review points covered, the numbers, and what was deliberately left (board 3 rollout, "resolved" threshold). Then re-verify on the MERGED head, never on the old numbers.

# The merge (never rebase) - three conflict kinds

- `AGENT_PROGRESS.md`: diff3 markers (`<<<<<<<`, `||||||| merged common ancestors`, `=======`, `>>>>>>>`). Keep every entry from both sides; confirm `git diff origin/<pr branch> -- AGENT_PROGRESS.md` is pure `+`.
- A source file whose conflict is one import line (`TaskDetailPanel.tsx`): union the two import lists (`TASK_TYPES` from one side, `PlanBlockInfo`/`Sprint` from the other).
- **`TaskDetailPanel.test.tsx` conflicted on the WHOLE file**: develop and the PR branch keep CRLF, the adopted session's copy was LF. Do not resolve in CRLF space. Recipe that worked: normalise the three versions to LF (`git show <merge-base>:f | sed 's/\r$//'` for base, same for ours/theirs), `git merge-file -p ours base theirs > merged`, resolve the one real conflict (both sides appended a `describe` block at the end of the file - keep both), then convert back with a Python `replace('\n','\r\n')` write using `newline=''`. Check with `file` ("with CRLF line terminators") and `git diff origin/<pr branch> --stat -- f` = only the adopter's added lines (73 + / 1 -).
- Everything else auto-merged; still rebuild: `dotnet build --no-incremental`.

# Verification that carried the push (numbers, on the merged head b32b9a4)

Full API suite 2196/2196 (the 4 formerly red tests were fixed by the 5415/5448 sessions); `tsc --noEmit -p tsconfig.app.json` clean; vitest 816/817 - the one red (TaskDetailPanel "pinned header holds the title...") is red on clean develop too (#354 wrapped the title in a div), compare counts, do not chase; `scripts/verify-5438-plan-blocked.py` 17/17 in real Chromium. Scratch instance for the browser run: `npx vite build` (outDir = `TaskManager.Api/wwwroot`, gitignored), then `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:5438 ConnectionStrings__Default="Data Source=C:/temp/<id>.db" dotnet run --no-launch-profile` (Auth:DevUser logs in via `GET /api/auth/login`), and stop it by the PID that owns the port (`netstat -ano | grep <ip-address>:5438`), never by image name.

# Finishing: the stale hold from the PREVIOUS review

- `GET /api/v2/task/{id}` showed `advance_hold_stage=review`, reason `review_confidence 20 < threshold 80` - set when the first version was reviewed. The fix round cannot clear it: `todo -> review` is not an allowed transition on the v2.3 lane graph (`todo` -> busy/blocked only; the score PUT in the same call still persists), `busy -> review` is refused 403 by the hold (task 5265), and raising my own score would be gaming the gate (review_confidence is the reviewer's field anyway).
- What worked, in order: post the PR comment (point-by-point table + numbers + open calls) and one task comment, `PUT implementation_confidence 80 -> status busy` (200), try `review` once to capture the 403 text, post a comment that LEADS with `**What I need from you:** ...` (task 5426 format, <=120 chars, details collapsed), then `PUT feedback` (200). A human Approve in the task panel (or a human move) clears the hold; the re-review should then cover all four tasks of the shared PR.
- A multi-task PR means the hold on ONE task (5438, rc 20) blocks only that task - check each task's own `advance_hold_*` instead of assuming the whole bundle is parked.

Related: [[taskmanager-5438-plan-blocked-lane-kind-none-is-a-back-door-around-planned-origin-gates-pr367-review]], [[taskmanager-5415-fix-round-v23-template-typed-ready-lane-phasename-fallback-applier-fills-null-typing-three-sessions-one-pr]], [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]], [[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]], [[python-text-mode-patch-script-converts-lf-repo-to-crlf-whole-file-diff]].
