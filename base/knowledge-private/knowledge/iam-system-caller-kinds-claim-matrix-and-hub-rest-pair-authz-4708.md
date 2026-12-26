# iam-system: which claims each caller kind carries (tenant authz), and why a SignalR hub + its REST twin need ONE authorizer

Task 4708 (security-scan finding, TelemetryHub; refined 2026-10-01). Reusable for every tenant-authz
ticket in the 4696-4719 scanner batch (4699 SCIM, 4702 webhooks, 4714 audit, 4715 claims-mapping, 4522 branding).

## Caller-kind claim matrix

| Caller | Token source | Tenant info in token | Other claims |
|---|---|---|---|
| Password-login user | auth service | **NONE** (sub/NameIdentifier, email, name, role claims only) | roles |
| OIDC/OpenIddict user | authorization controller | `tenant_id` (from the app-role gate, may be absent) | role, scope |
| Device | device authentication service | `tenant_id` + `device_id` | `token_type=device` |
| Service account | service-account service | `tenant_id` only if the account has one | `token_type=service_account`, `permission` per grant, NO roles |
| API key | shared API-key library | tenant helper / `CanAccessTenant()` | scope |

Consequence: a tenant check that only reads the `tenant_id` claim locks out normal password-login
admins (this is exactly what review of 4522 / PR #141 caught). For users the membership truth is
`UserRoles` (UserId, TenantId, ExpiresAt null-or-future), as the group service does, plus
`IsInRole("SuperAdmin")` for global. For devices, derive the tenant from the **device registry**
(`IDeviceService.GetDeviceByDeviceIdAsync`), never from message/body fields.

## Hub + REST twin rule

A realtime hub and its REST twin expose the SAME data: a hub subscribe action and the REST read actions are the same leak; a hub publish action and the REST ingest action are the same forgery path (the REST controller even re-broadcasts through the hub). Fixing only the file the scanner named leaves the twin open. Sibling actions the scanner did not flag were filed as a separate task. Spec rule: one shared authorizer used by both entry points; grep the sibling REST controller whenever a hub is the finding. A doc comment saying "admin only" is not evidence of a check.

## Smaller facts
- JwtBearer has no `OnMessageReceived` access_token-query handling, so browser WebSocket clients cannot
  authenticate to any hub yet (the admin UI deliberately has no SignalR client). Header-based clients
  (the Python SDK) work. Only the Python SDK calls telemetry ingest/read today.
- The refinement description cap (2485 chars) forced ~5 trim passes on a 9-endpoint spec; draft against
  the cap from the start (Problem/Solution/Done-when first, Technical notes last and shortest).

Related: iam-system-tenantid-route-param-ownership-class-4522.md,
iam-system-tenant-claim-missing-from-interactive-oidc-login-869ev451f.md,
iam-system-auth-entry-point-check-matrix-isactive-lockout-2fa-4706.md.
