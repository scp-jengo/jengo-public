---
title: TaskManager 5395 - removing the per-task AI chat panel is wider than the ticket lists (controller also hosts Start Jengo dispatch, shared test factory, 3 CSS blocks) and 5023 already mitigates small screens
source: JengoWork task 5395 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, jengowork, prioritization-lane, triage, task-chat-panel, removal-scope, task-476, task-3033, task-5023]
relevance_to_jengo: whoever refines or implements 5395 needs the verified removal map and the traps without re-deriving it
---

# TaskManager 5395 - chat panel removal map (origin/develop 0703fe8, 2026-10-13)

## Triage outcome
Scored V3 / E5 / U2 / IC80 and moved `prioritization backlog` -> `prioritized` in one PUT (200, no gate). No worktree, PR or AGENT_PROGRESS entry: there was no commit to make. Same dispatch-label trap as 5388, 5383 and 5466: the live status beat the "TODO" label.

## Why value and urgency are low
- Task 5023 (small screens, now in `testing`) already auto-collapses the chat under 1400px (`CHAT_AUTO_COLLAPSE_BELOW`), floats it over the detail under 1100px, and `display:none`s it on phones. The ticket's "eats horizontal space on small screens" is mostly handled.
- On wide screens `.task-editor-detail-inner` is capped at `max-width: 760px`, so freed width becomes margin. The acceptance criterion "the task detail now uses the freed width" is only literally true if that cap changes (related open PR #202, 4349/4352 full-width detail).

## What the ticket's scope list misses (why effort is 5, not 3)
1. `TaskChatController` is NOT chat-only. It also hosts `POST /api/tasks/{id}/dispatch` and `GET /api/tasks/{id}/run-status` (Start Jengo now, tasks 888/4371) used by `StartJengoModal`. Delete only the two `/chat` actions + the `BuildToolExecutor` tools; keep the controller (rename optional). Open PR #173 (4127) edits the same controller and `TaskChatApiTests.cs`.
2. `TaskAiChatService` stays: `AutoFillEstimator` and `SprintLifecycleService` call it (AiChat:* config).
3. `TaskChatApiTests.cs` defines `TaskChatTestFactory`, also used by `WorklogAgentRunApiTests` (dispatch tests). Extract the factory and the dispatch tests before deleting the chat tests.
4. Chat CSS is in three places in `App.css`: the base block (~1360-1376, incl. `.task-chat-panel`), a phone rule (~1541) and the 1100px float rule (~5731).
5. Also referenced: `api.ts` (`taskChat`, `sendTaskChat`, `TaskChatMessage`), `BoardView.editorLane.test.tsx` mock, `taskEditor.expandAiChat/collapseAiChat` i18n keys, `docs/mcp-parity.md` row 32 (the "zero grep hits for /api/tasks/*/chat" criterion needs it edited), ~10 collapse tests in `TaskEditor.test.tsx`, and the `CHAT_COLLAPSE_KEY` localStorage constant.
6. Nothing outside the frontend calls `/chat` (jengo-agi and jengo-mcp grepped clean; mcp-parity lists it as deliberately excluded).

## Open decision (non-blocking, default stated)
`TaskChatMessages` is a raw-SQL `CREATE TABLE IF NOT EXISTS` in `Program.cs` (no EF migrations). Default: remove the entity/DbSet and the CREATE TABLE, never DROP; existing rows orphan harmlessly. Dropping stored conversations is the destructive option and needs a human yes.

## Reusable
1. A "remove feature X" ticket whose backend controller was named after X may also host unrelated routes from later tickets; read the whole controller's route list before scoping a delete.
2. A shared test factory declared inside the test file being deleted is the usual hidden dependency; grep the factory name across the test project first.
3. When an earlier ticket in the same area already shipped mitigations (5023), score the REMAINING benefit, not the original complaint.

## Links
- taskmanager-5466-prioritized-entry-fence-draft-someday-bypass-premise-true-draft-has-no-step-pr327-conflicting.md (triage pattern, dispatch-label trap)
- taskmanager-5388-v2-status-route-already-returns-403-422-the-200-claim-is-a-stale-prompt-note-and-a-hidden-status-code.md
