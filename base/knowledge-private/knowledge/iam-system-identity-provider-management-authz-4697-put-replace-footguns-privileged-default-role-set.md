# iam-system: identity-provider management authz (4697) - PUT-replace footguns, the privileged-role set, and a login-time guard for old rows

Task 4697 (security-scan finding; PR owner/iam-system#144, develop, in review). The identity-provider management actions
had only a class-level authentication requirement; the class of problem is "a configuration write that decides who may sign in and
with which default role must be gated by authority over that configuration, not by being logged in".

## What shipped

- Actor built in `IdentityProvidersController.TryGetActor` (same shape as `GroupsController`); the service (`SocialAuthService`) enforces:
  coarse gate first (global admin = SuperAdmin|SystemAdmin, or an active `TenantAdmin` UserRole in some tenant) so a plain user gets 403
  whatever the payload or id (no 404 existence oracle), then authority on the STORED provider's tenant, then validation.
- Tenant admin = active `UserRoles` row, `Role.Name == "TenantAdmin"`, `ur.TenantId == provider tenant` (null-tenant rows do not count;
  a `tenant_id` claim narrows). A tenant admin cannot move a provider to another tenant or make it platform-wide - including by omitting
  `tenantId` in the PUT body (PUT replaces, so null = platform-wide). Only global admins can.
- `DefaultRoleId` validated INSIDE the service: exists, not privileged, global or owned by the provider's tenant -> 400.
- `PrivilegedRoles` (IAM.Core): names the API authorizes on + OrganizationOwner + legacy `Admin`; any name containing "admin"; any role
  with a wildcard permission (`*`, `Building.*`); fail closed on unreadable permission JSON. A reflection test over every
  `[Authorize(Roles=...)]` in the API assembly fails when a new role appears in an attribute but not in the set.
- `HandleCallbackAsync` auto-create no longer assigns a privileged/missing default role from a row that predates the rule (user is created
  without it, `LogCritical` names the provider). `SocialAuthService` got an OPTIONAL `ILogger` ctor param so the direct-construction tests still compile.
- `AutoCreateUsers` defaults to false on create, on PUT, and on the entity initializer (snapshot has no column default, so no migration).

## Facts worth not re-deriving

- **PUT-replace endpoints hide security regressions in `?? default`.** The old PUT did `AutoCreateUsers = request.AutoCreateUsers ?? true`:
  any edit that omitted the flag silently re-enabled auto-create. Audit the `??` defaults of every full-replace PUT when securing an endpoint.
- **"Tenant admin" is ambiguous in this repo** (see iam-system-audit-tenant-scope-4714-shared-resolver-and-tenant-admin-role-set.md): 4714's
  resolver accepts TenantAdmin/BuildingOwner/BuildingManager. 4697 deliberately accepts `TenantAdmin` only (SSO config decides who can sign in
  to a tenant; BuildingManager is the lowest operational role). `TenantAdmin` is not seeded in production, so until someone holds it per tenant
  only SuperAdmin/SystemAdmin manage providers there. Widening = one constant (`TenantAdminRoleName`). OrganizationOwner (self-service from
  onboarding) must NOT count.
- The test factory seeds roles `User`/`TenantAdmin`/... with `TenantId = root tenant`. With the role-fits-tenant rule, tests that need a valid
  default role must create a GLOBAL role (`TenantId = null`) themselves.
- Service-level tests can exercise `HandleCallbackAsync` end to end with an in-memory DbContext, a `HttpMessageHandler` fake answering Google's
  token + userinfo calls, and `GetAuthorizationUrlAsync` to register the one-time state.
- Mutation check: stubbing the two authority helpers fails 15 of the 96 new tests; stubbing role-privilege + move + tenant-fit checks fails 24.
- Baseline: `PkceMethodsTests` (2) fail on untouched develop too.
- Push: `GH_TOKEN` env is <ambient-account> and 403s on owner/iam-system. Push with `git push user@example.com:owner/iam-system.git <branch>`;
  PR create/ready/body-PATCH work with the vault PAT as a one-command `GH_TOKEN` (see iam-system-3481-resume-dead-session-pr-stray-staged-revert-hazina-root-push-identity.md).
- Existing data: a provider written before the fix may already hold a privileged default role. The login guard neutralises it; the next PUT on it
  returns 400 until the role is cleared. A read-only check of stored rows against the new rule is still worth doing.

## Follow-ups filed

Two follow-ups for the same class on sibling settings controllers and on the read side. Related, separate: 4707, 4573, 4706.
