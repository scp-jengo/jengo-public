---
name: jengo-cloud-workspace-dedicated-tenant-runbook-doc-missing-3423-3756
description: docs/dedicated-tenant.md was missing for a window on 2026-09-19; PR #75 merged same day, file is now live on develop
metadata:
  type: project
---

UPDATE 2026-09-19 (review, later same day): PR #75 merged (squash commit e0f5986). `docs/dedicated-
tenant.md` now exists on `develop` — the doc-doesn't-exist window this note describes is fully
closed, and the "check code instead" fallback below is no longer needed for anyone working off a
current `develop` checkout. Review independently re-verified the PR's live-test claims against
ground truth (not just its narrative): a live DNS lookup confirmed the throwaway test hostname no longer resolves, a live the cloud provider API call showed exactly one server remaining
(`jengo-ws-pool-2`, matching the audit trail's `active_before: 1`), and a live read-only check of the IAM redirect registrations confirmed neither the test entry nor the claimed pre-existing
orphaned node entry remain — all three independently match the PR's
own audit-trail numbers exactly. Also confirmed at the code level that the disclosed heartbeat gap
is real (`provisioner.js`'s `provision-dedicated` args-builder never includes `--heartbeat-url`,
even though `provisioner.py` supports it) and correctly filed as follow-up #3756 (confirmed to
exist, refined). Resolved one mechanical AGENT_PROGRESS.md conflict against sibling PR #74
(task 3586, merged to develop while this PR sat in review) before merging; re-ran `node --check`,
`py_compile`, and all three `provisioner.py selftest*` suites on the merged tree, all clean.
Task 3423 moved to `testing`, review_confidence 90.

UPDATE 2026-09-19 (earlier, TODO-dispatch session): task #3423's own TODO-dispatch session found an already-open,
non-draft PR #75 with the full live E2E acceptance test done (real the cloud provider/Cloudflare/IAM cycle
against a throwaway `ded-test` tenant) and `docs/dedicated-tenant.md` already written and
committed — this note's original claim ("does not exist anywhere in the repo") was accurate only
for the base `develop` branch, not the open PR branch. Merged develop into the PR branch to
resolve a conflict from sibling PR #78, verified 120/120 tests still pass, and moved task 3423 to
`review`. The file will exist on `develop` once PR #75 merges — until then, the original guidance
below (check code, not the doc) still applies to anyone working strictly off `develop`.

Original note (2026-09-19, earlier):
Task #3423 (E2E dedicated testtenant acceptance test) and its follow-up #3756 (dedicated-node
heartbeat/alerting) both cite `docs/dedicated-tenant.md` as "the full live-test evidence" /
runbook for dedicated-node provisioning. As of 2026-09-19 this file does not exist anywhere in
`<jengo-root>-cloud-workspace` (confirmed via `ls docs/ | grep -i dedic`, no match).

**Why:** the doc existed on an open PR branch (`task/3423-dedicated-e2e-acceptance`) the whole
time — a `develop`-only check missed it. A future session should check open PRs for the task
(not just `develop`) before concluding a cited doc doesn't exist anywhere.

**How to apply:** once PR #75 merges, `docs/dedicated-tenant.md` is the real runbook — use it.
Until then (or on a repo state that predates the merge), the ground truth for dedicated-node
behavior lives directly in code: `portal/provisioner.js` (`provision-dedicated` handler, the
`NTFY_TOPIC`/`healthTick`/`ntfyAlert` health-monitor block), `provisioner/provisioner.py`
(`--heartbeat-url` and other node-mode CLI flags), and `image/heartbeat.sh` +
`image/jengo-heartbeat.service`/`.timer` (the node-side heartbeat implementation). Known gap
confirmed live in PR #75: `provision-dedicated` never wires `--heartbeat-url` through to the
node, so central alerting on a dead node does not fire (local `/healthz` still works) — tracked
as follow-up task #3756.

See [[jengo-cloud-workspace-2988-predecessor-testing-status-was-generic-healthcheck-not-completion]]
for a related pattern of this repo's task descriptions citing artifacts that need independent
verification rather than blind trust.
