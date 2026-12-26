# Lango: tenant-management endpoints must be bound to the caller's tenant (task 4629)

**Date:** 2026-09-30 - **Project:** Lango (JengoWork board 64) - **Type:** refinement of a scan finding

- Pattern: list/get/update handlers queried the tenant table by id only; the gate evaluated policy in the caller's own tenant, so it never limited WHICH tenant was touched, while sibling endpoints filtered on the caller's tenant.
- Creating tenants and answering 409 for an existing id gives an existence oracle. Fixing that properly needs a platform-admin role, which did not exist; left out of the spec on purpose and flagged as optional scope growth rather than inventing a role in a low-severity ticket.
- Spec choice: another tenant is indistinguishable from an unknown one (same 404); list returns only the caller's own tenant.
- Same root pattern as `lango-decide-endpoint-tenant-source-4630.md`: a gate authorises the ACTION in the caller's tenant but the handler never binds the RESOURCE to it. When reviewing any endpoint, check the query, not just the gate.
