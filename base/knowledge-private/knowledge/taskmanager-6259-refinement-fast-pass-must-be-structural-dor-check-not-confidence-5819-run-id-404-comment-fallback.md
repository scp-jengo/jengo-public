# TaskManager 6259: fast-pass for already-refined tasks must be a structural check, not a confidence threshold

**Date:** 2026-10-22. **Task:** 6259 (board 3, JengoWork), refinement handler pass after the prioritize and schedule passes.

## What the refinement pass found (develop 48ffd8af)

- A task entering a typed `refinement backlog` lane goes through `TransitionEventService.TryDispatchPhaseHandlerAsync` -> `ExecutorPhaseHandler.OnBacklogEnterAsync`, which always queues a run. No "already done?" decision exists on that path.
- `RefinementReuse.DecideEntryAsync` (4678/4679) is keyed on a lane literally named `refinement` and on a stored `RefinementResultSpecHash`, so it never fires for tasks refined earlier in the pipeline.
- `ConditionBasedAutoAdvance` (5453) already skips handlers on entry, but task 5819 limited it to Execute/Review/Testing: intent_confidence is a prioritization score and says nothing about the Definition-of-Ready spec. Skipping refinement on intent_confidence alone jumped tasks past the whole refine/quote loop.

## Design that follows

The bar is structural: five DoR sections present in the description (Problem, Solution, Done when, How to test, How to review) plus the existing gate cascade for the forward move (`WorkflowActionService.EvaluateGatesAsync` with an agent actor, deploy / merged-version / completion-evidence checks). Reuse the hop body of `TryConditionAutoAdvanceAsync`; hook after it in `RecordCoreAsync` (about L518) and before `FireTriggersAsync` (about L568). Exclusions that must still run the handler: back-steps from later phases (5459 guard), return from a refinement input/approval/blocked lane (a human answered a question), `AdvanceHoldStage`, epics with sub-tasks (5455), non-governed boards.

## Handler-outcome note (repeat of 6251 / 6253)

The correlation id in the prompt (`run-...`) returned 404 from `report_handler_outcome`; the activity log had no `dispatched` event (only `assigned`), so there was no `sh-` id to try. Fallback used: description update + one TL;DR comment, task left in its lane, no scores written.

## Reuse

When someone proposes a "skip the handler if it looks done" shortcut for a phase, first read why 5819 narrowed `ConditionBasedAutoAdvance`; the check has to be the phase's own completion criterion, not a score. Related: [[taskmanager-6259-refinement-fast-pass-reuse-is-name-keyed-phase-typed-board-3-never-fast-passes-prioritize-scored-v13-e13-u8-ic75]].
