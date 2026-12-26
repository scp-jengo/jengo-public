---
title: Two green PRs built in parallel composed into a crash and a privacy hole (debate-thermometer 3842 x 3843)
source: JengoWork task 3842 REVIEW dispatch, PR #16 (multi-platform sources / CSV+JSON import) merged after PR #15 (tenants) and #20
type: pattern
date_integrated: 2026-09-24
tags: [review, merge-conflict, parallel-prs, multi-tenant, python, flask, debate-thermometer]
relevance_to_jengo: board 73 runs many agent PRs against one master; every later PR is reviewed against a master that moved under it
---

# Parallel PRs: textually clean is not semantically clean

PR #16 added `POST /import` (own-comment upload -> job -> report). PR #15 (merged first) put every
store call behind a tenant scope (`/t/<slug>/...`, `storage.*(vid, tenant)`), added per-tenant
usage metering and included the same `index.html` for the public and the workspace page. Each PR
had a green suite. The merge conflicts (README, AGENT_PROGRESS, i18n, app.py) were purely additive.
The merged tree still had three defects that neither suite could show:

1. **Eager dict lookup defeats a guard.** `_count_usage(tenant, JOB_USAGE[kind])` looks fine
   because `_count_usage` starts with `if tenant:`. But `JOB_USAGE[kind]` is evaluated as an
   ARGUMENT, before the guard, and also for public jobs (tenant None). #16's new job kind
   `import` was not in #15's table, so every import job raised `KeyError` right after saving the
   first report (before the translation), public or not. Fix: add the kind; a test that runs a job
   of every kind through `_run_job` is the real guard.
2. **A helper that was never told about the new scope.** #16's `_measured_platform(vid)` read the
   public store. In a workspace it returned `None`, so `/t/<slug>/remeasure` refused the
   workspace's own YouTube reports (regression of #15's feature) and `/t/<slug>/analyze` could
   overwrite an imported report. Any helper written before a scope existed defaults to the old
   scope; grep the new PR for every `storage.` / helper call and check it takes the scope.
3. **A shared partial included in a page that gained a second scope.** `_import_panel.html`
   was included on the workspace index and posted to the PUBLIC `/import` (`script_root` only).
   A member's private data would have landed on the public overview. Fix: route
   `/t/<slug>/import`, `scope_prefix()` in the panel, and tenant-specific privacy copy (the
   public copy said "shown on the public overview").

## How it was found / how to repeat
- After the conflict resolution: run the merged suite, then grep the PR's new code for every call
  that the sibling PR made scope-aware (`storage.exists(`, `load_report(`, `_start_job(`,
  table lookups by kind) and every template include that the sibling made scope-aware.
- Write tests for the interaction (`tests/test_import_tenant.py`) and mutation-check them: revert
  each fix and confirm a test fails (4/4 did; the usage-kind mutation broke 3 tests).
- Run ONE real end-to-end in the new scope (real server on a scratch data dir, Playwright upload
  from `/t/acme/`, real Claude CLI, 86 s): stored in the private store, `/health` reports 0 public
  reports, anonymous GET 302 to login, no author or comment text in the stored JSON. Note that
  with `DEV_FAKE_LOGIN=1` a Playwright request context follows the login redirect and logs
  itself in as admin, so an "anonymous" 200 is the fake login; use `curl` without redirects.
- Kill the scratch server by the listener PID (`Get-NetTCPConnection -LocalPort`), never by image.

Related: [[review-windows-backslash-video-id-walks-into-tenant-private-store-3843]],
[[debate-thermometer-sources-3842-fetcher-interface-import-real-run-found-video-wording-and-crlf-edit-trap]],
[[debate-thermometer-multitenant-3843-adopt-finished-pr-verify-isolation-shadow-widget-cross-origin-deploy-list-gap]]
