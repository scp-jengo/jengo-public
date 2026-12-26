# JengoKnowledge GIT-09 (6115): repo visualisations - four of five views already have a counterpart

Task 6115 (board 75, GIT-09) refined 2026-10-20 to `refined`, V8/E13/U3/R15/IC62, comment 30701. Companion to the GIT-01 baseline (db-first, generated git mirror) and the 6106 editor baseline.

## What the ticket assumes vs what origin/develop (cb4be42) has

| Ticket view | Already there | Gap |
|---|---|---|
| Bestandsboom | Files tab = flat list with `fileIcon()`; `FoldersController` (GET folders, folders/{id}/children) and `files?folderId=` exist, no tree UI | tree component |
| Tijdlijn (commits) | History tab = `SpaceHistoryTab`, list from `GET /history` (ChangeEntry, limit 500, GitCommit field), click opens `DocumentHistoryModal` | visual timeline |
| Entiteiten per type | Entities tab = paginated list (50) with classUri filter | grouping + counts |
| Kennisgraaf | `/projects/:slug/graph/:entityId` ego graph only (`GET graph?rootId=` requires a root); reactflow + `graph/layout.ts` | project-wide capped overview |
| Statistieken | nothing | `GET stats` endpoint + view |

## Traps
- `/projects/:slug/timeline` ("Tijdlijn" link in the tab bar, `TimelinePage.tsx`) is the GENEALOGY birth/death-year chart over entity properties, not commit history. A new "Timeline" must not replace it; name the new one differently or keep it inside the new tab.
- The tab bar mixes `Tab` state buttons and `extraNavLinks` (Stamboom, Tijdlijn, Code) that navigate away. Adding five more top-level tabs makes eleven; the spec chose one "Views" tab with five sub-tabs (inferred, unconfirmed).
- "linked git repo" in the series means the project's own stored version history here (db-first); an external repo only matters after the GIT-01/02 tickets are built.
- Frontend has no vitest; tests are Python e2e scripts in `tests/` (e.g. `e2e_versioning_ui.py`) plus xUnit in `JengoKnowledge.Tests`.

## How to apply
Read code with `git show origin/develop:<path>` (base checkout `<jengo-root>-knowledge` is stale). For sibling GIT tickets that touch the project screen, extend `ProjectPage.tsx` (`type Tab`, ~L2529) rather than adding pages.
