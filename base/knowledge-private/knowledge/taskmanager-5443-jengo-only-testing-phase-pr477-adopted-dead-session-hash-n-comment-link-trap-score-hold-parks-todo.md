---
title: TaskManager 5443 (Jengo-only testing phase, PR #477) - finishing a timed-out session's near-complete worktree, the "#N" comment-link trap, and a 72% score that parks the task in todo
source: JengoWork task 5443 (TODO dispatch, second session), PR <github-org>/taskmanager#477, follow-up 5735 (Jengo AGI board), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [taskmanager, testing-lane, 5443, 5024, 5142, 5459, advance-hold, confidence, adopt-worktree, agents-api, comments, jengo-agi-prompt]
relevance_to_jengo: a TODO dispatch that finds a worktree with a big diff and a "Timed out after 30 minutes" predecessor; any text a server writes into task comments; any score below 80 on a task that sits in todo.
---

# The case

Task 5443 asks for a Jengo-only testing phase (humans first enter at acceptance). The first session (agent-7c6370) built almost all of it on draft PR #477, then hit the 30-minute agent timeout while it was verifying; its last Bash call left a hung `vitest` chain behind. The second session (this one) adopted the worktree, merged develop, verified, filed the follow-up, and finished the PR.

# What was worth knowing

1. **Liveness of a predecessor is one call, not three snapshots.** `GET http://localhost:8199/api/agents` lists every agent with `state`, `spawnedAt`, `completedAt`, `errorMessage`. The predecessor read `Success` with `errorMessage: "Timed out after 30 minutes"` and its own `processId` was gone; only an orphaned `node ... vitest run` (parent chain ends at a dead bash) was left. Kill it by PID (Get-CimInstance parent walk first), never by image name. This replaces the multi-minute "does the diff still grow" protocol whenever the agents API names the task's earlier agent as finished.
2. **Merge develop BEFORE judging your own guards.** The predecessor had added a guard to `ConditionBasedAutoAdvance` (a failed testing round must not auto-advance on stale scores) and, after merging develop, had staged its removal: develop's 5459 back-step check (`fromStep > toStep`) already did the same. Its regression test stayed and passes on develop's guard. After a develop merge, diff your branch against develop for guards that now say the same thing twice.
3. **"#N" in anything a server writes into a task comment is rendered as a link to task N.** The first regression comment said "Regression #1 filed"; the browser check showed it as a link to task 1. Wording is now "Regression 1 filed" and a test asserts `DoesNotContain("#1")`. Same rule for PR bodies written for JengoWork readers when the number is not a task id.
4. **Lane instructions do not override the tester prompt.** jengo-agi appends the lane's instruction text to the task description as `--- CUSTOM INSTRUCTION (on-demand dispatch) ---`; `BuildTestingTaskPrompt` keeps its own hard-coded outcomes A/B/C and "if uncertain choose (C): leave in testing". So the server-side `AutoTestLane.DefaultInstructions` (classify, POST /testing/outcome, follow `next`) cannot remove the human touchpoint in testing; only a prompt change plus a jengo-agi deploy can: task 5735. Same family as [[review-lane-default-instructions-contradict-injected-tester-prompt-cross-repo-5024]].
5. **A score below 80 parks the task at once, even on a score-only PUT.** `PUT implementation_confidence=72` while the task sat in `todo` produced `[CONFIDENCE] ... parked for human approval in 'todo'` (hold stage `execute`) before any status move; `PUT status=review` then 403s ("transition from 'todo' to 'review' is not in the allowed transitions", board 3). Per [[taskmanager-4967-approved-hold-stays-stuck-approve-cannot-resume-parked-task-human-move-without-hold-accepts-nothing]]: leave the task in its stage lane, one comment with PR + evidence, do not move to needs input. A 72 was an honest score (the prompt change is outside the PR), so it was not raised to clear the hold.
6. **Full-suite parity, not a guess about "develop is red".** Run the branch and a detached worktree of plain `origin/develop` in parallel (`dotnet test --no-build`, ~9 min each), extract the `Failed TaskManager...` lines, `comm` the two sorted lists: identical 73 failures, 49 extra passes = the 49 new tests. Frontend the same way (178 vs 178). The one red test in the touched area (`AnOrdinaryAutomatedLane_stillGetsTheGenericWebhook...`) was proven baseline by running it alone on develop.
7. **AGENT_PROGRESS.md (1.8 MB, mixed CRLF/LF):** the Edit tool normalised CRLF in a neighbouring task's entry. Fix: rebuild from `git show HEAD:AGENT_PROGRESS.md` bytes with a Python splice so only your own stub is replaced; `git diff | grep -c '^-[^-]'` must equal your stub's line count. See [[debate-thermometer-sources-3842-fetcher-interface-import-real-run-found-video-wording-and-crlf-edit-trap]].

# Follow-ups

- 5735 (Jengo AGI board, backlog): tester prompt reports classified outcomes and routes low-confidence passes to acceptance. Needs a jengo-agi deploy, the owner decides.
- Open design question for the PR: an AGENT's non-test move out of testing files a regression (unconfirmed in production; the loop guard only stops automated runs).
