---
title: Restart-safe bounded retries count at attempt START; adopting a cut-off session's WIP (jengo-agi 5140)
source: task 5140 (jengo-agi PR #256, autonomous test-repair-retest pipeline), session 2
type: pattern
date_integrated: 2026-10-09
tags: [jengo-agi, test-pipeline, bounded-retry, restart, session-timeout, wip-adoption, evidence-contract]
relevance_to_jengo: any durable agent workflow with a "max N attempts" cap (repair loops, retries, escalation ladders) and every TODO session that finds a cut-off predecessor's worktree
---

# What happened

Task 5140 asked for a test -> repair -> retest pipeline with "limited repair attempts", escalation and a restart/audit demo. Session 1 wrote ~5,200 lines
(Services/TestPipeline + 170 tests), opened draft PR #256 and was killed by the 30-minute TODO session limit before it could finish, with
uncommitted hardening, docs and a half-written test file still in the worktree. Session 2 adopted it: checkpoint commit, clean build, full suite (1326/1326),
read the service end to end, found one real gap, finished, marked the PR ready.

# 1. Count a bounded attempt when it STARTS, not when it ends

The first version incremented `RepairAttemptsUsed` after the repair executor returned ("the attempt is spent whether or not it worked"). That reads right but is
not restart-safe: stop the service while the executor is running and the attempt was never counted; after the restart the run is resumed and gets a
"first" repair again. Stop it again during the repair, resume again: unlimited repairs from a cap of 1. The docs even claimed "restarting cannot reset the cap".

Rule: in any durable workflow with a cap, persist the increment BEFORE the side-effecting step begins (after the cheap, side-effect-free preparation succeeded,
so an environment failure that never tried anything is not charged). A crash then costs an attempt (safe direction) instead of granting one (unbounded).

Test shape that proves it: a fake executor with a `Gate` that blocks until cancelled -> `StopAsync` -> assert the counter is already spent -> restart ->
resume -> assert no second executor call and the run ends `repair-exhausted`. Mutation-check it: revert the one-line move and the test must fail
(it did: expected 1, actual 0).

# 2. Adopting a predecessor's cut-off worktree: the liveness check has a timezone trap

The TODO prompt asks for repeated `git status` / mtime checks before touching a worktree that may belong to a live concurrent session. `ls -l --time-style=full-iso`
prints LOCAL time (+02:00 here) while `date -u` is UTC: the files looked 2h31m old when they were 31 minutes old. Compare like with like (`date` without `-u`, or
`git log --format=%cI`, which is also local). What actually proved "abandoned": identical `git status --short` across several minutes, last write ~26 minutes after
the session's own "Started" comment (= the 30-minute limit), and the task `date_updated` only moving because the dispatcher itself touched it.

# 3. Cross-checking a contract with an unmerged sibling

The pipeline's evidence file must match what task 5141's deploy gate reads, and #255 only contains a plan commit. The real reader class lived uncommitted in the
5141 worktree (`Services/DeploymentGate/DeploymentEvidence.cs`); comparing field names and JSON casing by hand was cheap and caught nothing, but it is the only
check available until both merge. Side finding to pass on to 5141's reviewer: that WIP has `if (false) problems.Add("evidence is ... old")`, i.e. the staleness
check disabled, which must not ship.

# Connections

- Same cut-off pattern, other repos: [[taskmanager-review-5142-pr287-guard-on-move-routes-needs-a-creation-twin-and-leftover-reviewer-wip-after-30min-timeout]],
  [[jengo-agi-5052-review-session-timeout-successor-dirty-review-worktree-policy-token-gaps-codex-schema-probe]].
- A fresh `dotnet test` cannot take `--no-incremental`; build clean first (`dotnet build --no-incremental`), then `dotnet test --no-build`.
