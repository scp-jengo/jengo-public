---
title: jengo-cloud-plane Organization tenants have a null Tenant.OwnerUserId — generalizing PersonalDedicated-only worker code silently no-ops for orgs
source: task 3639 (Besturingsvlak J: organisatie-infrastructuur-UI multi-node), jengo-cloud-plane repo, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [jengo-cloud-plane, commercial-control-plane, domain-model, background-worker, xor-ownership, testing-pattern]
relevance_to_jengo: board 31's commercial-control-plane epic (3629, lettered tasks A-R = 3630-3647) has several more sibling tasks that will need to generalize PersonalDedicated/personal-tenant-only background-worker code to also cover Organization tenants — this exact trap will very plausibly recur.
---

# jengo-cloud-plane: Organization tenants have a null Tenant.OwnerUserId

## Core Claims

1. `Tenant` ownership in jengo-cloud-plane's domain model (`CloudPlane.Api/Models/Domain.cs`) is XOR by design: `Tenant.OwnerUserId` is set for personal tenants (Free/Paid/Own Machine), `Tenant.OrganizationId` is set for organization tenants — never both. The domain comment says this explicitly ("Eigendom is XOR").
2. Code originally written only for `TenantKinds.PersonalDedicated` (task H/3637's `DedicatedProvisioningService`) resolved the "owner" via `tenant.OwnerUserId ?? 0` with no fallback — correct for personal tenants, but `tenant.OwnerUserId` is ALWAYS null for `TenantKinds.Organization`, so `Users.FindAsync(0)` returns null and the code silently `continue`s past every Organization tenant with zero error, log line, or exception.
3. Generalizing that worker to also handle Organization tenants (task J/3639) reproduced this bug on the first pass: an Organization tenant's first pending workspace never triggered node provisioning at all — `tenant.NodeId` stayed null forever, no log warning fired (the code path that would log a failure is never reached; it just `continue`s past the owner-resolution step).
4. The fix is to resolve the acting "owner" via `Organization.OwnerUserId` (looked up through `Tenant.OrganizationId`) whenever `Tenant.OwnerUserId` is null, rather than assuming `OwnerUserId` is always populated.

## Key Concepts

- **XOR ownership invariant**: every `Tenant` row has exactly one of `OwnerUserId` (personal) or `OrganizationId` (org) set, never both, never neither (for a real, active tenant).
- **Silent no-op vs. loud failure**: this bug does NOT throw, 500, or log — it just skips the tenant on every worker cycle. The only symptom is "nothing happens" for that tenant, which is easy to misdiagnose as a downstream provisioning failure (execution-plane timeout, portal misconfiguration) rather than an upstream owner-resolution bug that never even reaches the portal call.

## Architecture / Mechanism

`DedicatedProvisioningService.ProcessOnceAsync()`'s first phase resolves an owner to derive a slug for the execution-plane tenant registration:

```csharp
// WRONG (task H's original PersonalDedicated-only code):
var owner = await db.Users.FindAsync([tenant.OwnerUserId ?? 0], ct);
if (owner == null || owner.Email.Length == 0) continue;

// FIXED (task J):
var ownerUserId = tenant.OwnerUserId ?? (tenant.OrganizationId != null
    ? (await db.Organizations.FindAsync([tenant.OrganizationId.Value], ct))?.OwnerUserId
    : null);
var owner = ownerUserId != null ? await db.Users.FindAsync([ownerUserId.Value], ct) : null;
if (owner == null || owner.Email.Length == 0) continue;
```

## Implications for Jengo

Any future board-31 task (K, L, M, N, O, P, Q, R — usage ledger, allocation, margin, billing, etc.) that touches a background worker, query, or service originally written against `TenantKinds.PersonalShared`/`PersonalDedicated` and now needs to also cover `TenantKinds.Organization` should grep that code for direct `tenant.OwnerUserId` reads before assuming it "just works" for orgs. The same trap can appear anywhere a query joins `Tenant` to `User` via `OwnerUserId` without branching on `Tenant.Kind`/`OrganizationId`.

## Connections to Existing Knowledge

- `jengo-cloud-plane-new-repo-commercial-epic-3629-jit-gated-membership.md` — the epic lives in a separate repo (`<github-org>/jengo-cloud-plane`), not `jengo-cloud-workspace`; this doc assumes that context.
- Testing pattern note (same session): the repo's `DedicatedTests.cs` establishes a convention worth following exactly — HTTP-level tests use the DI-registered `IExecutionPortal`, which is unconfigured (`IsConfigured=false`) in the `Testing` environment, so any endpoint that calls the portal synchronously (stop/health) will fail-closed with a 502 in an HTTP-level test regardless of what a locally-constructed `FakeExecutionPortal` says. Test the actual stop/health *logic* directly against `AppDbContext` + an explicit `FakeExecutionPortal` (data-layer test, like `DedicatedTests.cs` already does), and reserve HTTP-level tests for authorization (403/404) only. Confirmed by two initially-failing tests in this session's `OrgInfrastructureTests.cs` that were fixed by switching from HTTP calls to direct `db.StopDedicatedNodeAsync(...)`/`db.DedicatedNodeHealthAsync(...)` calls.

## Actionable Takeaways

- Before generalizing any PersonalDedicated/PersonalShared-only jengo-cloud-plane code to also handle Organization tenants: grep the touched file for `.OwnerUserId` and confirm every read either branches on `Tenant.Kind` or resolves through `Organization.OwnerUserId` as a fallback.
- When adding a new endpoint in this repo that calls `IExecutionPortal` synchronously, write its correctness test at the data layer (`AppDbContext` extension method + explicit `FakeExecutionPortal`), not through the HTTP test client — the HTTP client only proves authorization wiring in this repo's test environment.
