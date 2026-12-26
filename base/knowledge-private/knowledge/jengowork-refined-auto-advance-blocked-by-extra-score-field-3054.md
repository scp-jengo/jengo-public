---
title: JengoWork's description+value+effort auto-advance-to-refined did not fire when intent_confidence was included in the same PUT
source: JengoWork task 3054 refinement (a client Insights)
type: pattern
date_integrated: 2026-09-09
tags: [jengowork, taskmanager, refinement, api, status-gate]
relevance_to_jengo: refinement sessions rely on the documented auto-advance shortcut to skip a separate status PUT -- this shows it is not reliable whenever the payload carries a 4th field, so always re-GET (or read the PUT's own response body) and explicitly PUT status if it hasn't moved.
---

# Auto-advance-to-refined did not fire with a 4-field PUT (description+value+effort+intent_confidence)

## Core Claims

1. The documented JengoWork behavior ("REFINEMENT AUTO-ADVANCE", confirmed on task 392) is that a
   `PUT /task/{id}` supplying `description` + `value` + `effort` together while status is still
   `backlog` can move the task to `refined` by itself, with no `status` field in the payload.
2. On task 3054, a PUT was sent with FOUR fields in the body: `name`, `description`, `value`,
   `effort`, AND `intent_confidence` (five, counting `name`). The response body (echoing the
   full updated task) showed `"status":{"status":"backlog",...}` -- i.e. it did **not**
   auto-advance, even though `description`+`value`+`effort` were all present and non-null. A
   separate, explicit `PUT {"status":"refined"}` was required and worked immediately.
3. This does not contradict task 392's finding (that PUT genuinely can auto-advance) -- it shows
   the trigger is narrower than "these three fields are present in the payload somewhere." Given
   the response body is authoritative and cost nothing extra to read (no additional round trip --
   it's already returned by the PUT itself), the practical fix requires no behavior change: read
   `.status.status` off the PUT's own response before assuming it advanced, exactly as the
   existing guidance already says to do via a follow-up GET -- just don't skip that check when the
   PUT response already contains the answer.

## Implications for Jengo

- Never assume auto-advance happened just because the payload matched the documented recipe.
  Read `.status.status` from the PUT response itself (free) before deciding whether a separate
  status PUT is needed -- this was already the documented guidance, but this session is a concrete
  case where skipping it would have left the task silently stuck in `backlog` after refinement.
  If it didn't advance, send a plain `{"status":"refined"}` PUT immediately after; it is a normal,
  cheap follow-up, not a sign anything went wrong.
- Possible root cause (unconfirmed, not worth chasing further from a single data point): the
  server-side auto-advance check may pattern-match an exact field set rather than "at least these
  three," so any refinement PUT that also carries `intent_confidence` (routinely bundled per the
  CONFIDENCE SCORE protocol) or other score fields in the same call may reliably miss the
  auto-advance path. If this recurs on a future task, that would confirm it and make it worth a
  one-line addendum to the orchestration prompt's REFINEMENT AUTO-ADVANCE note recommending
  agents send value+effort+description separately from intent_confidence, or just always send the
  status PUT explicitly and stop relying on auto-advance at all.

## Connections to Existing Knowledge

- Extends `jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md` (task
  392) with a case where the same recipe, plus one extra field, did not trigger it.

## Correction (2026-09-10, task 3143)

A task 3143 GET (Lango board, list 64) showed the identical surface signature logged below —
full spec, non-null `value`/`effort`/`intent_confidence`, zero comments, still `backlog` — and
was initially logged here as a 5th confirmation of this auto-advance bug. That was wrong. A
same-day correction on task 3140 (see `jengowork-lango-board64-preseeded-backlog-verify-trim-advance`)
found the real cause for THIS board: JengoWork list 64 was bulk-seeded with ~16 backlog tasks
already carrying complete specs and scores from the architecture roadmap — nothing ever
attempted a PUT that should have auto-advanced them, because nothing ever refined them at all.
Do not count Lango-board (list 64) occurrences as evidence for this bug; the pre-seeding
explanation is canonical for that board. This bug's own confirmed occurrences remain
3035/3054/3072/3145 (non-Lango boards, or Lango board 3145 specifically still unconfirmed
either way — not re-litigated here).

Correction to my own edit above: task 3149 (Lango board) was briefly logged here as a "6th
occurrence" of this bug before I saw the 2026-09-10 correction two paragraphs up on the same
file. That was the same mistake again — 3149 is just another instance of the canonical
pre-seeded-Lango-board-64 pattern (see
`jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md`, which now also lists
3149), not this bug. Leaving this note so a future reader who skims past the correction above
doesn't get re-confused by my own transient error. Lango-board occurrences still do not count
as evidence for this bug.
