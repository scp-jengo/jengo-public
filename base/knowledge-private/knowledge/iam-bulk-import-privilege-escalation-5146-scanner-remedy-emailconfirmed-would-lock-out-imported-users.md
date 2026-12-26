# IAM bulk import SuperAdmin escalation (task 5146): verify a scanner's suggested remedy before putting it in the spec

**Date:** 2026-10-09 | **Project:** IAM System (`owner/iam-system`) | **Dispatch:** backlog refinement, security-scan intake [60d0c3480c]

## What was found
A bulk import path resolved each row's role by plain name lookup, while every other role-granting path already went through one shared grant-rules check. The import was the only path missing it, so a lower-privileged admin could grant a higher role through it. Typical lesson: when a shared gate exists, grep for every path that writes the same data and confirm each uses it.

## The non-obvious part
The scan finding proposed two fixes: (1) reuse the grant rules in the import, (2) "require EmailConfirmed for passwordless login". Fix (2) looks like cheap defense in depth but conflicts with the product: bulk-imported users are created with `EmailConfirmed=false` and a random password, so e-mail OTP / magic link is their ONLY way to sign in. Gating passwordless login on EmailConfirmed would lock out every imported user. The refinement kept (1) only and recorded (2) as deliberately excluded, with the reason, so a later implementer does not "complete" the finding literally.

## Pattern for future scanner-intake tasks
- A security-scan finding's "Fix:" line is a hypothesis, not a spec. Before copying a hardening step into Done-when, ask who legitimately depends on the behavior it blocks (here: the onboarding path of the very feature being fixed).
- Find the sibling that already solved the same problem (`grep -rn TenantRoleGrantRules`) and make "reuse it, no second copy of the role list" a review criterion.
- Caller level for a platform admin who is not a SuperAdmin: `new TenantGrantor(false, true)` (owner-level yes, platform roles no) is the least-breaking choice; `TenantGrantor.Manager` is stricter. `TenantManagementAuthority.ResolveAsync` returns null for a SystemAdmin who holds no tenant row, so it cannot be used as-is for the bulk controller.
- Refused rows: skip the row (bulk-invite precedent in `InvitationService`), do not create the user without a role.

## Connections
- `iam-system-2fa-gate-per-entry-point-not-centralized-4573.md` (same class: per-entry-point gates drift, one path forgets the check)
- `iam-new-user-account-creation-is-invitation-not-userscontroller-894.md`
- Spec lives on JengoWork task 5146 (board 44, status refined).
