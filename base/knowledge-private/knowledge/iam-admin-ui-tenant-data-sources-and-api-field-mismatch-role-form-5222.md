# IAM admin-ui: which endpoint answers "which tenants can this user pick", and the API-vs-UI field mismatches (task 5222)

Refinement of JengoWork 5222 (follow-up to 5163 / PR #181) on `owner/iam-system`, admin-ui. Checked against `origin/develop` and the open PR #181 branch.

## Core claims
- `GET /api/tenants/my-tenants` returns every tenant where the caller holds ANY tenant-scoped role (member, manager, owner). It is not an "owned tenants" list. A BuildingOwner picker built on it alone offers tenants the API will refuse (`You can only create roles in a tenant you own`).
- `GET /api/tenants` returns ROOT tenants only unless `parentId` is passed (`!Request.Query.ContainsKey("parentId")` filters to `ParentTenantId == null`). A SuperAdmin picker on it cannot reach child tenants (buildings). There is no flat "all tenants" endpoint.
- `GET /api/users/me` already carries what the UI needs to derive "owned": `roles[] = { id, name, tenantId, expiresAt }`. The admin-ui `User` type does not declare `roles`, so it has to be added. Owned = entries named `BuildingOwner` with a `tenantId` and a null or future `expiresAt` - the same rule PR #181's `OwnedTenantIdsAsync` applies server-side.
- PR #181 additionally pins the owned set to the token's `tenant_id` claim when present, so a picker can still offer a tenant the API refuses. The UI must always show the API's refusal text.

## Field mismatches the admin-ui carries
- API errors are `{ error: "..." }`; `RoleFormPage` and `RolesPage` read `err.response.data.message`, so every API reason collapses to the generic fallback string.
- Role payloads use `isSystemRole`; the UI reads `isSystem` in three places (RoleFormPage load, RolesPage badge, RolesPage Delete button). Effect: the System badge never shows and Delete is offered on system roles.
- `RolesPage` has no tenant label; `GET /api/roles` returns `tenantId` only, so a "role appears under tenant X" check needs a name lookup from the same tenant sources above.

## Implications for Jengo
- When refining an IAM admin-ui ticket that needs a tenant list, name the source and filter explicitly in Technical notes; the obvious endpoint (`my-tenants`) is the wrong one for authority questions.
- Predecessor handling: the 403 the ticket describes exists only on PR #181 (open). The UI change can be built against develop (API already accepts `tenantId`), but the BuildingOwner and refusal checks need #181 merged - recorded as the first Done-when checkbox, status `refined`, not `needs input`.
- Task 5154 (todo) may later scope `GET /api/tenants`; the SuperAdmin path is unaffected.

## Connections
- `iam-system-admin-ui-stale-deploy-diagnosis-3670.md`, `iam-5000-deploy-develop-head-refinement-live-recon-invite-role-rule-schema-diff.md`
- Refinement mechanics: a first PUT whose description was 2839 chars was stopped by the in-script length assert (cap 2485) before any request fired - build the body into a shell variable and gate the curl on it.
