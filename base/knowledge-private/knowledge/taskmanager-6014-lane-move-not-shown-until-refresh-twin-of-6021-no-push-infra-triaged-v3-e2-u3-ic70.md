---
title: TaskManager 6014 - lane move not shown until refresh is a twin of 6021; the product has no push channel
source: TaskManager task 6014 (board 3), meeting A8NAKO 2026-10-20, read-only code check on origin/develop 28aa8a2a
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, board, drag-and-drop, realtime, duplicate-ticket, prioritize-lane]
relevance_to_jengo: refinement of the ready-lane refresh fix needs to know what is and is not already in the product before anyone promises "real-time"
---

# Lane move not shown until refresh (6014) - twin of 6021

**What happened.** 6014 ("board does not update in real-time after task lane move") arrived as `draft ready -> prioritize backlog` under the TODO template. The board title scan (`GET /api/v2/list/3/task?include_closed=true`, regex on refresh/real time/stale) found 6021 ("Board: ready lane does not update in real time after task move"): same meeting, same the owner quote, already triaged V3/E2/U3/IC82 and already decided NOW by the schedule handler. 6014 is that report again, with one extra phrase in its Expected section: "optimistic UI update or WebSocket/SSE push".

**Code facts (origin/develop 28aa8a2a).**
- `frontend/src/BoardView.tsx` `onDragEnd` sets an optimistic copy (`setItems(... swimlaneId: targetLaneId ...)`) and calls `moveWithAck`; `reload()` runs only in the `catch` branch (and in the gate-retry callbacks). The bulk path `moveSelectedToLane` behaves the same. So a drop onto a ready lane, where the server immediately hops the card on to the next phase's backlog, leaves the card drawn in the ready lane until a manual refresh. Task-detail dropdown, workflow-action zones and quick-add already `reload()`.
- The product has NO push channel: no SignalR hub, no SSE, no WebSocket in `TaskManager.Api` or `frontend/src` (the only hits are the unrelated MCP proxy). Real-time today means polling: HumanAttentionView 30 s, ApprovalsView 15 s, RoutingInbox, TaskDetailPanel lane check. The board view itself does not poll.

**Consequence for sizing.** The narrow fix (reload after a successful drag, single and bulk, plus tests) is Effort 2. "True real-time" for moves by other people and agents is either board polling (about Effort 3, matches the existing pattern) or a new push channel (about Effort 8, new infrastructure). A ticket that says "WebSocket/SSE push" is asking for the second without knowing it does not exist yet.

**What I did.** Scored 6014 for the narrow fix (V3/E2/U3/IC70, values already on the 1,2,3,5,8,13 scale), posted the ask-first comment with a close-as-duplicate recommendation and the A/B choice (close vs keep for polling/push), moved it to `prioritize input` and assigned the owner. Same twin convention as 6015/6016/6019. No handler run behind the `auto-6014-...` correlation id (`handler-runs` = `[]`).

**How to apply.** When a TaskManager ticket says "real-time" or "push", check the infrastructure first: it is polling only. When a prioritize dispatch arrives for a meeting-sourced bug, run the board title scan before reading the transcript; this session found the twin in the first scan.

Related: `taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989.md`, `jengowork-status-put-needs-comment-first-gate-comment-5896` (comment first, then status PUT).
