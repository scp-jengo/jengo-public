---
title: jengo-agi's MonitoredProject.ListId is a source-agnostic primary key, not "the ClickUp list"
source: task 869e6pp0d (jengo-agi), Add Project task-management-source picker
type: pattern
date_integrated: 2026-08-22
tags: [jengo-agi, jengowork, clickup, project-configuration, architecture]
relevance_to_jengo: jengo-agi is the orchestration dashboard Jengo runs inside of — getting
  this key convention wrong breaks every /api/projects/{listId}/... route (deploy, backup,
  version-check, delete) for a project.
---

# jengo-agi's `MonitoredProject.ListId` is a source-agnostic primary key

## Core claim

`MonitoredProject.ListId` (`Services/ProjectConfiguration.cs`) reads as if it means "this
project's ClickUp list ID", but it is actually jengo-agi's own generic per-project primary
key, used identically regardless of which task-management system (`TaskSource`: `clickup` /
`jengowork` / `both`) the project is actually worked from:

- `ProjectConfigurationService.IsKnownProject`/`AddProject`/`GetProject`/`UpdateProjectFull`/
  `DeleteProject` all key exclusively on `ListId`.
- Every `/api/projects/{listId}/...` route (`deploy`, `backup`, `version-check`) takes
  `listId` as the route parameter.
- The dashboard's project-card `v-for` uses `:key="p.listId"`, and `saveProject`/
  `deleteProject` call `/api/projects/${p.listId}`.

None of this cares whether the string is a real ClickUp list ID. `ClickUpMonitor`'s own
pollers additionally filter on `p.UsesClickUp` (`TaskSource != "jengowork"`), so a project
whose `ListId` is *not* a real ClickUp ID is still safely skipped by ClickUp polling as long
as `TaskSource` is set correctly.

## Implication

When a project's board lives on JengoWork instead of ClickUp (`TaskSource == "jengowork"`,
board auto-created via `JengoWorkMonitor.CreateBoardAsync`), reuse the JengoWork board's own
id as `ListId` too. This lets a JengoWork-only project exist with no ClickUp list at all,
while still being addressable through every existing `{listId}`-keyed route without any of
them needing to branch on task source.

Do not treat `ListId` being blank as acceptable "no primary key yet" — `AddProject`'s
`IsKnownProject` check would let a second blank-`ListId` project collide/be rejected, and
every keyed route would break for it.

## Where this was applied

`Program.cs` `POST /api/projects`, JengoWork branch: after
`jengoWork.CreateBoardAsync(project.Name)` returns a board id, that id is written to both
`project.JengoWorkListId` and (if `project.ListId` is still blank) `project.ListId`.

## Connections

- [[todo-task-files-to-change-already-exist-pre-dating-task]] — same family of "read the
  existing convention before assuming a field/file means what its name suggests" carefulness.
