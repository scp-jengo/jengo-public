---
title: Task 5982 (DoR/DoD editable in Jengo Knowledge, linked from board) - machinery exists, only discoverability is missing; scheduled soon V8/E5/U5/IC72
source: JengoWork task 5982 (Schedule-phase handler run, 2026-10-20)
type: triage
date_integrated: 2026-10-20
tags: [jengowork, taskmanager, definition-of-ready, definition-of-done, jengo-knowledge, board-header, scheduling]
relevance_to_jengo: whoever executes 5982 (or 5446) should start from what already exists instead of building the documents again
---

# 5982: what already exists on develop

- `TaskManager.Api/Services/KnowledgeDocumentWriter.cs` writes `definition-of-ready.md` and `definition-of-done.md` into a board Knowledge project (constants `DorFileName` / `DodFileName`); the board reads them back through a 60 s polling cache. Built by the task that stores each board DoR/DoD in JengoKnowledge.
- `frontend/src/BoardView.tsx` (board sub-header, around the title row): the only Knowledge entry point is ONE unlabeled `ExternalLink` icon (class `board-knowledge-link`, title "Open knowledge project") that opens the project root `<internal-url><slug>`. Admins without a project get a create button. Nothing in the attention view, task panel or sprint view links to Knowledge.
- Board 3 still holds DoR/DoD only as DB rows (no backfill); on a linked board, editing the lane-settings DoR/DoD editor changes rows that are no longer the source, so the edit silently does nothing.

# Scope as it grew during the 2026-10-20 meeting (A8NAKO)
1. Surface and make editable the existing DoR/DoD (deep link per document, DoD document must exist).
2. the owner later added the principle "Jengo Knowledge is our information source": every board needs a directly accessible, visible Knowledge link inside JengoWork (boards, tasks, headers), so a labeled link in more places than the one icon.
Open choice: deep link plus edit in Knowledge (recommended, ~effort 5) vs inline editing in JengoWork (~effort 13). Unverified: whether board 3 Knowledge project already holds the two documents (no Knowledge admin key on the dev host).

# Siblings
- Board creation DoD/DoR prompt + Knowledge cache with auto-invalidation (board 3, lane soon, V5/E3/U5) touches the same Knowledge/board code - schedule together.
- Standardize DoR, DoD and review-agent evidence across every active board (someday, V8/E13/U5) is the content side, no dependency.

# Scheduling decision
Soon, not now: urgency 5, open design choice, IC 72, sibling already in soon. Lane load that day: soon 11, someday 18, schedule ready 0. Handler outcome posted as a comment only because of the missing correlation id (see `jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md`); the move to soon still needs a human.
