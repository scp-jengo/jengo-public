---
title: Pool slot release + scale-down (task 3673) - what was already there, what was missing, three traps
source: JengoWork board 31 task 3673; jengo-cloud-plane PR #17, jengo-cloud-workspace PR #84
type: discovery
date_integrated: 2026-09-21
tags: [jengo-cloud-workspace, jengo-cloud-plane, shared-pool, slot-model, scale-down, fail-closed, idempotent-delete]
relevance_to_jengo: Any future task that touches pool lifecycle (3674 tuning, restore-from-archive, GDPR hard delete) starts from this map instead of re-deriving it.
---

## The brief was half-shipped already
The task said "deprovision frees the slot automatically (usage = query over active subscriptions)".
That is only true if the deprovisioned tenant also leaves the query's join key. `UsedSlotsAsync`
joins `Tenant.NodeId` with active subscriptions; the existing `DELETE /api/tenants/{id}/workspaces/{wid}`
only set `Workspace.Status = "deprovisioned"`. The account stayed on the node and the slot stayed used
forever. `image/pool-deluser.sh` and the portal `DELETE .../users/{user}` route had ALREADY shipped
inside the 3671 PR (the script header even says "taak 3673") but nothing in the plane called them.
Lesson: "X happens automatically because Y is a query" needs a check that the state change actually
changes Y's inputs. Predecessors 3671/3672 were still `busy` though merged and released (plane v0.2.0,
workspace v0.3.x/0.4.0): trust `gh pr list` + git log over the status field.

## Design that shipped (plane `PoolLifecycleService`, all knobs config)
Release -> retention -> scale-down, each step only after the previous one is confirmed. Release when a
tenant has no live workspace (immediately) or a cancelled subscription older than 60 min (plan switch
and `suspended` never count). Retention: 14 days, then `archivesOnly` purge. Scale-down: node empty +
no un-purged archive + idle 60 min + no waiting customers + more than `PoolMinNodes`(1) serving, one
node per cycle. `Node.Status = "deleting"` is persisted before the minutes-long delete so the
active-only allocator stops placing on it; a second emptiness check after the flip closes the race.
Audit = `PoolAccountReleases` + `Nodes.EmptySinceUtc/DeletedUtc` + `GET /api/admin/pool/audit`.

## Three traps worth remembering
1. **404 is not "already gone".** An idempotent delete that treats 404 as success turns into
   fail-open when the client is deployed before the server: a portal without the new route also
   answers 404, and the plane would book a running (paid) server as deleted. Fix: the portal says
   `{"gone":true}` explicitly; the client counts only that. Applies to every "treat 404 as done" client.
2. **Name globs over accounts that contain `-<digits>`.** Pool accounts are `name-<userId>`, archives
   `<name>-<YYYYMMDD>-<HHMM>.tgz`. The old `--purge` glob `<name>-*.tgz` would also delete the archives
   of `klant-5-3`. Match exactly with a regex. Deterministic account names also mean a returning
   customer can get the same name back, so the retention purge must be `--archives-only` (never a
   full `--purge`, which would kill the live account).
3. **Deleting a server must not be decided by the DB alone.** The portal re-reads the node's
   `/etc/jengo-node/pool-users.json` and archive dir over SSH and answers 409 if anything is there;
   an uninspectable node is 502. Two independent locks on an irreversible action.

## Verification notes
No CI on either repo: I ran the suites myself (plane 78/78, portal 168/168) and mutation-checked the
guards (remove the guard -> tests fail). `provisioner.js` boots a server on import and runs
`git config --global --add safe.directory *` at start: smoke it with `JENGO_PROV_CONFIG` pointing to a
temp config, `GIT_CONFIG_GLOBAL` to a temp file and an unresolvable ssh hostname, so nothing on the host
changes. The success path of a real node delete needs the vault token and was not run.

Related: [[jengo-cloud-workspace-provisioner-acl-race-and-profile-cleanup-gap-3782]],
[[jengo-cloud-workspace-security-fix-collides-with-30kb-user-data-budget-3586]],
[[jengo-cloud-workspace-wildcard-tls-dns-inplace-reprovision-3586]].
