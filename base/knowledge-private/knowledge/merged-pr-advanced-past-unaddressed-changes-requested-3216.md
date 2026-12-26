---
title: A merged PR + status=testing does not prove a reviewer's requested fix landed
source: JengoWork task 3216 (a client Insights, 2026-09-11)
type: discovery
date_integrated: 2026-09-11
tags: [terminal-status-misfire, review-gate, merged-pr, a client-insights, changes-requested]
relevance_to_jengo: closes a real gap in the TODO-dispatch TERMINAL-STATUS MISFIRE SHORT-CIRCUIT
---

# A merged PR + status=testing does not prove a reviewer's requested fix landed

## Core Claims
1. The TERMINAL-STATUS MISFIRE SHORT-CIRCUIT (BuildTodoTaskPrompt) treats
   `status ∈ {testing, done, closed}` + linked PR `state == MERGED` as proof the task is
   fully resolved and exits with no action. This is unsafe when the task's OWN comment
   history's last entry, chronologically, is a CHANGES REQUESTED review naming a concrete
   gap — the merge can have landed on the commit BEFORE that gap was fixed.
2. Nothing in the merge itself, the PR state, or the task status distinguishes "review
   passed, then merged" from "review found a gap, gap never fixed, merged anyway (auto-merge
   or a human clicking merge without re-checking their own review comment)". Both look
   identical from `gh pr view --json state,mergedAt`.
3. The cheap, decisive check: read the comment thread chronologically (already required by
   Step 0) and confirm the LAST comment isn't a CHANGES REQUESTED review — if it is, diff its
   named file:line citation against the merged code on the base branch. A real gap there
   means the review's request was never actually applied before merge.

## Key Concepts
- **TERMINAL-STATUS MISFIRE SHORT-CIRCUIT**: existing dispatch-prompt rule that a
  merged-PR + advanced-status task needs no further action from a TODO-dispatch session.
- **Unresolved CHANGES REQUESTED**: a review comment naming a specific missed item, with no
  subsequent commit addressing it, that nonetheless sits underneath a MERGED PR state.

## Architecture / Mechanism
On task 3216 (a client Insights "sitewide hairline width" sweep):
- PR #1409 went through 2 rounds of pushes (round 1, then a "round 2" aligning with a
  refined spec).
- The reviewer's comment on round 2's commit (758ff5c) named ONE remaining gap:
  `.bi-era-header` (main.css:1041) — structurally identical to the already-converted
  `.bi-masthead`, but missing from both the "converted" and "excluded" inventory tables —
  and asked for "the one-line fix... and re-request review."
- No third commit ever landed. `gh pr view 1409 --json commits` showed exactly 2 commits.
- The PR was nonetheless MERGED, and the task's status had already advanced to `testing`
  by the time this session was dispatched (a re-queue, not a fresh TODO).
- Live-checking `origin/develop`'s `main.css:1047` confirmed the OLD
  `border-bottom: 1px solid hsl(var(--gold-hsl) / .12);` was still there — the reviewer's
  named fix genuinely never happened.

## Implications for Jengo
- A TODO-dispatch session must NOT treat "status is testing/done/closed AND linked PR is
  MERGED" as sufficient proof of full resolution, full stop. It must additionally check: is
  the LAST comment (by real chronological order, not array order — see the
  migrated-task-comment-order gotcha) a CHANGES REQUESTED review? If so, verify its cited
  file:line against the current base-branch content before exiting silently.
- This is a distinct failure mode from the existing "MERGE-COMMIT-PRESENT IS NOT THE SAME AS
  FEATURE-STILL-LIVE" clause (a LATER commit reversing a feature) — here there was no later
  reversing commit; the requested fix was simply never applied AT ALL before the merge that
  advanced status.
- The fix, once found, is small and low-risk by construction (the reviewer already named the
  exact one-line change) — ship it as its own small follow-up PR, referencing the original
  PR number, rather than re-opening/amending the already-merged PR.

## Connections to Existing Knowledge
- Sibling of the existing `PR-ALREADY-MERGED SHORT-CIRCUIT` guidance in BuildTodoTaskPrompt
  (route remaining agent-doable gaps to a new PR + `review`).
- Distinct from `a client-review-changes-requested-already-fixed-by-concurrent-session-merge.md`
  (that case is the opposite: a review's ask WAS already resolved by a sibling merge before
  the reviewing session acted on it).
- Direct sequel to `review-task-named-family-member-conflated-with-dead-component-3216.md`
  (same task, review session, 2026-09-10): that doc covers the REVIEW-side pattern (how the
  `.bi-era-header` gap was found and named). This doc covers the ORCHESTRATION-side pattern
  one round later: the named gap was never fixed, yet the PR still merged and the task status
  still advanced to `testing`, which is the exact condition the TERMINAL-STATUS MISFIRE
  short-circuit assumes cannot happen.

## Actionable Takeaways
- Before honoring TERMINAL-STATUS MISFIRE on any task with status ≥ `testing` + PR MERGED:
  read the LAST real comment. If it's an unaddressed CHANGES REQUESTED naming a specific
  file:line, verify that citation against the base branch before exiting silently.
- If the gap is confirmed real: fix it (usually mechanical, since the reviewer already named
  the exact change), open a small follow-up PR, and move status back to `review` — do not
  leave the task sitting in `testing` with a known, disclosed, unaddressed reviewer request.
