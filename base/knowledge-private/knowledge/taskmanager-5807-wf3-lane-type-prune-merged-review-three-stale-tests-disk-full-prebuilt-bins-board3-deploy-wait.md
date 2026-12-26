# TaskManager 5807 (WF-3 lane_type prune): merged review found 3 stale tests; disk full; board 3 deploy wait

Date: 2026-10-19. Task 5807, PR #523 (merged 514ec4e, v724), follow-up PR #534 (merged 4bd707b).

## What happened
- REVIEW dispatch arrived after PR #523 was already merged (cross-account APPROVED review existed on the PR, no verdict
  on the task). A prior review session (2026-10-18 23:50) had found the real gap and left it uncommitted in worktree
  `review-5807` (never pushed, no task comment) - most likely killed when the host disk filled up.
- The gap: a vocabulary PRUNE (removing `review`/`deployment` from `lane_type`) compiles fine because string literals
  are not constants, so tests that assert the old mapping by STRING stay red without a build error. Three did:
  `BoardWorkflowTests` ToWire theory (deployment -> option), `Build_withPhaseRows_...` (stored deployment lane),
  `BoardTypeApiTests` DTAP `dev deployment` lane (laneType deployment -> now waiting). The implementer's regression
  batches and the cross-account review did not include those two test classes.
- Check for any future prune/rename of a vocabulary value: `grep -rn '"<old value>"' *.Tests` (string literals, theory
  InlineData, template expectations), not just build errors; and run the test classes named after the touched helper
  (here BoardWorkflow / BoardType), not only the new ones.

## Disk full (0 MB free on C:)
- `dotnet build` died with "not enough space on the disk" (MSB3026 copying sqlite runtimes), MSB4017 logger failure.
  Removed only my own bin/obj (about 40 MB) to recover.
- Verification without a rebuild: the earlier session's worktree still held a complete build made AFTER its test edits
  (dll mtime later than the edits), so `dotnet test --no-build --no-restore --filter ...` gave 116/116. Then proved my
  clean-branch edits identical to the verified files (`diff <(tr -d '\r' < a) <(tr -d '\r' < b)`) and that later
  develop commits did not touch the code paths (`git diff --stat <verified-sha> origin/develop -- <paths>`). Disclosed
  the caveat in the PR body instead of claiming a fresh run.
- Edit tool quirk: on a file with mixed CRLF/LF it normalised two CRLF lines to LF; restore with
  `sed -i '21s/$/\r/;22s/$/\r/'` so the diff stays scoped.

## Board 3 cannot be passed by an agent after a merge (known, see the 5819 note)
- Live /api/version 723 < merged_in_version 724 -> `PUT status=testing` is 422 `deploy_verified` (missing: deployment);
  `PUT status=deployment` from review is 403 (review lane allowed transitions: todo, busy, feedback, testing).
  So an agent can only park in `feedback` (needs the `**What I need from you:**` comment first, 422 `input_summary`).
- An automated mover kept retrying `testing` every ~75 s and each failure posted a score-gate comment: 145 near-identical
  comments on the task. A reviewer should read past them (filter on text, not count) and end the loop by moving the
  task out of `review`.
- `completion_evidence` can answer 422 `evidence_unverifiable` when GitHub cannot be asked (fail closed, transient);
  a second identical PUT got past it to the next gate.
- Comments cannot be edited (PUT /api/v2/comment/{id} is 405): decide the target status before posting the verdict.
