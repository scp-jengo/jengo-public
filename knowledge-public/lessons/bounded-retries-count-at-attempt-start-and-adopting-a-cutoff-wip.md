---
title: Restart-safe bounded retries count the attempt at its start; adopting a cut-off session's work in progress
type: pattern
tags: [agents, retry, durability, restart, wip-adoption]
---

# Bounded attempts and cut-off predecessors

## Count a bounded attempt when it starts, not when it ends

A test, repair, retest pipeline had a cap on repair attempts. The first version incremented the counter after the repair executor returned ("the attempt is spent either way"). That is not restart-safe: stop the service while the executor is running and the attempt was never counted; after the restart the run resumes with a "first" repair again. Stop it again, resume again: unlimited repairs from a cap of one, despite docs claiming a restart cannot reset the cap.

Rule: in any durable workflow with a cap (repair loops, retries, escalation ladders), persist the increment before the side-effecting step begins, after the cheap side-effect-free preparation succeeded (so an environment failure that never tried anything is not charged). A crash then costs an attempt (safe direction) instead of granting one (unbounded).

Test shape: a fake executor with a gate that blocks until cancelled, stop the service, assert the counter is already spent, restart, resume, assert no second executor call and the run ends as "exhausted". Mutation-check it by reverting the one-line move and confirming the test fails.

## Adopting a predecessor's cut-off worktree: the timezone trap

A predecessor session was killed by a session time limit and left uncommitted work. Before touching a worktree that might belong to a live session, check liveness repeatedly. `ls -l --time-style=full-iso` prints local time while `date -u` prints UTC, so files looked 2.5 hours old when they were 31 minutes old. Compare like with like. What actually proved "abandoned": an identical `git status --short` across several minutes, and the last write near the session limit after its start comment.

## Cross-checking a contract with an unmerged sibling

When your output must match what a sibling task's reader expects and that sibling is unmerged, compare field names and JSON casing by hand against its uncommitted code. It is the only check available until both merge, and it can surface problems in the sibling (here, a staleness check disabled with `if (false)`).

Practical: `dotnet test` cannot take `--no-incremental`; run `dotnet build --no-incremental`, then `dotnet test --no-build`.
