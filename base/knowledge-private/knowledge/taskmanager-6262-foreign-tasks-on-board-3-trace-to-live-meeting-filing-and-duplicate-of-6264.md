---
title: Foreign tasks on board 3 (JengoWork) trace to live-meeting filing; 6262 is a duplicate of 6264
source: TaskManager task 6262 prioritize pass (2026-10-22), live meeting V14X8E
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, board-3, live-meeting, duplicate-ticket, prioritize-lane, search_tasks]
relevance_to_jengo: Where non-TaskManager tasks on board 3 come from, which ticket owns the investigation, and two tool gotchas hit while triaging
---

# Foreign tasks on board 3 trace to live-meeting filing

## Core claims
1. the owner noticed unrelated tasks on board 3 ("Jengo Work (Task Manager)") during the 2026-10-22 live meeting V14X8E and dictated a task to investigate. The meeting tool filed it as the detailed ticket 6264 (examples, Done-when); a raw truncated twin, 6262 ("items for other boards appear on jengo w..."), was created about one minute earlier by the same account. 6264 is the canonical one; 6262 is a strict subset.
2. The two named examples (6043 SSD install, 6055 a client credentials wait) were created 2026-10-20 straight into `draft` by the the owner account, and their descriptions cite meetings Y5AEYS and S2NHMU. They came from live-meeting action-item filing, not from a handler move or a lane transition.
3. The live meeting server (`<jengo-root>-live-meeting\server.js`) files each accepted proposal to the board its LLM classifier picked per item (`itemBoards`, `item.targetBoard || store.targetBoard`), falling back to `defaultBoardId` (6 in `C:\meeting\settings.json`). Board 3's description is "The task manager itself", so a meeting about TaskManager work plausibly pulls unrelated items onto it. Not yet proven: the classifier output for Y5AEYS / S2NHMU was not inspected.
4. No board-3 default exists in TaskManager (origin/develop): `RepoWatchService` files on the watch's own board, `TransitionFireRetryBackgroundService` alerts go to `TransitionEvents:AlertBoardId` (board 28 in prod), `ClickUpV2Controller` create uses the list id in the URL. Unchecked: jengo-agi `CapabilityGaps` filer (fallback board `CapabilityGaps:FallbackBoardId`, default 1) and agents calling `create_task` with board_id 3.

## Gotchas hit while triaging
- `mcp search_tasks keyword=` is a client-side filter applied per page of 25; on a 678-task board it returned `[]` for "SSD" and "SMTP" even though both tasks exist. Use the `statuses` filter (e.g. `["acceptance"]`) and read the list instead.
- A handler session whose activity log has no `dispatched` event has no usable sh- id; the prompt's `auto-<task>-<hex>` correlation id was not tried. `invoke_action ask_input` with `comment` satisfies the `input_summary` gate and moves the lane in one call (the comment must lead with `**What I need from you:**`). The server then adds a "[HUMAN-INPUT] nobody is assigned" system comment because the agent was unassigned by the move.

## Routing used
Scores set (V13/E8/U5/IC80) only to keep the estimate on record, then moved to `prioritize input` asking the owner to confirm the duplicate; leads were posted on 6264, the ticket to keep.

## Connections
- `knowledge/jengowork-6088-meeting-draft-duplicate-of-refined-sibling-6029-pointer-description-ask-close-handler-outcome-transition-is-object.md` (same class: meeting-sourced duplicate drafts)
- `knowledge/taskmanager-board3-backlogs-stall-exhausted-no-capacity-outside-busy-window-and-dispatched-runs-never-complete-6258.md` (the foreign tasks also burn handler runs on board 3)

## Actionable takeaways
- Whoever refines 6264: start with the classifier output for meetings Y5AEYS and S2NHMU (`/api/jengowork-boards`, `classifyMeetingBoard`, per-item `targetBoard`), then the jengo-agi capability-gap filer.
- Before scoring a meeting-sourced ticket, search the board's draft / prioritize lanes by `statuses` for a near-simultaneous sibling.
