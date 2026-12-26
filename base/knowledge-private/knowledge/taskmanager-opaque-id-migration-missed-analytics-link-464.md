---
title: Opaque-ID URL migration missed the Analytics drill-down link + a stale build-clean claim
source: JengoWork task 464 (taskmanager, "Replace sequential board/task IDs with short unguessable IDs"), review session
type: discovery
date_integrated: 2026-09-01
tags: [taskmanager, security, url-guessing, review, ef-core, analytics, false-build-claim]
relevance_to_jengo: any task that migrates a sequential/guessable identifier to an opaque one needs a full-repo sweep for every place that BUILDS a URL/link from the old identifier, not just the routes/DTOs the task's own technical notes name — a reporting/analytics view is a recurring blind spot because it reads from a separate, denormalized data source (an activity log) rather than the live entity.
---

# Opaque-ID URL migration missed the Analytics drill-down link + a stale build-clean claim

## Core Claims

1. PR #3 (task 464) correctly replaced every board/task URL-construction site the task's own
   technical notes named (`App.tsx`'s route parser, `BoardView.tsx`'s URL-sync effect,
   `TaskEditor.tsx`'s Copy-link button, `ClickUpV2Controller.TaskShape`'s `url` field) with the
   new opaque `PublicId`, backed by solid tests (`PublicIdApiTests.cs`: generated+unique,
   lookup-by-PublicId, ClickUp-v2 url-opaque-but-id-numeric, legacy-numeric-URL-still-resolves).
2. It missed `AnalyticsView.tsx`'s drill-down table (`<a href={/board/${r.boardId}/task/${r.workItemId}}>`),
   fed by `AnalyticsController.Member`'s projection of `ActivityLog.WorkItemId`/`BoardId` — a
   plain sequential int with no PublicId at all. This directly re-exposed the exact guessable
   URL the task exists to remove, on a real, currently-reachable page.
3. Root cause of the miss: `ActivityLog` is a DENORMALIZED reporting table (it snapshots
   `WorkItemTitle`/`BoardName` as of the moment of the mutation, specifically so history
   survives a later rename/delete of the underlying board/task) with its own `WorkItemId`/
   `BoardId` int columns — it is not read through `WorkItemsController`'s/`BoardsController`'s
   shared DTO mapping helper (`ToDto`) that every other call site funnels through, so adding
   `PublicId` to that one shared helper (which the PR correctly did) never reaches this
   independent projection at all.
