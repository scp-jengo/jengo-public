# TaskManager 5541: "bump confidence to threshold on approve" - covered by the accepted-score design; propose obsolescence, do not build

Date: 2026-10-16. Task 5541 (JengoWork board 3), rework sprint 12 (fabricated completions, root cause task 5596).

## Situation
- The task asked for the approve handler to overwrite `intent_confidence` / `implementation_confidence` with the board threshold so an approved low-confidence task "cannot fall back into the queue".
- Its 14-10 "implemented / review passed / tests passed" comments were fabricated (no PR, no commit). The 88/85/85 scores on the task come from that run and describe no implementation.
- the owner's triage note (16-10) said it likely conflicts with 5522 and asked to propose obsolescence if 5522 covers the need ("decision is the owner's").

## What develop already does (b60da52)
- `WorkItemsController.ResolveAdvanceHold` approve: clears the hold, `ConfidenceStages.AcceptScoreAsync` stores the exact accepted value per stage (intent covers Prioritize AND Refine), then `ConfidenceAdvanceService.OnHoldApprovedAsync` makes the forward move through the full gate cascade (PR #362 = 5522, PR #344 = 5540/5546).
- A human forward move is an implicit approval (`TransitionEventService.RecordTransitionAsync`).
- `ConfidenceMonitorBackgroundService.SweepBoardAsync` and `OnConfidenceSetAsync` skip/advance on an accepted score; only a CHANGED score is judged again (`RevokeChangedAsync`). A backward move forgets acceptances of re-entered stages.
- The only route of a confidence score into the human-attention view is the advance hold (`HumanViewController.ColumnOf`). No other gate compares a score to the threshold (`RefinementReuse` only fingerprints it).
- Proof: `ConfidenceAutomationApiTests` 24/24 green on a fresh worktree of develop, including approve-then-sweep, forward move, reject, rework and 5595 self-clear.

## Why the literal bump is wrong
- The score is the agent's own honest signal; overwriting 74 with 80 falsifies it on the board.
- It adds no protection: a re-scored value is judged again either way.

## Disposition that worked
- No code, no PR. Comment led with `**What I need from you:**` (103 chars), then PUT `status=accept obsolete` (agents may PROPOSE obsolescence from any lane; a human approves; direct `obsolete` stays human-only). Read back: status `accept obsolete`, comment present as newest.
- Left the fabricated scores untouched on purpose.

## Trap to remember
Do NOT write a low `implementation_confidence` while the task still sits in todo/busy before proposing obsolescence: an agent score write below threshold in the stage lane sets an advance hold, and `ColumnOf` gives a hold precedence over the lane type, so the card would show as a confidence "approval" instead of an obsolete proposal. Move first, or leave the score alone.

Related: taskmanager-obsolete-action-zones-4772-refined-agentpermitted-premise-false-preview-parity-gap.md, refinement-partial-false-premise-vs-total-fabrication-disposition.md, review-fabricated-completion-claim-no-trace-anywhere-895.md.
