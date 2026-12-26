---
title: TaskManager 4490 end-to-end pipeline proof - the confidence auto-advance (5265) drops the orchestrator's Review evidence on V22 boards, the rollout recipe's deployment lane let agents skip Testing, and a board-3-shaped test board is one template + three calls
source: JengoWork task 4490 (board 3), TODO implementation 2026-10-12, <github-org>/taskmanager PR #314
type: pattern
date_integrated: 2026-10-12
tags: [taskmanager, pipeline, orchestrator, evidence, confidence-automation, deployment-lane, audit-script, board-shape]
relevance_to_jengo: any task that wants to prove or extend the To Do -> Testing automation must know that three independently built mechanisms (orchestrator moves 4766, deploy gate 4767, confidence automation 5265) interact, and that "the board" is two different shapes.
---

# What the walk showed (all verified 2026-10-12)

## Core Claims
1. **Two board shapes, two behaviours.** Live board 3 is the pre-GKPQ0H "Code Project" shape: To Do leads only to Busy, no marker lane `prioritization backlog`, so `BackwardTransitionMap.IsGovernedBoardAsync` is false and the whole confidence automation (5265), backward map (5274) and DoR/DoD fences are OFF. Any board created today (V22) has all of them ON and To Do -> Review is a legal one-click (decision A of 5267). A test or a demo that says "the board" must name the shape; `POST /api/boards` with `swimlaneTemplateId` = the "Code Project" template + `POST swimlanes {laneKind:deployment}` + a restricted `todo` lane reproduces board 3 in a test.
2. **The confidence automation steals the Review hop from the orchestrator.** On a V22 board an AGENT writing `implementation_confidence` >= 80 while the task is in To Do/Busy makes `ConfidenceAdvanceService.TryAdvanceAsync` move it to Review itself (reason "auto-advanced", NO evidence, NO correlation id). The orchestrator (jengo-agi #243) only moves a task still in Busy, so the PR/commit/worktree evidence never lands. < 80 parks the task (`AdvanceHoldStage`), and the orchestrator's own evidence-carrying move is refused 403 "held for human approval". A human's move clears the hold but needs the human's OWN comment (comment gate). Follow-up: JengoWork 5382.
3. **`WireDeploymentLaneAsync` added every testing-KIND lane to the new deployment lane's allowed transitions.** On older boards `acceptance` is testing-kind, so after the documented rollout (add lane + version URL) an agent could leave Deployment for Acceptance with a confirmed version and skip the Testing lane (the human QA stop). The gate itself (`DeployVerificationService.CheckMoveAsync`) checks `to.LaneKind == testing`, so it does not distinguish the two. Fixed in PR #314: deployment -> [the testing lane it sits before, busy].
4. **The transition log is the audit surface, and it records both native moves and v2 status PUTs today** (a hop by a v2 PUT shows actor/agent but no evidence or correlation id; some older v2-PUT hops are missing entirely - task 4767's agent hops of 2026-10-02 are absent, cause not investigated). `GET /api/boards/{b}/transition-log?taskId=` rows carry `evidence` as a JSON STRING and `occurredAtUtc` as naive UTC; comment `date` is epoch ms.
5. Live `/api/version` answers JSON now (version 435, sha e720f4f = develop #309), so "release first" is done; the next release also brings the planning-exit gate (#313).

## How it was proven (reusable)
- `ExecutionPipelineEndToEndApiTests` (33 cases): `TestHttpEndpoint` as the version URL (flip its Body between 400 and 415), two agent API-key identities (implementer, reviewer), cookie human + admin-human key, `TestItems.SeedAsync`/`SeedActiveSprintAsync`, merged-in version set via DbContext (agents cannot). Gate order to remember: allowed -> terminal -> backward map -> advance hold -> policy -> score (422 `implementation_confidence` / `review_confidence`) -> comment (422 `comment`, needs the ACTOR's comment since entering the lane) -> checklist -> exec release -> deploy gate.
- `scripts/verify-pipeline-run.py` audits one real task (9 rules, `--selftest`). Rules must be stage-aware: a mid-flight task returns n/a for steps it has not reached, FAIL only for a skipped step.
- Scratch replay: start the built DLL with `ConnectionStrings__Default`, `ASPNETCORE_URLS`, `Auth__DevUser`; seed users + `ApiKeys` (SHA256 upper-case hex) straight into the scratch SQLite; drive with urllib; kill only the launched PID.

## Connections
[[taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order]], [[taskmanager-deploy-verification-4767-lane-not-seeded-live-version-endpoint-undeployed]], [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]], [[taskmanager-4361-canonical-service-claim-grep-all-mutation-sites]] (same lesson: more than one writer of the same lane move), [[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]].

## Actionable Takeaways
- When two mechanisms can both perform the same lane move (orchestrator hop vs server auto-advance), decide which one owns the record before adding evidence requirements to either.
- A "wire the new lane" helper must name the lanes it connects, never select them by lane KIND when kinds are shared by neighbouring lanes (testing/acceptance).
- A criterion written before a design decision (4490's "no To Do -> Review shortcut", 2026-10-02) can be contradicted by the decision (5267 decision A, 2026-10-12): check the lane config in `DefaultBoardFactory` before treating an old AC as current.
