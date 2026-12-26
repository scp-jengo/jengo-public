---
title: "jengo-live-meeting task 3431: 'generate a full board from a meeting' is a scoped prompt extension, not new infrastructure"
source: JengoWork task 3431 refinement (board 6, jengo-live-meeting)
type: discovery
date_integrated: 2026-09-19
tags: [jengo-live-meeting, board-routing, refinement, taskmanager, clickup-v2]
relevance_to_jengo: prevents over-scoping a plausible-sounding "generate a whole project board" feature request into new-infrastructure work when the infrastructure already exists
---

# jengo-live-meeting task 3431: "generate a full board from a meeting" is a scoped prompt extension

## Core Claims

1. the owner's feature idea ("meeting tool creates a structured board — lanes + initial backlog — for a new project, not just loose task proposals") sounds like it needs new board/lane-creation infrastructure, but it does not.
2. Task 866 (done) already shipped `createJengoWorkBoard()` in jengo-live-meeting's `server.js`, which calls `POST {JENGOWORK_BASE_URL}/api/boards`.
3. TaskManager's `BoardsController.Create` (server-side) automatically provisions the full standard 15-lane swimlane set on every new board — lanes come free, no separate lane-creation call needed.
4. The only real gap is that today, when a meeting triggers the "no existing board fits, propose a new board" path, only ONE flat draft item gets filed onto that new board — the rest of the conversation's scope is discarded.

## Key Concepts

- **`classifyMeetingBoard()` (task 866, `lib/board-routing.js`):** LLM call that either matches an existing JengoWork board or proposes `newBoard: <name>` when nothing fits.
- **`classifyDraftItemBoards()` (task 3049, in `testing`):** extends board classification to per-extracted-item (for mixed-topic meetings), still one batched LLM call, still flat output.
- **`generateDraftItems()` / `DRAFT_EXTRACTION_SYSTEM_PROMPT` (`server.js:1286-1355`):** the actual extraction step — flat `{actionItems, agendaItems}`, no grouping/priority-between-items, no "new project" signal of its own.
- **`fileDraftTask()` (`server.js:1497-1556`):** files one item via `POST /api/v2/list/{listId}/task` — no bulk-create endpoint exists in TaskManager, so N items = N POSTs.

## Key Relations

- newBoard-suggestion (866) IS ALREADY the "no existing project fits" signal — it does not need a separate/new "meeting-type: kickoff" classifier to be built.
- Board creation (866) already implies lane creation (TaskManager server-side default) — a "structured board" ask is really just "seed it with more than one task."
- 3049 (per-item classification for mixed-topic meetings) is a different branch than the new-board case in 3431 — related but not a hard predecessor.

## Architecture / Mechanism

Natural extension point: add a branch to `DRAFT_EXTRACTION_SYSTEM_PROMPT`/`generateDraftItems()` that, when classification's `newBoard` suggestion fires, emits a richer multi-item backlog array instead of the current flat action-item list. Filing still loops `fileDraftTask()` once per generated item (existing single-POST pattern, unchanged).

## Implications for Jengo

When refining a backlog ticket that *sounds* like it needs new platform capability (board creation, lane templates, bulk APIs), always check whether a recently-shipped sibling task already built the capability under a different name before scoping it as "new infrastructure" — this changes the effort estimate substantially (this ticket dropped from an assumed multi-repo/new-API build to a single-repo prompt/orchestration extension).

## Connections to Existing Knowledge

- `taskmanager-board-creation-bypasses-swimlane-template-system-3685.md` — documents that `BoardsController.Create` hardcodes the 15-lane layout (not template-driven), which is exactly what makes lanes "free" for 3431's purposes.
- `jengo-live-meeting-board6-maendeleo-3722-needs-input-zero-footprint.md` and sibling notes — prior zero-footprint tickets on this same board stopped at "flag ambiguity for the owner"; none previously identified that board-creation-with-free-lanes already existed as a reusable building block.

## Actionable Takeaways

- Before writing an effort estimate on any "generate/scaffold a whole X" feature ticket, grep the repo for an existing creation/scaffolding call first (`createXBoard`, `POST /api/boards`, etc.) — the answer is often "already exists, just needs to be fed more/richer input," not "build new."
