---
title: TaskManager/JengoWork collapsible sidebar + nested folders — verified via curl-only tree-mutation test
source: task 869efqmjq (ClickUp, "Verify: collapsible sidebar with nested project folders")
type: reference
date_integrated: 2026-08-08
tags: [taskmanager, jengowork, verification, api-testing, no-browser-tool, a client project]
relevance_to_jengo: TaskManager (JengoWork) is a second orchestration work-source alongside ClickUp. This confirms its folder/board tree feature is correct in production and documents a reusable technique for verifying tree-mutation UI (nest/move/delete-reparent) without a browser tool.
---

# TaskManager/JengoWork — sidebar folder tree verified end-to-end

## What was verified

Task 869efqmjq asked to verify a just-deployed feature: a collapsible sidebar with
arbitrarily-nested project folders (create subfolder, move a board into it via the row
menu, collapse sidebar + reload persists, deleting a folder re-parents its contents).
See [[taskmanager-jengowork-production-verification-869efqmgp]] for the base app's infra
verification (auth, deploy, agent API key) done the same day — this doc covers the
folder-tree feature specifically, built on top of that.

## Technique: curl-only tree-mutation test against production

No browser tool was available in this session (same recurring gap as the sibling infra
doc). Rather than settling for a static code read, the tree behavior was verified with
real, disposable data directly against the production API using the agent key
(see vault):

1. Read the deployed frontend bundle (`GET /assets/index-*.js`, plain curl) to recover
   the exact REST contract before guessing at it: `POST /api/folders {name,
   parentFolderId}`, `PUT /api/folders/{id} {name, parentFolderId}`, `DELETE
   /api/folders/{id}`, `POST /api/boards {name, description, folderId}`, `PUT
   /api/boards/{id} {name, description, folderId}`. The "move to folder" row-menu
   action a human would click is just `updateBoard(id, name, undefined, newFolderId)`
   — nothing browser-only about exercising it.
2. Created a disposable root folder A, a subfolder B inside A, and a disposable test
   board X inside B — all via `curl -X POST`.
3. Moved X between folders via `curl -X PUT` (the row-menu equivalent) and re-fetched
   `/api/folders` + `/api/boards` to confirm the new `folderId`/`parentFolderId` stuck.
4. Deleted B (which directly contained X) and confirmed X's `folderId` became A's id
   (moved up one level, not orphaned/deleted) — the exact behavior promised by the
   frontend's own delete-folder confirm dialog text.
5. Deleted A (root, now directly containing X) and confirmed X's `folderId` became
   `null` — re-parenting to root works at the top of the tree too, not just mid-tree.
6. Deleted the test board, leaving the 3 real boards / 2 real folders exactly as found.

This is a reusable pattern for verifying any tree-shaped CRUD UI (nesting, move,
delete-with-reparent) purely over the REST API when no browser tool exists: read the
bundle for the real contract, then run the actual mutation sequence with disposable
data and diff the tree before/after each step, cleaning up afterward.

## What could NOT be verified this way

`localStorage`-backed state (`taskmanager.sidebarCollapsed`,
`taskmanager.expandedFolders`) has no server-side surface at all — curl cannot prove a
value round-trips through a real browser's localStorage across an actual page reload.
The deployed bundle was read directly instead: `useState(() =>
localStorage.getItem(key) === '1')` on mount, `localStorage.setItem(key, ...)` on every
toggle — a standard, unambiguous read/write pattern with no async race or conditional
skip. Treated as strong (not absolute) evidence; routed to `testing` rather than
`feedback` on the same reasoning as the sibling MFA gap — the remaining piece is a
trivial human eyeball, not a functional unknown.

## Connections

- [[taskmanager-jengowork-production-verification-869efqmgp]] — base app infra
  verification (same day, same no-browser-tool ceiling, same agent API key).
- [[tree-ui-icon-prefix-defeats-depth-indentation-1550]] — same feature area, different
  concern: a later purely-visual indentation bug (folder icon prefix eating the depth
  gap) that curl-only verification like this doc's technique structurally cannot catch.
