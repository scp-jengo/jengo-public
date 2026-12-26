---
title: TaskManager 5433 (standardize DoR/DoD + review-agent evidence) - the gate engine already exists; the real gaps are a verdict contract, work-type overlays and versioning
source: JengoWork task 5433 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, definition-of-ready, definition-of-done, review-agent, triage, scoring, overlap-check]
relevance_to_jengo: Gives the refinement session of 5433 a verified starting point, so it does not redesign what 4362/5255/5256/5268 already shipped and does not collide with 5142/4490.
---

# 5433 - what exists, what is missing (verified on origin/develop, 2026-10-13)

## Already shipped (do not rebuild)
- One mechanism, two checklists: `IChecklistGateItem` + `VerifyGateService.CheckChecklist`; tables `DefinitionOfReadyItems` / `DefinitionOfDoneItems`; API `/api/boards/{id}/dor-items` and `/dod-items` (read = any board access, write = Full level). Tasks 4362, 5255, 5256, 5268; docs/checklist-gates.md.
- Seeds on new v2 boards, "none configured" fences on both ends (leave refinement, enter Done), advisory rows (`Required=false`), the 422 body `{gate, missing, taskId, reason}` on every move path.
- DoD check types are machine-checkable only: `has_merged_version`, `has_review_confidence`, `has_test_confidence`, `human_acceptance_given`, `has_description`. Items a person must tick (docs updated, changelog) have no check type.
- 5142 (testing automatic, acceptance human-only: sign-off gate + policy + status API) is in `busy`; 4490's TaskManager half is merged (PR #314) and only its live run waits on human gates; 4454 (count mismatch) is in `acceptance` and only tangential.

## Gaps (git grep on origin/develop found nothing)
- No pass/fail/unknown verdict type for review evidence (the only "unknown" strings are GitHub CI rollups).
- No work-type overlay concept (code/security/content/research/operations/personal/administrative) on boards or checklist rows.
- docs/checklist-gates.md describes no versioning of the contract; rows are plain per-board data.
- Legacy-template boards are never seeded or fenced; "every active board" therefore includes a migration step. Board 3 itself already carries the marker lane `prioritization backlog` (GET /list/3), so the 5268 note's "only scratch board 90 is v2" is stale for at least board 3.
- The review agent prompt lives in jengo-agi (`AgentCoordinator.BuildReviewTaskPrompt`), so a verdict contract spans two repos.

## Scoring decision (triage, not implementation)
Value 8, Effort 13 (was 8), Urgency 5, Intent confidence 88. Priority = Value x Urgency / Effort^2, so the 8 -> 13 change is not cosmetic: honest effort is several PRs in two repos plus a live pilot on a code, a content and an operations board (needs a human go to migrate live boards). Refinement should split into children (contract + overlays / review verdict / pilot + migration plan) rather than carry a 13.

## Not blocking, left for refinement
- Storage of the versioned contract: TaskManager DB (synchronous read in the move transaction, current choice) vs JengoKnowledge - still open from 5268.
- Description says "Django Work"; read as Jengo Work.
- The agent-written `implementation_confidence` was already 82 on a task nobody had implemented. Left untouched (not this stage's field), flagged here; a refinement/implementation session should overwrite it with its own honest value.

## Triage handling (same as 5383, 5388, 5466)
A TODO-labelled dispatch whose live status is `prioritization backlog` is a triage job: the lane text (set Value/Effort/Urgency/Intent Confidence, move to `prioritized`) is the instruction. Post the comment first, then one PUT with the four scores + status; read `status` off the PUT response; re-GET task and comments.

## Connections
- knowledge/taskmanager-dod-5268-none-configured-fence-lost-in-mirror-feature-test-asserted-the-opposite-pr312.md
- knowledge/taskmanager-5388-v2-status-route-already-returns-403-422-the-200-claim-is-a-stale-prompt-note-and-a-hidden-status-code.md
- knowledge/taskmanager-e2e-pipeline-4490-confidence-autoadvance-drops-review-evidence-and-deployment-lane-let-agents-skip-testing.md
