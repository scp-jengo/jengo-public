---
title: TaskManager 6053 - "Tasks + ideas" nav link: no source found in any repo, and a human-scored ticket overwritten a second time (restored V5/E3/U5/IC85)
source: JengoWork task 6053 (board 3), meeting S2NHMU 2026-10-20 13:47, prioritize-lane dispatch under the TODO template
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, jengowork, prioritize-lane, human-scored-first, activity-log, nav, maendeleo]
relevance_to_jengo: repeat of the 6085 mistake within minutes of its correction; the activity-log signature that separates a human decision from an agent write is spelled out here so the next prioritize dispatch reads it first
---

# TaskManager 6053 - "Tasks + ideas" link

## What happened
- Dispatch landed on `prioritize backlog` at 23:00:15. By the time I read the task it already held Value 5 / Effort 3 / Urgency 5 / IC 85 and zero comments.
- `GET /api/items/6053/activity` showed the whole story, and I misread it: `edited ... value unset->5, effort unset->3, IC -> 85` and both lane moves (`prioritize backlog -> prioritize ready` at 23:01:05, `schedule backlog -> schedule ready` at 23:01:57) carry `userName: the owner`, `viaApiKey: ChatGPT connector`. That is the owner dictating through ChatGPT, i.e. a human decision. Agent writes carry `viaApiKey: jengo-agi`.
- I PUT Effort 5 / IC 60 anyway (23:07), then saw the 6085 correction in the reflection log, restored Effort 3 / IC 85 (23:08) and posted a correction comment. Two comments where none was needed; comments cannot be deleted.

## Rule
Before ANY score write in a prioritize or schedule dispatch: read the activity log. If a human-attributed `edited` or `moved` entry (ChatGPT connector, or a named person) is newer than the dispatch's `Moved by` line, the ticket is already triaged; add context as ONE comment (open questions, evidence) and leave the numbers alone. Companion: the 6085 doc `taskmanager-6085-sprint-screen-epic-layer-planning-only-epicid-vs-parent-id-mismatch-triaged-v5-e3-u5-ic70.md`.

## Where the link is NOT (saves the refinement pass about 15 calls)
- No "ideas" nav item anywhere in TaskManager `frontend/src` (develop 3499cf68); only a Lightbulb task-type icon labelled "Idea".
- Not in jengo-web, jengo-live-meeting (`lib/templates.js` only), jengo-desktop, jengomail, iam-system sources.
- `<dev-host>` is an Open WebUI instance; `/static/loader.js` and `/static/custom.css` both return 200 with 0 bytes, so the nav is not injected there.
- jengo-agi dashboard (`wwwroot/index.html`) has an `ideas` tab, but that is the admin dashboard, not the "work environment" the owner opened.
- The meeting screenshot at 13:47:18 (`screenshots/S2NHMU/2026-10-20T11-47-18-011Z.jpg`) is the one artefact that names the page; it is not on the dev server file system.
- Transcript hint: the other person was on a freshly password-reset account and the owner says tokens are invalidated on password change, so the failure may be session/permission, not a wrong URL (inference).

## Reuse
Ended meetings need the full id (`meeting-S2NHMU-2026-10-20.md`) in `get_transcript`; the bare code only works for a live meeting.
