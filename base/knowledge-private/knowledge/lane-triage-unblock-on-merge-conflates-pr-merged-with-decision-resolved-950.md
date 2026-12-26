---
title: Lane-triage "unblocked on merge" conflates PR-merged with decision-resolved
source: JengoWork task 950 (example.com Review/AggregateRating schema)
type: pattern
date_integrated: 2026-09-16
tags: [jengowork, lane-triage, needs-input-loop, design-decision-gate, orchestration]
relevance_to_jengo: prevents a class of infinite needs-input/todo bounce on pure-decision tasks
---

# Lane-triage "unblocked on merge" conflates PR-merged with decision-resolved

## Core Claims

1. A task can sit in `needs input` for a genuine human DECISION (e.g. "the owner picks A, B,
   or C") while ALSO having an open, unmerged PR that ships the safe/common baseline shared
   by every option.
2. An automated lane-triage pass that scans for "was the referenced PR merged?" and moves the
   task back to `todo` on a YES treats PR-merge as if it were equivalent to decision-resolution.
   It is not — those are two independent blockers that happened to be attached to the same task.
3. On task 950, this produced an "Unblocked: PR #13 ... merged. Moving to todo." comment six
   days after the last real human reply, with the A/B/C decision itself still completely open
   (the owner's own last messages were still asking follow-up questions, never a letter pick).
4. A TODO-dispatch session receiving this task then has to re-derive, from 21 comments of
   history, that the "unblock" was about the PR, not the decision — the triage comment itself
   gives no hint that a real gap remains.

## Key Concepts

- **Compound blocker**: a task can be blocked on two independent things at once (an unmerged
  PR AND an unresolved human decision). Resolving one does not resolve the other.
- **Decision-gate task**: a task whose Done-when list explicitly names a human as the one who
  must choose between options (see `stalled-design-decision-gate-resolve-with-documented-default-749.md`
  for the general CRITICAL CORRECTION rule on these). The PR-merge auto-unblock has no concept
  of this distinction.

## Implications for Jengo

- When a task arrives at `todo` via a comment like "Unblocked: PR #N merged, moving to todo",
  do NOT assume the unblock means the task is now fully actionable end-to-end. Read the FULL
  comment history first — the merge may have only cleared one of several independent blockers.
- Specifically check whether the task's own Done-when list still has an unchecked item naming
  a human decision-maker. If so, and the merged PR already represents the safe/recommended
  default among the options, the correct move is usually: verify the PR is deployed live and
  matches the default, post ONE consolidating comment, and route back to `needs input` (per the
  NEEDS-INPUT LOOP SHORT-CIRCUIT + CRITICAL CORRECTION rules) — not to attempt further
  implementation, and not to silently treat the task as closed.
- This is a different failure mode from the previously-documented "DESIGN-DECISION GATE" and
  "NEEDS-INPUT LOOP SHORT-CIRCUIT" cases: those describe what an agent should do when it FINDS
  a stalled decision. This note is about a NEW way such a task re-enters the todo queue looking
  deceptively fresh (a positive-sounding "Unblocked... moving to todo" comment, not a stale
  silence) that can mislead a session into thinking real code work remains.

## Connections to Existing Knowledge

- `stalled-design-decision-gate-resolve-with-documented-default-749.md` (CRITICAL CORRECTION:
  named-human decision gates)
- `copy-review-signoff-gate-merge-first-not-needs-input-3060.md` (the narrower case where
  merging IS the right move for a visible-copy sign-off — task 950 is distinguishable because
  the open decision here is a forward technical/policy choice about adding NEW schema, not a
  review of already-shipped visible copy)
- `decision-needed-triage-resolve-not-bounce-2945.md` (triage tickets should resolve, not bounce)

## Actionable Takeaways

- Before implementing anything on a `todo` task whose only recent activity is an "Unblocked...
  moving to todo" comment, check: (a) what was actually unblocked (a PR merge, per this
  pattern, is common), and (b) whether a separate, still-open Done-when item exists that the
  merge does not touch. If yes to (b), this is a consolidate-and-route task, not a build task.
