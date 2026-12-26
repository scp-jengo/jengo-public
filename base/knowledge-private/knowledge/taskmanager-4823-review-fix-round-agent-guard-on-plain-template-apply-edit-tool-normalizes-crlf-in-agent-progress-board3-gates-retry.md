---
title: TaskManager 4823 review-fix round - agent guard on the plain Household template apply, proving the regression test by reverting the guard, the Edit tool silently normalizes CRLF in AGENT_PROGRESS.md, board 3 review move needs busy + own comment + a retry on a transient evidence gate
source: JengoWork task 4823 (board 3), TODO session 2026-10-18 (Scenario B after a CHANGES REQUESTED review), PR <github-org>/taskmanager#496
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, projects, review-fix, agent-gate, swimlane-template, regression-test, agent-progress, crlf, edit-tool, completion-evidence, board-3]
relevance_to_jengo: a reviewer-found bypass is closed by mirroring the existing agent guard at the new path; the test proves itself only if it fails with the guard reverted; and the append-only AGENT_PROGRESS.md can be damaged by the Edit tool itself, invisibly, in a chained commit
---

# The fix (small on purpose)

The review of PR #496 found that `SwimlaneTemplatesController.Apply` with the plain Household template reset a `done` lane's kind and deleted the Definition of Done rows for an agent, which `UpdateSwimlane` refuses (human-owned classification). Fix = the same pattern as the 4767 / 5024 guards just above the apply call: `IsAgentUser && HouseholdTemplate.IsPlain(template)` -> `VerifyGateService.LogViolationAsync` + 403. Agent-only, not admin-only: humans with `full` can already change lane kinds and DoD rows by hand, so the guard keeps the existing symmetry. Board creation with the template goes through `BoardsController.Create` and has nothing to clear.

# Proving the regression test is real

- Build the board in the database (todo/busy/review/done with `done` = kind done, one required DoD row, an agent user with a `full` BoardAccess + API key). On a standard 17-lane board the refinement-graph guards of Apply answer 403 first, so the test would pass for the wrong reason.
- `git diff <controller> > patch; git checkout -- <controller>`, rebuild, run the new test: it failed `Expected Forbidden, Actual OK`. Then `git apply patch`.
- TRAP: the build output is now the REVERTED code. A `dotnet test --no-build` started after re-applying the patch runs stale binaries (without the guard). Rebuild with `--no-incremental` before the full suite. I had already started the full run on stale binaries; killed only those two PIDs (`Get-CimInstance Win32_Process` filtered on the worktree path, then `Stop-Process -Id`), never by image name.
- The full backend suite on the fixed branch: 74 red of 2906 = the reviewer's 74 of 2904 on plain develop + 2 new passing tests, same 17 classes. Comparing counts plus class names is enough when a reviewer already did the set-diff for the same base.

# The Edit tool normalized CRLF in AGENT_PROGRESS.md (invisible until `git diff`)

`AGENT_PROGRESS.md` has mixed line endings: the task 5688 entry near the tail is CRLF. An `Edit` whose `old_string` was the last line of MY previous entry rewrote the CRLF lines of the NEIGHBOURING entry to LF. `git diff --stat` showed `13 ++--`; `git diff | grep -c '^-[^-]'` showed 4 deleted lines, all another task's. My command chain was `git diff --stat && git diff | grep -c ... ; git add ... && git commit`, so the check ran but did not gate the commit, and it was pushed. Repair (new commit, no force-push): `git show HEAD~1:AGENT_PROGRESS.md` as bytes, append my entry as bytes with Python (`open(..., "wb")`), `git diff HEAD~2 -- AGENT_PROGRESS.md | grep -c '^-[^-]'` = 0, commit, push.

Rule: append to AGENT_PROGRESS.md with a byte-level append (Python `ab`/`wb`, or `printf >>`), not with Edit; and make the pure-addition check a gate: `test "$(git diff -- AGENT_PROGRESS.md | grep -c '^-[^-]')" = 0 && git commit ...`.

# Board 3: moving todo -> review after a CHANGES REQUESTED round

- A CHANGES REQUESTED review on board 3 puts the task back in `todo`; the next dispatch is a normal TODO session on the SAME worktree (`git worktree list | grep 4823`; it was clean and in sync, develop already merged). Read the PR issue comment of the reviewer (`gh api repos/.../issues/<n>/comments`), not only the ClickUp comment.
- Sequence that worked: comment with the result -> `PUT status=busy` -> a SECOND short comment (gate `comment` 422 otherwise: "a comment written by someone else does not count", and it must be written after the move into busy) -> `PUT {implementation_confidence, status: review}`.
- gate `completion_evidence` (task 5596) answered 422 `evidence_unverifiable` "GitHub could not be reached ... Retry shortly; nothing is wrong with the work". It is transient: the next PUT succeeded. A few earlier PUTs returned an EMPTY body (0 bytes written with `-o`) - also transient; never trust an empty response, re-GET the task.
- Score: left `implementation_confidence` at 72 on purpose. The advance-hold approval from the previous round is bound to that value ("only a changed score is judged again"); my honest judgment had not moved by more than noise, so changing it would have forced a second human approval for nothing. Say so in the comment ("unchanged, already approved at this value") and still list the open uncertainties.
- `POST /api/v2/list/3/task` with no status fails the score gate (422, missing value/effort/urgency/intent_confidence). Board 3 has no backlog status: pass `"status":"draft"` to file a follow-up (done: task 5798, folder rename/move should require access to a board in the folder, a non-blocking review note).

# Reuse

Reviewer-found gate bypass on a new write path: find the sibling endpoint that refuses the same change for agents, copy its guard + violation log, write the test on a bare database-built board, revert the guard to see it fail, rebuild before the full run, append to AGENT_PROGRESS.md as bytes, and keep the merge-order caveat (PR #437 first, #437 itself is CONFLICTING with develop) in the PR body and the comment. Related: [[taskmanager-4823-projects-phase3-adopted-dead-session-stacked-pr496-baseline-set-diff-plain-household-template-legacy-folders-hole]], [[taskmanager-4823-review-plain-household-template-apply-bypasses-agent-done-lane-gates-pr496]].
