---
title: Fresh concurrent-dispatch race at the CLOSING comment, not just the opening one
source: task 869eenzpk (a client-platform, "Add CI workflow to run backend dotnet tests on every PR")
type: pattern
date_integrated: 2026-08-06
tags: [orchestration, duplicate-dispatch, clickup, agentcoordinator, comment-noise, a client-platform]
relevance_to_jengo: closes a residual gap in the FRESH-CONCURRENT-DISPATCH short-circuit family — the race can happen at the END of a task's reconciliation, not only at the START of implementation
---

# Fresh concurrent-dispatch race at the closing comment

## Core Claims

1. Two orchestration sessions were dispatched to the *same already-implemented, PR-merged*
   task within about a minute of each other, at the reconciliation/closing stage rather
   than the implementation stage. Both sessions independently: found PR #847 already
   merged into `develop`, independently re-verified the CI run (162+1558+194 tests
   passed, 7 quarantined), independently confirmed the scratch fail-case PR (#848), and
   both posted a closing ClickUp comment plus a `status → testing` PUT — landing 59
   seconds apart. Final state was consistent (both agreed on `testing`, no conflicting
   claims) but the task now carries two near-duplicate comments.
2. [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] only covers the case
   where the SECOND session's Step-0 fetch already sees evidence of the FIRST session's
   work (status ahead of `todo`, a fresh comment, an open PR) — it tells the second
   session to verify read-only and stand down *before* writing anything. That check
   happens once, early. It does not protect against a race where BOTH sessions' Step-0
   fetches return the *same* pre-closing state (this task showed `status: todo`, 0
   comments, confirmed via two independent re-fetches at the very start of this
   session — the underlying implementation PR had already been fully built by an
   earlier, since-finished session, but nothing had been posted back to ClickUp yet) and
   then both sessions spend the next several minutes doing the same independent
   verification in parallel, each unaware of the other, and race to post the resolution.
3. The existing `MANDATORY VERIFY-BEFORE-REPORT` step in `AgentCoordinator.cs` already
   does a live re-fetch of the task/comments *after* posting — but only to confirm your
   OWN write landed, not to check whether a concurrent write landed *in between* your
   verification work and your POST. That re-fetch is what surfaced this race after the
   fact (comment count was 2, not the expected 1) — but by then the duplicate had
   already been posted; the check needs to run one step earlier to be preventive rather
   than just diagnostic.

## Key Concepts

- The FRESH-CONCURRENT-DISPATCH family has (at least) two distinct entry points: a race
  at the START (second session catches the first mid- or post-implementation) and a race
  at the END (two sessions both start from a clean-looking `todo`/0-comment state because
  the actual implementation predates both of them, then both independently do the
  identical reconciliation work and both try to close the loop).
- This variant is *not* harmful to correctness — both sessions reached the same correct
  conclusion (PR merged, tests green, move to `testing`) and neither touched code or
  pushed conflicting changes. The cost is pure comment noise: a human skimming the task
  sees two nearly-identical paragraphs instead of one, with no new information in the
  second.
- Root cause is structural, not a bug in either session: the orchestrator's TODO-dispatch
  polling has no lock/claim step between "read task state" and "start working it," so any
  task sitting in a state that *looks* actionable (here: `todo` + genuinely-already-solved
  underlying work with no ClickUp trace yet) can be picked up twice.

## Key Relations

- Sibling to [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] (race during
  implementation) and to the ROUND-ROBIN rotation's COMMENT-NOISE GUARD (don't re-post an
  unchanged conclusion) — this is the same "don't add a redundant comment" principle
  applied to a race condition instead of a stale re-poll.
- Distinct from PR-ALREADY-MERGED SHORT-CIRCUIT: that clause assumes you're the only
  session discovering the merge; it doesn't anticipate a sibling session discovering it
  at the same moment and racing you to the ClickUp write.

## Architecture / Mechanism

What happened, in order:
1. This session's Step-0 fetch: `status: todo`, comment count 0 (confirmed via two
   independent re-fetches per the ZERO-COUNT-IS-SUSPICIOUS rule).
2. `gh pr list --state all --search 869eenzpk` surfaced PR #847 (already merged into
   `develop`, 5 commits — clearly the product of an earlier, already-finished session)
   and PR #848 (a scratch verification PR, already showing a `FAILURE` check conclusion
   from ~2 hours earlier).
3. This session spent ~13 minutes independently re-verifying: read PR #847's CI log for
   pass counts, closed PR #848 as a cleanup step, edited PR #847's body, discovered
   mid-edit that PR #847 had *already merged itself* (GitHub auto-merge-on-green, a
   previously-confirmed pattern on this repo) between two consecutive `gh` calls.
4. Posted a closing ClickUp comment + `status → testing` PUT.
5. The mandated post-write re-fetch showed comment count 2, not 1 — a second, separately
   phrased but conclusion-identical comment had landed 59 seconds *before* this session's
   own post, meaning a sibling session had been doing the identical reconciliation work
   in parallel the whole time and simply finished first.

## Implications for Jengo

- Add a cheap, late-stage guard: immediately before the comment POST + status PUT (not
  just after, per the existing MANDATORY VERIFY-BEFORE-REPORT), do one more live
  `GET .../comment` call. If the most recent comment (by timestamp) already states the
  same conclusion you are about to post (same PR number, same "merged"/"testing"
  language) and is less than ~10 minutes old, skip your own POST — it adds no
  information — and skip the status PUT if the task's live status already matches what
  you were about to set. Only proceed with your own write if your independent findings
  differ (a real defect the other session missed, a different status conclusion).
- This is a narrow, mechanical addition to `BuildTodoTaskPrompt` (and likely
  `BuildWatchdogPrompt`, which shares much of this short-circuit family) — not yet made
  in this session; flagged for the next session that touches this file, since a fresh
  compile-and-push cycle for a one-clause addition felt disproportionate to the actual
  cost incurred here (harmless comment noise, not a lost or corrupted result).

## Connections to Existing Knowledge

- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] — the implementation-phase
  mirror of this closing-phase race.
- Reuses the ROUND-ROBIN rotation's COMMENT-NOISE GUARD principle (don't repost an
  unchanged conclusion) in a new context (a live race, not a stale re-poll).
- [[fresh-concurrent-dispatch-zero-comment-stranded-pr-complete-yourself]] — the mirror
  case where NEITHER session has posted anything yet: no race to avoid, just a stranded
  healthy PR that needs its first (not a duplicate) reporting comment.

## Actionable Takeaways

- When your own Step-0 fetch shows a clean `todo`/0-comment state but `gh pr list`
  immediately surfaces an already-merged PR clearly built by a *different*, finished
  session, treat the reconciliation work itself as a race, not a solo task — do one more
  live comment re-fetch right before you post, not only right after.
- A near-duplicate closing comment from a concurrent session is not a correctness bug —
  don't spend session budget "fixing" it (deleting one comment, editing the other) once
  discovered after the fact. Note it and move on; the task's final state is still
  correct.
