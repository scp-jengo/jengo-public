---
title: Capability-gap handler (task 4086, PR #280) - where agent tool failures are visible and how to tell a tool gap from an agent mistake
source: jengo-agi task 4086, PR <github-org>/jengo-agi#280
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, mcp, capability-gap, stream-json, jengowork, dedupe, intake-lane]
relevance_to_jengo: Friction with a tool (JengoWork MCP create_task had no intent_confidence) was lost every run; this is the design and the facts it rests on
---

# Capability-gap handler (4086)

**What shipped (PR #280, review, not merged):** after each finished CLI session jengo-agi scans the session stdout for failed
`mcp__*` tool calls, classifies them, resolves the owning JengoWork board and keeps exactly one backlog task per gap
(first sighting creates, later runs add one comment). Docs: `docs/capability-gaps.md` in jengo-agi.

## Facts that are not obvious from the code

- **Agent tool calls are not mediated by jengo-agi.** The Claude CLI executes MCP tools itself, so the only place jengo-agi can
  see a failed tool call is the session's `--output-format stream-json --verbose` stdout, after the fact:
  `message.content[]` blocks `tool_use {id,name,input}` and `tool_result {tool_use_id,is_error,content}`. The "orchestrator
  tool-execution path" in the ticket therefore means a post-session scan, not an inline wrapper. A decorator would only ever see
  in-process tools (McpConnector, ToolGateway), not the calls that caused the original friction.
- **Real data: 835 tool errors in the last 700 deployed sessions, 0 of them MCP.** Bash 535, Read 138 (file > 256KB), PowerShell
  114, Grep 33 (20s timeout), Edit 6, Write 4, Monitor 4. Built-in tool errors are the agent's own business, so only `mcp__*` is
  scanned; nothing could be calibrated on real MCP error wording, the patterns are built from the shapes in the ticket and the
  known JSON-schema/zod messages.
- **Claude Code's client-side validation text separates a tool gap from an agent mistake.** `An unexpected parameter 'x' was
  provided` = the tool's schema has no such parameter (strongest gap signal). `The required parameter 'x' is missing` = the
  schema exposes it and the agent left it out (NOT a gap). A server-side "field X is required" for a field the call never
  carried is a gap because the CLI would have blocked a call missing a schema-required field before sending it.
- **JengoWork boards differ in intake lane.** Board 3 (TaskManager) has `draft` and no `backlog`; boards 1 and 75 have
  `backlog`. Read the lane from `GET /api/v2/list/{id}` (`statuses[].status`) instead of a constant, or the create is rejected.
- **JengoWork 409 is a free second dedupe.** A same-title create on a board answers 409 with `existingId`; with a deterministic
  title (built from the dedupe key) a lost ledger index adopts the existing task instead of duplicating. A gap that returns
  after its task was closed becomes a comment on the closed task (limitation, documented).
- **`IntakeRequest.StatusOverride` is `[JsonIgnore]` on purpose:** in-process callers pick the lane, the HTTP intake body can not.

## Decisions left open (PR #280)

- JengoWork MCP assumed owned by board 3 (built-in default in `CapabilityGapOwnerResolver`; overridable via
  `CapabilityGaps:ToolOwners`). Unmapped connectors fall back to board 1.
- The handler is ON by default (kill switch `CapabilityGaps:Enabled`); merging self-deploys jengo-agi, so it needs the owner's go.
- Caps are judgment values: 5 gaps/session, 10 new tasks/24h, 20 comments/gap.

## Connections

- Related earlier work: gap-task routing to JengoWork (task 4091, PR #219), `TaskIntakeService.CreateJengoWorkTaskAsync` (3555).
- The same "find the layer that can actually observe it" lesson as the stale-state notes: look at what the process really emits
  (stream-json) before choosing where to hook.
