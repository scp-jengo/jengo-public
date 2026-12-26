---
title: TaskManager 5944 - the deploy-verified gate opts a board in on lane presence alone (WF-5 regression); the ticket named 2 red tests but there are 3, and no test drives the gate with a phase-only version URL
source: JengoWork task 5944 (board 3, TaskManager), refinement handler run 7, 2026-10-19; verified by running the tests on origin/develop 73fd6199
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, deploy-verified-gate, wf-5, regression, opt-in-rule, test-coverage-gap, refinement, handler-session]
relevance_to_jengo: whoever implements 5944, and any refinement of a "N tests are red after PR X" ticket - the stated count and the stated cause are claims to run, not facts to copy
---

# 5944 - gate opt-in = lane presence (WF-5), 3 red tests, and a coverage gap that hides the wrong fix

## What the ticket said vs what running the tests showed
- Ticket: after WF-5 (PR #541, commit 635df666) two tests are red: `VerifyGateApiTests.AgentMove_intoTestingLane_isAllowed` and `AgentClickUpV2StatusUpdate_toTestingLane_isAllowed`. Cause named in `DeployVerificationService.CheckMoveAsync`: `boardOptsIn = board VersionUrl set OR the board has a deployment lane`.
- Confirmed by reading the code (the non-deployment branch returns the `deployment` refusal whenever a deployment lane exists, so lane presence alone opts in) AND by running the three neighbouring classes on a throwaway worktree of origin/develop 73fd6199: `VerifyGateApiTests` + `DeployVerifiedGateApiTests` + `MultiDeployPhaseApiTests` = 80 tests, 77 pass, **3 fail**. The third is `DeployVerifiedGateApiTests.BoardWithoutAVersionUrl_IsUnchanged_ForAgents`, which already is the "deployment lane, no URL -> agent review -> testing allowed" test the Done-when asked to ADD. The ticket's "add a test" line was already satisfied by an existing, red test; only a run could show that.
- Before #541 `CheckMoveAsync` returned null as soon as the board had no URL (`if (string.IsNullOrWhiteSpace(versionUrl)) return null;` ahead of the lane check). #541 moved the URL resolution per phase and loosened that early return.

## Why the obvious fix is a trap
- "Just revert to board-URL-only" turns all 3 red tests green and keeps every existing test green, but silently reopens review -> testing on multi-deploy boards whose only URLs live on deploy phases (`ConfigJson.versionUrl`). `MultiDeployPhaseApiTests` only drives the background sweep (`DeployVerificationBackgroundService.RunOnceAsync`); nothing drives `CheckMoveAsync` with a phase-only URL. A fix can pass the whole suite and still break the gate. The refined spec therefore adds a test (deploy phase with its own versionUrl, no board URL -> agent review -> testing refused, `missing: ["deployment"]`, version endpoint never called) and a mutation check in the Done-when.
- "Deploy phase has a ConfigJson" is the wrong opt-in test: the DTAP default board's Development deploy phase ships `{"deployTarget":"development"}` (`DefaultBoardFactory.DtapPhaseDefaults`) - config present, no URL. The sweep selects boards by `ConfigJson != null` (harmless there, it skips items without a URL), which is exactly why that predicate looks plausible. The correct predicate is `DeployPhaseConfig.Of(phase)?.VersionUrl != null` (it also drops malformed JSON and non-http(s) URLs), the same rule `CheckMergedVersionWriteAsync` already inlines.
- Reach: `CheckMoveAsync` is also called by the server-side auto-advance paths (`TransitionEventService` always as an agent, `ConfidenceAutomationService` when an agent set the score), so on a URL-less board the automatic advance into testing is refused too, not only manual agent moves.

## Reusable lessons
1. A regression ticket that lists N red tests: run the whole test classes of the same contract (here three classes, ~3 min) before writing the Done-when. A sibling test of the same contract can be red too, and it may already be the regression test the ticket wants added.
2. When the fix direction is "restore the old rule", ask which new-feature test would distinguish the old rule from the intended one. If none exists, the Done-when must include it plus a mutation check (restore the bug -> named tests red; restore the old rule -> the new test red).
3. "Config present" is not "feature configured": check what the default seeds put in a config blob before using its presence as an opt-in switch.
4. Cheap way to verify a ticket's claims from a refinement session without touching the shared base repo (which sat on a stale `main`, bab5d998): `git fetch origin develop`, read with `git show origin/develop:<path>`, `git worktree add --detach C:/projects/<repo>-<id>-verify origin/develop`, `dotnet build <tests> --no-incremental` (about 1 min), `dotnet test --no-build --filter "FullyQualifiedName~A|FullyQualifiedName~B"` (about 3 min), then `git worktree remove --force`. The tests are WebApplicationFactory integration tests, so no database or server setup is needed.

## Handler-session facts met in the same run (see the 5958 doc for the correlation-id bug itself)
- Refinement lane reproduces it too: the prompt carried no `sh-` id (only the orchestrator's `run-...` id), a handler-outcome probe with it returned 404 and recorded nothing, so the outcome went out as a comment.
- A description-only PUT on a task that already holds value/effort/urgency/intent did NOT auto-advance it: status stayed `refinement backlog`, no hold, scores untouched, the open handler run stayed `dispatched`. The auto-advance seen on tasks 392/3054 needs the three trigger fields in the same PUT.
- The Write tool answered "updated" for `C:/temp/comment_5944_body.json`: a stale file from an earlier session with the same task-stamped name was there. Overwriting whole and reading the body back before the POST was enough; the task id in the file name does not make it fresh.

## Cross-connections
- `jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md` (why the outcome could not be filed).
- `taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order.md`, `taskmanager-5448-deploy-gate-non-code-exemption-explicit-mark-only-pr425-task-reached-acceptance-mid-session.md` (the gate's other branches).
- `taskmanager-review-stage-5269-negative-test-gate-masking-deploy-gate-opt-in-release-deploy-outage.md` (an earlier time the gate's opt-in rule hid a problem).
- `deploy-gate-must-check-against-known-truth-not-self-declared-config.md` (same family: what a gate trusts to decide it applies).
- Memory note `feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first.md` (why the build above is `--no-incremental`).
