# JengoWork lane sets differ per board - a "canonical lifecycle" must be built from the swimlanes endpoint, not from memory (task 5948)

**Date:** 2026-10-19 | **Task:** JengoWork 5948 (board 1, backlog refinement) | **Level:** 1-2

## Trigger
Task 5948 asked for a canonical task-lifecycle diagram (meeting MOVZJE, the owner) and listed a "draft" sequence
(draft, draft ready, prioritization backlog, refinement, schedule backlog, plan/ready, busy, review, testing,
acceptance, done) to be "verified against the actual board config". Verification showed that sequence matches no board.

## What the live config says (2026-10-19)
`GET /api/boards` (83 boards, 79 active) + `GET /api/boards/{id}/swimlanes` per board, grouped by lane-name list:

| Lane set | Boards | Notes |
|---|---|---|
| 18 lanes: draft, backlog, needs input, refined, someday, soon, planned, blocked, todo, busy, feedback, review, testing, acceptance, done, accept obsolete, obsolete, archive | 71 | the default set; includes board 1 |
| 16 lanes (no draft, no soon) | 2 (boards 28, 41) | |
| 25-27 lanes, phase flow: draft, ready, prioritization backlog/input, prioritized, someday/soon/next, refined, quotation backlog/approval, planned, plan blocked, ..., review, deployment, testing, acceptance, done ... | 4 (boards 3, 93, 94 and 67 with 23) | board 3 = Jengo Work, the one the owner talks about |
| 32 lanes with "draft ready", "schedule backlog/approval", "refinement ready", "quotation ready", "planning backlog" | board 12 (Password Manager). Board 11 (Jengo Desktop) also has 32 lanes but as the 18-set followed by a second, partial copy (looks like a seeding duplicate; not investigated) | |

So lane sets are configurable per board; any lifecycle doc must be keyed on `stage` / `executionMode` / `laneKind`
(fields on each swimlane), not on lane names, and needs a mapping table per lane set.

## Ground-truth fields (per swimlane)
`stage` (Draft, Prioritize, Schedule, Refine, Quotation, Plan, Execute, Accept, Obsolete, Archive), `executionMode`
(human / automatic / waiting / terminal = who acts), `laneKind`, `automationInstructions` (what the AGI does in that lane),
`defaultTransitions` (UI suggestions) and `allowedTransitions` (enforced; empty = no restriction).
Only todo, busy, feedback, review, testing and acceptance carry an enforced `allowedTransitions` list.
On board 3 every such list contains lane id **1468**, which resolves to no lane on board 3 (its "accept obsolete" is 1576) -
a dangling reference; on board 1 the same slot resolves correctly to "accept obsolete".

## Order differs between sets
Board 1: backlog (AGI refines) -> refined -> someday/soon/planned -> todo ... Board 3: prioritization backlog (AGI scores)
-> prioritized -> someday/soon/next -> refined -> quotation backlog (AGI quotes) -> quotation approval (human) -> planned
-> todo -> busy -> review -> deployment -> testing (AGI) -> acceptance (human) -> done. Refinement comes AFTER scheduling on board 3.

## Meeting MOVZJE deviations (the owner, 2026-10-19 morning, board 3 style)
review -> acceptance with test_confidence null while the agent raised its own review/intent scores; scheduled -> busy
skipping ready/plan lanes; scheduled -> backlog; an agent session on a task seen in acceptance (unconfirmed - it may have
started in review; read the activity history first). Decisions: AGI may only move a task into the current sprint after the
rules; the owner wants "Tested" / "Accepted" buttons on the task detail instead of "Move to". Lanes were still being changed that day.

## API traps met
- `/api/swimlanes` and `/api/v2/list/{id}/lanes` return the SPA HTML with HTTP 200 (not JSON) - check content-type.
- `/api/v2/list/{id}` gives status names + orderindex only, no transitions or actors.
- A backlog task can arrive with value/effort/urgency/intent_confidence already set (meeting-extraction intake; intent 95 there
  was not a refinement judgement) - overwrite intent_confidence from your own work and say "95% -> N%" in the comment.
- The auto-advance to `refined` did not fire when `risk` and `intent_confidence` rode in the description PUT; the explicit
  status PUT worked (as the prompt warns). Read `.status.status` off the PUT response.

## Related
[[taskmanager-5262-planning-exit-gate-pr313-merged-lane-name-gate-hits-all-79-live-boards-zero-sprints]],
[[taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533]],
[[taskmanager-5510-draft-ready-hop-live-verified-by-probe-todo-to-review-goes-through-busy-plus-comment]],
[[jengowork-agent-testing-lane-gate-blocks-status-put-globally]].
