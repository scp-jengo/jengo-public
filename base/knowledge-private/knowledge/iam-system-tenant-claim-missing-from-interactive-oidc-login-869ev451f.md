---
name: iam-system-tenant-claim-missing-from-interactive-oidc-login-869ev451f
description: IAM System's OIDC token carries a tenant claim only for machine auth (API key/service account/device), not for interactive human login; the "data model without consumer wiring" gap on Organization/Invitation/Branding was later closed on develop, contradicting a stale warning in the task's own dispatch text.
metadata:
  type: project
---

**Two findings from refining task 869ev451f (IAM System multi-tenant customer federation + AI onboarding, 2026-09-03):**

**1. Tenant claim is machine-auth-only.** The OpenIddict-based IAM issues a tenant claim for API-key auth, service accounts and device auth, but the interactive browser-login flow only sets subject, email, name and role claims, no tenant claim. A `tenants` array exists only via the separate userinfo endpoint (scope `tenants`), not embedded in the tokens. App-specific roles (registered as `{clientId}:{role}`) do flow into the token's `role` claim, but the role assignment is never tied to which tenant the user belongs to. Any future IAM ticket about "external app trusts IAM for customer identity" will hit this same gap.

**2. The "megamerge gap" is ALREADY CLOSED for Organization/Invitation/Branding; don't re-verify it as if still open.** The task's dispatch text (repeating earlier session findings) warned that two tasks that came out of one large merge had "data model + admin-UI, but not the real consumer side" and told the next session to verify end-to-end wiring before building. Verification (2026-09-03) found it fully wired: the invitation service registered and enforcing organisation settings (allowed domains, member cap), the branding service wired end-to-end, and explicit remediation commits in git history. Both tasks correctly sat at `testing`.

**Why:** a stale warning like this tends to be copied forward into new tickets; without a correction a future session burns an exploration pass re-confirming something already fixed.

**How to apply:** on any future IAM ticket touching interactive customer login + tenant scoping, start from finding 1 (extend the machine-auth tenant-claim pattern to interactive logins, tenant-scope the app-role assignment) rather than re-deriving it. On any ticket that cites the megamerge gap as a live concern, check `git log` for the remediation commits first; a *new* gap of that shape elsewhere would need fresh verification.

## Update 2026-09-30 (a security-fix PR) - the predicted gap showed up, review caught it live

The prediction in point 1 came true almost verbatim. A task fixing a cross-tenant authorization gap in a settings controller pointed, in its technical notes, at an established working check in a group service as the shape to reuse. The implementer's PR added a helper that compared a `tenant_id` claim against the target tenant (with a SuperAdmin bypass). That copies only the SURFACE of the existing check (a claim-equality comparison) and drops the part that makes it work: when the claim is absent (the documented default for interactive/password login, confirmed with a real test using the repo's own test-host harness), the existing check falls back to an active role row in the database for that tenant; the new helper had no such fallback and returned false. Net effect: the fix returned 403 for every non-SuperAdmin, including a tenant admin managing their own tenant, which failed the task's own Done-when. Review sent CHANGES REQUESTED with the live test as evidence rather than a static-reading guess.

**Generalized lesson:** when a task's technical notes cite an established in-repo authorization pattern to reuse, verify the reused code replicates the MECHANISM (here: a DB-membership fallback), not just the SURFACE SHAPE (a claim-equality check). The two look identical in a diff-only read but only one works against the codebase's real, default token shape. Any future PR that adds a claim-only tenant authorization check is very likely to have this bug: compare it against the established two-part check before approving.
