---
name: refinement-decision-proposal-answered-in-thread-status-never-moved-1732
description: A backlog task can have a fully-scored, fully-drafted refinement plus a Decision proposal AND the owner's answer to it already sitting in the comment thread, with status never moved off backlog at all
metadata:
  type: project
---

## What happened

TaskManager/JengoWork task 1732 ("Add a branch and pull-request status panel to the task
view") was dispatched as a routine BACKLOG refinement. A GET showed:
- status: `backlog` (orderindex 0)
- value=3, effort=8, intent_confidence=55 (all already non-null)
- three comments: a full refined-spec explanation, a well-formed Decision proposal
  (board-wide vs. task-specific branch view, A/B/C phrasing), and a later reply from
  the owner: "B ofcourse"

None of the orchestration prompt's existing guards fired: the AUTO-BLOCKED marker wasn't
present, the LIVE-STATUS GUARD's orderindex check correctly saw `backlog` (0) is strictly
below `refined` (2) so it didn't block — but that check only prevents re-refining something
already moved FORWARD, it says nothing about a task that never moved at all despite the
comment thread showing the underlying question was already resolved.

## Why this is a distinct case

The skill file's existing pitfall #212 covers a similar-looking but different situation: a
description/value/effort already drafted, status still backlog, because a prior SAME
session got interrupted before finishing. The tell there is `intent_confidence` still null.
Here every score field was already set — the earlier session finished ITS job completely
(write a well-formed Decision proposal, cap confidence appropriately) but simply never
executed the "move to needs input" PUT the refinement procedure calls for immediately after
posting a Decision proposal. That housekeeping gap meant the task never surfaced to the owner
through the normal needs-input queue — he must have seen and answered it some other way
(comment notification, or manually reviewing backlog) — and once he did, nobody ever came
back to close the loop by finalizing the spec and moving status forward again.

## The resolution pattern

Detection: non-null value/effort/intent_confidence at `backlog`, comment thread contains a
"Decision proposal"-shaped comment AND a later reply that answers it.

Action:
1. Read the decision proposal's own options carefully — a one-word reply like "B" needs to
   be resolved against the OPTION'S DESCRIPTION, not just its letter. In this case, the
   proposal's final ask line ("Reply A ... B (wait for the per-task link before building
   anything) ... C ...") worded option B as "wait," but the substance of option B (earlier
   in the same comment) was the task-specific view — the owner's "B ofcourse" clearly meant
   "of course the task-specific view is right," not "leave this undone forever."
2. Rewrite Problem/Solution/Done-when/Technical notes around the CHOSEN option only.
3. Re-estimate value/effort — the chosen option changed the implementation shape (a new
   cross-repo field + jengo-agi write path vs. the original self-contained board-wide
   estimate), so effort went 8->13, value 3->5.
4. Raise intent_confidence now that the fork is resolved (55->88 here — not 100, because the
   exact field shape is still an implementation detail and the work now spans two repos).
5. Move directly to `refined` in the same PUT. Do not route through `needs input` — the
   question is already answered, routing there again would just be a wasted round-trip.
6. Post one comment stating old->new intent_confidence and the estimate changes.

## Cross-references

- Skill pitfall #212 (interrupted mid-draft before any status PUT — sibling but distinct
  trigger: null intent_confidence vs. this case's fully-set scores)
- Skill pitfall #199 (comment thread carries a binding verdict — but that's a decline/stop
  signal; this is a forward-implementing choice)
- `jengo-system-private/skills/clickup-refinement.md` pitfall #214 (this pattern, added
  2026-09-07)
