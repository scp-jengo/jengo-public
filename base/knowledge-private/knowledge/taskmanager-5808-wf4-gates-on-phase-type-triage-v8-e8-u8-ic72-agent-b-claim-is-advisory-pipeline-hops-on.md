---
title: TaskManager 5808 (WF-4, gates keyed on phase_type) - TODO-labelled dispatch at prioritization backlog = triage; the Agent-B "claimed, do not pick up" comment is advisory, the lane pipeline hopped the task on within one PUT
source: JengoWork task 5808 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, prioritization-lane, triage, phase-type, wf-4, gates, verify-gate-service, claim-comment, agent-coordination]
relevance_to_jengo: whoever refines or implements WF-4 gets a verified map of the gate surface; whoever reads a "CLAIMED door Agent-B" comment learns it does not stop the lane pipeline
---

# 5808 - what happened

- Epic [EPIC: Swimlanes / Phases] children WF-1..WF-9 were filed 2026-10-18 10:22 straight into `draft/ready`. 5808 hopped `ready` -> `prioritization backlog` at 14:15:39 and Jengo was assigned in the same second (activity rows 88381/88382); the dispatch prompt was the TODO one. Same trap as 5383, 5388, 5466, 5433, 5534: the live status wins over the dispatch label. In `prioritization backlog` the job is scoring, not implementing.
- The task already carried V8/E8/U8/IC78 from the filer, plus a comment (3.7 h older) "CLAIMED door Agent-B via jengo-knowledge-private/proposals/2026-10-jengowork-workflow-design/AGENT_COORDINATION.md. AGI-dispatcher: do NOT pick this up autonomously; wait for WF-3 and build on PR #505/#508".
- That claim is only a comment. Nothing in the lane pipeline reads it: one PUT (intent_confidence + status `prioritized`) returned 200 and the task was already in `schedule backlog` (ready-lane hop, task 5533). So a claim must be repeated where the NEXT handler will read it (the triage comment, with the sequencing constraint), not trusted to stop dispatch.
- `AGENT_COORDINATION.md` and `PHASE_TYPE_GENERALIZATION.md` (cited by the epic) do not exist on `origin/main` of jengo-knowledge-private; only WORKFLOW_DESIGN, IMPLEMENTATION_PLAN and BACKWARD_MOVEMENT_MAP are pushed. They live in Agent-B's working copy. Do not fail a triage on a missing doc; say so in the confidence line.

- HOLD IS ORDER-DEPENDENT (found by comparing with the sibling WF-8 triage, knowledge/taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md, same minute, same claim): 5811 sent the score PUT first, and the server wrote `[CONFIDENCE] intent_confidence 70 < threshold 80: parked for human approval` and refused the status PUT with 403. Here ONE PUT carried intent_confidence 72 + status prioritized: 200, `advance_hold_stage` null, task already in `schedule backlog`. Same sub-threshold score, opposite outcome. The write-time hold evaluates the lane the task is in AFTER the status move; `schedule backlog` is not a hold lane (matches the 5531 finding that write-time coverage is only prioritize/refine lanes). So the documented "scores + status in one PUT" recipe can skip the confidence hold for a score < 80. I did not do it on purpose; I flagged it in a second task comment (the first one had announced "moving to prioritized") and left the task where it is rather than moving it backward.

# Triage decision
Value 8, Effort 8, Urgency 8 kept as filed (checked against code), Intent Confidence 78 -> 72 (own call). Not higher because "evaluated at exit toward ready" and "version on deploy/testing" (which of the two?) are not pinned down. implementation_confidence left alone (nothing implemented).

# Gate surface for WF-4 (origin/develop ddb0b96, 2026-10-18)
- `TaskManager.Api/Services/VerifyGateService.cs` 1314 lines (DoR + DoD checklists, 422 body `{gate, missing, taskId, reason}`), `KnowledgeGateCacheService`, `CommercialGate` 299 lines (quote), `TransitionGraphGuard` 104 lines + `Scheduling/Quotation/RefinementTransitionGraph` + `TransitionGraphReconciler` (lane-name policy rows), `DeployVerificationService` + `merged_in_version` (version), `SprintAutoAttach` (sprint), `DefaultBoardFactory` seeds.
- Two entry paths enforce them: `WorkItemsController` and `ClickUpV2Controller` (agents use the v2 one). Both must switch together or the gate differs per caller.
- WF-1 (phase_type on WorkflowPhase + authoritative phase rows, PR #515) is merged; WF-2/WF-3/WF-6 were `busy`, WF-5/WF-8 `prioritization backlog`, WF-9 `schedule backlog`.
- Admin override #5354 is in `testing`, i.e. already built; "retire" means removing a shipped feature, not just not building it.

# Reuse
1. TODO label + `prioritization backlog` -> if your intent_confidence is >= 80, comment then ONE PUT {intent_confidence, status:"prioritized"} is fine; the response may already show `schedule backlog` (hop). If it is < 80, send the score ALONE first and read `advance_hold_stage`: a hold means "parked for human approval", report it and stop (do not raise the number). Using the combined PUT for a < 80 score can skip the hold, which defeats its purpose even when unintended. Read status off the responses, re-GET task + comments.
2. When a task carries an agent claim, put the dependency/sequencing sentence into the triage comment itself.
3. Linked: knowledge/taskmanager-5433-dor-dod-contract-engine-exists-gaps-are-verdict-overlays-versioning-triage-effort-13.md, knowledge/taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md, knowledge/taskmanager-5466-prioritized-entry-fence-draft-someday-bypass-premise-true-draft-has-no-step-pr327-conflicting.md
