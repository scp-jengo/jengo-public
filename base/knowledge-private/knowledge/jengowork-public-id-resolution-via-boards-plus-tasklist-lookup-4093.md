---
title: Resolving a JengoWork public task/board id to its numeric id with no dedicated endpoint
source: task 4093, jengo-live-meeting (PR #86)
type: pattern
date_integrated: 2026-09-30
tags: [jengowork, taskmanager, public-id, api-composition, jengo-live-meeting]
relevance_to_jengo: reusable technique for any repo that consumes JengoWork's ClickUp-v2-compatible API and needs to resolve a browser-copied task URL
---

# Resolving a JengoWork public task/board id with no dedicated endpoint

## Core claim

JengoWork (`tasks.a client project.com`, backed by the `taskmanager` repo) exposes no
endpoint that resolves an opaque public id (board or task) to its numeric id — every
route that takes a task or board id by path segment is `{id:int}`-constrained
(`ClickUpV2Controller.cs`, `TasksController.cs`, `WorkItemsController.cs`). A request with
a non-numeric segment never matches any of those routes and falls through to the SPA's
own client-side-routing fallback: a real `200 OK`, `Content-Type: text/html`, body =
`index.html`. This is a much more dangerous failure than a 404 — a naive `resp.ok` check
passes, and `resp.json()` on the HTML throws, which a `.catch(() => null)` swallows
silently. Confirmed live: `GET /api/v2/task/<publicId>` returns exactly this shape.

**A working resolution path exists anyway, composing two already-public endpoints, no
new JengoWork-side work required:**

1. `GET /api/boards` (bearer: the same API key already used for board classification
   elsewhere) returns every board's numeric `id` **and** its opaque `publicId`. Match the
   pasted URL's board segment (`/board/<boardPublicId>/task/...`) against `publicId` to
   get the numeric board id.
2. `GET /api/v2/list/<numericBoardId>/task?page=N` (the same ClickUp-v2 task-list route
   already used elsewhere in jengo-live-meeting for Suggested Tasks, paginated at a fixed
   100/page) returns every task's numeric `id` **and** its browsable `url`, shaped
   `{baseUrl}/board/{boardPublicId}/task/{taskPublicId}`. Match the URL's `/task/<...>`
   suffix against the pasted task public id to get the numeric task id.

This needs at most `1 + JENGOWORK_TASK_MAX_PAGES` HTTP calls (one for the board list, then
walking the target board's own task pages) — for board 6 ("Jengo Meet", 169 tasks at the
time of writing) this resolves in exactly 2 calls, well within a single page.

## Key relations

- A native (non-ClickUp-v2) JengoWork endpoint, `GET /api/tasks?boardIds=<id>&pageSize=500`
  (`TasksController.cs`), returns `publicId` and `boardPublicId` as **direct fields** on
  each row instead of embedding them in a `url` string — a cleaner shape for a NEW
  integration, but jengo-live-meeting already exclusively speaks the ClickUp-v2 shape
  (`/api/v2/list/.../task`, `/api/v2/task/.../comment`, etc.), so composing the two
  ClickUp-v2 routes above keeps one consistent API surface rather than mixing two.
- This is the SAME `/api/boards` call `fetchJengoWorkBoards()` already makes for board
  classification — the only change needed there was to stop stripping `publicId` out of
  the mapped board objects (`.map(b => ({id, name}))` → `.map(b => ({id, name,
  publicId}))`), which is a free, backward-compatible addition for every existing consumer.

## Detection method for future reviewers

Before trusting ANY "resolve public id → numeric id" fix against a ClickUp-v2-shaped API
(this one or a sibling instance), verify the target route's actual response for a
non-numeric id LIVE — `curl` it — rather than trusting `resp.ok`/`resp.status` reasoning
in the diff. A `200` with `Content-Type: text/html` for what should be a JSON API route is
the SPA-routing-fallback signature; a `.catch(() => null)` on the following `.json()` call
makes this failure mode completely invisible in logs and in a superficial code read.

## Generalized lesson

"Does the API expose endpoint X?" is the wrong question when the goal is achievable by
composing two endpoints that already exist and are already in use elsewhere in the same
codebase. Before concluding a task has "a JengoWork-side dependency" (per this task's own
explicit contingency: *"If JengoWork has no public-id lookup endpoint, say so ... and
request one on the JengoWork side"*), search the consuming repo's own codebase for any
existing call that already returns BOTH a numeric id and something derived from the public
id (a `url` field, a dedicated `publicId` field) for the same entity — that pairing is
usually enough to build the resolution client-side, without a new server endpoint or a
cross-repo dependency at all.

## Connections

- [[jengo-live-meeting-4093-fix-calls-endpoint-its-own-task-already-proved-broken]] — the
  review that diagnosed the no-op fix and live-verified the HTML-fallback response shape;
  this doc supplies the fix direction that review's own generalized lesson called for.
- Task-suggestions' existing `fetchBoardTaskList()` (task 3678) already established the
  same "paginate `/api/v2/list/:id/task` at 100/page, up to `JENGOWORK_TASK_MAX_PAGES`"
  convention this fix reuses rather than reinventing.
