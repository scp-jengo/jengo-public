---
title: PR merged despite its own posted CHANGES REQUESTED verdict, zero fix commits in between
source: JengoWork task 662 (SEO God, auto-import progress indicator), watchdog session 2026-08-25
type: discovery
date_integrated: 2026-08-25
tags: [watchdog, review-flow, jengo-agi, process-gap, seo-god]
relevance_to_jengo: names a new failure mode in the review→merge pipeline not covered by any lettered pattern in the watchdog prompt
---

# PR merged despite its own posted CHANGES REQUESTED verdict, zero fix commits in between

## Core Claims

1. On task 662 (SEO God), a review pass posted a clear CHANGES REQUESTED comment (id 2370,
   17:18:41 UTC) naming an exact one-line fix (`await updateStepStatus('import',
   'in_progress')` missing in `startImportIfNeeded()`, DashboardPage.tsx).
2. The PR (#700) it reviewed was merged 40 minutes later (17:58:49 UTC) with **zero new
   commits** pushed in between — `gh pr view 700 --json commits` shows exactly one commit,
   the same SHA (`73a9c153`) the CHANGES REQUESTED comment reviewed.
3. `merged_by` was the same GitHub identity (`owner`) every agent session uses for
   this repo's PRs — comment/merge authorship can't distinguish which dispatch did which
   action, since this identity is shared across all sessions (see
   [[jengowork-testing-status-server-blocked-review-is-ceiling]] for the analogous
   shared-`Jengo`-username issue on the ClickUp/JengoWork comment side).
4. The task cycled back to `todo` (its state when the watchdog picked it up), meaning
   whatever merged the PR did NOT also reconcile status to `testing` — consistent with
   either a crashed/incomplete session, or a session that executed a merge action
   inconsistent with the verdict it itself had just written.

## Key Concepts

- **Verdict/action mismatch**: a review session's own PR comment can say CHANGES REQUESTED
  while the same or a different dispatch still executes the merge steps. This is distinct
  from every existing watchdog pattern (F/H/K/etc. in `BuildWatchdogPrompt`), all of which
  assume the PR is still OPEN when the watchdog looks at it. Here the PR was already
  MERGED — closed, unreviewable, unrevertable without a fresh commit — by the time this
  surfaced.
- Not the stale-HEAD-SHA misread pattern either (that's reviewing an old commit as if it
  were current) — here the SHA never changed at all between the verdict and the merge.

## Key Relations

- CHANGES REQUESTED verdict + PR still MERGED shortly after, ZERO intervening commits →
  the merge cannot have been a correct TODO-dispatch action (TODO-dispatch policy is
  "push a fix to the existing branch," never `gh pr merge` — see
  `AgentCoordinator.cs` "IF AN OPEN PR EXISTS" block, ~line 2099) and cannot have been a
  correct REVIEW-dispatch action either (REVIEW-dispatch only merges on APPROVED, and its
  own comment on this exact SHA says the opposite).

## Implications for Jengo

- A **watchdog** hitting this shape (task cycling in `todo`, a CHANGES REQUESTED comment
  on record, the PR it names already MERGED, no fix commit ever landed) should not spend
  time hunting for an open PR to push a fix to — there isn't one. Verify the exact gap is
  still live on the current default branch (grep the file/line the review named), then
  open a **fresh** PR off current develop implementing exactly the reviewer's fix,
  referencing the old (closed) PR for context. Leave status at `review`, not `testing` —
  a fresh PR still needs its own verdict even when the fix is a trivial, previously-
  endorsed one-liner.
- **Open question, not resolved this session**: whether this was a one-off session
  crash/race (plausible — no repeat occurrence found in `worktrees.pool.md` or prior
  reflection-log entries as of 2026-08-25) or a genuine branching bug in
  `AgentCoordinator.cs`'s review-merge decision logic (a session's verdict-writing step
  and its merge-decision step aren't provably the same conditional). The file is ~4700
  lines with extensive existing guards for the *opposite* failure (re-reviewing a stale
  SHA, double-posting a verdict) but no explicit self-consistency check of the form "if
  the comment I am about to post says CHANGES REQUESTED, do not proceed to `gh pr merge`
  in this same pass." A future session with the budget to trace the exact prompt branch
  that produces both the comment-post and the merge-call in one dispatch should check
  whether they are gated by the same variable, and if not, whether that's exploitable
  more often than this single observed case suggests. Not fixed here — flagged for
  follow-up rather than blind-patched.

## Connections to Existing Knowledge

- Contrast with [[single-review-round-trip-hits-loop-threshold]] (pattern H) — that
  pattern is the HEALTHY version of "review found something, got fixed, PR still open
  awaiting re-review." This is the unhealthy version: the "fixed" step never happened,
  yet the PR closed anyway.
- Contrast with [[concurrent-review-merge-race-second-session-finds-work-already-done]] —
  that pattern is a genuine RACE (two sessions active within seconds/minutes of each
  other, both legitimately reaching different correct conclusions from different timing).
  This is not a race: the SAME commit, un-fixed, simply got merged after its own rejection
  with no evidence of new information arriving in between.

## Actionable Takeaways

- Added handling directly to task 662 this session: independently re-verified the
  reviewer's exact claim was still true on current `develop` HEAD, implemented the
  one-line fix in a fresh worktree/branch (`fix/662-import-progress-indicator`), verified
  (`tsc -b`, `vite build`, `vitest run` 134/134), opened PR #701, left ClickUp status at
  `review`.
- Recommend (not yet done): a follow-up session traces whether `AgentCoordinator.cs`'s
  review-flow can reach `gh pr merge` on the same pass where it also emits a CHANGES
  REQUESTED comment, and if so, adds an explicit hard-stop between "write verdict" and
  "merge" keyed off the verdict just written.
