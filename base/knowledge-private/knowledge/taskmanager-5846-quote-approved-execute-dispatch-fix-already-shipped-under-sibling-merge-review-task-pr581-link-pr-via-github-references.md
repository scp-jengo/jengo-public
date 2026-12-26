# TaskManager 5846: quote-approved execute dispatch whose fix already shipped under a sibling "merge PR review" task

Date: 2026-10-21. Board 3 (Jengo Work), repo <github-org>/taskmanager.

## What happened
Task 5846 (two red `WaitingLaneApiTests` on develop) went through triage, a priced quote (Option A,
EUR 40, test-only) and a team member's approval, then reached `execute backlog` via the owner's move. By then
the exact Option A fix was already on develop: PR #581 (task 6069, a "merge PR review" ticket for the
Waiting-lane feature branch), merged 2026-10-20. Its title and body carry only the sibling id, so a
search for "5846" finds nothing; `gh pr list --search WaitingLane` found it.

## Pattern
1. Before allocating a worktree, search PRs by TOPIC (`--state all --search "WaitingLane"`), not only
   by task id. A fix filed under a different ticket is invisible to the id sweep.
2. Verify on develop in a throwaway detached worktree: `dotnet build <tests> --no-incremental`
   (about 4 min cold), then `dotnet test --no-build --filter FullyQualifiedName~<Class>`. Filter the
   output with `^\s+(Passed|Failed) TaskManager|Total tests|Passed:`: a plain `Failed ` grep matches
   hundreds of EF "Failed executing DbCommand" log lines (guarded ALTERs), which are noise.
3. Link the shipped PR to the task so server-side evidence gates can see it:
   `POST /api/items/<id>/github/references {"url":".../pull/<n>"}` -> `{"id":282,"kind":"pr"}`.
   `GET /api/items/<id>/github` then lists it under `manualPullRequests` with `merged:true` (the
   GET on `/github/references` itself returns the SPA HTML, not JSON).
4. One comment (TL;DR first, sibling tasks as title links), then one
   `PUT {"implementation_confidence":88,"status":"execute ready"}` -> response `review backlog`.
5. Scan board 3 (all pages) for siblings covering the rest of the red cluster before writing
   "not covered": found 6102 (PlanBlockedLane), 6144 and 6197 (sprint lifecycle).

## Gotchas
- A second session (posting under the owner's account, the shared key) wrote a near-identical
  "Triage completed - fix already in develop" comment 17 s after mine. Harmless, but it shows two
  dispatches for one task can finish together; re-read the comments right before the PUT.
- The 6069 task title in the API is already mojibake (em-dash stored as three characters), so it
  cannot be used as faithful link text; reference the PR instead.

## Earlier passes on this task
Triage (cause, 6/6 green with a throwaway seed edit):
[[taskmanager-5846-waiting-lane-resume-tests-red-condition-auto-advance-5453-carries-seeded-task-on-triaged-v3-e2-u5]].
Quote (Option A EUR 40 vs unpriced Option B):
[[taskmanager-5846-waiting-lane-tests-red-from-5453-carry-on-quote-a-test-only-fix-and-leave-the-rule-change-as-unpriced-option-b]].

## Reuse
Same class as [[taskmanager-5802-execute-dispatch-on-already-delivered-direct-push-verify-no-pr-dotnet-test-no-incremental-sdk10]]
(fix already delivered, verify, no PR, `execute ready`), but the delivery vehicle here was a merged
PR under another ticket, so the extra step is the manual PR link.
