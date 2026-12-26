# TaskManager 6073: reworking a merged-then-reverted PR (revert the revert, drop what develop already ships, baseline-diff the red tests)

Date: 2026-10-21. Task 6073 (JengoWork board 3), PR #625, rework of reverted PR #585 (task 5533).

## Situation

PR #585 was squash-merged, the post-merge test gate found a CS0152 compile error plus two broken suites, and the merge was reverted (4a60e94). The ticket then came back to `execute backlog` as "re-apply without the breakages". The task description (written before the revert) still read like a merge-review checklist, so the LAST comments (the revert correction) were the real spec.

## Recipe that worked

1. `git worktree add -b fix/<id>-rework <path> origin/develop`, then `git revert --no-commit <revert-sha>`. It re-applies the whole original diff with zero conflicts and leaves it staged, so you start from the reviewed content instead of re-typing it. (Do not touch the reviewer's detached `<repo>-<id>` worktrees: use a new path.)
2. Diff the re-applied files against what develop shipped SINCE the PR was written. Three of the PR's pieces had been shipped by other tasks in the meantime and rode along as duplicates:
   - a `case "schedule backlog":` in `WorkflowStageResolver` that task 5667 had added too (CS0152) -> `git checkout HEAD -- <file>`, no edit needed;
   - the PhaseName + lane-order fallback in `ReadyLaneAutoAdvanceService` (task 5510, WF-1, WF-2): the PR's only diff there was one blank line;
   - pure-function tests for that fallback, one of which asserted the OLD "stay put when the next phase has no backlog lane" contract that WF-1 deliberately replaced with "skip to the first phase that has one".
3. Fix the one real failure that remained: a test that walked a public static list (`SchedulingTransitionGraph.Lanes`) against a hand-built board that lacked the newly added member. Make the test name its lanes explicitly and add a second board that carries the new lane, so the new member is proven instead of silently assumed.
4. Do not "fix" a failing test by loosening it when the test pins a contract: read what develop's own tests of that route say first (`ReadyLanePhaseNameAdvanceTests` already had the skip-ahead cases).

## Baseline-diff for a red develop

The full API suite showed 45 failures. Before analysing any of them, run the same full suite on a clean develop worktree (detached at the revert sha, `dotnet build --no-incremental` first) and diff the failing-name lists:

```
dotnet test --no-build 2>&1 | grep -E "^\s+Failed |Passed!|Failed!" > fail.txt
sed -E 's/^\s+Failed //; s/ \[.*//' fail.txt | sort > names.txt   # then: comm -23 mine base ; comm -13 mine base
```

Result: identical 45 names (SprintLifecycle, TerminalWorkflow, SprintManagement, TestingAcceptanceSeparation, PlanBlockedLane, VerifyGate, SprintTimebox, ExecutionLaneGuardrails, ...), so zero regressions from the change. Facts worth keeping:

- Plain `dotnet test | tail -40` hides the failing names: capture the `Failed ` lines to a file (grep buffers until exit, so the file stays empty while the run is going).
- Running branch and baseline suites concurrently doubled the wall time (5.5 min each alone, 11.7 min together) but gave the same result.
- Cross-check that costs two file reads: `C:\buildagents\taskmanager\test-results.json` (`backend.failedTests`) is the build agent's last full run. At 2026-10-21 07:07Z (commit 7640d6f) it listed 39 reds (3037/3076 passed, `baselineExcluded` empty); 37 of those are in my 45, the rest differ by a handful of timing-sensitive cases (WaitingLane, TestingAcceptanceSeparation routes). So the reds are the build agent's reality too, not a quirk of my worktree.
- Develop is NOT green on this host even though the deploy gate calls a build "deployed green": the gate and a local full run do not run the same set, so "no new failure vs clean develop" is the claim a rework PR can honestly make.

## Board 3 finish move

Final PUT `{"implementation_confidence":80,"status":"execute ready"}` returned 200 and landed in `review backlog` (see the board-3 finish-move note). Post the comment before the PUT.

## Related

taskmanager-5972 board-3 execute-ready note; stale-branch merge PRs (jengo-agi 6181/6183: old hunks ride along as duplicates); feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first.
