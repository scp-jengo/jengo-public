# iam-system: audit endpoints tenant-scoped (4714) - which roles mean "tenant admin", and a resolver the sibling authz tickets can copy

Task 4714 (security-scan finding; PR owner/iam-system#146, develop). The audit read actions were authentication-only and fed
tenant, user and policy ids from the request into the audit service, so a signed-in user could read other tenants' audit rows.

## What shipped

`IAM.API/Authorization/AuditAccessResolver.cs` (scoped, registered in Program.cs) returns
Allowed(tenantId?) / Forbidden / TenantRequired; the controller calls it first in all three actions and
passes `access.TenantId` (never the raw query/body value) to the service.

- Platform = `SuperAdmin`, `SecurityAdmin` -> any tenant or all tenants. (`SystemAdmin` alone is not.)
- Tenant admin = active `UserRoles` row (ExpiresAt null/future) in that tenant whose Role.Name is
  `TenantAdmin` / `BuildingOwner` / `BuildingManager`. Null-tenant rows do not count. A `tenant_id`
  claim, when present, narrows the memberships to that tenant. Foreign tenantId -> 403; administering
  several tenants without naming one -> 400.
- Tokens with a `token_type` claim (service account, device) -> 403 up front.

## Facts worth not re-deriving

- **Which role is "the" tenant admin is genuinely ambiguous in this repo.** `TenantAdmin` appears only in
  TemporalPolicyController, SuperAdminClaimsTransformation's implied list and the test seed; it is not
  seeded in production. The roles actually assigned per tenant are `BuildingOwner` (onboarding) and
  `BuildingManager` (IAMDbContext seed ~line 2113), and TenantsController/InvitationsController gate on
  those. BuildingManager can change member roles and remove members, so it is admin-level in practice.
  The resolver accepts all three; narrowing is one array.
- Role claims are global names, so `[Authorize(Roles="TenantAdmin")]` is not a tenant check. The
  membership truth is the `UserRoles` row (same lesson as 4522/PR #141, 4708, 4726).
- Nothing in the repo calls these actions (admin UI, SDKs, Terraform), so tightening broke no client.
  The pre-existing admin test token (SecurityAdmin) stays a platform caller, so old tests kept passing.
- `AuditService` already scopes every sub-query (events, policy counts, temp-access counts) by tenantId,
  so pinning the id at the controller closes the leak; no service change was needed.
- Baseline on develop 181be66: `PkceMethodsTests` (2) fail with or without changes.
- An unmerged local branch `fix/869ck5f1g-tamper-detection-siem-export` also edits AuditController
  (adds a `SecurityAdmin` `verify-integrity` action, no PR) - expect a trivial conflict if it ever lands.

## Reuse for the sibling tickets (4699 SCIM, 4702 webhooks, 4708 telemetry, 4715 claims-mapping, 4726 devices)

Copy the shape: one scoped resolver doing platform-role check -> UserRoles lookup (+ optional claim
narrowing) -> tenant decision, called before any validation, with the tenant taken from its result.
Test matrix that caught real behaviour: ordinary user, role-claim-without-membership, expired role,
null-tenant role row, service-account token, own/foreign tenant on every endpoint (incl. POST body),
several-tenant admin, tenant-scoped token. Run the new tests against the old controller once: 36 of 54
failed there, which proves they test the fix.

## Process notes

- Push for owner/iam-system: `git remote set-url --push origin user@example.com:owner/iam-system.git`
  in the worktree; PR create/edit/ready via inline `GH_TOKEN` from vault (see
  iam-system-3481-resume-dead-session-pr-stray-staged-revert-hazina-root-push-identity.md). The ambient
  <ambient-account> token only reads.
- JengoWork lane: `todo -> review` is refused ("transition ... not in the allowed transitions"); go
  `todo -> busy`, post a comment, then `-> review` (see taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md).
  `implementation_confidence` in the failed PUT still landed.

Related: iam-system-tenantid-route-param-ownership-class-4522.md,
iam-system-caller-kinds-claim-matrix-and-hub-rest-pair-authz-4708.md,
iam-system-device-management-authz-4726-role-attribute-is-not-tenant-scope-caller-inventory.md.
