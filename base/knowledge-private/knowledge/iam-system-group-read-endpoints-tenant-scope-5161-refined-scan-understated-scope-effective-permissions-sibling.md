# Group READ endpoints must be tenant-scoped too (task 5161, refined 2026-10-09)

Security-scan finding, medium. Refined with value 34 / effort 5 / risk 30 / intent_confidence 78.

## What the scan said vs. what the code does
The scan named three read routes. The controller had a fourth read route with the same gap, whose id parameter was a user id despite the route shape. A scan finding lists what the scanner noticed, not the full blast radius: sweep every read action of the controller before scoping the spec. (Self-scoped and already admin-only routes were fine.)

## Why only reads were open
An earlier task put all group authority in the service layer, but only for mutations. The read methods took a bare id and filtered by nothing else.

## Fix pattern chosen (reuse, do not reinvent)
- Reuse the shared tenant-access resolver (can-read / can-manage / all-tenants; refuses device and service-account tokens; honours a tenant claim; resolves API keys before user roles). The device controller is the template for a read gate.
- Effective permissions: the user themselves, a tenant admin, or a global admin.
- Decide from the STORED group's tenant, never from request input.

## Two design points worth remembering
1. Group-only members can exist (membership does not require a tenant role). A strict "tenant members only" read gate would lock them out of their own group, so the spec lets an active member read that one group.
2. Do not leak existence: unknown and foreign ids return the same 403 for non-admin callers.

## Refinement mechanics reconfirmed
A single PUT with name, description and scores did not auto-advance backlog to refined; the explicit status PUT worked. Never rely on the auto-advance (see jengowork-refined-auto-advance-blocked-by-extra-score-field-3054).

Related: [[iam-system-device-management-authz-4726-implemented-tenant-access-resolver-api-key-resolved-before-user-roles]], [[iam-system-audit-tenant-scope-4714-shared-resolver-and-tenant-admin-role-set]], [[iam-system-delegation-sod-authority-4712-delegation-is-authority-transfer-check-delegator-holdings-wildcard-cover-expired-roles]].
