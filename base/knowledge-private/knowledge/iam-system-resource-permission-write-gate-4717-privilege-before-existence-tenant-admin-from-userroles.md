# IAM 4717 - resource-permission write gate: one decision enum, privilege check before existence, tenant admin from UserRoles

Task 4717 (IAM board 44), PR owner/iam-system#145, branch `fix/4717-resource-permission-manageaccess`, base `develop`.
Status at wrap-up: review, implementation_confidence 80. Not deployed (IAM deploy is the owner's call).

## The shape that worked

- ONE decision method on the service, `IResourcePermissionService.AuthorizeManageAccessAsync(userId, isSuperAdmin, type, resourceId, tenantId, grantedActions?, requireResourceInTenant, ct)`
  returning an enum (`Allowed / ResourceNotFound / Forbidden / ExceedsOwnPermissions`). The controller has one private helper that maps the enum to
  404/403 and logs the refusal; all four write endpoints (grant + 3 revokes) call it. Easy for a reviewer to verify "all four covered".
- Revoke-by-id authorizes against the STORED row: `GetByIdAsync(id, tenantId)` first (404 if not in the caller's tenant), then the check uses
  `existing.ResourceType/ResourceId`, with `requireResourceInTenant: false` (the row is already tenant-scoped). Never trust a resource id from the request there.
- Order inside the decision: admin/ManageAccess check FIRST, resource-exists-in-tenant SECOND. A non-admin therefore gets 403 for a foreign or missing id
  (effective permissions are tenant-filtered, so it is just "None"), and cannot probe which ids exist in other tenants. Admins get 404. Doing the existence check
  first would turn 404-vs-403 into a cross-tenant existence oracle.
- "Tenant admin" = an active, non-expired `UserRoles` row whose `TenantId` == the caller's tenant and whose `Role.Name` is in a small constant set
  (`TenantAdmin, SystemAdmin, BuildingOwner`). SuperAdmin is the only global admin and is read from the token (`User.IsInRole("SuperAdmin")`).
  Role CLAIMS in a token are global names, not tenant-scoped (see the 4726 refinement) - a test with `roleClaims: TenantAdmin,SystemAdmin,BuildingOwner` but no
  UserRoles row must get 403. The in-memory test factory seeds the admin user (99999999...) with real UserRoles rows, so existing admin-token tests keep working.
- Non-admins cannot grant more than they hold: `(requested & ~effective) != None` -> 403. Admins exempt. Revokes pass `grantedActions: null`.

## Traps hit

- An existing test encoded the hole: `RevokePermission_RemovesAccess` revoked the grant as the low-privilege grantee. After a permission-gate fix, grep the
  suite for tests that perform the now-forbidden action as a low-privilege actor and change the ACTOR (admin), not the gate or the assertion.
- Mutation check that proved the tests: stub the decision method to `return ManageAccessDecision.Allowed;` -> 12 of 22 new tests fail. Restore from a copy and
  confirm `git diff --stat` shows only the intended +68 lines.
- .NET 10 / C# 14: use `List<string>.Contains` (instance method) in an EF predicate, not `string[].Contains`, to avoid the span `Contains` overload ambiguity in expression trees.
- Controller helper return type: `Task<ActionResult?>`, not `IActionResult?` - an `ActionResult<T>` action cannot return a bare `IActionResult`.
- Seeding for ASP.NET integration tests: InMemory DB does not enforce FKs, so a test can seed Tenant B + its Location/Building/Floor/Room/IoTDevice rows and
  role/permission rows directly through `IAMDbContext` (scope from `factory.Services`) - far quicker than creating through the API as a second tenant.
- Caller inventory before tightening an endpoint: grep admin-ui, sdk, terraform-provider, docs, examples, widgets. For /api/ResourcePermission the answer was
  "tests only", so no client had to change.

## Tooling notes (this host)

- `gh` keyring accounts are dead/pull-only for owner/iam-system (active ambient account was <ambient-account>, pull only). Working path: `git push user@example.com:owner/iam-system.git HEAD:refs/heads/<branch>`
  plus inline `GH_TOKEN` from vault entry for `gh pr create/edit/ready`. `vault-api.py credential` prints a banner line before the JSON: `sed -n '/^{/,$p' | python -c "...json.load..."`
  (or use `--meta` when you do not need the secret - it masks it).
- JengoWork lane: `todo -> review` is refused; `todo -> busy`, post OWN comment, then `review` (documented in [[taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment]]).
  Setting `implementation_confidence` in the rejected PUT still persisted (read back 80) - the score lands even when the status transition errors.

## Related

- [[iam-system-device-management-authz-4726-role-attribute-is-not-tenant-scope-caller-inventory]] (same role-claim trap; 4726/4708 want a shared authorizer too - this PR's `HasTenantAdminRoleAsync` pattern is a candidate)
- IAM has no `main` branch; `develop` is trunk.
