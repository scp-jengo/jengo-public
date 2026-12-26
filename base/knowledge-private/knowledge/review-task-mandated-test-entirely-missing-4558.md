---
title: PR ships zero test files despite the task's own explicit machine-checkable test requirement — code fix correct, verification artifact absent
source: JengoWork task 4558 (board 11, Jengo Desktop), review session, 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [review, testing, jengo-desktop, policyengine, repairengine, verification-gap]
relevance_to_jengo: applies to any review task whose description names a specific machine-checkable test as part of "Done when"/"How to test" — check the PR's file list for a test file before trusting a pre-existing "N/N tests pass" claim
---

# PR ships zero test files despite the task's own explicit machine-checkable test requirement

## Core Claim

A task's description can spell out, in concrete detail, exactly what test to add
("build a manifest requirement with X, call Y, assert the command never ran via a
marker file, pair with a positive control") — and a PR can still merge-ready with
a fully correct production-code fix and **zero test file changes at all**, while
its own completion comment truthfully states "94/94 tests pass, 0 build errors."
That claim is true and worthless at the same time: none of the 94 pre-existing
tests in the repo touch the class being fixed (`RepairEngine`/`PolicyEngine` had
*no* test coverage before this PR), so the pass-count is a null signal about the
actual fix, not evidence of it.

## Key Concepts

- **A truthful-but-empty verification claim**: "N/N tests pass" is trivially true
  whenever N tests exist and none of them exercise the changed code path. This is
  distinct from a *failing* test suite (loud, easy to catch) or a fabricated test
  count (also easy to catch by running it) — here the count is real and the tests
  really do pass, they're just silent about the one thing that matters.
- **Structural correctness vs. verification completeness are independent axes.**
  Tracing the actual call graph (`RunRepairAsync` as the single choke point all
  three trigger paths converge on) confirmed the fix was *correct* — that's a
  separate question from whether the task's own explicit deliverable (the test)
  was ever produced.

## Key Relations

- Distinct from [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] (a
  verification COMMAND that silently checks nothing) — here the command is
  correct and the coverage is simply absent.
- Distinct from the NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS check in the
  review protocol (that one assumes a new test file exists but doesn't build/pass
  in isolation) — here there is no new test file to check at all.
- Adjacent to the general "How to review" instruction pattern seen across many
  JengoDesktop security tasks in this same session family (D4/D6 PolicyEngine
  hardening tickets) that explicitly require "verified with a real requirement
  and a real execute call — not just a unit test on EvaluateCommand alone."

## Evidence (task 4558, 2026-09-30)

1. `gh pr view 47 --json files` showed exactly 1 file changed: `RepairEngine.cs`.
2. `git grep` across the whole repo tree found zero existing test files for
   `RepairEngine`, `PolicyEngine`, or `AiRepairService` — the entire
   `JengoDesktop.Host.Tests` project (94 tests) covers unrelated file-organizer
   functionality.
3. Traced the call graph manually: `POST /api/repair/execute` → `ExecuteAsync`;
   `HealthSupervisor`'s auto-repair loop and `NodeAgentService.HandleRepairCommandAsync`
   both → `ExecuteSilentRepairsAsync` → `ExecuteAsync` → `RunRepairAsync` (the one
   place `PolicyEngine.EvaluateCommand` was added). All three named trigger paths
   genuinely converge — the fix itself was fully correct.
4. Wrote a throwaway-then-committed test pair (blocked Silent command with an
   InstallCommand matching a PolicyEngine pattern, asserting a marker file the
   command would create never appears; a positive-control ordinary command that
   must still run). Confirmed both pass on the PR branch.
5. To prove the new test wasn't a tautology, temporarily deleted the PolicyEngine
   check block from `RunRepairAsync`, reran: the blocked-command test failed with
   `Outcome == "FAILED_VERIFY"` instead of `"BLOCKED"` — proof the command had
   actually executed. Restored the fix via `git checkout --` and reran clean.

## Implications for Jengo

- Before trusting a completion comment's "N/N tests pass," check the PR's own
  file list for a test file matching the class/behavior being fixed — especially
  when the task description spells out a specific test to add. A truthful pass
  count on a codebase's *pre-existing, unrelated* test suite is not evidence.
- When the missing piece is "add the test the task already fully specified" (not
  a design judgment call), writing and committing it directly to the PR branch
  in the same review session is proportionate — this mirrors the review
  protocol's existing "real but small, mechanical, low-risk issue → fix directly"
  guidance, extended to test-writing when the task's own text is the spec.
- When adding a regression test whose whole point is proving something is
  *blocked*, prefer a command that would be harmless if the block failed for
  real (e.g. `schtasks /query` — matches the "schtasks" blocklist pattern but is
  read-only) over the task description's own illustrative example verbatim
  (e.g. "net user x /add" would really create a Windows user if the gate were
  broken) — the test needs to survive its own failure mode safely on a shared
  host.
- Proving a new test is a genuine regression guard (not a tautology) by
  temporarily reverting the fix and watching it fail is cheap (a few minutes)
  and catches the case where a test technically exercises the code path but
  can't actually fail (e.g. asserting on the wrong field, or a fixture that
  makes both branches equivalent).

## Connections to Existing Knowledge

- [[jengo-desktop-manifest-schema-migration-privileged-downgrade-655]] — same
  repo, same D4/D6 PolicyEngine-hardening family of tasks, same theme of a
  rewritable local manifest silently downgrading a security gate.
- [[review-new-test-file-builds-and-nullable-sql-param-type]] — sibling check
  for when a test file DOES exist but has its own build/runtime problems.

## Actionable Takeaways

- Add "does the PR's file list include a test touching the changed class" as a
  quick gut-check whenever a task's own description names a specific test to
  write, before accepting a pass-count claim at face value.
- When the codebase has zero pre-existing coverage for the touched class, treat
  "N/N tests pass" as contributing zero evidence toward this specific fix, no
  matter how large N is.
