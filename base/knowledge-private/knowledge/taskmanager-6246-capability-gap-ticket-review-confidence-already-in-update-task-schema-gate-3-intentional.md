---
title: A capability-gap ticket "update_task rejects calls without review_confidence" is a working-as-designed workflow gate - the field is already in the tool schema and the error already names the fix (task 6246, scored V3/E3/U2/IC75)
source: JengoWork task 6246 (board 3, TaskManager), score-first triage dispatch at `prioritize backlog`, session agent-d4b826, 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, capability-gap-handler, score-gate, review-confidence, mcp-tool-schema, prioritization-lane, report-handler-outcome]
relevance_to_jengo: any triage of a ticket filed by the Jengo AGI capability-gap handler (task 4086) about an MCP tool "rejecting" a call; and any agent that moves a task into a testing lane through update_task
---

# 6246 - "Tool gap: update_task (Jengo Work) rejects calls without review_confidence"

## What the ticket claimed
The capability-gap handler (task 4086) filed it after an agent working task 6230 sent `update_task` with `status` = a testing lane and got:
`Validation error (workflow gate 'review_confidence'): review_confidence must be set before a task can enter a testing lane. Missing: review_confidence. Set the missing field(s) in the same call and retry.`
Its question: "is the field missing from the schema, or only undocumented?"

## What is actually true (checked, not assumed)
1. **The field is in the schema.** The loaded `update_task` input schema lists `review_confidence` (0-100, optional), next to `implementation_confidence`, `intent_confidence`, `test_confidence`. Nothing is missing.
2. **The tool description already tells the caller what to do.** "Status changes go through the same workflow gates as update_task_status - a gate violation returns a validation error naming the missing fields, and you can set those fields and the status together in one retry."
3. **The error already names the fix** ("Set the missing field(s) in the same call and retry"). Both Done-when items of the ticket were met before anyone touched it.
4. **The gate is intentional.** `TaskManager.Api/Services/VerifyGateService.cs`, `CheckScores`, three gates:
   - Gate 1: leaving an intake/refinement lane for a progress lane needs `value`, `effort`, `intent_confidence` (refinement -> only `effort`).
   - Gate 2: entering a review lane needs `implementation_confidence`.
   - Gate 3 (line ~108): entering a testing lane needs `review_confidence`.
5. The same fact was already documented from the agent side: `jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616.md` (two-hop chain on a never-refined task) and the 6230 memory note (review_confidence, then completion_evidence).

## Reusable triage rule
When the capability-gap handler files "tool X rejects/does not accept field Y": (a) read the tool's input schema for Y, (b) read the validation error text for a "set ... and retry" instruction, (c) grep the server for the exact error string (here `grep -rn "must be set before a task can enter"` in `C:\projects\taskmanager`). If all three hold, it is a working gate, not a gap. The only honest remainder is a documentation tweak (list which status needs which score field in the tool description), scored small (V3/E3/U2).

## Open loose end
The MCP tool descriptions are NOT in `C:\projects\taskmanager` (grep for "same workflow gates as update_task_status" and "lets one call set missing scores" found nothing). Whoever picks the doc tweak up has to find the MCP server repo first (candidates: jengo-mcp deployed under `C:\deployed\jengo-mcp`, or a TaskManager-side MCP adapter). That is why intent confidence was 75, not higher.

## Platform facts re-confirmed in the same pass
- Board 3 score-first lane: a score PUT `{value:3,effort:3,urgency:2,intent_confidence:75}` did NOT auto-advance (status stayed `prioritize backlog`, `advance_hold_*` null); the later status PUT to `prioritize ready` echoed `schedule backlog` - the lane hops on by itself. Matches 5944. The rationale comment I posted before the move said "moving to prioritize ready"; the task ended one lane further. Write "advances through prioritize ready" in the comment next time.
- `report_handler_outcome` now EXISTS as an MCP tool (the 5958 note said it did not). With the human move's top-level correlation id (`auto-6246-66988f3a`, the move's own audit id, not a handler run id) it answers `404 no handler run on this task has that correlation id`; nothing is recorded, so one probe is safe and enough. The score-first work is visible through the task comment and the scores.
- `get_available_actions` lists `schedule`/`refine`/`execute` as gated on `value, effort, urgency, intent_confidence` while the task sits in `prioritize backlog` - a quick way to see which scores are still missing before scoring.

## Links
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616.md
- jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md
