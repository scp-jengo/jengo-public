# TaskManager 6022 - Approve/Reject buttons "hard to find": duplicate of 5996, NHA card shows only "Decide" (triaged V5/E3/U5/IC70)

Date: 2026-10-20. Board 3 (Jengo Work), prioritize lane, dispatched under the TODO template while live status was `prioritize backlog` -> treated as score-first triage (no worktree, no PR, no code).

## What the ticket is
Ticket text: "Approval and rejection buttons should be clearly visible on tasks that are pending approval. Currently hard to find." (meeting A8NAKO, 07:43:22). It is a vague paraphrase of the same quote that produced task 5996 ("Fix: tasks requiring approval must show explicit Approve and Reject buttons", already scored V8/E5/U8/IC72, plan backlog, comment 30154 covers the task-detail `LaneAwareTaskHeader` on input lanes). Same meeting also produced 5998 (acceptance "Changes" -> "Reject" label) and 6001 (approval screen scrollbar / server name).

## The one distinct surface found (read on origin/develop 28aa8a2a, nothing run)
`frontend/src/HumanAttentionView.tsx` card actions: the `decision` kind and the generic `approval` kind render a single primary "Decide" button (`humanView.actionDecide`); Approve/Reject exist only on `hold`, `quote` (Approve quote / Re-quote) and `acceptance` (Accept / Changes) cards. That is literally the owner's "over here it says decide, and I want to see buttons approve and reject". `LaneAwareTaskHeader.tsx` (task 5419) already shows Approve/Not OK for `human-approval` lanes, so the detail view is fine for those; the gap is input lanes (5996) plus the NHA card (this ticket).

## Decision
- Scored V5/E3/U5/IC70 (scale values; E3 is the add-on cost on top of 5996), comment 30228 led with the one-line ask, then ONE PUT carried scores + `status: "prioritize input"` (200, no gate error), then `assignees.add [1]` (the owner). The server posted its `[HUMAN-INPUT] ... nobody is assigned` notice (30230) in between, as in the 5991 precedent.
- Ask to the owner: confirm 6022 duplicates 5996 so it can be marked obsolete (agents cannot). If yes, 5996 refinement takes the NHA-card surface as an extra item; if no, re-score for what differs.
- Open sub-question shared with 5996: what Reject does on a decision/approval card (target lane, comment required).

## Reusable bits
- A meeting yields several near-duplicate tickets that paraphrase the same quote; compare against sibling tickets from the same meeting code (GET each id) before scoring, and diff the surfaces: the sibling's analysis covered one render path, the duplicate pointed at a second one.
- Order that worked for a blocked prioritize ticket: comment (ask first) -> single PUT with scores + status -> assign a human. Writing scores alone would have auto-advanced the task to schedule backlog.
- Related: taskmanager-5999 (same meeting), 5991 (duplicate-triplet merge question), `feedback-meeting-sourced-ticket-read-transcript-before-scoring` (memory).
