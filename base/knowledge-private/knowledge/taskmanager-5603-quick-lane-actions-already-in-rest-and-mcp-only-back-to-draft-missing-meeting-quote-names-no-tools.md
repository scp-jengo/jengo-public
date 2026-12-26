# TaskManager 5603 - "expose the quick lane actions via API and MCP": three of four already exist, the meeting quote names no tools

**Date:** 2026-10-15 | **Task:** JengoWork 5603 (board 3, BACKLOG dispatch) | **Result:** needs input, A/B/C scope proposal, intent_confidence 50

## What the ticket claimed
A meeting-extractor task (meeting CEA62F, 11:15:32, the owner: "add these tools to the API and MCP of Jengo Work") said the quick lane actions of task 5440 (Re-prioritize, Back to draft, Obsolete, Done) need API/MCP exposure, and that it "needs a refinement session with the owner to clarify 'these tools'".

## What is actually true (origin/develop 4412a40 == live /api/version sha)
- The four buttons are NOT four tools. `useQuickLaneActions` composes them from the server's own action read: Re-prioritize = `back_to_prioritize` (or `prioritize`), Obsolete = `obsolete` (a proposal in 'accept obsolete'), Done = `accept` with target lane acceptance ("propose done").
- `POST /api/items/{id}/actions/{key}` and MCP `invoke_action(task_id, action, comment, target_lane_id)` already serve them (task 4769, done; live `/mcp` tools/list shows `get_available_actions` + `invoke_action`). `accept` is `AgentPermitted=false`, so agent keys are never offered Done.
- Only "Back to draft" is not a catalog action: the hook posts a comment then calls the lane mover. Over MCP that is `comment_on_task` + `update_task_status`. The backward map leaves draft ungoverned, and the agent-only allowed-transitions gate reaches draft only from 'prioritization backlog' on the default template.
- `invoke_action` cannot send `skipAhead` / `acknowledgeOutstanding` / `humanAcceptance`, so a human-keyed connector gets a 422 when Done/Obsolete skips stages (an old follow-up note of task 5276). The Needs-Human-Attention read (`GET /api/human-view`) has no MCP tool.
- The transcript around the quote names no tools: the owner had just been testing the Jengo chat assistant (it declines screenshots; he had asked it for "every tool it has"). The link to 5440 is the extractor's inference ("four" actions) - unverified.

## Reusable lessons
1. **Meeting-derived task, ambiguous referent:** read the transcript around the quote before refining. `mcp__jengo-meeting__search_transcript` finds the meeting id, `get_transcript` is too big for context (it saves to a tool-results file) - grep that file, then Read +-40 lines around the hit. Do not trust the extractor's "intent" paragraph as the referent; put the doubt into intent_confidence and say so in the ask.
2. **"Expose X via API/MCP" ticket:** first diff X against `docs/mcp-parity.md` and the live `tools/list` (JSON-RPC `initialize` then `tools/list` with the agent key, `Accept: application/json, text/event-stream`, response is SSE `data: {...}`). A big part of the ask is often already covered; the real gap is usually the one action that is client-side only.
3. **JengoWork search is not a search:** MCP `search_tasks` `keyword` is a client-side title filter over the first page of 25, so it returns "No tasks found" for anything not on page 0. For a duplicate sweep page `GET /api/v2/list/{id}/task?page=N&include_closed=true` (100 per page, ~5 pages on board 3) and regex name+description.
4. **Needs-input without losing the spec:** comment first (newest comment leads with the ask), PUT `status=needs input`, confirm, THEN PUT name+description (no scores), THEN scores. Value/effort/intent were already non-null on this seeded backlog task and none of the PUTs auto-advanced it.

Related: [[taskmanager-5440-quick-lane-actions-fix-round-pr365-server-driven-hook-no-done-action-comment-gate-untyped-lanes-hold-at-74]], jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md
