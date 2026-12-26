---
title: TODO task blocked on a prose-declared hard predecessor — fix the predecessor's own PR instead of only waiting
source: JengoWork task 3304 (JengoMail, board 37), session 2026-09-16
type: pattern
date_integrated: 2026-09-16
tags: [jengowork, predecessor-blocking, real-pr-small-gap, jengomail, threading]
relevance_to_jengo: clarifies a real ambiguity in the TODO-dispatch prompt about whether the "don't strand nearly-finished work behind a block" principle applies across task boundaries
---

# TODO task blocked on a prose-declared hard predecessor — fix the predecessor's own PR instead of only waiting

## Core Claims

1. Task 3304 ("merge Inbox/Sent into unified threads + reply badge") named task 1456 (PR #20)
   as a HARD PREDECESSOR in its own Done-when, including "the reconciliation fix requested on
   PR #20" specifically.
2. Live re-check showed 1456 was NOT merged — status `todo`, PR #20 open with a round-2
   CHANGES REQUESTED review citing a real, concrete, mechanical regression (thread
   reconciliation matched purely on subject, so two unrelated customers sharing a generic
   subject like "Offerte" got silently merged into one thread).
3. The BuildTodoTaskPrompt's PROSE-DECLARED PREDECESSOR guidance says to apply the same
   terminal-status-check + `blocked` handling as the formal `dependencies` array path — i.e.
   just block and post a comment.
4. The same prompt's REAL-PR-SMALL-GAP EXCEPTION (under the AUTO-BLOCKED section) argues against
   blocking when a real, substantially-complete PR exists with CHANGES REQUESTED naming one
   concrete, mechanical, low-risk gap — "blocking here just strands real, nearly-finished work
   behind a status a human has to notice and reopen." Its own wording is scoped to a marker
   scenario for the SAME task, leaving genuinely ambiguous whether it also licenses fixing a
   DIFFERENT task's PR when that task is the literal blocker.

## Key Concepts

- **Prose-declared hard predecessor**: a Done-when item naming another task ID as a prerequisite,
  outside the formal `dependencies` array — must be live-checked, not assumed resolved just
  because it isn't in the array.
- **Cross-task unblocking**: fixing the ACTUAL blocking task's PR (not the dispatched task's own
  PR) when the fix is small, concrete, and reviewer-specified, then leaving that fix for its own
  review cycle rather than self-merging.

## Key Relations

- A prose-declared predecessor with an OPEN, UNMERGED PR and a concrete reviewer-named gap is
  structurally identical in spirit to the REAL-PR-SMALL-GAP EXCEPTION's target case — the
  "stranding real work" argument doesn't care whose task ID the PR belongs to.
- Fixing the predecessor does NOT unblock the dispatched task in the same session — merging still
  requires a genuine review pass (the same account had already reviewed rounds 1 and 2; self-
  merging round 3 without a fresh look would erode the review gate's value, especially for a
  correctness-sensitive data-merging bug that had already regressed once).

## Architecture / Mechanism

Session sequence:
1. Step 0 found task 1456 unmerged with an unresolved round-2 regression, exact file:line +
   reviewer-specified fix direction already in the comment thread (`MailSyncService.cs:214-226`,
   `ReconcileStaleFallbackThreadKeyAsync`).
2. Instead of only posting a block comment on 3304, opened the EXISTING worktree for 1456
   (`<jengo-root>mail-1456`, already tracking PR #20's branch), fixed the regression
   (scope reconciliation to overlapping participant domains: From, or any To/Cc address — not
   the reconciling message's own From domain alone, since a genuine back-and-forth conversation
   alternates senders and the customer's domain only shows up in the reply's To), added a
   regression test, and verified the new test genuinely fails against the pre-fix code via a
   throwaway `git stash` revert (proving it reproduces the reviewer's exact repro, not just a
   plausible-looking assertion).
3. Pushed the fix to PR #20's branch (no new PR — same branch, same PR, matching the
   IF-AN-OPEN-PR-EXISTS convention), posted a comment on 1456, moved 1456 back to `review`.
4. Returned to 3304: posted a consolidating comment (predecessor still not merged, what was
   fixed, why 3304 remains blocked) and set 3304 to `blocked` — did NOT attempt to implement
   3304's actual cross-folder-merge scope on top of an unstable, still-regressing foundation.

## Implications for Jengo

- When a TODO dispatch finds itself blocked on a prose-declared predecessor, check whether the
  predecessor's own blocker is a small, reviewer-specified, mechanical gap on an otherwise
  complete PR before defaulting to "post one comment and block." If so, fix it — in the
  predecessor's own worktree/branch, never inside the dispatched task's own worktree — and leave
  it for a genuine review cycle rather than self-merging.
- This is NOT license to implement the predecessor's missing FEATURES on its behalf, only to
  close small, already-diagnosed review gaps — the same scoping discipline as the
  REAL-PR-SMALL-GAP EXCEPTION itself.
- Building the dispatched task's own scope stacked on top of a predecessor PR that is still
  actively regressing (two review rounds, both citing real correctness bugs in the same core
  logic) is higher-risk than waiting one more review cycle — the predecessor's own
  Done-when explicitly demands the FULL fix land first, not just "a" fix.

## Connections to Existing Knowledge

- `jengomail-threading-1456-pr20-changes-requested.md` (prior round context for 1456/PR #20)
- `auto-blocked-real-pr-trivial-staleness-fix-directly-1014.md` and
  `auto-blocked-marker-honored-with-open-pr-real-gap-2966.md` — the same-task-scoped precedent
  this session generalized to a cross-task predecessor case
- `stalled-design-decision-gate-resolve-with-documented-default-749.md` — same family of
  "don't default to blocking when a concrete, low-risk action is available" reasoning

## Actionable Takeaways

- On any future PROSE-DECLARED PREDECESSOR block: before writing the block comment, check the
  predecessor's own PR for an OPEN state + a CHANGES REQUESTED review naming a concrete,
  file:line-scoped, mechanical gap. If found, fix it in the predecessor's worktree, push to its
  branch, comment + move IT back to review — then still block the dispatched task (a fix doesn't
  equal a merge), but the comment now reports genuine forward progress instead of pure waiting.
