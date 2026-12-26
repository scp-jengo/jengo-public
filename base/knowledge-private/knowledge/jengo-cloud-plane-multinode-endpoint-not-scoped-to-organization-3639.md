---
name: jengo-cloud-plane-multinode-endpoint-not-scoped-to-organization-3639
description: PR #16 (task 3639, org multi-node infra) let PersonalDedicated "Own Machine" owners self-provision extra real dedicated nodes invisible to any UI, because the new mutating endpoint checked entitlement, not tenant kind
metadata:
  type: project
---

Task J (3639, jengo-cloud-plane) added org-admin multi-node infrastructure endpoints
(`GET/POST /api/tenants/{id}/dedicated/nodes`, `.../nodes/{id}/stop|health`) on top of
task H's (3637) single-node "Own Machine" provisioning. The new mutating POST endpoint
gated only on `CanAdministerTenantAsync` + `ent.DedicatedNodes` + a node-count cap —
never on `Tenant.Kind`. Both the `own-machine` (PersonalDedicated) and `organization`
plans set `DedicatedNodes = true`, and `CanAdministerTenantAsync` returns true for a
Personal tenant's own owner — so an ordinary Own Machine customer could call the new
endpoint themselves and get the worker to fully provision a second real dedicated node.

That second node is then a real, billed resource with **no UI path to see or stop it**:
the new "Infrastructuur" tab only renders for `tenant.kind === "organization"`, and the
pre-existing single-machine panel + `StopDedicatedAsync`/`DedicatedHealthAsync` only ever
resolve via the singular `Tenant.NodeId`, which stays pinned to node #1
(`tenant.NodeId ??= node.Id` in the worker). Only a direct API call against the new
node-scoped stop endpoint by id could manage it. This directly contradicted the PR's own
AGENT_PROGRESS claim that "Own Machine keeps its existing single-machine panel ...
unchanged" — true for the UI, false for the API surface reachable by that same account.

Confirmed live (not just by reading code): a throwaway xUnit test seeded a
PersonalDedicated tenant exactly like the existing `DedicatedTests.SeedPendingDedicated`
helper, let the worker bootstrap node 1 normally, then had that same owner POST
`/dedicated/nodes` — 200 OK, and a follow-up worker cycle provisioned a real second
`active` node. Sent CHANGES REQUESTED on PR #16 with a one-line-per-endpoint fix
(guard on `t.Kind == TenantKinds.Organization`).

**Why:** when a feature generalizes a single-tier mechanism (H's one-node-per-tenant) to
a new tier (J's N-nodes-per-org), it's natural to reuse the existing entitlement flag
(`DedicatedNodes`) as the gate, since that flag already existed and already meant "this
tenant gets a dedicated machine." But the entitlement flag answers "does this tenant get
*a* dedicated node at all", not "does this tenant get the *multi-node self-service*
feature" — those are different questions the instant a second, narrower-scoped plan
shares the same flag. The new UI's own tenant-kind gate (`orgs = overview.filter(t =>
t.kind === "organization")`) is exactly the check the backend endpoint needed and didn't
get — the implementer clearly knew the feature was org-only (the whole task and the AGENT_PROGRESS
note say so) but only encoded that boundary in the frontend filter, not the API.

**How to apply:** whenever a new tier/plan-specific self-service endpoint is added to a
codebase that reuses an existing boolean/entitlement flag as its authorization gate,
check whether that same flag is also true for a DIFFERENT, narrower-scoped plan that
predates this feature — and if so, add an explicit kind/tier check to the endpoint
itself, not just to the new UI surface that consumes it. This is a specific, concrete
instance of the review checklist's PARALLEL-IMPLEMENTATION-PATH-UNGATED / FAIL-OPEN-
DEFAULT-ON-EXISTING-RECORDS family: the new capability is technically reachable by an
account class the task was never scoped to touch, purely because nobody added the one
missing kind check. Verify live with a throwaway test using the existing seed helper for
the OTHER tier (not the tier the task is nominally about) — that's usually the fastest
way to prove the gap is real rather than a hypothetical.

See also [[jengo-cloud-plane-organization-tenant-null-owneruserid-trap]] (a different,
already-known trap in this same codebase's dedicated-provisioning code, which this same
PR correctly fixed) and [[jengo-cloud-plane-h-3637-gate-3626-resolved-plus-withwebhostbuilder-sqlite-reentry-risk]]
for the original single-node design this PR extends.

**Update 2026-09-20 (fixed, commit ecb448d):** the TODO-dispatch session that picked up
the CHANGES REQUESTED verdict applied exactly the recommended fix — a
`tenant.Kind != TenantKinds.Organization -> 404` guard on all four multi-node routes
(list, add-node, per-node stop, per-node health) — plus a regression test
(`MultiNodeEndpoints_ownMachineOwnerCannotSelfProvisionExtraNode`) reproducing the
reviewer's own xUnit repro as a permanent test. 61/61 tests pass. PR #16 updated and
moved back to review.
