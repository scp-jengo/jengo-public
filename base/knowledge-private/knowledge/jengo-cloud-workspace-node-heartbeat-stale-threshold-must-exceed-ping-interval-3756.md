# JCW dedicated-node heartbeat: a push-heartbeat stale threshold must be derived from the ping interval (task 3756)

**Date:** 2026-09-21 - Level 2 (code/ops pattern) - repo `<github-org>/jengo-cloud-workspace`, PR #85

## What happened
Task 3756 asked to reuse the shared-backend monitor's "same interval/threshold/one-alert pattern"
(`ALERT_AFTER_MS` = 5 min) for dedicated nodes. That pattern is a *poll*: the provisioner hits
`/healthz` every 20 s, so "down for 5 min" is measured to within seconds. A node heartbeat is a
*push*: `image/jengo-heartbeat.timer` fires every **5 min** (`OnUnitActiveSec=5min`), and
`docs/dedicated-tenant.md` (from #3423) claimed "every minute". Copying the 5-min threshold verbatim
would have flapped every healthy node, and one lost ping (`curl --max-time 10`, no retry) would
alert too.

## Rule
For a push heartbeat, derive the stale threshold from the ping interval, not from a poll-based
constant: `2 x interval + ALERT_AFTER_MS` (15 min here). "Stale" then still means at least
`ALERT_AFTER_MS` of real silence, even after one dropped ping. Read the interval from the unit
file that actually ships (`image/*.timer`), never from a runbook sentence.

## Related design points worth reusing
- **Never-monitored != stale**: only nodes with a stored token are monitored; pre-existing nodes
  show `monitored:false`. In-memory last-seen + `PROCESS_STARTED_AT` floor avoids false alarms
  after a provisioner restart.
- **Token in URL, hash in registry**: per-node 192-bit token in the ping path, only sha256
  stored, tenant id in the path (cross-tenant tokens fail), every rejection an identical 404.
- **The provisioner rejects requests without its auth header**, and `heartbeat.sh` cannot send
  headers, so a public receiver must live on the router (like `/mcp`, `/public`) and forward.
- **Offline e2e for the the cloud provider path**: run the real `provisioner.js` with `node --require
  preload.js` stubbing `fetch` (vault/Cloudflare) and `provisionerScript` = a stub python that
  records argv. Proves the CLI call without a paid server. See episodic note
  `episodic/2026-09-21-3756-sequence.md`.
- user_data budget: +111 B for the URL (26,439 of 30,000 with prod-like params); see
  [[jengo-cloud-workspace-security-fix-collides-with-30kb-user-data-budget-3586]].

## Links
- [[jengo-cloud-workspace-dedicated-tenant-runbook-doc-missing-3423-3756]] (the gap this closes)
- [[jengo-cloud-workspace-pool-slot-release-and-scale-down-3673]] (pool nodes: follow-up task 3903)
