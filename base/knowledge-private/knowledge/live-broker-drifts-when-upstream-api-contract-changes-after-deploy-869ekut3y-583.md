---
title: A working, E2E-verified broker can silently rot when the upstream API it calls changes its contract after deploy
source: JengoWork task 583 (JIT vault access), old ClickUp id 869ekut3y, 2026-08-25
type: pattern
date_integrated: 2026-08-25
tags: [jit-access, vault, api-drift, silent-failure, scheduled-task, already-shipped, live-verification]
relevance_to_jengo: extends the "already-shipped, unlinked from ClickUp" family with a case where the shipped work was real and E2E-proven at the time, but had since gone live-broken with zero alerting
---

# A working, E2E-verified broker can silently rot when the upstream API it calls changes its contract after deploy

## Core Claims

1. "E2E-verified at deploy time" is not the same as "still working today." The JIT vault-access broker (`jengo-system-private/tools/vault-access/`) was built, deployed, and genuinely E2E-tested with two real phone-tap approvals on 2026-08-19 — then the vault it calls (`owner/passwordmanager`) merged PR #34 renaming the `POST /api-keys` request field from `projectIds: [int]` to `projectAccess: [{projectId, maxAccessLevel}]`. A subsequent deploy of the vault backend brought the live API in line with that change. Every real mint request from the broker started 400ing, and the nightly `VaultAccessKeyCleanup` scheduled task (which calls the same renamed endpoint) failed silently every night since — `Get-ScheduledTaskInfo` showed `LastTaskResult: 1` with nobody watching.
2. Compounding failure with zero external signal: the broker's Python process itself was also not running (port dead, no supervisor, no crash alert) by the time this task was picked up 6 days later. Two independent silent failures stacked on top of a real, working, already-shipped feature — and nothing about ClickUp/the orchestrator surfaced either, because the feature was linked only via an old ClickUp task id (869ekut3y) in a commit message, never propagated to the new JengoWork task (583) that migrated it.
3. A code comment asserting a specific API path ("the real externally-reachable path is /api/api-keys, not the bare /api-keys the controller's own [Route] attribute suggests") was itself stale/wrong by the time this task ran — live testing showed the OPPOSITE (`/api-keys` bare works, `/api/api-keys` 405s). Do not trust an in-repo comment's claim about a live third-party/sibling-service API's routing behavior without re-verifying it against the actual live endpoint; comments like this drift the same way payload shapes do, and drift in the same direction (both were "written when true, now false").
4. Live-testing a "should be read-only" scoped credential is not optional even when the higher-level scoping guarantee (which project) checks out. Minting a real read-only key through the broker and attempting a write against its own scoped project exposed a second, independent enforcement gap (tracked and fixed separately) that the project-scoping check alone would never surface. A Done-when phrased as "works only on the requested projects" bundles at least two separable guarantees (which projects; which operations) — verify each one with its own live negative test, not just one happy-path + one obviously-wrong-project test.

## Concrete Mechanism

- Route drift: `[Route("api-keys")]` on `ApiKeysController` (no `/api` prefix in the attribute) is the actual live route. A prior session's comment claiming a reverse-proxy only forwards `/api/*` was never re-verified after being written and was wrong by the time this session tested it directly (`curl`/`requests` against both paths, comparing status codes and body shape).
- DTO drift: `CreateApiKeyRequest.ProjectIds: List<int>` was renamed to `ProjectAccess: List<ApiKeyProjectAccessRequest>` (`{ProjectId, MaxAccessLevel}`) in `owner/passwordmanager` commit `7ae51ee` / PR #34 (merged 2026-08-09, i.e. *before* the broker was even built on 2026-08-19 — the broker was built against a deploy that hadn't yet picked up an already-merged change, then a later deploy caught up and broke it).
- Detection method that worked: don't trust the repo's own claims about the live contract. Log in as the broker's own real service account (vault entry), hit the real endpoint with the code's current payload, read the *actual* validation error (`{"errors":{"ProjectAccess":["...required"]}}` names the real expected field directly), and binary-search the fix from there. Then re-verify the full chain live: submit a real request through `request_vault_access.py`, approve it by hitting the exact tap-link URL a phone approval would use (`GET /api/approve/<id>?t=<secret>`), poll `/api/status/<id>` for the real key, and drive real scoped/non-scoped/expired HTTP calls with it — not a mock.

## Why This Matters for Jengo

- A "built + deployed + E2E-verified" commit message is a snapshot, not a standing guarantee, whenever the feature calls another service that ships independently (here: two separate GitHub repos, two separate deploy cadences, no contract/integration test tying them together). Any broker/adapter-shaped tool built against a sibling service's HTTP API should be re-verified live before being trusted as still-working, especially after any gap of days, not just re-read from its own source.
- Scheduled-task health (`Get-ScheduledTaskInfo -TaskName X | Select LastTaskResult`) is a two-second, zero-cost check that caught 6 days of silent nightly failures nobody else would have noticed — worth running proactively on any Windows-scheduled-task-backed automation being touched or reviewed, not just when explicitly investigating a failure.
- When a Done-when says a scoped credential "works only on X", decompose it into every independent guarantee it implies (which resource; which verbs; expiry; revocation) and live-test each one separately with a real negative case, not just the positive path. This is what surfaced the second bug that a scoping-only check would have missed entirely.

## Cross-references

- [[jengoagi-orchestrator-requeues-already-shipped-tasks]] — same root shape (old-id work not linked to new task id), but this case adds "and it had genuinely rotted in the meantime," not just "was already fine and just needed reconciling."
- [[github-multi-account-workflow]] — the account-fallback technique (embedded PAT in a sibling repo's `.git/config`) was needed here too, to reach `owner/passwordmanager` under the `<ambient-account>`-defaulted `GH_TOKEN` env var.
