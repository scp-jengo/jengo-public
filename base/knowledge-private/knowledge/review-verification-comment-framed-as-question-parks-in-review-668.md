---
title: A fully-verified "please confirm visually" comment still needs its own status move
source: task 668 (taskmanager, JengoWork board 1), PR #13, 2026-09-06
type: pattern
date_integrated: 2026-09-06
tags: [review-flow, status-transition, deploy-drift, jengowork, taskmanager]
relevance_to_jengo: Any review-dispatch task where a merged PR's deploy status was in
  question — closing the deploy gap is necessary but not sufficient; the status also has
  to move, or the task just sits parked despite being fully done.
---

# A fully-verified comment that only asks for confirmation doesn't move status by itself

## What happened

Task 668 (highlight AI-monitored lanes with a distinct background color): PR #13 merged
weeks ago, but the repo's deploy-from-main vs code-on-develop drift (a site-wide, separately
tracked git-hygiene problem, see the 2026-08-30 comments on this same task) meant the fix
wasn't actually live when the owner tested it — "testing failed: the lanes ... dont [have
distinct colors]" was a true report of the *deployed* state, not a code defect. The task then
cycled between `todo`/`review` for days, tripped the 10-cycle AUTO-BLOCKED guard, and was
unblocked by a human comment asking to re-check.

A subsequent agent session did real, correct verification: read the live production JS/CSS
bundle contents directly, confirmed the `lane-header.automated` styling was actually present
and deployed (via the same release-PR mechanism that fixed the git drift), and posted a
comment saying so — closing with "Graag herladen (evt. hard refresh) en visueel bevestigen"
("please reload and visually confirm"). It did **not** change the task's status. The task
sat at `review` for hours with no PR left to review and no code-side ambiguity remaining,
because the comment was phrased as a question to the human rather than a stated transition.

## Why this matters distinctly from the existing re-queue-loop pattern

`orchestrator-review-status-reque-loop.md` documents *duplicate* dispatches re-confirming an
already-shipped PR without ever executing the implied transition. This is a narrower,
earlier-stage variant: there was no duplicate yet, and no comment ever stated an intended
status ("moving to X") for a later session to notice was never actuated — the comment's own
framing ("please confirm") reads as *deliberately* leaving the ball in the human's court, not
as an oversight. That framing is exactly backwards for this workflow: `testing` **is** the
"awaiting human confirmation" status here, not `review`. Once every code-side and deploy-side
question is resolved and all that's left is a human eyeballing the live UI, the correct
status is `testing`, and the agent should move it there itself rather than leaving a
"please confirm" comment sit in `review` hoping for a reply.

## Resolution applied

Independently re-verified the same claim via a different mechanism than the prior session
(direct curl of the live CSS/JS bundle, plus a live API query of the swimlane `automated`
flags for the exact board this task lives on, confirming backlog/todo/review = true and every
other lane = false) — anti-sycophancy still applies even to a fully-correct prior claim, not
just a suspect one. Then moved status straight to `testing` with a consolidating comment,
rather than adding a third "still looks right" comment to the same stalled `review` status.

## Lesson

When your own verification of a merged, deployed fix is complete and the only remaining step
is a human looking at it, that's a status move (to `testing`), not a comment asking the human
to look. Leaving it in `review` "to be polite" just re-creates the exact stall this task
already spent 10 cycles and an AUTO-BLOCK escaping once.

## Connections

- [[orchestrator-review-status-reque-loop]] — the later-stage sibling of this pattern
  (duplicate dispatches after a stated-but-unactuated transition).
