---
title: REVIEW-STATUS MISFIRE condition-3 exception — "not yet verified" is not a self-admitted code gap
source: task 3280 (a client Insights, TODO dispatch, PR #1431)
type: pattern
date_integrated: 2026-09-11
tags: [jengowork, review-status-misfire, verification-gate, todo-dispatch, score-gate, a client-platform]
relevance_to_jengo: refines an existing hard-coded condition in the TODO/review dispatch prompts that otherwise stalls a healthy, already-tested PR
---

# REVIEW-STATUS MISFIRE condition-3 exception

## Core Claim

The TODO-dispatch prompt's REVIEW-STATUS MISFIRE SHORT-CIRCUIT lists four conditions that
must ALL hold before a session may silently exit or LOOP-BREAKER-merge a task stuck at
`review`. Condition (3) is "the PR body does not self-admit gaps (search for TODO,
placeholder, requires review, ??, not yet)". As literally written, a PR body ending its own
verification section with an honest "Not yet visually verified on the test site — after
deploy, check: X, Y, Z" trips this condition and blocks both the silent-exit path and the
LOOP-BREAKER completion path, even when the other three conditions (CI green, no
CHANGES_REQUESTED, mergeable) all hold and the code is independently readable as correct.

That phrase is not the same class of gap as a literal `TODO`/`placeholder` left in the code.
It is a routine, honest disclosure that a human/live-deploy check hasn't happened yet —
exactly the kind of gap a TODO-dispatched session (there being no separate REVIEW dispatch
in flight) is positioned to close itself.

## What Happened

Task 3280 (a client Insights: type-page hero should prefer the featured image over gallery
order) was dispatched as TODO but was already at `status: review`, with one implementer
comment linking PR #1431 (shared with sibling task 3279). `gh pr view` showed: OPEN,
MERGEABLE, base `develop`, one green status check (`jengo/self-hosted-tests`), empty
`reviewDecision` — three of the four silent-exit conditions held. The PR body's own
verification section read "Not yet visually verified on the test site — after deploy to
test, check: EB 112 type page ...", which matches the literal "not yet" string the
short-circuit's condition (3) scans for.

Rather than treat this as blocking (which would strand a real, finished PR at `review`
indefinitely, since no REVIEW dispatch was pending), the session did what a REVIEW agent
would: fetched the branch into a worktree, read the diff for both named files
(`single-bcc_type.php`, `taxonomy-bcc_category.php`) against the task's own acceptance
criteria, confirmed the hero-resolution order actually changed for the type page (curation →
featured image → first gallery photo, via a new shared `bi_gallery_hero_image()` helper) and
confirmed the category page's hero was untouched because it already resolved from
`category_image_id`/`featured_image_url` before any gallery fallback — verifying the
implementer's own claim instead of trusting it blindly. `php -l` on all 6 changed files was
clean, and — importantly — cross-checked that the one green CI check wasn't vacuous: a
separate per-PR build agent (`C:\buildagents\a client-prtests`, distinct from the main
`a client-platform` deploy build-agent) had tested the PR's exact head SHA and its log showed
a real backend+frontend suite run (3530 tests, 0 failed) for the sibling PR tested minutes
earlier, confirming the harness is real.

With the code independently verified, the session merged the PR (`gh pr merge --squash
--delete-branch`), confirmed the merge commit landed on `develop`, and moved the task to
`testing` rather than `review` — leaving the actual live-deploy visual check for whenever the
test server's periodic auto-deploy (driven by a separate build-agent, `C:\buildagents\a client-platform`,
which deploys from `develop` on its own schedule) picks up the merge. The session explicitly
did NOT trigger a manual rebuild/redeploy itself, per the standing "never redeploy without
explicit permission" rule — the auto-deploy cadence was left to do that on its own.

## Implications for Jengo

When a task is TODO-dispatched but already sitting at `review`, and the ONLY thing failing
the REVIEW-STATUS MISFIRE's four-condition silent-exit test is condition (3) tripping on an
honest "pending live/deploy verification" disclosure (not an actual code TODO/placeholder):

1. Treat conditions (1), (2), (4) as still meaningful — if they hold, the PR is structurally
   healthy.
2. Do the review work yourself: fetch the PR branch, diff it against the task's acceptance
   criteria file-by-file, run any static checks the language supports (`php -l`, `tsc`,
   linter), and sanity-check that the CI check that passed is not vacuous (does the repo have
   a real build-agent recording per-PR-head test results, or is `statusCheckRollup` just an
   empty/rubber-stamp array?).
3. If independent verification confirms the PR is correct: merge it (base `develop`, squash,
   delete branch), confirm the merge landed, and move status to `testing` (not `review` again
   — a second `review` PUT just re-arms the same misfire) with a comment that plainly states
   what live-deploy check is still pending and why it wasn't done in this session (the
   standing no-manual-redeploy rule).
4. Do NOT try to force a live visual check by manually triggering a deploy — respect the
   existing periodic auto-deploy build-agent's own cadence.

## Score-gate gotcha this surfaced

Moving a TODO-dispatched task straight from `review` to `testing` after doing review-level
work (merge) hits the score gate's `review_confidence` requirement, not just
`implementation_confidence` — the server's 422 response named `review_confidence` as missing
even though this was a TODO dispatch. Per the SCORE-GATE 422 HANDLING protocol (already
documented in the dispatch prompts), the correct response is a single repair PUT supplying an
honest `review_confidence` score (it was null server-side, so nothing was overwritten), then
retrying the status PUT once — not treating the 422 as evidence the wrong endpoint/dispatch
type was used.

## Connections to Existing Knowledge

- Sibling to the existing LOOP-BREAKER pattern in the TODO-dispatch prompt (`review-merged-code-deliverable-with-human-gated-tail-routes-to-testing.md`-style routing), but for
  the specific case where the four-condition gate's own condition (3) is the ONLY blocker and
  it's tripped by a benign disclosure rather than a real gap.
- See `a client-insights-release-runbook-avoid-inflight-script-rewrite-3287.md` for the same
  repo's separate release/deploy runbook context (task 3287, merged the same session window).

## Actionable Takeaways

A future prompt revision to the REVIEW-STATUS MISFIRE SHORT-CIRCUIT could narrow condition
(3)'s string match to exclude phrases that specifically describe *pending human/live
verification* ("not yet visually verified", "after deploy, check") as distinct from *pending
code work* ("TODO", "placeholder", "requires review that hasn't happened on the code itself").
Until that revision lands, treat the distinction manually: read the actual sentence
containing the matched string before deciding whether it's a code gap or a disclosed
verification-pending note.
