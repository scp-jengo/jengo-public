# TaskManager 6144: finishing a PR another session already opened, and the board-3 implementation_confidence cap

Task 6144 (11 stale SprintLifecycleApiTests, JengoWork board 3, repo <github-org>/taskmanager), 2026-10-21. Execute dispatch came from "Automatic fire retry" (task 5524) at 11:16Z.

## What happened

- The fix was already on `origin/task/6144` and PR #640 was open (opened 11:12Z by the `owner` account, commit author "a team member", a Sonnet 4.6 co-author line). That session wrote the code but never touched JengoWork: no comment, no score, task still `execute backlog`. Step 0's open-PR search (`gh pr list --search 6144` with the <ci-account> token from `git credential fill`) found it; `git branch -r` showed the branch before any search.
- This is the fresh-concurrent-dispatch case with one twist: the other session left the ClickUp side undone, so "take no action" would strand the task. Right call: verify the PR independently, then do only the missing parts (AGENT_PROGRESS entry, PR body, comment, score, status move).
- Verification recipe that worked (about 4 minutes): `git worktree add -b task/6144 C:/projects/taskmanager-6144 origin/task/6144`, `dotnet build TaskManager.Api.Tests --no-incremental` (0 errors), then the task's filter -> 33/33. Baseline: `git checkout origin/develop -- <test file>`, rebuild, rerun -> 22 passed / 11 failed with exactly the 11 named tests, then `git checkout HEAD -- <test file>` to restore. That proves the fix by contrast without a second worktree.
- A refinement comment (posted as the owner by the ChatGPT connector, 22:53Z the night before) argued the cause was PR #545 lane naming and proposed rewriting `LaneAsync`. The run disproved it: the two fixture fixes alone give 33/33. When a refinement comment and the task description disagree on the cause, run the filter; do not pick by authorship.

## The new gate: agents cannot raise implementation_confidence above the human-set value

`PUT {"implementation_confidence":90,"status":"execute ready"}` returned HTTP 403 `{"err":"agents cannot raise implementation_confidence above the human-set value (85); only a human may raise it (task 5447)"}`. The 85 had been written at refinement (activity entry "Implementation confidence: - -> 85", user the owner via the ChatGPT connector), so the refinement-stage human value is the ceiling for the execute stage too. Re-sending 85 with the status worked (HTTP 200, task landed in `review backlog`).

I had already posted the "85% -> 90%" explanation comment before the PUT, so a correction comment was needed (comments cannot be deleted).

## How to apply

1. Before writing the score rationale, `GET /api/v2/task/<id>` and read `implementation_confidence`. If it is non-null and it came from a human (check `GET /api/items/<id>/activity` for an `edited` entry by a human/connector), treat it as a cap: you may set a lower or equal value, never higher.
2. Send the score + status PUT first (or in the same breath), read the response for `err`, and only then post the comment that quotes the final number. Order: PUT, verify, comment.
3. If your honest score is above the cap, say that in the comment ("my assessment is higher than the stored value, which only a human can raise") instead of claiming a change that did not land.
4. Finish move on board 3 from `execute backlog` is still `execute ready` (auto-advances to `review backlog`); see the board-3 memory note.

Related: fresh-concurrent-dispatch short-circuit in the TODO prompt; knowledge doc `taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.md`.
