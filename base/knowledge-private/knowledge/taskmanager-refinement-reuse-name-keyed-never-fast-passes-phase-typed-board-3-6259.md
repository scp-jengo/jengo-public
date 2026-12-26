# TaskManager: refinement reuse is name-keyed, so phase-typed boards never fast-pass (task 6259)

Task 6259 (board 3, meeting V14X8E, 2026-10-22): tasks that were already refined earlier in the pipeline still queue in the refinement phase (about 49 waiting). Prioritize pass scored V13/E13/U8/IC75 and left the implementation to the executor.

## What exists on develop (48ffd8af)
- `RefinementReuse.DecideEntryAsync` (tasks 4678/4679, PR #253/#317) is the reuse-or-rerun decision. It only runs when the lane is literally named `refinement` (`IsRefinementLane` compares the lane name) and an automatic handler is configured on it.
- It also needs `WorkItem.RefinementResultSpecHash`, which is recorded only when a completed refinement run leaves for `refined`/`quotation`. A task refined by an earlier handler never has it.
- Board 3 uses typed phase lanes (`refinement backlog` / `refinement ready`). Entering a typed backlog lane goes through `TransitionEventService.TryDispatchPhaseHandlerAsync` -> `ExecutorPhaseHandler.OnBacklogEnterAsync` (PhaseHandlers.cs), which seeds instructions, ensures the trigger and calls `QueueRun`. There is no reuse decision on that path.

## Fix shape (for the executor)
Before `QueueRun` for a `refinement` phase_type, decide "already meets the bar": the Refinement -> ready gate cascade evaluated with an agent's authority (as RefinementReuse step 5 does), a Done-when section in the description, intent confidence above the threshold. If it passes, advance with a system move through the same audit path as `RefinementReuse.AdvanceAsync`, with a comment. Otherwise queue the run unchanged. The `DorCheckTypes` set has no Done-when check yet, so that is new.

## Pitfalls
- Open PR #564 (task 5943, phase-keyed refinement fingerprint) is a conflicting WIP stub (only AGENT_PROGRESS.md); it is not a real overlap.
- The DoR rows for the exit lane can be phase-keyed (`TargetPhaseType`), see the fingerprint code in RefinementReuse.cs around line 195.
- Not verified: how many of the ~49 queued tasks actually satisfy the bar.

Related: [[taskmanager-6251-sprint-end-restore-lane-prioritize-scored-v5-e3-u5-ic85-start-side-fix-reuses-isexecutionlane]].
