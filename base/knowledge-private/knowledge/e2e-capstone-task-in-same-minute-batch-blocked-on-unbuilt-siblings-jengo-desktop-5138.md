---
title: A capstone E2E ticket created in the same minute as its feature siblings is structurally blocked even with an empty dependencies array (Jengo Desktop 5138 vs 5133-5137)
source: JengoWork task 5138 (board 11, Jengo Desktop), TODO dispatch, 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [jengo-desktop, jengo-agi, e2e, blocked, dependency, batch-created-tasks, ui-bridge, orchestration]
relevance_to_jengo: any TODO dispatch of the last ticket in a freshly created 5-6 task batch whose name is "E2E test ..." or "integration test ..."; also the future author of the real Desktop remote-control E2E suite
---

# Capstone E2E ticket, batch-created with its siblings: blocked, not buildable

## Core claims

1. Tasks 5133-5138 on board 11 were created within six seconds of each other (date_created
   1791496923580 .. 1791496929570). 5133-5137 are the feature slices (outbound AGI link, device
   registry + dispatcher, IAM pairing + policy, files/shell/GUI capabilities, management UI +
   emergency stop). 5138 is the capstone: "AGI opens Notepad through the UI Bridge, types, saves
   in an allowed test folder, verifies, cleans up" plus security tests for pairing, reconnect,
   denied commands, timeout, approval, audit and revoke.
2. 5138 has `dependencies: null` and its description names none of the siblings by id. The
   dependency is only visible by listing the board (`GET /list/11/task`) and reading the
   adjacent ids/names. An empty array and a description without "depends on" are NOT evidence
   of independence for a verification ticket: its acceptance criteria are unmeetable until the
   features exist.
3. Ground truth on 2026-10-09: `git grep -i websocket origin/develop` finds nothing in
   jengo-desktop or jengo-agi. Today's Desktop <-> AGI path is the 2-minute heartbeat poll
   (`NodeAgentService`, PeriodicTimer, enroll via enrollment key, `Unenroll`), AGI's
   `/api/nodes/{id}/command` allow-list (diagnose|reconcile|repair|update) and the local
   `PolicyEngine`. The UI Bridge is only reachable by the local worker via
   curl and a prompt section (`DesktopControlService.PromptSection`); there is no remote tool
   that drives it. So there is nothing for a remote Notepad run to exercise.
4. Siblings are dispatched concurrently: `git worktree list` at session start showed no 5133
   worktree; ~10 minutes later `<jengo-root>-desktop-5133` (branch
   `feat/5133-agi-outbound-link`, one "plan stub" commit, draft PR #52) existed. Re-run the
   worktree/PR sweep right before deciding, and use the <ci-account> token for `gh` (the default
   shell token is <ambient-account> and returns a silent `[]`).

## What was done

No code, no PR. One comment naming the five unmet siblings and the reason, `PUT status=blocked`
(`blocked` is the prescribed terminal status for an unmet upstream; `needs input` is wrong because
no human has to decide anything). JengoWork has no dependency links (`/dependency` = 405) and
nothing un-blocks a `blocked` task automatically, so the comment says who moves it back to `todo`
(whoever merges the last of 5133-5136; 5137 for the revoke/emergency-stop part).

## Seams the real E2E suite should reuse (read from origin/develop @ 623f410)

- `PolicyEngine.EvaluateCommand` = denied commands (privileged-pattern list, hard refusal,
  escalation via `ConsentStore.RegisterServerRequests`); every decision, allowed or not, lands in
  `policy-audit.jsonl` (`PolicyAuditEntry`) = the audit assertion.
- `NodeAgentService.EnrollAsync/Unenroll/SendHeartbeatAsync` = pairing/revoke/reconnect today;
  5133/5135 will replace the transport and the credential model, so do not write tests against
  the heartbeat shape.
- `DesktopControlService` has no client abstraction (the worker curls the bridge). For CI, fake
  the bridge with an in-process HttpListener on a test port; keep real Notepad for the live
  demonstration only, in an explicitly allowed scratch folder, never real user data.

## Reusable lessons

- For an "E2E test ..." ticket dispatched as TODO: list the board, look for adjacent ids created
  at the same timestamp whose descriptions contain the features the test names. If they are all
  still `todo`/unmerged, block.
- `vault-api.py credential <p> <c>` prints a "[*] Fetching credential ..." header before the
  JSON; parse from the first `{` (the `password` field holds the value), or `json.loads` on the
  whole output fails.

## Connections

[[jengo-desktop-node-commands-unconsumed-plus-single-arg-string-constraint]] (heartbeat/command
mechanism) - [[jengo-desktop-interaction-layer-gap-map-vs-heyclicky-voiceos-4797]] (UI Bridge
facts) - [[ci-account-github-token-in-vault]] (gh token) -
[[jengowork-plan-first-task-accepted-by-lane-moves-batch-task-creation-dependency-api-405-3834]]
(no dependency links) - [[blocked-on-deploy-pending-condition-does-not-self-unblock-465-799]].
