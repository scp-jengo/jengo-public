---
title: Cross-task "reachable from sibling task" claim goes stale when the sibling's design diverges during implementation
source: JengoWork task 675 (jengo-agi PR #116) review, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [review-pattern, task-coordination, orphaned-endpoint, jengo-agi, jengo-desktop]
relevance_to_jengo: extends the existing TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT review check to a narrower, cheaper-to-miss variant specific to two sibling tasks written and implemented independently
---

# Cross-task "reachable from sibling task" claim goes stale when the sibling's design diverges

## Core Claims

1. When task A's own Done-when criteria states "reachable from [task B]" as an acceptance
   bullet, that claim is only as good as task B's design *at the time A was written* — task B
   can (and did) evolve its own implementation independently, silently invalidating A's bullet
   without either task's own diff containing a defect.
2. This is distinct from the existing TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT check
   (`knowledge/review-task-named-touchpoint-orphaned-endpoint-869efh21k.md`): that pattern is
   about ONE task's own technical notes misidentifying which of ITS OWN code paths is live.
   This pattern is about TWO SEPARATE, sibling tasks whose Done-when criteria cross-reference
   each other, where the cross-reference itself goes stale because the two tasks were
   implemented at different times by different sessions with no live coordination.
3. The two implementations can each be individually correct and fully test-covered — the gap
   is purely at the integration seam neither task's own review scope forces a reviewer to check
   (task A's review checks A's own diff; task B's review checks B's own diff; neither review
   naturally re-opens the OTHER task to confirm the cross-reference still holds).

## Key Concepts

- **Cross-referencing Done-when bullet**: an acceptance criterion phrased as "reachable from
  [sibling task]" or "consumed by [sibling task]" rather than as a self-contained, verifiable
  property of the task's own diff.
- **Design divergence during implementation**: the sibling task's own technical notes can
  correctly identify a *different, better-fitting* mechanism once its implementer actually
  reasons through the architecture (e.g. a remote node scaffolding onto its own disk has no
  reason to call back to a central host's local-disk endpoint) — the divergence is not a
  mistake, it's the sibling task's own design maturing past what the cross-referencing task's
  author assumed when writing the original bullet.

## Architecture / Mechanism

Task 675 ("Add POST /api/projects/scaffold endpoint to Jengo AGI") had a Done-when bullet:
"Plain HTTP, reachable from the Desktop heartbeat scaffold command (task 686, refined)."

Task 686 ("Jengo Desktop: run jengo-components scaffold.ps1 when AGI sends a 'scaffold'
command") was written referencing task 675's future endpoint informally, but by the time it was
actually implemented (PR #18, jengo-desktop), its own technical notes had settled on a
genuinely different, defensible design: Desktop's new `ScaffoldService` clones
`jengo-components` and runs `scaffold.ps1` **locally on the Desktop node's own machine**,
reporting the result back to AGI only via the existing heartbeat `commandResults` field. It
never calls `POST /api/projects/scaffold` at all — and architecturally, it shouldn't: that
endpoint scaffolds onto the AGI *host's* own `C:\projects` (via `Projects:CheckoutRoot`), which
is meaningless for a project meant to live on a remote Desktop user's machine.

Reviewing task 675 in isolation: PR #116 is fully correct, secure (ArgumentList + allow-list +
regex, no half-registration, reuses `ProjectConfigurationService.AddProject` /
`RepoCheckoutService.EnsureCheckoutAsync` exactly like the existing `POST /api/projects`
handler), and independently rebuilt clean. Bullets 1-4 of its own Done-when are all met. Bullet
5 is not — not because of a defect in this PR, but because task 686 (in review at the same
time, PR #115/#18) took a different path.

## Implications for Jengo

- When reviewing a task whose Done-when references a sibling task's consumption of what's being
  built, **fetch the sibling task's own current technical notes** (not just its title) and, if
  the sibling already has an open/merged PR, check whether that PR's diff actually calls the
  reviewed endpoint/reads the reviewed field. A stale title-level reference is not enough to
  assume the wiring holds.
- This is a **non-blocking finding** under the same proportionality precedent as
  ORTHOGONAL-DEFERRED-DECISION / DUAL-SYSTEM-SETTINGS-TOGGLE-ORPHANED / BACKEND-FLAG-UNCONSUMED-
  BY-FRONTEND: the reviewed PR's own code is correct and independently useful (any agent or
  human can call the HTTP endpoint directly), and the "gap" would need to be closed — if it's
  even worth closing — in the SIBLING task's scope, not this one's. Approve and merge on the
  PR's own merits; name the finding as a follow-up note in the merge comment.
- Do not treat this the same as a genuine CROSS-TASK-CONVERGENT-PR-SUPERSET
  (`knowledge/review-cross-task-convergent-pr-superset-869egbckn.md`) — that pattern is about
  REDUNDANT overlapping work where one PR should be dropped in favor of the other. Here neither
  PR is redundant; they solve genuinely different problems (agent-triggered scaffold-on-AGI-host
  vs. Desktop-triggered scaffold-on-remote-node) that happen to share a design-time reference.

## Connections to Existing Knowledge

- [[review-task-named-touchpoint-orphaned-endpoint-869efh21k]] — sibling pattern, single-task variant
- [[review-cross-task-convergent-pr-superset-869egbckn]] — sibling pattern, redundant-work variant (not this case)
- [[jengo-desktop-scaffold-command-686-refined]] — earlier state of task 686 before this divergence was confirmed; that memory's "never consumed client-side" framing is superseded now that PR #18/#115 exist, but the underlying "server-complete, not actually wired to a consumer" shape recurred here in a new form

## Actionable Takeaways

- When a task's own Done-when explicitly names a sibling task as the consumer of what's being
  built, add "verify the sibling's actual current implementation still calls this" as a review
  step, not just "check the sibling task exists."
- When writing a NEW task whose acceptance criteria depend on a not-yet-implemented sibling
  task's design, phrase the dependency as a testable HTTP/interface contract wherever possible
  ("if X, then a call to this endpoint should return Y") rather than a loose "reachable from"
  claim — this survives the sibling's own design evolving without becoming silently false.
