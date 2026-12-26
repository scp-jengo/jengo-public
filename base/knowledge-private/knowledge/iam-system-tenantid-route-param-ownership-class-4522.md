# iam-system-base: tenantId route params without an ownership check is a repeating bug class, not a one-off

Task 4522 (security-scan finding, TenantBrandingController): GET/PUT/DELETE `/api/branding/{tenantId}`
carried only a class-level `[Authorize]` with no check that the caller actually belongs to
`{tenantId}` or is a SuperAdmin. Any authenticated user of any role, from any tenant, could
read/overwrite/delete another tenant's branding, and because CustomCss/EmailHeaderHtml/
EmailFooterHtml are later rendered unsanitized (`dangerouslySetInnerHTML` in the admin UI, plus
the anonymous public login page), this chains into stored XSS against a SuperAdmin's browser and
the victim tenant's public login page.

**The codebase already has the right fix pattern, it's just not applied consistently.**
`GroupsController.TryGetActor()` (IAM.API/Controllers/GroupsController.cs) builds a
`GroupActor(UserId, IsGlobalAdmin, TenantId)` from the `tenant_id` claim + `User.IsInRole("SuperAdmin")`,
and `GroupService.CreateGroupAsync` (IAM.Infrastructure/Services/GroupService.cs:40-55) enforces it:
if not `IsGlobalAdmin`, the actor's `TenantId` must equal the resource's tenant AND an active
`UserRoles` row for that tenant must exist, else throw (mapped to 403). This is the reusable shape
for any endpoint taking a tenantId route parameter in this repo — there is no shared
`ICurrentUserService`/`ITenantContext` abstraction yet, each controller re-derives the actor.

**Grep before trusting any single "fixed" ticket is the whole story.** A one-off Explore pass for
task 4522 turned up three OTHER controllers with the apparent same missing-check shape:
`EmailTemplatesController`, `OrganizationSettingsController`, `NetworkPolicyController` — none of
these were flagged by the same security scan run, so the scan is not exhaustive for this bug
class. Before closing out any single tenantId-scoped controller fix in this repo, grep sibling
controllers for `[HttpGet("{tenantId}")]` / `[HttpPut("{tenantId}")]` / `[HttpDelete("{tenantId}")]`
with only a bare `[Authorize]` and no actor/ownership check, and flag them as follow-ups rather
than assuming the scan already covers the whole surface.

Task: JengoWork 4522, 2026-09-30, Identity and Access Management System.
