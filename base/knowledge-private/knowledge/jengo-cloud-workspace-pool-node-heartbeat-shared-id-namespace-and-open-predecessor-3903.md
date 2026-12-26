# JCW pool-node heartbeat (task 3903): pool names and tenant ids share no uniqueness guarantee, and the shared lib lives only on an open PR

**Date:** 2026-09-21 - Level 2 (code/ops pattern) - repo `<github-org>/jengo-cloud-workspace`, refinement pass

## What happened
Task 3903 is the pool-node follow-up of #3756 (dedicated-node heartbeat, PR #85). The ticket says
"reuse `portal/lib/node-heartbeat.js` ... extend the path/lookup beyond tenants". Two things were
not visible from the ticket text:

1. **The shared code is not on `develop`.** PR #85 is still OPEN, so `node-heartbeat.js`,
   `nodeHeartbeatTick`, the router receiver and `nodeHealth`/`nodeBeats` exist only on
   `origin/task/3756-dedicated-heartbeat`. Refined with PR #85 as a HARD PREDECESSOR (first
   Done-when checkbox), status `refined` (a predecessor chain alone is not a `needs input` reason).
2. **Receiver path `/internal/heartbeat/<id>/<token>` mixes two registries.** Pool machine names
   (`^[a-z][a-z0-9-]{1,20}$`, `t.machines`) and tenant ids (`^[a-z0-9-]{2,30}$`, `t.tenants`) both fit
   the same regex, and `slugTakenReason()` (provisioner.js) only compares the *hostname* against
   dedicated tenants' `placement.url` plus a Cloudflare DNS check. A shared tenant (no placement)
   with the same id as a new pool node is not rejected. Reusing the two-segment path would make the
   lookup ambiguous; the in-memory maps (`nodeBeats`/`nodeHealth`, keyed by id) would also collide.

## Rule
When extending a per-entity mechanism to a second registry, do not assume the ids are disjoint just
because they look different: check what the create-time uniqueness guard actually compares. Give the
new registry its own path segment (`/internal/heartbeat/pool/<name>/<token>`) and its own state key
(`pool:<name>`), so a token from one registry can never validate against the other.

## Verified facts for the implementer
- Node side is already done for pool nodes: `image/setup-pool-node.sh` installs
  `jengo-heartbeat.timer` (lines ~96-105); `cloud-init.node.tmpl.yaml` renders `HEARTBEAT_URL`;
  `provisioner.py` accepts `--heartbeat-url`. Only the central wiring is missing.
- Pool machine records (`t.machines`) have `createdAt`, no `provisionedAt` - use `createdAt` as the
  "since" floor. Machines are removed from `t.machines` by the 3673 delete route, so the tick's
  "clean up unwatched ids" step also covers scale-down (no alert for a deliberately deleted node).
- Pings arriving before the create call returns (create is synchronous, up to 15 min) hit an unknown
  machine and get the uniform 404; harmless, because the stale threshold (15 min) is measured from
  `createdAt` and the first ping lands within 5 min of the record being written.

## Process notes (this session)
- `skills/clickup-refinement.md` is ~700 KB; `Read` refuses it whole. `Grep '^#{1,3} '` for the
  phase headings, then `Read` with offset/limit for Phases 2-4.
- Ambient `gh` cannot see `<github-org>/*` repos; `GH_TOKEN=<vault PAT> gh pr view ...` works.
- Description drafting: assert `len(DESC) <= 2485` and ASCII-only *before* the PUT in the same script
  (chained), so an over-cap draft aborts with no write. It aborted twice here, zero live damage.

## Connections
- [[jengo-cloud-workspace-node-heartbeat-stale-threshold-must-exceed-ping-interval-3756]] (the mechanism being extended)
- [[jengo-cloud-workspace-pool-slot-release-and-scale-down-3673]] (delete route that removes machines)
