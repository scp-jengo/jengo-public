---
title: taskmanager 4767 - deploy-verification gate refined; the 'deployment lane exists' premise was false (not seeded anywhere), live /api/version not deployed yet, and the gate has to run before the merged-version auto-fill
source: JengoWork task 4767 (board 3, split from 4490), BACKLOG refinement 2026-10-02
type: pattern
date_integrated: 2026-10-02
tags: [taskmanager, jengowork, deploy-verification, execution-lanes, gate-wiring, refinement, premise-check]
relevance_to_jengo: any future task that gates a lane move on "is it really live" depends on three facts that the ticket text got wrong or omitted - check them first.
---

# taskmanager 4767 - what the ticket said vs what origin/develop and the live site said

## Core Claims (all verified 2026-10-02)
1. **The deployment lane is not seeded anywhere.** Ticket context said "the deployment lane and its graph exist (4364)". Reality: `LaneKinds.Deployment` and the `ExecutionAllowedTransitions` table mention it, and a Program.cs backfill sets `AllowedTransitionsJson` on a lane *named* `deployment` if one exists - but `DefaultBoardFactory.DefaultLanes` (17 lanes) has no such lane and board 3 has none (`GET /api/v2/list/3` statuses: ... review, testing, acceptance ...). Boards "that omit the deployment lane" are the normal case, and on them review -> testing stays allowed for agents. Consequence: a gate on deployment -> testing alone is bypassable by review -> testing; the spec must close that on opted-in boards.
2. **Live `/api/version` does not exist yet.** `curl <internal-url>` = HTTP 200 text/html (the SPA fallback). #245 (4599) is merged to develop but `git merge-base --is-ancestor baabbce origin/main` fails: main (what `C:\buildagents\taskmanager` deploys; build-status commit b7090a03, 2026-09-30) is 9 commits behind develop. A verifier must treat an HTML 200 as "not confirmed" (check JSON content type + parse), and the live demo needs a release merge + redeploy first.
3. **Ordering trap:** `MergedVersionService.TryFillFromMergedPrAsync` runs only when entering a testing-kind lane, and in `ClickUpV2Controller.UpdateTask` it runs after the gates. A gate that compares the task's `MergedInVersion` on deployment -> testing would see null the first time unless the fill is also triggered on entering deployment.
4. **No single transition handler** (same lesson as [[taskmanager-4361-canonical-service-claim-grep-all-mutation-sites]]): the five sites that already call `_mergedVersion` are exactly the five that need the new async check - WorkItemsController Move + MoveToBoard, ClickUpV2Controller.UpdateTask, TasksController.Transition, WorkflowApprovalsController. `VerifyGateService` is static/sync, so the HTTP check is an injected service in the style of MergedVersionService, reusing the existing 422 `{gate, missing, taskId, reason}` contract.
5. jengo-agi side: the review prompt (`AgentCoordinator.cs` ~L5172) and the default `review` lane text both say "move to testing"; jengo-agi does not dispatch a deployment lane, so re-verification belongs in TaskManager (a background check like TaskCheckBackgroundService).

## Disposition
Both open decisions in the ticket carried recommendations; adopted them in the spec (fail-closed for agents only; per-board URL, empty = off) instead of bouncing to needs input - gate is opt-in and reversible. Moved to refined, intent_confidence 65 (the background auto-advance and the review -> testing closure are inferred).

## Takeaway
When a refined split-ticket's "Context (verified ...)" block is written by an agent from a code read, treat each "exists" claim as a hypothesis: `git grep` the seed/default data (not just the constants), probe the live endpoint (content type, not status code), and `git merge-base --is-ancestor` the dependency commit against the DEPLOY branch. See also [[taskmanager-merged-in-version-4599-build-number-via-merge-base-refined]] and [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]].
