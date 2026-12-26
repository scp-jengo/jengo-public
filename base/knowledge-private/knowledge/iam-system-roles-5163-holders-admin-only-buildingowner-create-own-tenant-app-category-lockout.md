# iam-system: role catalog read = admins only, BuildingOwner role creation = own tenant only (5163)

Task 5163 (scanner finding; PR owner/iam-system#181, develop). The role-catalog reads were behind a bare authentication
requirement (role permissions and holder identities visible to any user) and role creation took tenant, category and permissions
straight from the request body for any tenant owner.

## What shipped
- Reads: SuperAdmin / SystemAdmin / SecurityAdmin (and a platform admin-scope API key) see everything; a tenant admin
  (UserRoles row TenantAdmin/BuildingOwner/BuildingManager, via the shared `ITenantAccessResolver`, new
  `TenantAccess.ManageableTenants`) sees global roles + their tenants' roles; others 403 BEFORE the lookup. Holders and
  `userCount` are filtered by the same tenants, so a BuildingOwner looking at the global SuperAdmin role sees 0 holders.
  A role of a foreign tenant is 404 for a tenant admin.
- Create: `IAM.Core/Services/RoleCreationRules.CheckForTenantOwner` (pure). Owned tenants = the caller's active BuildingOwner
  UserRoles rows (tenant_id claim narrows), never the body. 403 for no tenant / other tenant / `app:` category (trimmed,
  any case) / any `*` in a permission / a platform role name.

## Facts worth not re-deriving
- **The lock-out vector is the category, not the name.** When "this app has a role catalog" is decided by the existence of any role in a given category, one role created in that category by anyone who can create roles locks everybody else out of that app's sign-in. Validate who may create roles in reserved categories.
- **`SuperAdminClaimsTransformation` adds the BuildingOwner claim (and every other admin role) to SuperAdmin.** Any code that
  branches "BuildingOwner vs SuperAdmin" must test SuperAdmin first.
- **API-key principals carry no role claims** (Hazina.Security.ApiKeys), so `[Authorize(Roles=...)]` is always 403 for a key,
  while a bare `[Authorize]` accepts keys in production (the middleware sets HttpContext.User). The test host pins the default
  policy to JWT, so API-key behaviour of such endpoints is tested by constructing the controller directly
  (`RolesApiKeyAccessTests`, same pattern as `DeviceManagementApiKeyTests`).
- The admin-ui role form (`RoleFormPage.tsx`) posts only name+description and reads `data.isSystem` while the API returns
  `isSystemRole`: after this fix a BuildingOwner creating a role in the UI gets 403 (before: a silent platform-wide role).
  Follow-up task 5222 (tenant picker). SuperAdmin unaffected.
- Callers of IAM `/api/roles` in `C:\projects`: admin-ui, Python SDK `admin.py`, Terraform provider, all admin tokens.
  TaskManager has its own `/api/roles`.

## JengoWork mechanics seen on the way
- `PUT status=review` from `todo` is rejected ("transition ... not in the allowed transitions"); lane is todo -> busy -> review,
  and the review move needs a comment posted AFTER the move to busy (gate `comment`). A PUT that is rejected for the status can
  still persist the other fields in the same body (`implementation_confidence` was stored by the rejected call).
- HTTP 429 from tasks.a client project.com comes with an EMPTY body; `json.load` then fails with "Expecting value: line 1
  column 1". Treat an empty response as rate limit, back off ~15 s, re-read live state before retrying.

Related: [[iam-system-audit-tenant-scope-4714-shared-resolver-and-tenant-admin-role-set]],
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
