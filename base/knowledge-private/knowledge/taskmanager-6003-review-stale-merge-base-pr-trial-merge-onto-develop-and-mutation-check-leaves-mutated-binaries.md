# Review of a PR with an old merge-base: trial-merge onto develop before judging the red tests (task 6003)

**Date:** 2026-10-21. **Task:** JengoWork 6003 (board 3), review lane, TODO-template prompt (`execute ready -> review backlog`). **PRs:** <github-org>/taskmanager #601 (WhatsApp approver fan-out off by default + 1 msg per approver per 10 min), owner/whatsapp-bridge #22 (task-intake auto-reply through the outbound guardrail). Both approved and squash-merged to develop; task moved with `PUT {"review_confidence":80,"status":"review ready"}` after the verdict comment (200, body already `testing backlog`).

## 1. A stale merge-base inflates the red count - prove "no new reds" on a trial merge, not on the branch

- Full `TaskManager.Api.Tests` on the PR branch: 47 red (known baseline family: Sprint*, TerminalWorkflow, TestingAcceptanceSeparation, PlanBlockedLane, VerifyGate, ...; none WhatsApp/approvals).
- The same classes on clean develop (142c52da): 23 red. 24 names were red on the branch and green on develop, because the PR's merge-base (28aa8a2a) predates fixture fixes that landed on develop.
- A reviewer who compares the branch to the old "45 red" baseline would either bounce a good PR or wave through a real regression. Neither number answers "does the merge add a red test".

**Recipe (about 10 min):** detached worktree at a pinned develop sha -> `git merge --no-edit origin/pr-<N>` locally (never pushed) -> `dotnet build --no-incremental` -> run the filter `<every class that was red on the branch>|<feature classes>` -> `comm -23 merged_failed.txt develop_failed.txt`. Empty output = no new reds. Here: 22 red (all already red on develop, 1 fewer than develop's flaky AutoTestDispatch case), 0 new, WhatsApp + approvals green. Remove the throwaway worktrees afterwards.

## 2. A mutation check leaves mutated binaries behind

Mutation proof (strip both guards with `sed`, run the new tests, expect red, `git checkout` the file) worked: both new tests went red. But `git checkout` restores the SOURCE only; `bin/`/`obj/` still hold the mutated build. A following `dotnet test --no-build` (the full-suite run) would have tested the mutated code. Caught before reading any result; killed the two processes by PID (`Get-CimInstance Win32_Process` filtered on the worktree path, never by image name), then `dotnet build --no-incremental`, then the run.

**Rule:** after any mutation check, `dotnet build --no-incremental` before the next `--no-build` run. Same family as [[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]].

## 3. Incident-task specifics worth keeping

- The task's main acceptance item ("name the sender of the 07:58 UTC messages") was NOT met by the guard PRs and cannot be met by an agent (live bridge audit showed zero send attempts in the window and a disconnected session). The review judged the PRs on their own merits (`review_confidence` 80, with the unmet item listed as the first reason it is not higher) and left the human tail explicit in the comment instead of parking the task in `review input`, because the earlier implementer comment had already asked and said it does not block review.
- `owner/whatsapp-bridge` has no build agent: merge does not deploy, deploy is the manual `deploy-robust.py` and needs its own go. TaskManager develop merges feed the build agent's test gate.
- `implementation_confidence` (55, written by the implementing session) was left untouched: a reviewer does not rescore the implementer's own signal.
- Merge tokens: <ci-account> PR via `git credential fill` token; owner PR via vault, run `gh pr merge` from a non-repo directory.

Related: memory `taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972`, `taskmanager-6073-reverted-pr585-rework-pr625-45-red-tests-on-develop-are-baseline`, `gh-merge-owner-repos-needs-vault-pat-default-token-push-false`.
