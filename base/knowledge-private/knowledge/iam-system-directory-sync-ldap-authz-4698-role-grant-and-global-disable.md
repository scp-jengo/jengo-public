# Directory-sync configuration (task 4698): config authorization plus other classes of hole in the same sync loop

Refined 2026-10-01 (spec only). Lessons for any directory-sync or provisioning feature:

- A sync that maps external groups to roles must forbid mapping platform-wide roles, not just scope the row to a tenant: role claims in tokens are global names, so a tenant-scoped row for a platform role still yields the platform role.
- A "disable users missing from the directory" job must be scoped by tenant, not only by a marker value on the account.
- A server URL supplied by the configuring user is an outbound-request (SSRF) vector: require TLS and block private ranges for non-platform admins.
- Stored bind secrets must be encrypted at rest; existing rows need a migration.
- Authorization default: platform admin or the tenant's owner role via role-assignment rows (not role claims), as in the sibling tasks.

Related: iam-system-device-management-authz-4726-role-attribute-is-not-tenant-scope-caller-inventory.md,
iam-system-scim-user-ops-not-tenant-scoped-user-has-no-tenant-link-4699.md
