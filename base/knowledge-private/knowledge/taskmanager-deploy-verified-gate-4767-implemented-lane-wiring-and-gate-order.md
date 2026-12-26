---
title: TaskManager 4767 deploy-verified gate - implemented (PR #255 + jengo-agi #244); gate order, lane wiring and test-actor facts
source: JengoWork task 4767 (board 3), TODO implementation 2026-10-02
type: pattern
date_integrated: 2026-10-02
tags: [taskmanager, deploy-verification, gates, execution-lanes, allowed-transitions, tests]
relevance_to_jengo: anyone adding another agent-only gate to the five TaskManager move paths, or opting a board into the deployment lane, hits the same four facts.
---

# What was built
`DeployVerificationService` (injected, async; reuses the 422 `{gate, missing, taskId, reason}` contract with gate `deploy_verified`) at Move, MoveToBoard, Transition, the v2 status PUT and Approve (fill only, a human decision). Board setting `Boards.VersionUrl` via `PUT /api/boards/{id}/deploy-verification` (admin human only). Background re-check service. jengo-agi sends an approved review to `deployment` on boards with that lane. Docs: `docs/deploy-verified-gate.md` in taskmanager.

# Facts worth knowing
1. **Gate order:** in `WorkItemsController.Move` the comment gate (task 750) runs BEFORE any later gate, so an agent review -> testing test needs a comment first (`POST /api/v2/task/{id}/comment`) or it fails with gate `comment`, not yours. Put new agent gates after the exec-release gate and test with a comment in place.
2. **Adding a lane to an existing board does not wire agent transitions.** `AllowedTransitionsJson` (task 4364) is seeded by lane name only at board creation, so a `deployment` lane added later is unreachable for agents from review (403 "not in the allowed transitions"). `BoardsController.AddSwimlane` now wires a new deployment-kind lane (before testing, added to restricting review lanes).
3. **Agents cannot go todo -> review** (4364 guardrail: todo -> busy -> review), which is exactly the lane move task 4766 hands to the orchestrator; a hand-run agent session must do busy first and post a comment after entering busy.
4. **Test actors:** "admin human" = an API-key client whose User has `IsAgent=false` (IsAdmin via the key transport); the cookie login is a NON-admin human. `TestHttpEndpoint` (real local HTTP stub) needed a `ContentType` property to model HTML-vs-JSON answers.
5. **Gate-config write paths (lesson from the 4677 review):** the gate is keyed on lane KIND, so an agent relabeling/deleting/creating a deployment lane, or clearing the URL, switches it off; all three are refused for agents in the same PR.

# Still open (human)
Live `/api/version` answers the SPA page until develop is released to main and redeployed; board 3 needs the lane + URL; jengo-agi merge self-deploys. See [[taskmanager-deploy-verification-4767-lane-not-seeded-live-version-endpoint-undeployed]] and [[review-reconcile-deletes-enforcement-rows-on-lane-rename-agent-switch-off-4677]].
