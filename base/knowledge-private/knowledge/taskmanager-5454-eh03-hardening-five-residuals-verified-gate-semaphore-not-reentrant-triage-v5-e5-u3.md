---
title: TaskManager 5454 (EH-03 hardening) - all five residuals are real on develop; the hierarchy Gate is a non-reentrant SemaphoreSlim; scored V5 / E5 / U3 / IC80
source: JengoWork task 5454 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, jengowork, epic-hierarchy, visibility-scrub, cascade-gate, parent-completion-gate, triage, task-5100, task-5260]
relevance_to_jengo: Gives the refinement/implementation session of 5454 a verified map of the five touch points, so it does not re-derive them and does not deadlock the Gate semaphore.
---

# 5454 - the five residuals, verified on origin/develop 0703fe8 (2026-10-13)

No PR, worktree or comment existed for this task. Nothing was built: the lane only scores. All five claims in the ticket hold.

The ticket lists five hardening residuals: three are visibility scrubs (what a caller may SEE about items on boards they cannot open: names in gate refusal text, parent references in a compatibility shape, depth hints), one is a missing lock around check + save on the completion paths, and one is a gate preview that omits a gate the move itself enforces. Details removed; the structural lessons are below.

## The trap in item 4
`WorkItemHierarchyService.Gate` is `new SemaphoreSlim(1, 1)`: it is NOT re-entrant. Taking it around check + save on a path that already holds it (any path that also edits parent/epic) deadlocks the request instead of failing loudly. Before wrapping a path, grep it for `Gate.WaitAsync` and for calls into `SetParentAsync` / `SetEpicAsync` callers. A unit test of the lock order (as the ticket suggests) can assert `Gate.CurrentCount == 0` from inside the check, and that a second waiter only proceeds after the save.

## Triage outcome
- V5 / E5 / U3 / IC80, one PUT (scores + `status: prioritized`), 200, no gate. Siblings for calibration: 5466 V5/E2/U3, 5354 V5/E3/U3, 4486 V8/E5/U8.
- Effort 5, not 2-3: five separate items, each needs a test that fails without its fix, and item 4 touches four controllers behind a non-reentrant lock.
- IC 80: the ticket is specific; the missing 20 is whether the `hierarchy_*` error TEXTS should be generalised or only the depth hint changed.

## Reusable
1. A hardening ticket about "do not leak hidden X" has two halves: what the caller SEES (scrub) and what the server DECIDES (must keep using the full data). Check that the fix cannot weaken the second half.
2. Same dispatch-label trap as 5466/5433/5388/5383: live `status` beats the "TODO" label; no worktree, no PR, no AGENT_PROGRESS entry is right when there is no commit.

## Links
- taskmanager-5466-prioritized-entry-fence-draft-someday-bypass-premise-true-draft-has-no-step-pr327-conflicting.md (same dispatch trap, same lane)
- taskmanager-5433-dor-dod-contract-engine-exists-gaps-are-verdict-overlays-versioning-triage-effort-13.md (inventory-before-scoring)
