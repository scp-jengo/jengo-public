---
title: Human explicitly asks to move task to done - cap at testing, explain why, and file the promised follow-up in the same pass
source: JengoWork task 424 (coachingplatform / Coach OS board 8)
type: pattern
date_integrated: 2026-09-01
tags: [jengowork, clickup, status-gate, human-request, deferred-scope, follow-up-task]
relevance_to_jengo: recurring collision between a human's direct instruction and the hard agent status-cap rule; also demonstrates the deferred-scope-follow-up rule actually firing end-to-end
---

# Human explicitly asks to move task to done - cap at testing, file the promised follow-up

## Core Claims

1. A human commenting directly on a task with "move this one to done" does NOT override the
   agent status-cap rule (Zero-Tolerance Rule 3: max agent-settable status is `testing`) or the
   JengoWork server-side gate (a `PUT status=done` from an agent account returns HTTP 200 with
   `{"err":"agents cannot move or create tasks in 'done' lanes..."}` - a 200 status code that is
   NOT success). The correct response is to move to `testing` (the actual ceiling) and say
   plainly, in the comment, that closing it is now the human's own remaining step.
2. When a prior PR/comment already promised a follow-up ticket for explicitly-deferred scope
   ("worth a follow-up ticket... not blocking this task's own wording") and no such ticket exists
   yet, a human's "make a new task for the remaining issues" instruction is the trigger to
   actually file it - do this BEFORE touching status, so the new task ID can be linked in the
   closing comment.
3. Verifying the deferred-scope claim from an old comment against CURRENT code (not just trusting
   the AGENT_PROGRESS.md prose) is worth the extra `grep`/`gh pr diff` pass - in this case the
   task's own comment thread already named the exact files/endpoints, and a live `git log`/`grep`
   check confirmed which specific endpoints (DeelnemerEndpoints.cs plan-genereren + coach-chat,
   PlanStapEndpoints.cs coach-chat, PersoonlijkeTekstEndpoints.cs motivationals, PubliekEndpoints.cs
   intake-chat) were still on the pre-retrieval `KennisbankTekst` 24k-char concatenation, vs. which
   had already been migrated by the referenced merged PR.

## Key Concepts

- **Status-cap collision**: any comment thread where a human's own words say "done" but the
  system-level rule says the agent may not act on it literally - the resolution is always
  "do the maximally-advanced agent-legal thing, then say why it stopped there," never silent
  non-compliance and never bending the rule.
- **Promised-but-unfiled follow-up**: a PR body/comment saying "worth a follow-up ticket" is a
  promise, not an action - it silently evaporates unless something re-reads the thread looking
  for it. See `duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md` for the
  sibling failure mode (the propagation gap runs the other direction: a diagnosis posted on one
  task never reaching a related task).

## Architecture / Mechanism

Task 424 (coachingplatform, "Echte RAG-embeddings voor de kennisbank") duplicated task 390's
spec. History: 424 correctly deferred to 390 (PR #16, merged) for the core chat retrieval; a
later session on 424 itself shipped PR #33 wiring the remaining "analyses" consumers
(ToetsAiEndpoints.ai-genereer, TrainingAiEndpoints.ai-chat, ToetsEndpoints.GenereerAnalyse) to
`KennisRetrievalService`, while explicitly leaving DeelnemerEndpoints/PlanStapEndpoints/
PersoonlijkeTekstEndpoints/PubliekEndpoints.intake-chat on the old concatenation with a promise to
follow up. the owner then commented "can you make a new task for the remaining issues and then
move this one to done." This session: created task 1151 with the specific endpoint list (verified
live against current `develop`, post-merge-commit `b8ba3688`), posted a comment linking it and
explaining the status-cap, and set 424 to `testing`.

## Implications for Jengo

- Never let a human's plain-language "done" instruction short-circuit the hard status-cap check -
  always cap at `testing` and make the reason explicit and visible in the same comment, so it
  reads as compliance-with-explanation, not silent refusal.
- When closing out a task whose own history contains a "worth a follow-up" line, treat that line
  as an open TODO for THIS session, not a completed action - grep the task's own comment history
  for that phrase before finalizing.

## Connections to Existing Knowledge

- `jengowork-testing-status-server-blocked-review-is-ceiling.md` - the underlying server-side gate
  mechanics this pattern relies on.
- `duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md` - the earlier chapter
  of this same task's history (390/424 duplicate diagnosis never propagated).

## Actionable Takeaways

- On any task where a human comment contains "move to done" (or similar direct close instruction),
  treat it as confirmation the work is accepted, not as a status value to attempt literally - PUT
  `testing`, and name the cap explicitly in the comment so it doesn't read as ignoring the request.
- Before closing a task with prior "will file a follow-up" language, actually create that follow-up
  task and link its ID - don't let the promise ride into the closing comment unfulfilled again.
