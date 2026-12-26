# A role attribute is not a tenant check, and take a caller inventory before tightening (task 4726)

Lesson from refining a spec for a device-registry REST API. Extends `iam-system-caller-kinds-claim-matrix-and-hub-rest-pair-authz-4708.md`.

## Core claims

1. **Copying a role-name authorization attribute from a sibling controller does not build a per-tenant check.** Role claims in tokens are global names; the attribute never compares a tenant. The per-tenant check is a lookup of the caller's role-assignment rows (user + role name in the allowed set + tenant equal to the resource's tenant + not expired). A null tenant on an assignment means "global" and must NOT count as managing every tenant (fail closed).
2. **Authorize before the existence checks.** A "already exists" conflict returned before the authorization check lets a caller probe which ids exist elsewhere. Authorization must run first.
3. **Hidden write paths live in the DTOs, not only in the verbs:** an update DTO that can re-activate a deactivated record needs the same gate as deactivate, audit fields should be set from the caller and never taken from the request body, and read endpoints should not return free-form metadata that may hold network identifiers.

## Caller inventory (so the spec locks nobody out)
Before tightening an endpoint, list who calls it: the admin UI (user JWT), SDKs and infrastructure-as-code providers (API keys with scopes: read for reads, write for changes, plus a tenant-access guard), device clients (which never call the management API, so refusing device tokens is free), and service accounts (no roles; refuse by default, opt-in permission is a later, separate decision).

API-key scopes are hierarchical (Read < Write < Admin); keys issued before scopes existed were back-filled to write so existing automation keeps working.

## Process note
The refinement description cap (2485 characters including one per newline) forces a compact spec: a long endpoint list and caller matrix fit as five Done-when lines plus a one-paragraph technical note.

Related: iam-system-tenantid-route-param-ownership-class-4522.md,
iam-system-auth-entry-point-check-matrix-isactive-lockout-2fa-4706.md.