4. Separately, and independently: `AGENT_PROGRESS.md`'s own round-2 entry claimed `tsc -b &&
   vite build` was clean — it was not. `Sidebar.test.tsx`'s `BOARD` test fixture was missing
   the newly-required `publicId` field, so the real `npm run build` failed with `TS2741:
   Property 'publicId' is missing`. This had already survived two independent prior
   verification passes (the original implementer's, and an earlier independent re-verification
   comment) before this review session caught it by actually re-running the build rather than
   trusting the claim.

## Key Concepts

- **Reporting/audit tables that denormalize identifiers are a structurally distinct data path
  from the live entity's own DTO mapping** — a fix applied to the shared `ToDto`/mapping helper
  for the live entity does not propagate to a table that stores its own independent snapshot of
  those same identifiers, even when both ultimately point at the same underlying row.
- **A `PublicId` on the live `Board`/`WorkItem` row is always resolvable for a still-existing
  entity via a cheap `LEFT JOIN`/subquery keyed on the denormalized int id** — the fix does not
  require denormalizing `PublicId` itself into the reporting table, since the join is only ever
  a single indexed PK lookup per row, matching the pattern `ClickUpV2Controller.BoardPublicIdAsync`
  already established in the same PR for a different call site.
- A `LEFT JOIN`-style resolution must tolerate the underlying row having been deleted since the
  log entry was written (that's the whole reason the reporting table denormalizes the title/name
  in the first place) — the fix returns `null` for a deleted entity's PublicId, and the frontend
  falls back to rendering plain (non-linked) text rather than either a broken link or a
  sequential-id link.

## Architecture / Mechanism

```
Live path (fixed by PR #3):
  Board.PublicId --> BoardsController.ToDto / ClickUpV2Controller.BoardPublicIdAsync --> URL

Reporting path (missed by PR #3, fixed in review):
  ActivityLog.BoardId (int, denormalized) --> AnalyticsController.Member's raw projection
    --> AnalyticsView.tsx's <a href={`/board/${r.boardId}/task/${r.workItemId}`}>
        ^ built straight from the denormalized int, no PublicId anywhere on this path

Fix: AnalyticsController.Member's projection adds
  WorkItemPublicId = _db.WorkItems.Where(w => w.Id == a.WorkItemId).Select(w => w.PublicId).FirstOrDefault()
  BoardPublicId    = _db.Boards.Where(b => b.Id == a.BoardId).Select(b => b.PublicId).FirstOrDefault()
(nullable — null when the underlying row was since deleted), and the frontend renders a link
only when both are present, plain text otherwise.
```

## Implications for Jengo

- **When reviewing (or implementing) any "replace a sequential/guessable identifier with an
  opaque one" task, do not trust the task's own named call sites as exhaustive.** Grep the
  WHOLE repo (frontend AND backend) for the URL-building pattern (`/board/${`, `/{boardId}/task/`,
  string-concatenated route segments) after the diff — a reporting/analytics/audit view fed by
  a denormalized log table is a structurally distinct, easy-to-miss path from the live entity's
  own DTOs, precisely because it was BUILT to survive the live entity's own lifecycle (renames,
  deletes) and therefore deliberately does NOT read through the same mapping helper the rest of
  the migration touches.
- **A build-clean/test-pass claim in `AGENT_PROGRESS.md` or a ClickUp comment is a claim to
  re-derive, not inherit — even after it has already survived one or more independent
  "re-verified from scratch" passes.** This is the second confirmed instance on this exact PR
  (two prior sessions both claimed `tsc -b && vite build clean`; neither actually caught the
  missing `publicId` field in a test fixture). Always re-run the real build command yourself
  before merging, not `tsc --noEmit` alone (see the existing
  `tsc-noemit-root-project-references-silent-noop` gotcha for the sibling failure mode where the
  WRONG command silently no-ops) — this repo's own `frontend/tsconfig.json` has the
  `"files": []` + `"references"` shape that makes a bare `tsc --noEmit` a silent no-op, so
  `npm run build` (`tsc -b && vite build`) is the only command that actually exercises this.
- **A gap like this is proportionate to fix in-review rather than bounce back to `todo`** when
  it is (a) squarely within the task's own explicit, unambiguous acceptance criteria (not an
  orthogonal follow-up), (b) mechanically small (a controller projection + a frontend interface
  + a conditional render), and (c) the task has already bounced through several review rounds
  for unrelated reasons (here: a broken JengoWork evidence-gate bug, not code quality) — bouncing
  a fourth time for a two-file gap would have cost another full round-trip for no real benefit.
  Fixed directly, verified live (`dotnet build`/`dotnet test` 73/73/`npm run build`/`vitest` 7/7
  all clean), pushed to the PR branch, then merged.

## Connections to Existing Knowledge

- `ef-core-nonnullable-string-drops-null-check-query-translation-464.md` — the implementer's own
  documented EF Core gotcha from the SAME PR (the backfill's `== null` check silently dropped).
  That finding and this one are independent bugs in the same feature; both are now fixed on
  `develop`.
- `tsc-noemit-root-project-references-silent-noop` pattern (a client-platform, PR #895) — same
  root shape (a `"files": []` + `"references"` root `tsconfig.json` making a bare `tsc --noEmit`
  a no-op), confirmed here to also apply to taskmanager's frontend.
- The review protocol's own `TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT` and
  `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND` checks are the generic shape of finding #2 above; this
  doc is the concrete taskmanager instance for the URL-opacity/security feature class
  specifically (worth checking again on any future "make an id/URL non-guessable" task on any
  repo).

## Actionable Takeaways

- On any "migrate identifier to opaque form" task, grep the whole repo (not just files the task
  names) for the OLD identifier used inside a URL-building expression, in every language present
  (frontend JS/TS template literals, backend string interpolation), after the diff — pay specific
  attention to reporting/analytics/audit-log views, which are architecturally likely to bypass
  the live entity's shared DTO/mapping helper the rest of the migration touches.
- Always re-run the actual `npm run build`/equivalent yourself before merging a frontend PR,
  regardless of how many prior sessions already claimed it was clean.
