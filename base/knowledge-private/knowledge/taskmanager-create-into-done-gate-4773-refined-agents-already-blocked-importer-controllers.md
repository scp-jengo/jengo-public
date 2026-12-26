---
title: TaskManager 4773 - gating task CREATION into Done/Obsolete: the premise is humans-only, the importer never hits the controllers, and the UI would fail silently
source: JengoWork task 4773 (board 3) backlog refinement, 2026-10-02
type: discovery
date_integrated: 2026-10-02
tags: [refinement, taskmanager, terminal-workflow, create-path, premise-check, silent-ui-failure]
relevance_to_jengo: A "this path skips gate X" ticket needs three checks before it is sized - which actors are already refused, which writers bypass the endpoint entirely, and what the client does with the new refusal.
---

# 4773: closing the create-into-Done hole left by 4491 (PR #252, merged to develop 3e732a6)

## Core Claims
1. **Agents are already refused, only humans slip through.** `VerifyGateService.CheckTargetLane` (done/closed are `LaneKinds.HumanOnly`) runs on `WorkItemsController.Create` and `ClickUpV2Controller.CreateTask`, and tests already pin it (`VerifyGateApiTests.AgentCreate_directlyInDoneLane_isBlockedWith403`, the `v2Create` assertion in `ScoreGateApiTests`). The ticket's "tests for human and agent" is therefore half pre-existing; the new gate only changes the human case. Obsolete is a done-KIND lane (`RoleOf`: kind done + name obsolete), so it is covered by the same agent refusal.
2. **The importer is not an obstacle.** `TaskManager.Import/PlanApplier.cs` builds `WorkItem` rows through EF directly (and creates lanes with default `LaneKind = none`), so a controller-level gate cannot break "JengoWork import / ClickUp migration". The ticket's "check import flows still work" collapses to "confirm PlanApplier does not call the endpoints" - no named import exception is needed, which is what makes plain REJECT the clean decision.
3. **The 4491 override cannot be reused for creation.** `TerminalWorkflow.HasOverridePolicyAsync` matches an exact `(FromSwimlaneId, ToSwimlaneId)` row; creation has no from-lane, and wildcard rows deliberately never count. "Reject unless an explicit override policy exists" would need a brand-new concept, so the decision was: reject, no override (an admin can still use an exact-pair policy on a MOVE).
4. **The client would swallow the new 403.** `BoardView.addTask` handles only `ScoreGateError` and rethrows everything else; `QuickAdd.submit` awaits it with no catch, so the title stays in the box and nothing is shown. The move path uses `setBlocked({message: describeError(err)})`. The spec therefore carries a UI Done-when item - backend-only would have shipped a refusal nobody can see.
5. **Other creators checked:** only three `new WorkItem` sites exist outside migrations/tests - the two controllers and `RepoWatchService` (ready-kind lane only). `MoveToBoard` already runs `TerminalWorkflow.CheckAsync` (WorkItemsController ~L701).

## Mechanism / traps hit
- JengoWork description cap 2485: first honest draft was 2705 chars; measure with `len()` before the PUT (same as [[taskmanager-obsolete-action-zones-4772-refined-agentpermitted-premise-false-preview-parity-gap]]).
- PUT with description + value + effort + risk + intent_confidence did NOT auto-advance out of backlog (response `.status.status` still backlog); the explicit `{"status":"refined"}` PUT worked first time with no gate 422. Never rely on the auto-advance.
- `git show origin/develop:<path>` against the shared base repo is the safe way to read code when the checkout is on `main` with untracked files; no worktree needed for refinement.

## Connections
[[taskmanager-obsolete-action-zones-4772-refined-agentpermitted-premise-false-preview-parity-gap]] (sibling 4491 follow-up), [[taskmanager-verify-gate-must-cover-every-swimlaneid-mutator]] (same family: every mutator of the lane must run the gate - creation is the mutator 4491 missed), [[taskmanager-lane-move-writers-inventory-approval-executes-move-4029]].

## Actionable Takeaways
For a "path X skips gate Y" ticket: (a) list which actors the existing gate already refuses on X, (b) grep every writer of the entity - EF-direct writers (importers, seeders, background services) are unaffected by an endpoint gate and need no exception, (c) trace what the client does with the new refusal status before declaring the backend change complete.
