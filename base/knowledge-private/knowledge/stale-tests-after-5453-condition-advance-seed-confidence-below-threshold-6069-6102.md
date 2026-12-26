# Stale tests after the 5453 condition advance: seed confidence below 80 (tasks 6069, 6102)

**Pattern.** `ConditionBasedAutoAdvance` (JengoWork task 5453) carries a task on in the same request when it enters an automated Execute/Review/Testing lane and that stage's confidence is already >= the board threshold (80). Any TaskManager API test that seeds `implementationConfidence: 90` / `reviewConfidence: 90`, moves the item into `todo` and then asserts on the lane (or on a sprint effect that depends on it) now sees a later lane. It is not a flaky test and not a production bug: the fixture predates 5453.

**Seen twice.** `WaitingLaneApiTests` (task 6069, PR #581) and `PlanBlockedLaneApiTests` (task 6102: 4 of 26 red on develop 3499cf68; one-line `SeedAsync` change 90 -> 50 makes 26/26 green). The reds were first noticed as "out of scope" in an unrelated review and sat on develop for a day.

**Fix recipe (test-only).** In the fixture's seed helper use `intentConfidence: 90, implementationConfidence: 50, reviewConfidence: 50`, document why next to it, do not touch assertions. Only tests that move an item into an automated lane and assert on where it rests depend on those two values; the rest of the class is unaffected (verified by running the whole class).

**Verification trick for a refinement pass.** A "test-only, one line" ticket can be proven before it is implemented: `git worktree add --detach <path> origin/develop`, `dotnet build TaskManager.Api.Tests --no-incremental`, run the filter for the baseline, apply the line, re-run, then `checkout --` + `worktree remove --force`. That turns the spec's "should be green" into a measured 4 red -> 0 red, and closes doubts like "does lowering the shared fixture break the other tests".

**Next candidates.** Other test classes seeding 90/90 and asserting a lane after a move into `todo` will fail the same way; grep `implementationConfidence: 90` in `TaskManager.Api.Tests` when a new red appears after a lane-move test change.

Related: handler-session reporting gap (task 5958), see jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md.
