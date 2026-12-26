---
title: TaskManager 5995 - "subtask form in task detail is garbage" names a form that does not exist; the transcript timestamp points at the new-task form the owner used 20 s earlier (task 5992); triaged V5/E5/U3/IC40 and parked in prioritize input with an A/B question
source: JengoWork task 5995 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-6d8f8d, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, meeting-derived-task, premise-check, task-detail, subtasks, new-task-form, intent-confidence]
relevance_to_jengo: anyone refining 5995, or triaging a task that a connector built from a live-meeting transcript
---

# 5995 - which form is "garbage"?

## What happened
- TODO-labelled dispatch, but live status was `prioritize backlog` and the lane text said score-first: no worktree, no PR, no code. Zero comments on the task.
- Premise check against `origin/develop` (`frontend/src/SubtasksPanel.tsx`, `TaskDetailPanel.tsx`): the detail view has NO sub-task creation form. The Sub-tasks section is a read-only tree plus a "Set parent" picker (`ParentPicker`), followed by a "Blocked by" section that reuses the same picker. A sub-task is made by setting a parent on an existing task. So the task text ("subtask creation and display form") describes something that is not there.
- Transcript check (meeting A8NAKO, via `search_transcript` / `get_transcript` on the live code): at 07:41:00 the owner says "With the subtasks and everything. See, this form is garbage here. For this picture, yeah. Text picture with... the description of which columns we need for the needs human attendance screen." The activity log of task 5992 shows he created it at 07:40:40 (title only), pasted a picture at 07:40:45, commented the real description at 07:41:18, moved it at 07:41:25. Its description is still empty. So the "text/picture input field that does not work" is most likely the NEW-TASK form (no description, picture only after creation), and "subtasks" may be speech-to-text drift or the Sub-tasks section simply being on screen.
- Scored V5 / E5 / U3 / IC40 in ONE PUT together with `status: prioritize input` (comment first, so the `input_summary` gate saw the one-line ask). The PUT echoed all four scores and the new status; no auto-advance because the status was named explicitly. The server then posted a `[HUMAN-INPUT]` notice (nobody assigned); `PUT assignees.add [1]` assigned the owner.
- Ask to the owner: A) the Sub-tasks section in task detail (about E3, V5) or B) the new-task form where he pasted the picture (about E8, V8: it is the intake path for every task).

## Reusable technique
When a task was written by a connector from a live-meeting quote, find the real referent by lining the quote's timestamp up with the speaker's own actions in the same minute: `GET /api/items/{id}/activity` on sibling tasks created from the same meeting (ids next to the task) shows what they had just done on screen. Here that turned "subtask form" into "the form he had just used to create 5992".

## Calibration neighbours (same meeting, same day)
5997 chat/post overlap V5/E3/U3/IC80; 5984 scroll-back V21/E8/U8/IC80; 5976 full-screen detail V8/E8/U8/IC82; 5994 buttons fire without state check V5/E5/U5/IC62; 5996 approve/reject buttons V8/E5/U8/IC72.

## Not done / caveats
- Did not open the live UI (no logged-in browser session); the verdict rests on code + transcript + activity log.
- Task title carries a mojibake dash from the connector; left alone (editing names is the same server-side corruption risk as descriptions).

Related: [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]], [[taskmanager-5991-nha-six-column-lanes-triplet-overlaps-5953-prioritize-input-merge-question]], [[taskmanager-5975-board-move-to-project-menu-missing-server-supports-it-project-half-is-sibling-5972-triaged-v5-e3-u3-ic75-no-hold]]
