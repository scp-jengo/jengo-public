---
title: Worklog reports (4375, PR #271) merged - the new /api/worklog controller skipped WorklogAccessFilter, so a tenant-bound account read the reports
source: task 4375 review of <github-org>/taskmanager PR #271 (merged cec3333, task to testing, review_confidence 72)
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, worklog, access-gate, tenant-isolation, code-review, reporting]
relevance_to_jengo: any new controller under /api/worklog is silently ungated unless it opts in; the confinement middleware trusts the path prefix
---

## What happened
PR #271 adds read-only `/api/worklog/reports/*` (overview, effort by person/task/board/client/sprint/phase,
costs/margin inputs, estimates + calibration + trend, CSV) and a Reports tab. The guardrail design was good
(four data classes as separate blocks, other people's activity redacted server-side in person grouping, costs
admin-only, EffortRevisions history so estimates are compared at the moment work started).

The gap: `WorklogReportsController` had `[Authorize]` and its own `IamAuthorization.IsCustomer` check, but not
`[ServiceFilter(typeof(WorklogAccessFilter))]`, which every other `/api/worklog` controller carries (task 4376).

## Why nothing caught it
- `Program.cs` confines a worklog-scoped key to the `/api/worklog` PATH PREFIX and leaves the scope check to the
  per-controller filter. A new controller under that prefix is therefore open to every scoped key and
  to every tenant-bound account unless it opts in.
- `WorklogPermissions.IsTenantAccount` = `IsCustomer || TenantId != null` (fail closed); the controller's own check
  was only `IsCustomer` (the `customer` role claim). A user with a TenantId and no customer role passed it.
- The existing guard test `SiblingWorklogControllers_honourTenantIsolationAndKeyScopes` lists the sibling controllers
  by name (inference, calendar). A new controller is not in the list, and the PR's own `Customers_getNoWorklogReports`
  only used a `customer`-role user.
- 2014 passing tests prove nothing about a gate nobody tested.

## How it was found and fixed
Compared the new controller's attributes with the period-summary controller (`[ServiceFilter(WorklogAccessFilter)]`
+ comment "same gate as WorklogController"), then a throwaway test: tenant-bound non-customer user ->
`/api/worklog/entries` 403, `/api/worklog/reports/overview` 200. Fix = the one attribute + regression test
`Reports_sitBehindTheWorklogAccessGate_likeEveryOtherWorklogController` (red without the attribute: Expected Forbidden,
Actual OK). The only scope that skips read is `worklog:billing`, which only a human admin can mint, so the
scope half of the gap is low impact; the tenant half is the real one.

## Reusable checks
- New controller under `/api/worklog/`: grep it for `WorklogAccessFilter`; probe with a user that has `TenantId` set
  and an empty `IamRoles` (not only the `customer` role).
- Structural fix worth making (not done here): a reflection test that walks every controller whose route starts with
  `api/worklog` and asserts the filter is present, so the next one cannot forget it.
- Read-only reports answer GET only, so `WorklogWriteFilter` (idempotency/audit of writes) is not needed.

## Other findings (not blocking, left for the owner)
- All existing estimates are backfilled as `unverified`, so the calibration table is empty until new tasks finish or
  `includeUnverified=true`.
- Billable value = approved hours x rate snapshot; billing-bridge rounding is not applied (margin inputs, not an invoice).
- Overview session block is not narrowed by board/client.
- Startup self-heal: EffortRevisions is a NEW table created before any save can write to it; the PublicId backfill
  SaveChanges earlier in startup does not touch Effort, so no ordering risk.

## Tooling notes
- <ci-account> fine-grained PAT: `vault-api.py credential <project> <id>` prints a banner before the JSON; parse from the first
  `{` and use as `GH_TOKEN` for `gh` (see [[ci-account-github-token-in-vault]]). Plain `git push` over the
  credential store also worked.
- Bash tool: a failed `python - <<EOF` on one line does NOT stop a later `git add ... && git commit` on the next line;
  a conflict-marker file was committed locally (not pushed) and amended. Chain with `&&` or check the exit status first.
- Full API suite takes ~3.5-4 min; one unrelated attachment test failed once in the full run and passed alone.

Related: [[taskmanager-worklog-four-eyes-4687-pr278-round2-approved-merged-enumerate-state-writers-and-scratch-webroot-recipe]]
