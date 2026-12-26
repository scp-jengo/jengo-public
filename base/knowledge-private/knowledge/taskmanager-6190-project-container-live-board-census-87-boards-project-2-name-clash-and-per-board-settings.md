# TaskManager 6190: live board census and model gaps for "Project as top-level container" (refinement)

Date: 2026-10-22. Task 6190 (board 3, refinement handler). Repo <github-org>/taskmanager, read at origin/develop 48ffd8af. Meeting 6SS8RT (2026-10-21, the owner the only participant).

## Why this note exists

6190 is the design-document slice of "a Project holds several boards (coding/sprint, epic, service desk)". The document author needs the numbers below; they took an hour of cross-checking to reconcile and the counts differ depending on which call you use.

## Live census (2026-10-22)

| Source | Count | Note |
|---|---|---|
| `list_boards` (default) | 83 | hides archived/inactive boards |
| `list_project_boards` Project 1 (a client project, default) | 81 | 14 folders; includes 4 boards that `list_boards` hides (21 Video Editing System, 90 and 92 and 95 scratch/E2E) |
| `list_project_boards` Project 2 ("Jengo Work", nested under a client project) | 1 | board 99 PHP Autonomous Agent, NOT the Jengo Work product boards |
| Listed but placed in neither visible Project | 5 | 66, 67, 69, 72, 98 (tenant "workspace" boards: CoreE2E, Plane E2E, CoreUpg E2E, Demo Client, a client project intern) |
| Total to map | 87 | 83 listed + 4 hidden placed |

Types: 81 code, 1 epics (96 Jengo Work Epics), 1 noncode (97 a third party), 0 support; 82 sprint mode, 1 kanban; 27 AGI-monitored; 0 archived/inactive among the listed ones.

Naming clash: Project "Jengo Work" (id 2) is not where board 3 (Jengo Work, Task Manager) and 96 live; those sit in a client project folder 17.

## Where the product-level settings live today (all per board)

`Board.AgiMonitored` (+ AgiSyncPending/AgiSyncError/AgiNotReporting/AgiLastAgreedMonitored), `KnowledgeProjectSlug`, `VersionUrl`, `TenantId`, `Restricted`, `EpicsBoardId` (tasks 5980/6061, code board -> its epics board); repo link in `RepoWatch` rows (GitHubRepo, LocalPath) per board, plus jengo-agi's own ProjectConfiguration. Sprints: `Sprint.BoardId`. Epics: workspace-level `Epic` entity + `WorkItem.EpicId`. Project model: Name, IsArchived, IsDefault, SortOrder, ParentProjectId/ParentFolderId; `ProjectBoard` placement (home or linked); docs/projects-api.md states a Project never grants or removes board access. Frontend: only `/board/{publicId}...` URLs (App.tsx pushState), no Project route.

## Process facts from the run

- A description-only `update_task`, then a separate `intent_confidence` write (no value/effort in either call), left the card in `refinement backlog` (no auto-advance).
- `report_handler_outcome` with the orchestration `run-...` id: 404. `get_task_activity` had no `dispatched` event / `sh-` id for this dispatch. Outcome went in one comment (32226), task not moved.
- The meeting transcript is reachable with `search_transcript` first (gives `meeting-6SS8RT-2026-10-21.md`), then `get_transcript` on that file id; the bare meeting code 404s once the meeting has ended. The relevant passage is 10:01-10:08 local.

## Reuse

When the design document is written: start from this census, re-count before merging (boards are created daily), and cover the 4 hidden and 5 tenant boards explicitly in the mapping table.
