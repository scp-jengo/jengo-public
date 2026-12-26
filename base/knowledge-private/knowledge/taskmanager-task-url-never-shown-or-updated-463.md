---
title: TaskManager (JengoWork) never shows or updates a task's URL when opened in-app
source: JengoWork task 463 refinement, 2026-08-18
type: discovery
date_integrated: 2026-08-18
tags: [taskmanager, jengowork, spa-routing, deep-link, ux-gap]
relevance_to_jengo: taskmanager is a repo Jengo built and self-hosts; this is a structural
  gap in Jengo's own tooling, not a client bug
---

# TaskManager: deep-link route exists but is never written back on in-app navigation

## Core Claim

`<github-org>/taskmanager`'s frontend (`frontend/src/App.tsx`) already **parses**
`/board/{boardId}/task/{taskId}` on page load (`parseRoute()` → `initialTaskId` →
`BoardView.tsx` opens that task once items load) — so a hand-typed or pasted deep
link works. But nothing in the normal in-app flow ever **writes** that URL back:
`BoardView.tsx`'s `setOpenItemId` (used by card clicks, `TaskEditor`'s Previous/Next,
close) never calls `history.pushState`/`replaceState`. Result: opening a task from
inside the app leaves the address bar unchanged, so there is no way to see, copy, or
bookmark a link to the specific task you're looking at. `TaskEditor.tsx`'s header
(lane name, progress counter, Previous/Next/Close) also has zero URL/copy-link
affordance.

## Pattern (general, not just this repo)

A route is "supported" in two independent directions in an SPA — **read** (deep
link → app state on load) and **write** (app state → address bar during
navigation). Building the read direction first (because it's needed for
bookmarks/deploys/sharing to even resolve) is common, and it's easy to stop there
and assume the feature is done, since every existing manual test only ever loads
the URL fresh. The gap only shows up when someone tries to *get* a link while
already inside the app — exactly what task 463 reported ("i dont see the url for
the task").

## Implications for Jengo

- When refining/reviewing any "can't find/share/bookmark a link to X" complaint in
  an in-house SPA, check both directions of the route explicitly — grep for where
  the id-bearing state is *set* (e.g. `setOpenItemId`) versus where the URL is
  *parsed* (e.g. `parseRoute`). A repo can have full read-side support and zero
  write-side support with no error anywhere, which is exactly what happened here.
- The task's own API response already carries a ready-made `url` field
  (`GET /api/v2/task/{id}` → `"url": "<internal-url>{boardId}/task/{taskId}"`),
  so the fix doesn't need to invent a URL format — it needs to push the existing
  one to `history` and expose a copy affordance in the header.

## Connections to Existing Knowledge

- `jengo-registry-machine/projects/PROJECT_MASTER_MAP.md` "TaskManager (aka
  JengoWork)" section — repo/deploy facts, no PR workflow (commits go straight to
  `main`).

## Actionable Takeaway

Refined task 463 with this exact grounding (Problem/Solution/Done-when naming the
missing `history.pushState` call and the missing copy-link button) so the TODO
implementer doesn't have to re-diagnose it.
