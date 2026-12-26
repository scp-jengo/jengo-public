---
title: TaskManager 5809 (WF-5) - multi-deploy phases triaged V8/E8/U5/IC72; the deploy gate and poller key on the lane kind WF-3 removes, phase config needs a stricter permission rule, and the same TODO-label triage trap bit a fourth session in one day
source: JengoWork task 5809 (board 3, TaskManager), session agent-126017, 2026-10-18; code on <github-org>/taskmanager origin/develop at ddb0b96
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, prioritization-lane, triage, advance-hold, intent-confidence, phase-type, deploy-verified-gate, wf-series, agent-b-claim, dispatch-label]
relevance_to_jengo: whoever refines or builds WF-5 (per-deploy-phase config) needs the overlap map and the authorization point; any session dispatched as TODO on a task whose live status is `prioritization backlog` needs the order of operations and the proposed prompt block
---

# 5809 - WF-5 Backend+AGI: multi-deploy phases (per-phase target-env + version-URL config)

## What happened
- Task sat in `ready`, claimed by comment ("CLAIMED door Agent-B ... AGI-dispatcher: do NOT pick this up autonomously, wait for WF-1 (#5805)"). At 14:15:43 the owner moved it `ready` -> `prioritization backlog`; a TODO-labelled session was dispatched. Live status and the lane text decide, not the label: triage only, no worktree, no code, no PR.
- Scores were already attached (value 8, effort 8, urgency 5, intent 75). My own read gave the same V/E/U; intent went 75 -> 72 (design-doc sections 3a/5/6 unreadable from this host, boundary with WF-2/WF-4 blurry).
- The write of intent 72 set `advance_hold_stage = prioritize` in the same second; `PUT status=prioritized` -> HTTP 403 (task 5265). Followed the 5799 playbook: `**What I need from you:**` comment first, then `PUT status="prioritization input"` (200), agent unassigned by the server, `[HUMAN-INPUT] nobody is assigned` system comment.

## The mistake (fourth time today: 5738, 5799, 5811, 5809)
My rationale comment said "Moving to prioritized" BEFORE the status PUT. The 403 then forced a correction comment, and the ask comment became a third. Comment DELETE is 405, so the thread now reads three Jengo comments to say one thing. The 5811 note already described exactly this; it did not reach me because nothing in the dispatch prompt carries it.

Order that works: (1) PUT scores only; (2) read the echo / `advance_hold_stage`; (3) if held (intent < 80) write ONE comment that leads with `**What I need from you:** ...` (<=120 chars) and keeps the scores rationale in the collapsed details; (4) `PUT status="prioritization input"`; (5) re-GET. If not held: one rationale comment, then `PUT status=prioritized`.

## Proposed prompt block (not applied; the live AgentCoordinator prompt needs a reviewed PR)
For a TODO-labelled dispatch whose live `status.status` is `prioritization backlog`: do the lane text (score-first), never implement; follow the five-step order above; never raise intent to 80 to pass the hold; do not announce a move in a comment before the PUT returned. Better still: route such tasks to the backlog prompt in the dispatcher instead of relying on the agent to notice. No ticket for this turned up (name search over the first 100 open tasks of boards 1 and 3, 2026-10-18; later pages not checked).

## Triage content for WF-5 (for refinement / the builder)
- Today one board = one `Board.VersionUrl`; the deploy-verified gate (`DeployVerificationService.CheckMoveAsync`) fires on an agent moving into a `LaneKinds.Testing` lane, and for a move out of a `LaneKinds.Deployment` lane it checks the running version against the task's merged-in version. The background sweep (`DeployVerificationBackgroundService`) selects boards with a VersionUrl and tasks whose lane kind is Deployment. About 12 call sites (WorkItems Move/MoveToBoard, ClickUpV2 UpdateTask, Tasks Transition, WorkflowApprovals, ConfidenceAutomation, TransitionEvent) all go through that one method, so swapping where the URL comes from is contained.
- WF-1 (PR #515, merged) already provides `WorkflowPhase.PhaseType` (`deploy` allowed more than once per board) and `ConfigJson`; the entity comment even shows `{"deployTarget":"test","versionUrl":"...","pollIntervalSec":30}`. Lanes reach their phase through `Swimlane.PhaseId`.
- Overlap: WF-3 (5807, in progress, Agent-A) removes `review`/`deployment` from lane_type; the gate and poller key on exactly that lane kind. WF-4 (5808) moves the version gate onto phase_type. WF-2 (5806) already routes the deploy handler to the version-poller. So the real dependency is WF-3/WF-4, not only WF-1; building WF-5 first rewrites the same code twice. Default put to the owner: WF-4 owns the gate, WF-5 does config + poller.
- Authorization point: the permission needed to edit phase config is weaker than the one guarding the deploy gate switch. Once the gate reads its version URL from phase config, the stricter admin-only rule has to move onto that field, and the existing guard on the merged-in version has the same shape.
- Cross-environment comparability is NOT a risk for TaskManager: `/api/version` is the develop commit count and task 5688 maps a main release back to the newest develop commit with the same tree. Other boards need the same stamp convention before they can use a prod URL.
- The existing `waiting` lane (task 5544) resumes to the pre-waiting lane via `WaitingForTaskId` / dependency edges. A deploy phase's `waiting` lane resumes to the phase's `ready` lane on version match, so `PendingResumesAsync` (which only looks at tasks with a blocker) will not touch it, but the two meanings of "waiting" should stay explicit in the code.
- Migration shape: copy `Board.VersionUrl` into the existing deploy phase's ConfigJson on backfill, keep `Board.VersionUrl` as the fallback so boards with a single environment behave as before.

## Reuse
1. Read the live status before trusting the dispatch label; the lane description arrives as the task description header.
2. Same `[CONFIDENCE]` hold, same exit as 5799: ask comment first, then `prioritization input`.
3. `AGENT_COORDINATION.md` (named in the claim comments) is not in the knowledge repo's origin/main; claims are only visible as comments.

## Links
- taskmanager-5799-triage-low-intent-trips-write-time-advance-hold-403-forward-move-park-at-prioritization-input-projects-hierarchy-overlap.md
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
- taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order.md
