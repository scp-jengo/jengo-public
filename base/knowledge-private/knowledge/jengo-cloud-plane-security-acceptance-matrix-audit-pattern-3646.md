---
name: jengo-cloud-plane-security-acceptance-matrix-audit-pattern-3646
description: How task Q (3646, tenant-isolation security-acceptance) closed a whole-matrix "prove isolation" task by auditing predecessor test coverage instead of writing tests from scratch, and independent verification that jengo-cloud-plane's TenantScope choke point holds up cleanly
metadata:
  type: project
---

Task 3646 ("[Besturingsvlak] Q: tenant-isolatie/security-acceptatie", epic 3629) asked for
"volledige aanvalsmatrix groen in geautomatiseerde tests" (full attack matrix green in
automated tests) across workspace/session/node/usage/charges x tenant A/B, member vs admin,
removed member, expired/revoked invite, shared infra != shared data, vault/prod-gates.

**The pattern that worked (PR #19, merged f8cd1ba):** rather than writing a fresh test suite,
the implementer inventoried every matrix cell, then mapped each cell to an EXISTING test in a
predecessor task's own file (TenantIsolationTests/OrganizationMembersTests/DedicatedTests/
CostEndpointTests/BillingBoundaryTests/PoolLifecycleTests/UsageLedgerTests — from tasks
B/H/I/K/L/P), producing a file:line-level mapping table in the PR body. Only 2 of the ~18
cells were genuinely uncovered (two tenants co-located on the same shared pool node never
cross-read/write; a real org owner never gains a platform-admin endpoint) — those got 2 new,
tightly-scoped tests (148 lines total diff). Gaps that couldn't be tested at all (no
customer-facing session/usage/charges endpoint exists — M/3642 and N/3643 are blocked) were
disclosed explicitly as "Known gaps (not this PR's to close)" rather than glossed over or
faked with a placeholder test.

**Why this matters for future "prove X is secure/isolated" tasks:** this is a distinct shape
from both a fresh-implementation task and the NO-PR QA-CHARTER pattern already documented in
the review protocol — it's a PR, but its main value is the AUDIT (the coverage-mapping table),
not the 2 new tests. A reviewer should verify the mapping table's claims are real (grep for
each cited test method name, confirm it exists and asserts what's claimed) rather than only
reviewing the diff — most of the actual proof lives in code the PR doesn't touch.

**Independent review verification (this session, review_confidence 90%):** re-ran build+test
(122/122 pass, matches claim exactly), and independently audited the underlying security
surface rather than just trusting the PR: grepped every `/api/admin/*` endpoint (7 total, all
call `IsAdmin(ctx)` before any DB lookup — no existence-leak) and confirmed all 7 are exercised
by the new org-owner test; read `TenantScope.cs` (the codebase's single tenant-scoping choke
point, explicitly modeled in its own doc-comment on taskmanager's `BoardAccessExtensions`
pattern — see [[taskmanager-boardaccess-helper-doc-comment-overstates-coverage-3580]] and
[[taskmanager-clickupv2-tenant-scoping-3581-3606]], which found REAL gaps in that
sibling pattern) and confirmed it scopes strictly by `OwnerUserId`/`OrganizationId` membership,
never by shared `NodeId`; checked member-management endpoints for the
CHILD-ID-NOT-SCOPED-TO-PARENT and ASYMMETRIC-PRIVILEGE-TRANSFER-GUARD failure classes from the
review protocol (both endpoints correctly scope by both parent+child id, and Owner role is
explicitly un-demotable/un-removable via PATCH/DELETE members); confirmed `IsPlatformAdmin` is
recomputed server-side every request from a config allow-list against the verified OIDC email
claim, never client-controllable; confirmed the test-only `TestAuthHandler` is registered only in the test project's
`WebApplicationFactory`, not in production `Program.cs`.

**Result: no gaps found.** Unlike taskmanager's `BoardAccessExtensions`-family helper (which
had 2 confirmed real gaps across board 3580/3606), jengo-cloud-plane's `TenantScope` currently
has no known bypass. Worth re-checking this centralization holds as more endpoints get added by
future tasks (H/J/M/N/O in the same epic) — the taskmanager precedent shows this exact pattern
can drift once enough endpoints accumulate and one forgets to route through the shared helper.
