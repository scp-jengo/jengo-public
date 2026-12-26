# TaskManager 5983 - "task rejected from acceptance disappears": premise mostly false, triaged V5/E3/U5/IC62

Prioritize-phase triage, 2026-10-20 (board 3). Source: live meeting A8NAKO.

## What the code does (origin/develop, verified by reading, not run)
- A rejection at acceptance is the back-edge `(Accept, Plan)` in `BackwardTransitionMap.cs` (task 5272): the task goes to the
  **planned** lane (Plan phase), never to-do/busy. `DefaultBoardFactory.DefaultTransitions["acceptance"]` = feedback, done, planned, accept obsolete.
- The move needs a fresh comment: `VerifyGateService.CommentGatePairNames = [(acceptance, "planned")]` (pair rule wins over the
  acceptance source-only exemption). So a real rejection always leaves a why on the task.
- No hidden-lane mechanism and no "returned from acceptance" marker exist (grep for IsHidden / ReturnedFromAccept / RejectedAt found nothing),
  so a rejected task re-enters Planning looking like any other planned task.

## What actually happened
The follow-up comment on the ticket (posted after the meeting) says the task was found in **testing** with an approved confidence hold
(review_confidence 58) - it was never rejected through acceptance, and it showed up in the Needs human attention view. Reports of a
"vanished" task on this board are more likely a held / approved-hold task in testing than a lost rejection.

## Triage call
Value 5, Effort 3, Urgency 5, Intent confidence 62 (below the 80 default threshold on purpose: the wanted fix is ambiguous).
Smallest honest slice: a "Rejected at acceptance" chip + the rejection comment on the card, derived from transition history.
The held-task-in-board-view half overlaps Needs Human Attention v2 (task 5953). Open question left for refinement: which task was it.

## Mechanics worth reusing
- Board 3 has no `prioritized` status: use `prioritize ready` (see taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md).
  PUT scores first, post the comment, then the status PUT; the ready lane auto-advanced to `schedule backlog` and no hold fired at IC62.
- Read the ticket's follow-up comments before scoring: this one had already corrected its own premise.
