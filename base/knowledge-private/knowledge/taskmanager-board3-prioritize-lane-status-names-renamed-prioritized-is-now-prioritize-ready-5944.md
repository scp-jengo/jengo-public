---
title: TaskManager board 3 - the score-first lane statuses were renamed (`prioritized` is now `prioritize ready`, `prioritization input` is now `prioritize input`); a PUT with the old name fails with a NON-JSON body, and a score write at intent 88 did not auto-advance this time
source: JengoWork task 5944 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-1df174, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, status-names, lane-rename, confidence-automation, dispatch-label]
relevance_to_jengo: any session doing a score-first triage pass on board 3; the older notes (5811, 5903, 5552) still say `prioritized` / `prioritization input`
---

# 5944 - triage of "agents refused review to testing on boards with a deployment lane but no version URL" (V8 / E3 / U8 / IC88)

## What happened
- TODO-labelled dispatch, live status `prioritize backlog`, transition "draft ready -> prioritize backlog". Same dispatch-label trap as 5534 / 5811 / 5903: the live status and the transition text decide, so this was a score-first pass (no worktree, no PR, no code).
- Grounding for the scores: read `DeployVerificationService.CheckMoveAsync` on origin/develop (eda0dbe3 at the time). `boardOptsIn = !IsNullOrWhiteSpace(boardVersionUrl) || hasDeploymentLane` is the WF-5 regression; `CheckMergedVersionWriteAsync` in the same file already has the right rule (board URL OR a deploy phase whose ConfigJson carries a versionUrl). No PR, branch or worktree existed for it (`gh pr list --search`, `git worktree list`, `git log --all --grep`).

## New facts about the lane (differs from the 5811 / 5903 notes)
1. **Status names on board 3 changed.** `GET /api/v2/list/3` now lists: `draft`, `draft ready`, `prioritize backlog`, `prioritize input`, `prioritize approval`, `prioritize ready`, `schedule backlog`, ... The names `prioritized` and `prioritization input` no longer exist. `PUT status=prioritized` answers with a plain-text body (`status 'prioritized' does not exist on this list`), not JSON and not an `err` key, so a `json.loads` on the response throws. The exit of the score-first lane is `prioritize ready` (question exit: `prioritize input`). Read the list's status set instead of trusting an old note.
2. **`prioritize ready` is not a resting place.** The PUT echo already read `schedule backlog`, and a re-GET six seconds later confirmed it: the lane pipeline hops on by itself, so the final status is one lane further than the one you PUT.
3. **The score write did NOT auto-advance this time.** One PUT `{"value":8,"effort":3,"urgency":8,"intent_confidence":88}` echoed 200 with the status still `prioritize backlog` and `advance_hold_stage` null; a re-GET after 5 s was unchanged. In 5903 the same kind of write (intent 85) was carried past the lane within seconds. So the auto-advance on a >= 80 score is not something to rely on in either direction: after the score PUT, re-GET and read `.status.status`; if it is still `prioritize backlog`, send the explicit status PUT.
4. **Rationale comment wording.** The comment I posted said "Moving to prioritized" before the status PUT; the lane is called `prioritize ready` now. The meaning held (the move did land), but name the real lane in the comment, and post it only after the score echo is read.

## Reusable
- Order for a score-first pass: GET task + comments (check for an `err` key and a `comments` key) -> read the code the task cites -> PUT scores in one call (ASCII body file written with the Write tool) -> re-GET and read status/hold -> post the comment naming the real outcome -> status PUT to the lane's `... ready` (or `... input` if a question blocks) -> re-GET to confirm.
- Dispatch-prompt sanity: the prompt's "implement" text is boilerplate; the Transition Context block holds the real lane instructions.

## Links
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5903-subtasks-loading-blocks-triaged-v5-e3-u5-ic85-panel-has-no-loop-score-write-auto-advances-past-prioritized.md
- taskmanager-backlog-dispatch-raced-driver-own-prioritized-hop-live-status-guard-threshold-gap-5552.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
