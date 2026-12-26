---
title: Task detail History tab prints every activity row unfiltered (6222 triage, prioritize input on an owner note)
source: JengoWork task 6222 (board 3), meeting 0XWLF7 2026-10-21 (the owner + a team member), screenshot 2026-10-21T16-50-18-868Z.jpg
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, task-detail, history-tab, activity-log, prioritize, triage, meeting-ticket]
relevance_to_jengo: a future refinement/execute session on this ticket can reuse the root cause and the proposed default instead of re-deriving them
---

# 6222: History tab noise

**Ticket:** "Task detail history/presentation: reduce noise". the owner (18:50 in meeting 0XWLF7): the history is too much information and some of it is not needed. The ticket also says he wants to build it himself and to coordinate before an agent picks it up.

**Root cause (origin/develop, `frontend/src/TaskDetailPanel.tsx`):** the History tab does `activity.map(a => <ActivityRow/>)` with no filter. `describeActivity()` renders every ActivityLog action: created, moved, commented (full comment text in `detail`), edited (score churn), assigned/unassigned (the orchestrator adding and removing itself), dispatched (`started Jengo on demand: agent sh-<32 hex> ...`), handler_outcome (falls to the `default: row.detail || row.action` branch). The Active tab shows only `activity[0]`.

**Measured on task 5968 (20 events):** 7 are created/lane moves, 3 are comments (already on the Comments tab, shown in full a second time), 10 are noise (3 assigned, 3 unassigned, 2 edited, 1 dispatched, 1 handler_outcome). So a default filter halves the list; the comment duplication is the biggest visual weight.

**Proposed default (put to the owner as an open default, not decided):** History shows created + lane moves + comments cut to their first line; assign/unassign, dispatch, handler outcome, edits and attachments sit behind "Show all (N more)". Frontend only: the API already returns every row.

**Overlap:** PR #671 (task 5947, activity score labels, `TaskDetailPanel.tsx` + `scale.ts`) edits the same file and the text of the edit rows. PRs #681/#568 (full-screen detail) also touch the panel. No 6222 branch or worktree exists on the dev server; the owner's local work (if any) is invisible from here.

**Triage outcome:** V5/E5/U3/IC70 (stored exactly as sent), comment 31784 led with `**What I need from you:**`, status moved to `prioritize input` in one `update_task` call; a system `[HUMAN-INPUT] nobody is assigned` comment (31785) followed because the agent is unassigned on that move. Chosen over `prioritize ready` because ready chain-advances toward schedule/refinement and the ticket itself says coordinate first. If the owner answers "agent, go", the same numbers go straight to ready.

**Method that worked (reusable):** list the board by REST pages for sibling titles, `get_transcript(meeting-<CODE>-<date>.md)` then Grep the saved file for the quote (the ticket's quote was at line 867), Read the screenshots at the quoted second from `C:\meeting\transcripts\screenshots\<CODE>\`, then read the render path on `git show origin/develop:<file>` (the base clone is not on develop). The meeting-extracted ticket's "Note" line is a human-sign-off gate even though it is prose: treat it like the PRE-IMPLEMENTATION go-ahead gate and ask one question.

Related: [[taskmanager-6215-phases-view-cards-cut-in-half-is-flex-shrink-bug-phase-crud-is-6093-triaged-v5-e3-u3-ic72]], [[taskmanager-6216-popup-side-panel-ask-contradicts-full-screen-ask-same-component-taskslideover-prioritize-input]].
