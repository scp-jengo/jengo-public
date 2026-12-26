---
title: Pool-node heartbeat (3903): execFileSync error messages leak argv secrets, and a preload-stub round trip proves provisioner+router end to end
source: task 3903, jengo-cloud-workspace PR #86 (builds on PR #85 / task 3756)
type: pattern
date_integrated: 2026-09-24
tags: [jengo-cloud-workspace, provisioner, heartbeat, secrets-in-logs, execFileSync, smoke-test, node]
relevance_to_jengo: any provisioner/CLI wrapper that passes a per-resource secret as a command-line argument will write that secret into logs on failure
---

# What happened

Task 3903 gave pool nodes the same heartbeat monitoring dedicated nodes got in 3756:
per-node token URL passed as `--heartbeat-url` to provisioner.py, only sha256 stored,
receiver + stale alert reusing `portal/lib/node-heartbeat.js`.

# Insight 1: argv secrets leak through `e.message` of `execFileSync`

`child_process.execFileSync` builds its error message as `Command failed: <file> <all args>` +
stderr. The pool/dedicated create handlers logged `e.message` and returned
`String(e.stderr || e.stdout || e.message)` on failure, so a failed create wrote the full
`--heartbeat-url https://.../<token>` into `provisioner.log` and the 502 body. The token was
unusable in that case (its hash is only stored after success) so the impact was low, but the
same pattern would leak a REAL secret the moment a value that is stored survives a failed call.
Fix used: `redactHeartbeatTokens(text)` in the lib (regex on `/internal/heartbeat/.../<32 chars>`),
applied to both the log line and the response of both create handlers. A smoke step forces the
CLI to fail and asserts the token is in neither the log nor the response.
Rule: when a wrapper passes a secret in argv, redact `e.message` and `e.stderr` before logging or
returning them; do not assume "the token was never stored" makes the leak harmless.

# Insight 2: put the decision in the lib, keep the tick a thin loop

The dedicated healthTick step lived inline in provisioner.js (untestable: the module starts a
server on load). Adding pool nodes as a second inline loop would have duplicated the stale logic.
Moving the whole step into `tickNodes(registry, {beats, health, now, startedAt, staleAfterMs})`
(returns events, cleans state of vanished nodes) made "exactly one stale per outage, recovered on
ping, deleted node leaves no state, unmonitored never flagged" plain unit tests, and dedicated and
pool share one path. Pool names and tenant ids are both free slugs, so they need separate URL
shapes (`/pool/<name>/<token>`, different segment count) and separate state keys (`pool:<name>`,
`:` cannot occur in a tenant id).

# Insight 3: round trip on real processes with a `-r` preload

`provisioner.js` and `router.js` need Windows/vault/the cloud provider/ssh, so they are normally only
unit-tested. A throwaway harness (temp dir, not committed) spawns both as REAL child processes:
`node -r preload.js provisioner.js`, where the preload replaces `globalThis.fetch` (vault, Cloudflare,
ntfy.sh -> file) and wraps `child_process.execFileSync` for `ssh`; `pythonExe` is set to `node` and
`provisionerScript` to a stub CLI that records its argv. Timers are shrunk through the existing env
knobs (JENGO_HEALTH_INTERVAL_MS, JENGO_ALERT_AFTER_MS, JENGO_NODE_HEARTBEAT_INTERVAL_MS), so
"silent 15 min" becomes 3 s. This proved create -> ping via router -> 204 -> health -> stale once ->
recovered -> delete -> re-create in about 25 s. Gotcha: `online` flips on the NEXT health tick after
a ping, so assert `lastSeen` immediately but `online` only after one tick.

# Related

- jengo-cloud-workspace-node-heartbeat-stale-threshold-must-exceed-ping-interval-3756.md (why 15 min)
- jengo-cloud-workspace-pool-node-heartbeat-shared-id-namespace-and-open-predecessor-3903.md (the refinement)
- Open, unchanged from #85: the IIS `/workspace/internal/*` path is unproven live; ntfyTopic is unset in prod.
