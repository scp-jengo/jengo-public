# Member/invitation role grants (task 4700): a denylist of one role name is not a guard

Refined 2026-10-01 (spec only). Lesson: when role-change and invitation actions reject only one top role by name, any low-privilege manager passing the gate can grant other privileged roles, and the gate checks never compare the tenant. Platform roles that are referenced only by authorization attributes (not seeded as rows) are invisible to a denylist built from the role table, and custom roles can be named like platform roles.

The fix shape: an allowlist of tenant roles plus a deny-by-name of platform roles (custom roles named like one included), a rank rule (a manager cannot grant owner), no self-change, and last-owner protection. Use the same shared authorizer as the sibling tasks (role-assignment lookup, not role claims).

Related: iam-system-device-management-authz-4726-role-attribute-is-not-tenant-scope-caller-inventory.md
