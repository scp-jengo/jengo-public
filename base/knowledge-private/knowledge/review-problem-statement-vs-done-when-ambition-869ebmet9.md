---
title: Review large audit-epic PRs against the Problem statement, not the most ambitious Done-when bullet
source: task 869ebmet9 (a client-platform, PR #844), 2026-08-06
type: pattern
date_integrated: 2026-08-06
tags: [code-review, deferral, scope, clickup, a client-platform]
relevance_to_jengo: recurring review-seat judgment call on large "audit" tasks that spawn follow-ups
---

# Review large audit-epic PRs against the Problem statement, not the most ambitious Done-when bullet

## Core Claims
1. A ClickUp task's `Problem` section states the actual defect; its `Done when` checklist can
   contain a bullet that is a strictly larger ambition than fixing that defect (a UX
   consolidation, not just closing the visibility gap).
2. When a PR fixes the `Problem` but not the largest `Done when` bullet, and the author
   discloses this and files a properly-scoped, verified follow-up task for the gap, the right
   verdict is APPROVE + merge + move to `testing` — not CHANGES REQUESTED, and not blocking the
   parent task open waiting for the follow-up.
3. This is the DEFERRAL-TARGET CHECK / ORTHOGONAL-DEFERRED-DECISION pattern applied to a case
   where the deferred item is large (not a small orthogonal side-decision) — the same proof
   obligation applies (verify the follow-up task's own text actually covers the deferred scope
   and its own acceptance test), just at bigger scale.

## Key Concepts
- **Problem vs. Done-when gap**: task 869ebmet9's Problem was "modifications ... invisible in
  the Change record." Its Done-when bullet 2 was "editing multiple things in one Edit session
  produces ONE Change containing all of them" — a UX/consolidation ambition beyond "visible
  somewhere." PR #844 fixed the Problem (added Comment tracking, normalized EntityType strings
  across 6 entity types so every mutation shows up in *some* Change record) but did not
  implement session consolidation.
- **Verified deferral**: before trusting "filed as a follow-up," fetch the follow-up task
  (869eemact) and confirm its own text names the exact deferred requirement, including
  reproducing the parent task's own literal "How to test" scenario as its own acceptance test.
  It did, verbatim. This is what makes the deferral legitimate rather than a scope-loss.

## Key Relations
- Problem-statement-satisfied AND Done-when-bullet-unsatisfied AND deferral-target-verified
  → APPROVE + merge + testing (not CHANGES REQUESTED, not blocked-open).
- Deferral-target-unverified (task fetch shows the follow-up doesn't actually cover the gap, or
  doesn't exist) → treat as an undisclosed scope drop, same as BULLET-TAG-VS-FULL-SPEC.

## Implications for Jengo
When reviewing an "audit"/epic-class task whose own PR comment lists multiple follow-up
ClickUp IDs for out-of-scope items: fetch every named follow-up and check its text against
the deferred requirement before deciding severity. Don't reflexively bounce the PR to
`todo` just because a literal "How to test" script in the parent task would still fail —
check whether the reason it would fail is a disclosed, correctly-scoped follow-up rather than
a silent gap. Re-sending the parent to `todo` here would have resumed the exact 3x todo-loop
memory already flagged for this task (see [[a client-change-completeness-869ebmet9-pr844-watchdog-stood-down]]).

## Connections to Existing Knowledge
- Same review-seat family as the numbered checks in AgentCoordinator's `BuildReviewTaskPrompt`
  (DEFERRAL-TARGET CHECK, ORTHOGONAL-DEFERRED-DECISION CHECK) — this is a confirmed real-world
  instance of applying both at once, at epic scale.
- [[a client-change-completeness-869ebmet9-pr844-watchdog-stood-down]] — the prior session that
  opened PR #844 and filed the 3 follow-ups (869eemact, 869eemaj4, 869eemarh).

## Actionable Takeaways
- Independently fetch and read every named follow-up task before accepting a PR's own
  deferral claim, even when the PR author already looks credible (clean diff, real tests).
- A large, multi-bullet "Done when" list on an audit-class task is not a single pass/fail gate
  — grade each bullet against the diff separately, and treat "Problem fixed, one ambitious
  bullet deferred to a verified follow-up" as a legitimate partial-completion merge, not a
  blocker.
