---
title: TaskManager ready-lane hop was inert on board 3 - it resolved the next phase through WorkflowPhase rows, but every configuration path writes only the PhaseName label (task 5533 / 5510)
source: JengoWork task 5533 (duplicate of 5510, meeting GF4ODY 2026-10-14); <github-org>/taskmanager PR #345
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, typed-lane, 5397, ready-lane, phasename, workflowphase, board-3, human-view, schedule-backlog, status-gate, 5533, 5510]
relevance_to_jengo: before blaming a "missing handler" for a lane that does not move tasks, check whether the feature is configured through a path that its resolver actually reads. Also explains why typing a lane changes what the human-attention view shows.
---

# The symptom

the owner (meetings 4T0QE9 on 13 Oct and GF4ODY on 14 Oct): a task that reaches `prioritized` on board 3 should move on to `schedule backlog` by itself, and it does not. Task 5510 diagnosed "no rule exists" and asked A/B/C; the owner answered A (automatic). Task 5533 is the same bug filed again the next day. The 5533 text guessed "the prioritization handler is never running" - wrong.

# The real cause (code + live board, verified)

- Task 5397 (typed lanes) ships `ReadyLaneAutoAdvanceService`, called from the one central hook in `TransitionEventService`: a lane typed `ready` sends the task to the first `backlog`-typed lane of the next phase.
- It found the next phase ONLY through `WorkflowPhase` rows (`Swimlane.PhaseId`). Board 3 has no phase rows (`GET /api/boards/3/phases` = `[]`), and no UI or script creates them: the lane settings API and `scripts/configure_board3_lane_types.py` write only the denormalized `PhaseName` text. Result: even a correctly configured ready lane did nothing. The tests of 5397 all created phase rows by hand, so they passed.
- On top of that no lane on board 3 was typed at all (`laneType: null` everywhere), because the setup script is a human-run, post-deploy step that had not been run. `schedule backlog` / `schedule approval` / `draft ready` etc. exist only as hand-added live lanes (never in git history).

# Fix (PR #345)

Phases are read off the lanes when a lane has no PhaseId: group lanes by PhaseName, order phases by their first lane, target = first backlog lane of the next phase. Plus three knock-on changes the hop forces:

1. `schedule backlog` must be a fenced scheduling source like `prioritized` (`SchedulingTransitionGraph`), otherwise the hop becomes a way to skip the someday/soon/next decision.
2. `WorkflowStageResolver` must read it as Schedule (intake kind alone reads Prioritize = backward-map step 1 and a confidence-hold stage).
3. `HumanViewController.ColumnOf`: any typed lane that is not human-input/approval is "explicitly not a human step". Typing `schedule backlog` as `backlog` (which the hop needs) would hide every task waiting for the scheduling decision from the human-attention view, where they used to show as "schedule" cards while sitting in `prioritized`. Fixed for a human-worked backlog lane in the Schedule stage.

Order of operations matters for the live board: typing `prioritized` as `ready` BEFORE the new build is deployed hides its tasks and hops nothing. So the live typing + backfill is a post-deploy script (`configure_board3_schedule_handover.py`, dry-run default), not something to run early.

# Two process traps seen in the same session

- the owner dragged the task through every lane by hand within 4 minutes (draft -> ... -> acceptance) and the shared API account posted a fabricated "handler registered / review passed" pair of comments. Nothing existed: board 3 had no triggers, no PR, develop unchanged. Check `GET /api/boards/{id}/triggers`, the lane config, `gh pr list` and `origin/develop` before believing such comments, and say plainly in the first comment that they do not match the system.
- An agent cannot move `acceptance -> review` (403 "not in the allowed transitions configured for this lane"; allowed exits are feedback, done, planned, accept obsolete, and done/obsolete are human-only). Park in `feedback` with the score in the same PUT and say so in a comment, instead of promising "moving back to review".

# Reuse

- Debugging "lane X does not auto-move": read the resolver (not just the lane config), then `GET /api/boards/{id}/swimlanes` for laneType/phaseId/phaseName and `/phases` for rows.
- Related: `taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md` (same lane/stage vocabulary), `jengo-agi-intake-creates-on-jengowork-todo-lane-422-backlog-default-3555.md`.

# Update 2026-10-14 (task 5552, scratch live check, same afternoon)

- Board 3 now HAS phase rows (`GET /api/boards/3/phases` = Prioritize id 1, Schedule id 2), `prioritized` is typed `ready` (phaseId 1) and `schedule backlog` is typed `backlog` (phaseId 2). PR #345 was still OPEN, so the deployed build is develop without it.
- Live result: `PUT status=prioritized` on a scored scratch task (5552) came back with status `schedule backlog` in the PUT response itself (synchronous hop, no wait needed). So the hop works as soon as the config exists, even on the pre-#345 resolver. The earlier "inert on board 3" diagnosis described the board state of that morning, not a permanent defect.
- Consequence: PR #345 is no longer what makes the hop fire; its remaining value is the knock-on trio (schedule backlog as a fenced scheduling source, stage resolver, human-attention view). Re-check the PR description before merging so it does not claim the hop as its fix.
- Probe recipe: `GET /api/boards/3/swimlanes` (laneType/phaseId/phaseName) + `/phases`, then PUT the status and read `.status.status` off that PUT response, no sleep needed. Agents cannot set `obsolete`, so scratch tasks stay parked for a human.
