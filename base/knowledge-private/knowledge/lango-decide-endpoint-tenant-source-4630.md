# Lango: a decision endpoint must take the tenant from the authenticated caller, not the body (task 4630)

**Date:** 2026-09-30 - **Project:** Lango (JengoWork board 64) - **Type:** refinement of a scan finding

## Pattern
- The endpoint resolved the caller (which already carries a tenant for both API keys and bearer tokens) but then built its inputs from the payload's tenant, falling back to the configured default. The caller's own tenant was never compared, and principal lookup was by id only. The audit record was written under the payload's tenant.
- Gate authorises the ACTION in the caller's tenant, but the handler never binds the RESOURCE to that tenant.

## Spec decisions taken (no human decision needed)
- Mismatch => 403 `tenant_mismatch`, identical whether or not the named tenant/target exists (no existence oracle). Omitted tenant => the caller's tenant (not the config default). Refuse rather than silently override, so a misconfigured enforcement point is loud.
- A key serving several tenants is unsupported by the schema (one tenant per key); out of scope.
- The deployment model (one install per client, not the tenant column, as the isolation boundary) makes this a code-versus-claim gap of low severity.

## Reuse
Audit every endpoint that takes a tenant from a payload (grep for payload tenant usage). A simulation endpoint that passes an explicit tenant must keep matching the decision endpoint. When reviewing any endpoint, check the query, not just the gate.
