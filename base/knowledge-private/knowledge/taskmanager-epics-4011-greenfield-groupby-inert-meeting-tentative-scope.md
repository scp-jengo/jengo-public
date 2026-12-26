# TaskManager epics (task 4011): greenfield, "Group by" is an inert button, and the meeting ask was tentative

## Core Claims
- TaskManager has NO epic, parent, initiative or sprint concept. `WorkItem` (TaskManager.Api/Models/Entities.cs) has no EpicId/ParentId; the only "Epic" string in the repo is a lucide icon label in `frontend/src/components/projects/task-types/task-type-icons.ts`, unrelated to any data. A ticket that says "extend epics" would be wrong; it is a new entity + nullable FK.
- The board toolbar "Group by" button in `BoardView.tsx` (~line 643) renders but has no handler: an inert placeholder. It is the natural hook for "Group by > Epic". The board also has five view modes (board/list/gantt/calendar/spreadsheet), so any grouping spec has to name which one (refined spec: kanban, per lane).
- Sidebar-level pages are a `View` union in `App.tsx` (`'board' | 'tasks' | 'calendar' | ...`), so an Epics overview page is one new union member plus a sidebar entry, not a router change.
- The ClickUp-v2 shim's `V2UpdateTask` record (ClickUpV2Controller.cs) lists every settable task field explicitly; a new field like `epic_id` must be added there AND to the task-response projection, or agents (Jengo) can never set it.
- Epics are cross-board by definition ("all epics across boards"), which collides with per-board tenant scoping (`BoardAccessExtensions`, Board.TenantId). Spec'd as a Done-when: customer-tenant users never see internal epics or counts, no cross-tenant links. This repo's ClickUpV2Controller has a recurring tenant-scoping gap, so this needs an explicit API test.

## The meeting ask was tentative; the extracted ticket was not
The 2026-09-23 meeting transcript (`C:\meeting\transcripts\meeting-282RHT-2026-09-23.md`, 15:49-15:50) shows the owner saying he is "not exactly sure yet how we should develop this functionality. Maybe the system can look at how Jira does this." The auto-extracted tickets 4011 (epics) and 4012 (sprints) turned that musing into confident Jira-shaped specs (target quarter, % complete, collapsible header rows). The real pain he named: "quite unclear how much work there is still to be done for a project", and planned/soon/someday being used randomly.
- Consequence for scoring: intent_confidence set to 60, not the 80+ a well-formed spec tempts. Uncertainties named in the ticket comment: count-vs-effort progress, cross-board scope, header-row layout interpretation.
- Tracing technique: task 4011 was NOT in `meeting-282RHT-*.drafts.json` (grep for the ID found nothing), but the ticket text embeds "Meeting (15:50)"; `grep -n -i epic` on the transcript `.md` found it, and 25 lines of surrounding context gave the real wording.

## Decisions taken in the refined spec (defaults, not asked of the owner)
- Progress = linked tasks in done/closed lane kinds / all linked tasks (count-based; `Effort` is often null so effort-weighting would be unstable).
- Epics shared across boards, tenant-filtered. Sprints stay in 4012 with no dependency either way.
- Value 8, Effort 13 (was pre-seeded 8/8 by the extractor).

## Implications for Jengo
- Meeting-extracted tickets: read the 20-30 transcript lines around the quoted timestamp before scoring intent_confidence; the extractor systematically firms up tentative asks.
- Refining a TaskManager UI ticket: check whether the toolbar control it wants already exists as a stub (here Group by, Fields) before speccing it as new.
- Hygiene: `git remote -v` in the base clone `C:\projects\taskmanager` prints a GitHub PAT embedded in the remote URL. Use `git remote get-url origin | sed 's#//[^@]*@#//***@#'` when a remote check is needed, so the token never lands in a session transcript.

## Connections to Existing Knowledge
- `taskmanager-lane-description-field-missing-soon-lane-custom-no-sprint-concept-4006.md` (same meeting, no sprint concept, decision task 4029)
- `jengowork-agenda-item-trace-to-source-meeting-transcript-865.md` (transcript tracing via drafts.json; this adds the keyword fallback)
- `refinement-partial-false-premise-vs-total-fabrication-disposition.md`
