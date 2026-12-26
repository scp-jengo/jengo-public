---
name: jengo-agi-5141-gated-deployment-adopted-uncommitted-wip-evidence-age-check-disabled-with-if-false
description: "Task 5141 (jengo-agi gated deployment): the unstick sweep called PR #255 a stub, but the worktree held the finished implementation uncommitted for 4 days. Adopting it: the existing test suite caught a security gate that had been disabled with if (false). Also the board needs todo->busy->comment->review."
metadata:
  type: project
---

# Task 5141 - adopt the uncommitted worktree, then run its tests before trusting it (2026-10-13)

## What happened
- Sweep comment: "PR #255 is only a stub ... the code cannot be reused". True on GitHub (1 commit, 5 lines), false on disk: `<jengo-root>-agi-5141` held `Services/DeploymentGate/` (13 files, ~150 KB) plus four test files, untouched since 2026-10-09 00:49 (mtime check, then no growth across the session = stalled, not concurrent).
- Checkpoint commit, merge develop (2 trivial keep-both conflicts: a `using` line and AGENT_PROGRESS.md), clean rebuild, run the deployment tests: 170/171. The failing `stale` case exposed `if (false) problems.Add("evidence is Nh old")` in `PredeployGates.TestEvidence`: stale test evidence passed the predeploy gate. A debugging leftover; the compiler warned (CS0162 unreachable code) and nobody read it.
- Shipped: the one-line fix, docs/gated-deployment.md, an example policy plus a test that keeps it loadable. Full suite 1669/1670, the one failure the known ProviderBroker login-timeout flake (9/9 alone).

## Reusable
1. A "stub" verdict from the sweep is about the PR on GitHub. Always `git status` the named worktree before agreeing.
2. In adopted WIP, read build warnings: CS0162 on a gate/validation method is a red flag; grep the diff for `if (false)` / `if (true)` / `#if DEBUG` around checks.
3. Board lane rules for jengo-agi tasks: todo -> review is refused; go todo -> busy, post the comment (the score gate wants one after busy, 422 `missing: [comment]`), then review. Send implementation_confidence with the busy PUT.
4. Sibling PRs #256 (test pipeline) and #257 (testing lane) share only Program.cs / appsettings.json / AGENT_PROGRESS.md with this one; #256's evidence writer already matches the gate's contract (`{root}/{taskId}/{commit}.json`).

Related: [[jengo-assistant-gateway-4197-v1-contract-pr4-in-review-wip-was-behind-stub-pr]], [[todo-session-resumes-stuck-pr-acceptance-sweep-squash-merges-it-underneath-ship-delta-as-followup-pr-4979]], [[worktree-pending-diff-prior-session]].
