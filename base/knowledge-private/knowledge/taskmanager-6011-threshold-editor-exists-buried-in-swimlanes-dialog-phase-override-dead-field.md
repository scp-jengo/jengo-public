# TaskManager 6011: threshold scores "not viewable or editable" - editor exists, phase-level field is dead

Date: 2026-10-20. Board 3 (Jengo Work), prioritize pass under the TODO template. Scored V5 / E5 / U3 / IC65, landed schedule backlog (comment 30316).

## Finding
The ticket (the owner, A8NAKO 08:13: "the threshold scores, you are not able to change them. You're not able to view them in detail") says the thresholds are not accessible. On origin/develop (and in the live bundle) they are, in a hard-to-find place:

- `StageThresholdSettings.tsx` (tasks 5265 + 5447) renders at the bottom of the `LaneSettings` dialog, section "Confidence thresholds", opened by the board toolbar button labelled "Swimlanes". Five stages (prioritize, refine, execute, review, testing), default 80, plus the manual-approval default (90). Backed by `BoardStageThresholdsController` (`/api/boards/{id}/stage-thresholds`, writes need Full board access).
- `ConfidenceStages.ThresholdAsync(db, boardId, stage)` reads ONLY `BoardStageThresholds` rows, else 80. Every gate (ConditionBasedAutoAdvance, ConfidenceAutomationService, TransitionEventService, RefinementReuse) goes through it.
- The Workflow Editor `PhaseCard` has a second "confidence threshold" input that writes `WorkflowPhase.ThresholdOverride` (WF-1 5805 / WF-9 5812). Nothing on the server reads it for a gate: it is a dead setting.
- `TaskDetailPanel.tsx` hard-codes `const threshold = 80` for the low-score-reason display, so a board with a changed threshold shows the wrong cut-off.
- Hold text (`"{field} {score} < threshold {threshold}"`) names the number but not where to change it.

## How to spot this class of ticket
"X is not viewable/editable in the UI" raised in a meeting: grep the frontend for the backend concept before believing it (`git grep -i threshold origin/develop -- frontend/src`), then check the live bundle (`curl` the index, fetch `assets/index-*.js`, grep the endpoint path). Here the answer was "exists, buried, and a lookalike field lies", which changes the work from build to surface + reconcile.

## Open decision (left to refinement, not blocking)
Per-stage (as built, the single source of truth) vs per-phase thresholds. Default: keep per-stage, add a "Threshold scores" block reachable from the hold banner and task detail, and either wire `ThresholdOverride` into `ThresholdAsync` (phase of the stage's lane first) or remove the PhaseCard input.

Related: 5670 (human forward move must accept below-threshold scores; owns the actual bounce), 5447 (editable scores + manual-approval default), 6037 (manual review of scores), 5602.
