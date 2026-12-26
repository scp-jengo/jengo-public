---
title: Completing a dual-tracked ClickUp+JengoWork project migration (task 418)
source: JengoWork task 418 (board 8, Coaching Platform), 2026-08-16
type: pattern
date_integrated: 2026-08-16
tags: [jengowork, clickup, taskmanager, migration, project-configuration, jengo-agi, review-flow]
relevance_to_jengo: jengo-agi supports a "gradual migration" mode (TaskSource: both) for boards
  moving from ClickUp to JengoWork, but nothing previously documented how to recognize the
  migration is already content-complete, or how to safely flip a project over to
  JengoWork-only via the live API.
---

# Completing a dual-tracked ClickUp -> JengoWork project migration

## Core Claims
1. `ProjectConfiguration.TaskSource` ("both" | "clickup" | "jengowork") is jengo-agi's own
   built-in mechanism for gradual ClickUp -> JengoWork board migration — `UsesClickUp`/
   `UsesJengoWork` are *computed* from it, not independently settable.
2. A task asking to "migrate board X to TaskManager and remove jengo-agi from the old list"
   can be **already content-complete** with zero PR anywhere, because jengo-agi's own dual
   poller (TaskSource: both) already mirrors ClickUp tasks (title, description, and comments,
   tagged `[ClickUp · <author>]`) into the JengoWork board in real time. The only literal
   remaining gap is flipping `TaskSource` to `"jengowork"`.
3. A task title can cite a ClickUp list's OLD/informal business name; the list itself may have
   been renamed in ClickUp while keeping the same list ID. Searching ClickUp for the literal
   old name across every space/folder returns nothing — that is not proof the list doesn't
   exist, it's proof the name changed. Cross-check via `jengo-agi`'s own
   `project-configuration.json`/`/api/projects` (which tracks `ListId` + `JengoWorkListId`
   pairs and a human `Description`) and confirm by fetching the ClickUp list's *current* name
   and task content (task-count, individual task titles/IDs) for a plausible match.
4. jengo-agi's own live control API (the one serving `/api/projects`, `PUT /api/projects/
   {listId}`, etc.) is NOT on an obviously-guessable port on the host: other unrelated services
   also listen on common ports. Find the `JengoAGI.exe` process (`tasklist //FI "IMAGENAME eq JengoAGI.exe"`),
   then `netstat -ano | grep <pid>`.

## Key Concepts
- **TaskSource migration lever**: `"both"` = dual poll+dispatch (both trackers see the same
  logical task independently); `"jengowork"` = ClickUp poller stops touching this list
  entirely, JengoWork is sole source of truth. Flipping it is a one-line, fully reversible,
  non-destructive PUT — no rebuild/redeploy of jengo-agi required.
- **Renamed-list disambiguation**: match by `task_count` + individual task title/ID overlap
  with the target JengoWork board's tasks, not by list name string search.

## Architecture / Mechanism
`PUT http://localhost:<port>/api/projects/{listId}` takes a FULL `MonitoredProject` JSON body
(camelCase, case-insensitive) and calls `ProjectConfigurationService.UpdateProjectFull` — must
send the complete current object (fetched from `GET /api/projects` first) with only the target
field(s) changed; `usesClickUp`/`usesJengoWork` are read-only computed properties, safe to
include or omit in the body.

## Implications for Jengo
- Before concluding a "migrate ClickUp board to TaskManager" task has zero prior work (and
  routing it to `todo` for full reimplementation), check whether it's a dual-tracked project
  already in "both" mode — the generic migration tooling AND continuous mirroring may already
  satisfy the content requirement, leaving only a config flip as the real remaining action.
- This is a legitimate "Scenario C — No-PR exception" (per `CLAUDE.md` Phase 2): a live,
  reversible ops config change with a plain-language verification comment, not a PR-shaped
  deliverable.

## Connections to Existing Knowledge
- [[jengowork-coaching-platform-board8-coachingplatform-repo-mapping]] (board 8 = Coaching
  Platform = "Coach OS" project = ClickUp list 901219765213, formerly informally called
  "Yin Yoga Sound-board", currently named "Yoga Studio App" in ClickUp)
- `jengo-knowledge-private/knowledge/jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`
  (same "don't spin up a second jengo-agi" caution — this task instead used the ALREADY-running
  instance's own live API, which is safe/intended, distinct from booting a duplicate poller)

## Actionable Takeaways
- When a JengoWork board-8-mapped project task asks to sever ClickUp tracking: verify content
  parity first (task-count + title/description/comment spot-check), then flip `TaskSource` to
  `"jengowork"` via the live `PUT /api/projects/{listId}` endpoint on its local control port, and verify the
  change persisted both in the live `GET /api/projects` response AND on disk
  (`project-configuration.json`).
