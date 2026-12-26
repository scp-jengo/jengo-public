---
title: Loop threshold fires on a healthy first-pass pipeline that just hasn't been reviewed yet
source: task 344 watchdog session (SEO God, favicon), 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [watchdog, orchestration, loop-threshold, false-positive, seo-god, ci-billing-block]
relevance_to_jengo: Cited by name (STEP 2.F) in the live BuildWatchdogPrompt template since at least 2026-07-31 — until this entry the file itself did not exist (see [[watchdog-dangling-knowledge-doc-citations]]). This is the companion/precursor pattern to [[single-review-round-trip-hits-loop-threshold]] (pattern H): F is what a task looks like BEFORE it ever reaches its first review round.
---

# Loop threshold counts a linear pipeline as a loop

## Core Claims

1. `ProcessCount` in the orchestrator counts every dispatch regardless of which distinct status
   it landed in or whether a human/reviewer ever actually looked at the output. A task's
   completely normal first pass — `backlog` → `refined` → `todo` → `review` — already touches
   3-4 distinct statuses before any reviewer verdict exists, which alone can trip
   `LoopThreshold` and fire a watchdog dispatch on a task that isn't stuck at all.
2. Detection: exactly ONE implementation comment (PR-creation) and ZERO reviewer verdicts (no
   CHANGES REQUESTED, no rejection, no re-submission) on the CURRENT open PR. Confirm via
   `gh pr view <N> --json state,mergeable,mergeStateStatus,reviews` — `reviews: []`.
3. When this fires, the correct remediation is to do **nothing** to the PR or the ClickUp/task
   status — leave it at `review` so the normal review pass picks it up. Touching the PR (editing,
   merging) at this point is premature: nobody has evaluated it yet, and the watchdog has no
   basis to substitute its own judgment for a review that hasn't happened.
4. A long, tortured multi-month task history (many prior failed rounds, many prior comments) does
   **not** disqualify the current round from being a clean F instance. What matters is only the
   shape of the *current* open PR's review history, not the task's cumulative past. A task can
   have failed five times before and still have its sixth attempt be a perfectly healthy,
   unreviewed-so-far PR.
5. Red/failing CI checks (`mergeStateStatus: UNSTABLE`) on an F-pattern PR do not by themselves
   indicate a problem with the PR's code. Confirm pre-existing/repo-wide before treating them as
   noteworthy: `gh run list --repo <owner>/<repo> --branch <default-branch> --limit 5` — if every
   workflow on the default branch itself is failing identically in a few seconds (an "all checks
   red in ~3-9s across unrelated jobs — Backend Tests, Security Scan, static-analysis, aggregate,
   auto-merge, discover-tests" signature), that's the GitHub Actions billing-block pattern (see
   [[github-actions-billing-failure-signature]]), not a real test failure caused by this PR.

## Key Concepts

- **Linear-pipeline false positive**: the loop-guard's dispatch-count metric conflates "many
  dispatches" with "stuck" — a task can accumulate a high `ProcessCount` purely by moving forward
  through its normal lifecycle stages, with zero actual rejection/re-submission cycles.
- Distinct from pattern H (completed review-fix round trip): H requires at least one CHANGES
  REQUESTED verdict already answered by a matching fix, still awaiting re-review. F requires
  **zero** reviewer verdicts ever on the current PR — nothing to independently verify or merge,
  just a case of "hasn't had its turn yet."

## Architecture / Mechanism

The root cause (`ProcessCount` incrementing per-dispatch instead of being gated on genuinely new
`SeenStatuses`/reviewer input) lives in the orchestrator's `RecordTaskProcessed` path — same
underlying gap tracked in `jengoagi-deploy-drift-gap.md`. Until that fix is deployed, every task
that happens to need 3+ dispatches to reach its first review (which is most tasks) is a latent F
trigger waiting to fire.

## Occurrence Log

- **Occurrence 1** — task 344 (SEO God, "Replace Vite default favicon with SEO God branding").
  This specific favicon task has an unusually long history: PR #186 (2026-03-14) and PR #304
  (2026-03-23) each shipped an SVG-only favicon that didn't take effect in production (browsers/
  iOS/PWA installers cache and prefer raster `.ico`/`.png` over SVG — see
  [[favicon-svg-only-insufficient]]); PR #456 (2026-04-18) added the full raster set but still hit
  an `[AUTO-BLOCKED]` after 10 dispatches, followed by a stale-`vite.svg`-still-served bug found in
  a later QA round (2026-08-26). The watchdog that dispatched this session was queued while the
  task sat at `todo` after 3 unresolved cycles. By the time the session actually read the task, a
  *different*, already-completed session had independently used the real logo the owner attached
  (comment posted 2026-08-29), regenerated the full favicon set from it, fixed the missing
  `.webmanifest` MIME mapping and a stale-file deploy-cleanup bug, and opened PR #791 — landing the
  task at `review` with zero reviewer verdicts on that PR. `gh pr checks 791` showed all 11 checks
  failing in 2-4s; `gh run list --branch develop --limit 5` confirmed the identical failure
  signature on plain pushes to `develop` itself (unrelated commit, same instant uniform failures)
  — the classic billing-block signature, not a PR regression. Watchdog stood down: left status at
  `review`, posted one comment naming PR #791, confirming it's open/mergeable/zero-reviews, and
  explaining the CI redness is pre-existing. No code or status change made.

## Implications for Jengo

- Before assuming a `[WATCHDOG]`-triggering task needs a structural fix, check the *current* PR's
  review shape first (F vs. H vs. C/D) — a long, ugly task history is not evidence the current
  attempt is also broken.
- A concurrent/prior session may resolve the original stuck state before the watchdog dispatch
  even starts reading (see [[watchdog-live-concurrent-session-detection-before-worktree-edit]] for
  the mid-session variant of this same race). Always re-derive the task's live state from the API
  rather than trusting the trigger description's "last status" as still current.
- Pre-existing CI outages (billing blocks, infra flakiness) recur on this specific repo
  (owner/seo-god) — this is at least the second documented instance (see the 2026-04-18
  comment on this same task citing the identical pattern) of uniform ~3-6s cross-workflow failures
  being correctly identified as non-code-related.

## Connections to Existing Knowledge

- [[single-review-round-trip-hits-loop-threshold]] — pattern H, the "next stage" of this same
  underlying counting bug once a reviewer has actually looked once.
- [[watchdog-dangling-knowledge-doc-citations]] — this file itself was one of the ten dangling
  citations in `BuildWatchdogPrompt`; now backfilled with a live occurrence.
- [[favicon-svg-only-insufficient]] — the recurring root-cause bug class this specific task kept
  re-triggering on (SVG-only favicons don't override cached/preferred raster icons).
- [[github-actions-billing-failure-signature]] — the CI-redness diagnostic used to rule out a code
  regression here.
- [[jengoagi-deploy-drift-gap]] — the underlying `ProcessCount` counting gap both F and H
  compensate for until it's fixed at the source.

## Actionable Takeaways

- When `gh pr view` shows `reviews: []` on the task's current PR, do not touch the PR or change
  status — post one short standdown comment and let the review pipeline run normally.
- Always cross-check `mergeStateStatus: UNSTABLE` against `gh run list --branch <default-branch>`
  before treating red checks as meaningful; a uniform few-second failure across unrelated jobs on
  the default branch itself is diagnostic of an outage, not a regression.
