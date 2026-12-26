---
title: Self-service org onboarding grants a pre-existing globally-privileged role with zero tenant scoping
source: task 1741, PR #99 (owner/iam-system)
type: pattern
date_integrated: 2026-09-07
tags: [security-review, privilege-escalation, multi-tenant, rbac, iam-system]
relevance_to_jengo: seventy-first entry in the review protocol's growing "run BEFORE forming verdict" checklist — a new, distinct privilege-escalation shape not covered by the existing SELF-SERVICE API-KEY MAX-LEVEL / SELF-SERVICE CREDENTIAL-ISSUER / GATE-CONFIGURATION-WRITE-PATH checks
---

# Self-service org onboarding grants a pre-existing globally-privileged role with zero tenant scoping

## Core Claim

When a diff adds a self-service "create your own Organization/tenant" onboarding flow and grants the creator an "owner" role by **reusing an existing role NAME already referenced by unrelated `[Authorize(Roles=...)]` gates elsewhere in the codebase**, the new flow can grant those unrelated gates' full, system-wide privileges to any self-registered user — not just management rights over the new tenant — if none of those gates perform per-request tenant-scoping in their method bodies.

## Mechanism

ASP.NET Core's `[Authorize(Roles = "X")]` checks a plain `ClaimTypes.Role` claim match. It has no concept of "scoped to tenant Y" unless the controller's own method body adds that check explicitly (comparing a route/query tenantId against the caller's own tenant-scoped role assignment). A `UserRole.TenantId` column existing on the assignment does NOT retroactively tenant-scope every `[Authorize(Roles=...)]` attribute that names that role — it only matters wherever code explicitly reads it.

Confirmed concretely in task 1741 / PR #99 of an IAM system: the onboarding endpoint picked (or created) a role with a legacy name and assigned it to the calling user, scoped via a tenant id on the role assignment. But that name was not fresh — it was already seeded as a system role with broad permissions and already referenced, with no tenant filtering in the method body, by several unrelated admin endpoints (tenant management, role creation, invitations, policies). A standing TODO in one controller even acknowledged the missing tenant-based authorization.

Result: any self-registered user who completed the onboarding call would hold the legacy role and could reach admin operations on other customers' tenants, not just their own new one.

The PR's own doc comment ("the caller becomes that org's owner ... scoped to the new tenant") shows the implementer assumed tenant-scoping was already enforced downstream and never verified it — a `DOD-ASSERTS-PRE-EXISTING-PROTECTION`-shaped mistake, but the artifact here is a role-name collision, not a route-guard claim.

## Detection Recipe

1. When a diff introduces (or reuses) a role name inside a new self-service/onboarding flow, grep the WHOLE codebase for every other `[Authorize(Roles=...)]` referencing that exact literal.
2. For each hit, read the method BODY (not just the attribute) — does it compare a route/query resource id against the caller's own tenant-scoped assignment, or does it operate on the resource unconditionally once the role check passes?
3. If any hit has no such comparison, the new self-service flow inherits that hit's FULL blast radius, not just the caller's own new tenant.
4. Cheap confirming signal: an existing `// TODO: tenant-based authorization` comment, or a class-level bare `[Authorize]` with no further per-method tenant check anywhere in the controller.
5. No dynamic reproduction needed when the seeded role row + the lookup filter + the gated controller bodies are all directly readable and mutually consistent (as here) — static tracing across the 4-5 files is fully conclusive.

## Fix Direction

Do not reuse a role name already referenced by an existing `[Authorize(Roles=...)]` gate for a new self-service grant unless every one of those gates has been retrofitted with real tenant-scoped enforcement. Minimal safe fix: mint a distinct role name unused anywhere else in the codebase for the new self-service purpose, even if it means the org owner temporarily can't reach the legacy admin UI built for the reused role — that's a smaller, well-scoped follow-up (add tenant-aware endpoints) rather than an immediate live escalation.

## Update 2026-09-07 — Fixed as designed

PR #99 round 2 (same task) applied exactly the "Fix Direction" above: the onboarding role was renamed to a new, distinct name that does not appear in any role-based authorization attribute anywhere in the codebase (confirmed via a full-repo grep before renaming). A regression test now asserts a token carrying only the new role gets 403 from the tenant-creation and invitation endpoints, closing the escalation path this doc describes. Known accepted limitation, stated in the PR body rather than fixed: `OrganizationOwner` currently has no admin-endpoint reach at all beyond the onboarding call itself (can't invite more teammates later, can't edit org settings) — retrofitting real per-tenant checks into the legacy admin controllers is deliberately out of scope, tracked as a future follow-up rather than attempted here.

**Reusable takeaway for the review protocol:** when the fix direction is "mint a new role name," the review's own verification step for round 2 should include grep-confirming the NEW name still doesn't collide with any existing gate (not just that the OLD name was removed) — a rename fixes the specific found collision but doesn't structurally prevent a *different* future collision if the new name is later reused elsewhere.

## Connections

- Sibling of [[iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741]] (same task/PR — the actual tenant claim work was correct; this finding is scoped to the separate onboarding self-service piece of the same PR)
- Same family as `SELF-SERVICE API-KEY MAX-LEVEL NOT CAPPED TO CREATOR'S OWN CLEARANCE CHECK` and `SELF-SERVICE CREDENTIAL-ISSUER HAS NO ROLE GATE CHECK` (both in the review protocol) — all three are "a self-service endpoint grants more authority than the caller's own current standing," but this one's root cause is specifically a **role-NAME collision with an unrelated, unscoped legacy gate**, not a missing cap comparison or a missing issuer-side role check.
- Also related to `iam-system-widespread-migration-drift-38-tables` and `iam-system-no-main-branch-develop-is-trunk` (existing project memories) — this is the third security-shaped IAM finding in this project's recent history (see also `iam-service-account-creation-permissions-1496`).
