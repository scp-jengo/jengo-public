---
title: TaskManager 5985 - "organise project/folder structure before the team grows" triaged V5/E3/U5/IC72; "Jengo Knowledge project" is really board 75, two of the three named moves were already done, eight active boards have no folder
source: JengoWork task 5985 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-80c7e5, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, projects, folders, board-placement, meeting-derived-task, confidence-hold]
relevance_to_jengo: whoever refines or executes 5985 (board placement housekeeping); any score-first pass on board 3; anyone auditing the sidebar tree through the API
---

# 5985 - project/folder structure housekeeping before onboarding

## What happened
- Live meeting A8NAKO (the owner, 2026-10-20) ticket, created at `prioritize backlog`. TODO-labelled dispatch again; the Transition Context block was the real instruction (score-first, no worktree, no PR, no code). Same trap as 5534 / 5811 / 5944 / 5975.
- Scored V5 / E3 / U5 / IC72 in one PUT, posted one rationale comment, then `PUT status=prioritize ready`. The PUT echoed 200; a re-GET 6 s later showed `schedule backlog` (the lane pipeline hops on) with scores kept, `advance_hold_stage` null and no `[CONFIDENCE]` comment.
- IC 72 did NOT park a hold. Data points so far: 70 parked (5811, a task already claimed by another agent), 75 and 72 did not (5975, 5985). Do not predict it; write, re-GET, then word the comment.

## Live tree facts (read through the API at 2026-10-20 ~08:50 UTC)
- Endpoints that show placement: `GET /api/projects`, `GET /api/folders`, `GET /api/boards` (board JSON has `projectId`, `folderId`, `isActive`, `placements`). The v2 list API does not carry this.
- Two projects only: a client project (id 1, default, holds all 14+ folders) and Jengo Work (id 2, no folders). Folders belong to a project; projects are roots (no parent columns yet).
- Boards 3 "Jengo Work (Task Manager)" and 96 "Jengo Work Epics" were already in project 2 (the owner moved board 3 through MCP in the meeting; the task text lists both as scope).
- "Jengo Knowledge project" in the ticket is board 75 `JengoKnowledge`: still project 1, no folder. One board update (`projectId` is accepted by `PUT /api/boards/{id}`) moves it.
- Eight active boards in project 1 have no folder: Design Intelligence (85), Jengo Commerce (68), Jengo Listings (89), Jengo Open Source Release (87), Jengo Speech & Expression Library (79), JengoKnowledge (75), Marketing Machine (86), a household board. Also loose: inactive scratch boards 90/92/95 and four E2E workspace boards (69/72/66/67) with no project.
- The other Jengo-family boards (AGI, Calendar, Mail, Meet, Cloud Workspace, Lango, Password Manager, WhatsApp Bridge, IAM...) sit in folder 11 "Infrastructure" under "Company Software". Whether they belong in the Jengo Work project is a taxonomy call for the owner, not something to guess.

## Dependencies kept out of scope
- "Project in the correct folder" needs nested projects: [Move project to folder via sidebar context menu] (5972, execute backlog). Board "Move to project" menu: 5975. Indentation: 5977. 5985 stays a data-move task.
- Risk to check at refinement: moving a board between projects can change who sees it (project membership differs); compare member lists before moving board 75.

## Reusable
1. Before scoring a "tidy the tree" ticket, pull `/api/boards` and group by `projectId` / `folderId`; half the stated scope may already be done and a "project" in the text may be a board.
2. Git Bash trap: `python C:\projects\...\vault-api.py get taskmanager` inside `$(...)` loses its backslashes and returns an empty key (`keylen=0`), after which curl returns an empty body and `json.load` throws "Expecting value". Use the PowerShell tool for the key (`(python C:\projects\...\vault-api.py get taskmanager | Out-String).Trim()`) and `Invoke-RestMethod`.
3. Comment POST from PowerShell: read the Write-tool body file as UTF-8, send the bytes; the post echoes only `{id,date}`, so confirm with a comment-list GET.

## Links
- taskmanager-5975-board-move-to-project-menu-missing-server-supports-it-project-half-is-sibling-5972-triaged-v5-e3-u3-ic75-no-hold.md
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
