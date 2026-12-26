---
title: Watchdog should implement an unfixed CHANGES REQUESTED finding directly, not just re-diagnose
source: task 869ebn59q (a client Insights, payment flow for report/dossier downloads), watchdog session round 4, 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [orchestration, watchdog, loop-threshold, code-review, a client-platform]
relevance_to_jengo: New category K added to the watchdog prompt (jengo-agi/Services/AgentCoordinator.cs, BuildWatchdogPrompt) — distinct from the existing H (fix already posted, watchdog merges) and F (zero reviewer verdicts, false-positive loop) categories.
---

# Watchdog completes an unaddressed single CHANGES REQUESTED round itself

## Core Claims

1. `ProcessCount`/`LoopThreshold` accumulates across a task's **entire history**, not just the
   current PR. A task can legitimately cycle through 3+ full pipeline rounds — each one genuine
   forward progress on a growing or QA-narrowed scope — and trip the watchdog threshold well
   before any *individual* round is actually stuck.
2. When the watchdog fires in that state, the current PR may hold a real, well-described,
   completely unaddressed reviewer finding — not a rejected-twice fix (C/D), not a healthy
   zero-verdict PR (F), and not a case where a fix already exists awaiting a second review (H).
   No todo-dispatch has had a turn to address it yet, and the same cumulative counter that
   flagged the task as "looping" may prevent one from ever getting that turn.
3. In that specific shape, the correct watchdog action is to **implement the reviewer's described
   fix directly** — not merely re-post the diagnosis and hope a future dispatch is allowed to
   run. Waiting produces another watchdog fire on the identical, still-unfixed finding.

## Key Concepts

- **Cumulative vs. current-round loop counting**: the orchestrator's loop-guard doesn't
  distinguish "this exact review cycle is stuck" from "this task has legitimately gone through
  many cycles." A task can be un-stuck at the round level and still trip the task-level counter.
- **Category K** (new, jengo-agi `BuildWatchdogPrompt`): exactly ONE CHANGES REQUESTED comment on
  the CURRENT open PR, NO fix comment posted yet. Distinguishing test vs. category H: does a fix
  comment already exist for this PR's latest CHANGES REQUESTED? If yes → H (watchdog verifies and
  merges). If no → K (watchdog must write the fix itself).

## Architecture / Mechanism

Timeline on task 869ebn59q that produced this pattern:
1. PR #753 (payment gate) — reviewed, CHANGES REQUESTED, fixed, watchdog merged (case H). → testing.
2. QA bounce was a false positive (dead unreachable duplicate controller) — corrected via PR #762,
   merged. → testing again.
3. A genuinely NEW "testing failed" comment asked for two new things (admin subscriber list +
   WordPress subscribe bridge) — real new scope, not a repeat of the same bug.
4. PR #769 opened for that new scope. Its first (and only) review found a real bug — see
   [[review-api-key-bridge-role-not-verified-869ebn59q]] — but no fix had been posted yet when
   this watchdog dispatch fired.
5. Steps 1-4 alone already crossed LoopThreshold, purely from legitimate history — nothing about
   step 4's single review round was itself a loop.

This watchdog session implemented the fix directly: added a role check
(`User.IsInRole(UserRoles.Admin)`) to `RequireApiKeyCaller()`, matching the existing
`[Authorize(Roles = "Admin")]` pattern already used by sibling admin controllers, added a
regression test using a Proposer-role API key claim, resolved a trivial `AGENT_PROGRESS.md`
merge conflict against develop, and re-verified the full build + test suite before pushing —
leaving status at `review` (not `testing`, since no reviewer has verified the new fix yet).

## Implications for Jengo

- Watchdog dispatches must check, per open PR: (a) how many reviewer verdicts exist on it, and
  (b) whether each verdict already has a matching fix comment — not just count total dispatches.
  A single un-answered CHANGES REQUESTED with no fix yet is not evidence of a stuck loop; it's
  evidence the loop-counting is coarser than the actual state of the work.
- The remediation itself must mirror what a normal todo-dispatch would have done: read the
  reviewer's exact claim, confirm it against current code (don't trust the review text
  blindly), find and match the codebase's existing correct pattern, add a regression test,
  verify build + full suite against the SAME pre-existing failure baseline documented in prior
  PR comments, resolve any merge drift, and leave status at `review` (not `testing`) since the
  fix itself is still unreviewed.

## Connections to Existing Knowledge

- [[review-api-key-bridge-role-not-verified-869ebn59q]] — the specific bug this session fixed;
  documents the code-review-side discovery (added as the review protocol's 16th pre-verdict
  check). This doc documents the orchestration-side pattern (when/why the watchdog should
  implement it rather than wait).
- [[single-review-round-trip-hits-loop-threshold]] — category H, the closest existing pattern;
  this is the "fix doesn't exist yet" counterpart.
- [[loop-threshold-counts-linear-pipeline-as-loop]] — category F, the "zero verdicts" false
  positive; this pattern's detection explicitly distinguishes itself from F by requiring exactly
  one verdict to exist.

## Actionable Takeaways

- Before assuming a watchdog-flagged task is a genuine stuck loop, check whether the CURRENT PR's
  review history alone would trip the threshold, or whether it's riding on cumulative history
  from earlier, already-resolved PRs on the same task.
- If the current PR has exactly one un-answered CHANGES REQUESTED, don't just diagnose — fix it,
  verify it, and leave status at `review` for the next real review pass.
