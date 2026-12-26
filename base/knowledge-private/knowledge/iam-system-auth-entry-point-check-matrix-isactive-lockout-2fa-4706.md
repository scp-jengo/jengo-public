---
title: Login entry points each enforce a different subset of active / lockout / 2FA / risk checks
source: JengoWork task 4706 refinement (Identity and Access Management System, 2026-10-01)
type: pattern
date_integrated: 2026-10-01
tags: [iam-system, auth, deactivation, lockout, social-login, security-scan, refinement]
relevance_to_jengo: checklist and scope map for any identity-provider security-scan ticket
---

# No login path enforces the full check set: map before you spec

Extends `iam-system-2fa-gate-per-entry-point-not-centralized-4573.md` (same root cause, wider check set).

## Method
Build a matrix with one row per token-minting path (password login, passwordless completion, social login, refresh) and one column per check (user active, lockout, 2FA, risk assessment). Fill it from the code on the integration branch (`git show origin/develop:<path>`), not from a lagging local checkout. Expect uneven results: some paths check only a subset, and a path that clears lockout state deliberately differs from the password path.

Deprovisioning is equally uneven: an admin deactivate that also revokes refresh tokens is not the same as an automated lock that only flips the active flag. Check every route that deactivates a user for token revocation.

## Decision recorded
Lockout is a password-guessing control. Passwordless paths ignore it by precedent, so social login should not enforce it either (enforcing would let an attacker lock a victim out of social login by guessing passwords). The real gap is the active-flag check; the lockout aside in the scan finding was not the hole. Stated as a flippable assumption in the ticket.

## Sibling scope map (do not fold these into one ticket)
Keep each fix an in-place guard (no token-minting refactor) so it merges cleanly with the 2FA-gate work that reroutes social login through the shared auth service. Split tickets by entry point: active-flag on social, active-flag on refresh, 2FA on passkey/social, unverified-email linking, account merge, tenant scoping of provisioning.

## Tooling note
A refinement skill file of ~700 KB defeats `Read` even in small chunks (giant mapping-table lines). Grep the heading map, read only the lines needed for the phase checks, and skip the table.

## Connections
`iam-system-tenantid-route-param-ownership-class-4522.md`, `iam-system-delete-user-stateless-jwt-survives-plus-bundled-pr-missing-frontend-4479.md` (a stateless JWT outlives deactivation: same family).
