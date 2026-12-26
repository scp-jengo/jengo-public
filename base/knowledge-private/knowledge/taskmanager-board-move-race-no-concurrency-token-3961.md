---
name: taskmanager-board-move-race-no-concurrency-token-3961
description: TaskManager WorkItem has no EF Core concurrency token — a cross-board move racing a same-board lane write can silently desync BoardId from SwimlaneId
---

# TaskManager: board-move race can desync WorkItem.BoardId from SwimlaneId

Found during refinement of task 3961 (full audit of every post-creation board/list-membership
write path in TaskManager.Api + jengo-agi — see task 3835/PR #207 for the sibling creation-time
fix this follows the same principle as).

## The pattern

Every board/lane-changing endpoint in `TaskManager.Api` is individually safe — each validates the
target swimlane belongs to the target board, with no client-trusted raw id and no default/fallback
board:
- `WorkItemsController.Move` (:288) — same-board lane change only, never touches BoardId
- `WorkItemsController.MoveToBoard` (:344) — the only endpoint that changes BoardId
- `TasksController.Transition` (:178) — same-board status transition
- `ClickUpV2Controller.UpdateTask` (:396) — status-string lookup scoped `s.BoardId == w.BoardId`

But `WorkItem` (`Models/Entities.cs:310-314`) has no concurrency token (no `RowVersion`, no
`[Timestamp]`, no `IsConcurrencyToken()` column), and `AppDbContext` is registered with the EF
Core default scoped (per-request) lifetime (`Program.cs:27`). Each endpoint's `SaveChangesAsync()`
generates an UPDATE that only includes the columns THAT request's own change tracker actually
reassigned in memory — not the full row.

**Race:** request A (e.g. `Move`, same-board lane change) reads the task while `BoardId=1`.
Request B (`MoveToBoard`) reads it too, then commits first, setting `BoardId=2` +
`SwimlaneId=<board-2-lane>`. A's own UPDATE — issued afterward — only sets
`SwimlaneId`/`Position`/`UpdatedUtc` (it never touched BoardId in memory, since A's snapshot still
matches its original read). The result: `BoardId=2` but `SwimlaneId` pointing at a lane that
belongs to board 1 — an internally inconsistent row. No error anywhere; the task can render on the
wrong board or vanish from both depending on how a given view joins `Swimlane.BoardId`.

## Why this matters generically

This is not a TaskManager-specific mistake so much as a general EF Core trap: **per-request
partial-column UPDATEs are only safe when a single logical operation can only ever touch one
mutable invariant at a time.** The moment TWO endpoints can each independently mutate one half of
a two-column invariant (here: BoardId + SwimlaneId must agree), the default EF Core change-tracking
behavior silently allows them to interleave into an inconsistent state — with no DB constraint or
concurrency check catching it. SQLite has no native rowversion type; the fix pattern here is an
`IsConcurrencyToken()`-configured int/Guid column, manually incremented, since `[Timestamp]` is
SQL-Server-only.

## Reuse

Any TaskManager entity with more than one endpoint able to independently mutate related FK columns
(not just WorkItem/Board/Swimlane) is a candidate for the same audit. Check for: (1) no
concurrency token on the entity, (2) two or more endpoints that read-modify-write a subset of its
columns, (3) an invariant spanning more than one of those columns that no DB constraint enforces.

## Resolution (task 3961, <github-org>/taskmanager PR #165, 2026-09-23)

- `WorkItem.PlacementVersion` (int, `IsConcurrencyToken()`), bumped in `AppDbContext.SaveChanges`
  ONLY when BoardId/SwimlaneId change - not on every edit, so different-field edits by two people
  never conflict. One MVC `ConcurrencyConflictFilter` maps `DbUpdateConcurrencyException` to
  `409 {err, errCode: task_modified_concurrently}` for all four listed endpoints and every other
  WorkItem writer (instead of a try/catch per action, which would leave edit/autofill/delete as 500s).
- **TaskManager runs NO EF migrations.** "Additive migration" = a guarded `TryExec("ALTER TABLE ...
  ADD COLUMN ...")` in `Program.cs`, and it must sit BEFORE the file's first EF LINQ query (a mapped
  column added later kills the boot on an existing DB - production outage 2026-09-03). A test that
  drops the column, reboots on the same file, and checks the row survives proves it (mutation-checked).
- **A 5th placement writer the audit missed:** `TaskCheckService` auto-revert reads the item, does an
  HTTP GET (up to 20 s), then sets `item.SwimlaneId` from a lane looked up via the STALE `item.BoardId`
  - the widest race window of any writer. The token protects it for free; both callers already catch
  per-task exceptions, so a lost race is logged and skipped. Lesson: an "every write path" audit
  must grep for `SwimlaneId =` / `BoardId =` across Services/, not just Controllers/.
- A tracked delete also carries the token, so a delete racing a move gets a 409 (retryable).
- Test technique that made it provable: see [[ef-core-optimistic-concurrency-race-test-savechanges-interceptor]].
