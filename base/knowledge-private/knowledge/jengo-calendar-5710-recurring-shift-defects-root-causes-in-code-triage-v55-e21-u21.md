---
title: Jengo Calendar 5710 (CAL-23) - the five recurring-shift demo defects are all real in the code on develop; triaged V55/E21/U21
source: JengoWork task 5710 (board 93, Jengo Calendar), session agent-b9bbb8, 2026-10-17
type: discovery
date_integrated: 2026-10-17
tags: [jengo-calendar, jengowork, prioritization-lane, recurring-shifts, schedule-rule, google-calendar, week-view, triage]
relevance_to_jengo: whoever refines or implements 5710 starts from these root causes instead of re-reading the repo; whoever gets a TODO label on a prioritization-backlog task scores and stands down
---

# 5710 - recurring shift creation fails in the live demo (meeting U3MC9M, 2026-10-17)

## What the dispatch was
A TODO-labelled dispatch arrived for a task that was really in `prioritization backlog` (board 93). The task description opens with the lane contract (score, short rationale, move to prioritized). Correct handling: triage only, no worktree, no PR. Same trap as 5534 (see Links).
- Scores were pre-filled (V34 E8 U21 IC85). One `PUT {value,effort,urgency,intent_confidence}` WITHOUT a status field moved the task to `prioritized` by itself, and the server added a `[CONFIDENCE] intent_confidence 85 >= threshold 80: auto-advance` comment. Read `.status.status` off that PUT's response; no extra status PUT was needed.
- Posted scores: V55 (core input flow, same weight as CAL-05, CAL-09 onboarding depends on it), E21 (was 8), U21 (blocks acceptance of CAL-05/06), IC85.
- Second hop, 3 minutes later: with all four triage scores set, the server (task 5533) auto-advanced `prioritized` -> `someday` (schedule backlog) with a `[PRIORITIZED] auto-advance` comment. Final resting status after a scoring pass is therefore `someday`, not `prioritized`; do not post "moved to prioritized" as the end state and do not move it back. Re-GET the task a few minutes after the PUT, and read `/api/items/{id}/activity` for the full trail.

## Root causes, verified on origin/develop (repo `owner/jengo-calendar`, local clone `<jengo-root>-calendar`, base branch develop)
1. **End date mandatory.** `SchedulingEndpoints.BuildPlanAsync` parses `rec.Until` with `TryParseDate` and answers 400 "recurrence.from/until must be yyyy-MM-dd" when empty; also caps the period at 370 days and a batch at 200 shifts. In `ShiftWizard.tsx` the default `until` is the last day of NEXT month (`new Date(y, m+2, 0)`): on 17-10 that is ~45 days, which is the "45 days" the owner asked about in the transcript.
2. **One plain Shift + one non-repeating Google event per day.** `/api/shifts/confirm` expands the recurrence with `ShiftPlanner.ExpandRecurrence` and loops `google.CreateEventAsync` per date. `Shift` has no `ScheduleRuleId`; the `ScheduleRule` row saved at confirm is not linked to its instances. Google therefore shows "Does not repeat" on every event.
3. **Nothing reads shifts back.** `git grep "api/shifts" frontend/src` only hits the wizard (preview + confirm). `WeekView.tsx` and `MonthView.tsx` do not call `GET /api/shifts`; shifts only appear through the Google sync, and in the demo they did not render properly. Exact reason for the invisible events still needs a look during refinement.
4. **No edit/delete UI.** `PUT /api/shifts/{id}` (date/start/end) and `DELETE /api/shifts/{id}` exist in the backend and are unused by the frontend. No series scope (this occurrence vs whole series).

## Design constraints already on record
- CAL-06 (#5644) enrichment from meeting ZH97NJ: Google's own repeat options are too limited; one occurrence must be movable to another day/time ("afwijken van de afspraak") without breaking the series; rule type C must allow later swaps.
- Open for refinement: series as one Google recurring event vs linked single events; default horizon when no end date is given. Migration must be additive (hard rule 5).

## Reusable
1. For this task, start refinement from the four root causes above; do not trust the pre-filled effort 8.
2. A transcript is cheap ground truth for a bug that quotes a meeting: `mcp__jengo-meeting__get_transcript <meetingCode>` works for a live meeting code too.
3. CAL-06 already carries the live-demo evidence comment, so no cross-post was needed.

## Links
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-backlog-dispatch-raced-driver-own-prioritized-hop-live-status-guard-threshold-gap-5552.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
