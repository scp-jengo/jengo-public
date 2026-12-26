# Provisioning (SCIM) user operations: users have no tenant column, so "scope to tenant" needs a definition (task 4699)

Refined 2026-10-01 (spec only). Lessons:
- User operations that look users up by id only (with the tenant merely logged) are unscoped; group operations in the same service already filtered by tenant. Because passwordless login resolves accounts by email or phone, an unscoped email rewrite is an account-takeover path.
- A plain `.Where(u => u.TenantId == tenantId)` is impossible when the user entity has no tenant: membership is a role-assignment row. Provisioned users with no role-assignment are in no tenant by that definition.
- Spec default: in scope = a non-expired role-assignment in the tenant OR a successful provisioning-log row for this tenant; users that also hold null-tenant or other-tenant roles are refused for changes (fail closed). Users provisioned before the fix with neither a log row nor a role become invisible: flag that in the comment.
- A "email already exists" conflict response is a platform-wide email oracle (unavoidable for uniqueness); it must at least not leak the other user's id.

Related: iam-system-device-management-authz-4726-role-attribute-is-not-tenant-scope-caller-inventory.md
