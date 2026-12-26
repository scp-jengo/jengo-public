---
title: TaskManager 6255 - a backlog-lane handler cannot propose obsolescence because its authority envelope only lists its own phase's lanes; duplicates bounce to needs input (prioritize pass V5/E5/U3/IC82)
source: JengoWork task 6255 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-0286a4, 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, state-handlers, authority-envelope, accept-obsolete, phase-handlers, score-first-triage, meeting-derived-task]
relevance_to_jengo: whoever refines or implements 6255; any session that, as a handler, concludes "already implemented / duplicate" and wonders why it can only ask for needs input
---

# 6255 - already-implemented / duplicate tasks bounce to refinement input instead of accept obsolete

## What happened
- Meeting-derived ticket (live meeting V14X8E, 2026-10-22): a sidebar-indent task that was already merged was picked up again, the agent said "close this as a duplicate", and the refinement backlog handler moved it to refine input; the owner moved it to accept obsolete by hand.
- Dispatched as `draft ready -> prioritize backlog` under the TODO template (no handler run, `CorrelationId auto-6255-...`), so a score-first pass: V5 / E5 / U3 / IC82 stored exactly as sent (all on the Fibonacci scale), one rationale comment, `PUT status=prioritize ready` echoed 200 and the card came back in `schedule backlog`. No worktree, no PR, no code. First score PUT hit HTTP 429 (nothing written); a 20 s PowerShell `Start-Sleep` and one retry worked (a foreground `sleep` in the Bash tool is blocked).

## Root cause (read on origin/develop 48ffd8af)
1. The agent has no allowed way to say "obsolete": `PhaseHandlerDispatch.EnsureTriggerAsync` (TaskManager.Api/Services/PhaseHandlers.cs) writes the dispatch trigger's `allowedLanes` from `AllowedLaneNames(phase, phaseLanes)`, which keeps only lanes of the SAME phase with lane types input / approval / blocked / waiting / option / ready. `accept obsolete` lives in the Obsolete phase, so it is never in the list.
2. `WorkItemsController.ReportHandlerOutcome` holds the handler to that list: a requested transition outside `allowedLanes` is answered 403 `authority_envelope`, the run is failed (transition) and the outcome stays on record. The legacy name-keyed handlers (`AutomaticStateHandlers`: Refinement -> needs input / quotation / refined) have the same fence via `RefinementTransitionGraph.AllowedEdges`.
3. The default instruction `Tail` in `PhaseHandlerRegistry` says "You may only ask for one of this phase's own lanes ... its input/approval lane when a human is needed", so a handler that finds a duplicate follows it literally into needs input.
4. Nothing else blocks it: `VerifyGateService.CheckAllowedTransitions` deliberately exempts moves whose TARGET is `accept obsolete` for agents (reachable from every lane), and `WorkflowActionScopes` maps that target to the `obsolete` action. The envelope is the only fence.

## Fix shape (for refinement / the executor)
- Add the board's `accept obsolete` lane name to `allowedLanes` for every agentic phase handler: in `EnsureTriggerAsync` for new triggers AND for already-seeded `[phase-handler]` / `[state-handler]` triggers (their stored `ActionConfigJson` is stale; a reconcile pass or startup self-heal has to extend it, idempotently).
- Extend the default instructions (`Tail`, `RefinementInstructions`, `QuotationInstructions`) with one sentence: if the work is already implemented, a duplicate or obsolete, report outcome `completed`, put the evidence (PR / commit / sibling task) in the summary and ask for the obsolescence proposal lane. Open question left to refinement: seeded lane `AutomationInstructions` are never overwritten when an admin edited them - decide whether managed defaults get a marker-aware refresh.
- The executor side (jengo-agi backlog prompts) may need the same sentence; it is outside this repo.
- Tests: envelope lists `accept obsolete` for a phase handler; outcome endpoint with `transition: accept obsolete` returns 200 and the human then only confirms; reconcile is idempotent; a board without the lane is unaffected.
- Do not let a handler move straight to `obsolete` or `done`: those stay human-only (the proposal lane is the only agent-reachable disposal).

## Reusable
- When a handler "can only ask for needs input", read `allowedLanes` (the trigger's `ActionConfigJson`, or the `allowedTransitions` list in the contract's stateHandler envelope) first, before blaming the prompt.
- Score pass order that worked again: GET task + comments (0 comments, all scores null) -> read code -> PUT scores (Write-tool body, task-stamped path) -> echo check -> comment worded destination-agnostic -> status PUT -> fresh GET of task and comments.

## Links
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- taskmanager-5903-subtasks-loading-blocks-triaged-v5-e3-u5-ic85-panel-has-no-loop-score-write-auto-advances-past-prioritized.md
- taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.md
