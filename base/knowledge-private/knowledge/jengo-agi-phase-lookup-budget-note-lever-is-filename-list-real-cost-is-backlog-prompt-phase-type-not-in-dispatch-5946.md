# jengo-agi: a per-phase "lookup budget" ticket - the note-selection lever is only a filename list, the real cost is the backlog prompt, and the phase type never reaches dispatch (task 5946)

**Date:** 2026-10-22 | **Project:** Jengo AGI (board 1) | **Pass:** backlog refinement

## What the ticket assumed vs what the code does

The ticket (meeting MOVZJE, 2026-10-19) says "gate the `knowledge-note-selection` strategyLever behind the phase_type" and expects prioritization to finish in seconds. Reading the code shows three facts that change the shape of the fix:

1. **The lever is cheap.** `StrategyTrialService.AssignForRun` (global per run, no work-type scoping beyond the trial envelope) hands `KnownProjectContextService.BuildContextBlock` a `NoteSelection(MaxNotes, Ordering, MatchTaskWords)`. All it does is list up to 6 `knowledge/*.md` FILENAMES in the "KNOWN PROJECT CONTEXT" block. No search, no LLM call. Setting it to zero notes alone will not move a 30-minute run.
2. **The expensive part is the prompt.** `BuildDispatchPrompt` maps `WorkItem.Type` to a template; every backlog-lane dispatch (`ClickUpTask_BACKLOG`) gets `BuildBacklogTaskPrompt`, the full refinement procedure (read the skill, Phase 2 codebase analysis, Explore sub-agents, integration step). A prioritize run landing on that template follows the refinement procedure no matter what the context block says. So the budget needs an explicit rule at the head of the prompt, not only a smaller note list.
3. **The phase type does not reach jengo-agi.** `WorkItem` has no phase field; `ClickUpTaskStatus` parses only `status`; `TransitionContract` carries lane NAME and KIND only. TaskManager has the data (`status.phase_type` is in the v2 task payload; `PhaseTypes` = custom, prioritize, schedule, refinement, quotation, plan, execute, review, testing, deploy, acceptance, obsolete). Board 1 lanes have no phases at all (phase_type null, lane_kind `intake`), so a plain backlog task there is refinement.

## Design chosen in the spec

Tiers: prioritize/schedule = task-only; refinement/quotation = bounded (notes the task text names, cap 3, no knowledge-repo sweep; reading project code allowed); everything else and unknown/null = full (byte-identical to today). Only full-budget runs may be assigned an arm in the knowledge-note-selection trial, otherwise gated runs (no notes in either arm) would pollute the experiment's evidence.

## Reuse

- When a ticket says "gate lever X by Y", first check what X physically controls and whether Y is available at the gate point. Here both assumptions were off.
- To find where a TaskManager concept (phase_type) is visible to jengo-agi: GET `/api/v2/task/{id}` exposes `status.lane_kind` and `status.phase_type`; `GET /api/v2/list/{id}` statuses do NOT.
- Related: [[jengo-agi-5361-strategy-trials-adopted-wip-pr267-mutation-must-isolate-each-gate]].
