---
title: Task 4029 - "hard predecessor" sprint work was already on develop; todo->review needs busy plus a fresh comment
source: JengoWork task 4029 (TaskManager board 3), implementation 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [taskmanager, jengowork, sprints, predecessor-check, status-gate, allowed-transitions]
relevance_to_jengo: a task can sit blocked on a predecessor whose needed core already shipped under a different task id
---

# 4029: the blocking predecessor was mostly already on develop

- Task 4029 (attach the current sprint on planned -> todo) was parked for days as "blocked on 4012 (sprints)". the owner finally said: "is 4012 resolved? if not, implement it as part of this task."
- `git grep -i sprint origin/develop` showed the sprint entity (`Sprint`, `SprintStatuses` planning|active|closed, `WorkItem.SprintId`, `SprintsController`) had already shipped under task 4363. Only 4012's UI (picker, filter, velocity chart; draft PR #166) was missing, and 4029 does not need it.
- Rule: before treating a named predecessor as a blocker, grep develop for the entities it is said to add. Blocker status is about what exists, not about which ticket owns it.
- Implementation: one static helper (`SprintAutoAttach`) called from all three move paths (WorkItemsController.Move, TasksController.Transition, ClickUpV2Controller.UpdateTask). Lanes matched by name because planned and someday share lane kind "ready". Tests that revert the wiring fail exactly the 3 attach cases.

## Status-move gotcha on board 3
- `todo -> review` is not an allowed transition (todo allows needs input / blocked / busy). Path is todo -> busy -> review.
- The comment gate for leaving busy needs a comment written AFTER entering busy; a comment posted earlier does not count. Post the completion comment (or a one-liner) after the busy PUT, then move to review.

Related: `taskmanager-sprints-4012-sibling-4029-comment-thread-holds-the-decision.md`, `taskmanager-update-task-assignee-mutation-report-was-orchestrator-claim-release-4648.md`.
