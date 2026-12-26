---
title: Refinement — a needs-input sibling among SEVERAL hard predecessors does not force needs-input; only a SOLE/complete blocker does
source: JengoWork task 3114 (Sinema, board 27), refinement session 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [refinement, clickup-refinement, hard-predecessors, needs-input, sinema, decision-proposal]
relevance_to_jengo: resolves an apparent conflict between two existing precedents on this exact board, on the same day, for the same fork (task 3184)
---

# Refinement — a needs-input sibling among several hard predecessors does not force needs-input; only a sole/complete blocker does

## Core Claim

Two existing knowledge docs look contradictory at first read:

- `refinement-sibling-at-needs-input-shared-blocker-consolidate.md` (trip planner, 2026-08-09):
  a sibling stuck at `needs input` on a human decision → the dependent ticket ALSO goes to
  `needs input`, consolidated with a cross-referencing comment, not `refined`.
- `refinement-split-vendor-capability-fork-into-sibling-decision-task-3154.md` (Sinema, same
  board, same day as this task): the resolvable remainder of a ticket goes to `refined` with a
  `HARD PREDECESSORS` line, while only the unresolved fork itself — carved into its own sibling
  — starts in `needs input`.

The distinguishing factor is whether the needs-input sibling is the **sole, complete blocker**
or just **one of several** hard predecessors:

- If resolving the needs-input sibling is BY ITSELF sufficient to unblock the dependent ticket's
  implementation (trip planner case: GTM/GA4 was the only gate on the weekly-report ticket) →
  consolidate, both go to `needs input`. Refining to `refined` there would manufacture a second,
  redundant go-ahead request with no compensating benefit — nothing else stood between the ticket
  and implementation.
- If the needs-input sibling is only ONE of several hard predecessors, and the others are
  ordinary unbuilt (`backlog`/`refined`) work that gates the ticket regardless of how the
  needs-input sibling resolves → `refined` with a `HARD PREDECESSORS` line naming all of them,
  the needs-input sibling included. Waiting for that one answer does not, by itself, get the
  ticket any closer to implementable — the other predecessors still block it. Consolidating to
  `needs input` here buys nothing (the ticket isn't 1-decision-away from unblocked) and costs a
  full needs-input round-trip.

## Concrete Case

Task 3114 ("document-to-deck recipe") has SIX hard predecessors: 3184 (`needs input`, the
recipe-storage-location decision, already carrying its own A/B/C proposal), 3109 (`refined`),
3111/3112/3115/3152 (`backlog`). Answering 3184 today would not make 3114 implementable — the
other five still have to be built first. The recipe's actual CONTENT (deck-authoring rule,
headless-Edge render path, phonetic-adjustment list) is also independent of 3184's outcome; only
the file location the recipe gets written to depends on that answer. Moved to `refined`, citing
all six as `HARD PREDECESSORS`, per the split-fork precedent above — not consolidated to `needs
input` with 3184.

Contrast with the trip-planner case: there, GTM/GA4 was the *only* thing standing between the
weekly-report ticket and being buildable. Resolving it unblocked the ticket completely, so
gate-and-wait there was strictly better than a premature `refined`.

## Actionable Takeaway

Before defaulting to either pattern, count how many hard predecessors a ticket has and ask: does
resolving the needs-input one, by itself, make this ticket implementable? If yes → consolidate to
`needs input` (trip-planner pattern). If no — other unbuilt predecessors still gate it regardless
— → `refined` with a `HARD PREDECESSORS` line naming everything, needs-input sibling included
(split-fork pattern). Don't apply the consolidate pattern just because *a* predecessor happens to
be sitting at `needs input`; check whether it's the *last* one.

## Connections to Existing Knowledge

- `refinement-sibling-at-needs-input-shared-blocker-consolidate.md` — the sole-blocker case this
  contrasts with.
- `refinement-split-vendor-capability-fork-into-sibling-decision-task-3154.md` — same board, same
  day, the multi-predecessor case this task matches.
- `refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` — the base
  "predecessor chain alone is not an open decision" rule both of the above extend.
