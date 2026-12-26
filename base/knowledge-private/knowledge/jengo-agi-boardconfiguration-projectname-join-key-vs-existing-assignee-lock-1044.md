---
title: jengo-agi's existing "assignee" field is a self-dispatch lock, not developer ownership - and BoardConfiguration.GetBoardName is the ready-made join key for the new ownership routing
source: task 1044 refinement ([dev-identities] Auto-assign tasks to their owning developer), board 1, Jengo AGI
type: pattern
date_integrated: 2026-08-30
tags: [jengo-agi, dev-identities, board-configuration, assignee, refinement]
relevance_to_jengo: prevents conflating two unrelated "assignee"-shaped concepts when implementing the dev-identities routing cluster (1043-1046)
---

## What happened

Refining task 1044 ("Auto-assign tasks to their owning developer, never by quota") required
finding where a task's project/board resolves to a name, and whether any "ownership" or
"developer" concept already exists in `jengo-agi`. Two things worth recording:

1. **`BoardConfiguration.GetBoardName(listId)`** (`Services/BoardConfiguration.cs`) already
   resolves a ClickUp/JengoWork `ListId` to a human project name string (e.g. `"Jengo AGI"`,
   `"a client Insights"`) and is already used this way in `ClickUpMonitor.cs`,
   `OrchestrationService.cs`, and `TrayApplicationContext.cs`. This is the ready-made join key
   for matching a task to a Developer's `{project, ownership area/skill}` entries (task 1043) -
   no need to re-derive project identity from task content or board IDs.

2. **The existing `task.Assignees` field is already a live concept, but an unrelated one.**
   `OrchestrationService`'s dispatch loop (~1020-1088) and `ClickUpMonitor`/`JengoWorkMonitor`'s
   `AddSelfAssigneeAsync`/`RemoveSelfAssigneeAsync` use the ClickUp/JengoWork `assignees` field
   purely as a session-lifetime self-lock: Jengo assigns itself to a task while working it, and
   any assignee other than Jengo's own user ID causes the dispatch loop to skip the task
   entirely (treated as human-owned, not for automated execution). This has nothing to do with
   "which developer owns this area of the codebase" - it is a mutex, not an ownership map.
   `grep -rn "assignee" Services/ Program.cs` in `jengo-agi` turns up zero references to any
   developer-ownership concept; none exists yet (`DeveloperRegistryService`/`Developer` type
   absent as of this refinement, consistent with 1043 being only `refined`, not implemented).

## Why this matters

Implementing 1044 (or any sibling in the dev-identities cluster) risks accidentally reusing or
extending the existing `assignees` self-lock field to also carry developer-ownership meaning -
that would conflate "Jengo is currently working this task" with "this developer owns this
area," breaking the self-lock semantics the dispatch loop already depends on. The new
ownership-routing/assignment data (from 1043's Developer entity) needs its own field/store, not
a repurposing of `assignees`.

## Reuse

When implementing or reviewing 1043-1046: use `BoardConfiguration.GetBoardName` as the project
join key without hesitation, and keep any new "owning developer" data structurally separate
from the existing `task.Assignees`/self-lock mechanism in `OrchestrationService.cs`,
`ClickUpMonitor.cs`, and `JengoWorkMonitor.cs`.

## Connections to Existing Knowledge

- [[jengo-agi-dev-identities-cluster-design-doc-missing-1043]] - confirms the cited DESIGN.md is
  absent across the whole cluster; this doc adds the assignee/join-key detail on top.
- [[jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045]] - the transport half
  (node enroll/heartbeat/command) is separately confirmed already live; this doc's finding is
  about the *dispatch-loop* assignee field, a third distinct piece of existing infrastructure
  in the same cluster's blast radius.
