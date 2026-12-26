---
title: iam-system social login (4707) - match existing accounts only by provider-verified e-mail; Microsoft never; Apple claim-map trap; pre-hijack residue
source: JengoWork task 4707 (IAM board 44), TODO session 2026-10-02, PR owner/iam-system#163
type: pattern
date_integrated: 2026-10-02
tags: [iam-system, social-login, account-takeover, apple, claims, board-44]
relevance_to_jengo: the reusable rule for linking external identities by e-mail, and a latent Apple parsing bug found on the way
---

# What shipped (PR #163, task at `review`, implementation_confidence 84)

`ExternalUserProfile.EmailVerified`, read from the provider response and never defaulted: Google `email_verified` (bool or "true"), GitHub primary entry of `/user/emails` with `verified`, Apple `email_verified` id_token claim, Microsoft always false. `HandleCallbackAsync`: no linked identity + e-mail matches an existing user + unverified => refuse before any write; auto-create sets `EmailConfirmed = EmailVerified`. `LinkAccountAsync` (logged in) untouched.

## Non-obvious facts

1. **Microsoft Graph gives no verified-e-mail signal and `mail`/`userPrincipalName` are attacker-controlled in an attacker's own Entra tenant** (IAM uses the multi-tenant `common` endpoint), so Microsoft can only sign in through an existing link or explicit linking.
2. **GitHub's public profile e-mail has no verified flag; only `/user/emails` does.** The old code fetched `/user/emails` only when the profile e-mail was empty and ignored `verified`. Always read it; primary + verified decides; a verified NON-primary address does not count.
3. **A custom `email` attribute mapping breaks the link between the flag and the value**: the verified flag describes the standard claim, so treat a remapped e-mail as unverified.
4. **Apple parsing trap**: `JwtSecurityTokenHandler.ValidateToken` maps `sub`/`email` to `ClaimTypes.NameIdentifier`/`ClaimTypes.Email` unless the process-wide `DefaultInboundClaimTypeMap` is cleared. The test factory clears it, `src` never does, so the old Apple code probably returned an empty provider user id while tests could pass depending on order. Read both spellings. Not verified against real Apple.
5. **Residual pre-hijack** (filed as a follow-up): auto-create can still create an account holding an unverified e-mail; a later verified login with that e-mail must not silently link the victim into it.
6. **Test setup**: the Apple path is testable end to end with a self-signed RSA id_token plus a stubbed JWKS response (the service caches Apple's keys in a static field, so use one static RSA key for all tests). Other social tests needed their stubs updated to report verified e-mails.
7. Merge note: `AGENT_PROGRESS.md` conflicts with every sibling PR that lands first; resolve by keeping both entries (theirs first), then check `git diff origin/develop -- AGENT_PROGRESS.md` shows no `-` lines.

Related: `iam-system-auth-entry-point-check-matrix-isactive-lockout-2fa-4706.md`, `iam-system-2fa-gate-per-entry-point-not-centralized-4573.md`.
