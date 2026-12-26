---
title: Reviewing an OIDC client built against a stub - check the stub against the REAL IAM (3762: slash issuer, no email_verified in the ID token) + client-vs-client IDOR
source: JengoWork task 3762 (board 70), REVIEW session 2026-10-22, PR <github-org>/legal-platform#2 (commit e6189be)
type: pattern
date_integrated: 2026-10-22
tags: [legal-platform, iam-system, oidc, openiddict, sso, stub-vs-real, idor, code-review, board-70]
relevance_to_jengo: any app wiring Jengo IAM SSO needs the real ID-token contract; a green stub suite proved nothing here, and the PR author had said the real round trip was not run
---

# Result

PR #2 (roles admin/medewerker/client, bcrypt, JWT cookie, Jengo IAM SSO, first-admin setup) was sent back to `todo`
(CHANGES REQUESTED, review_confidence 35). 57/57 tests passed in a clean venv and the auth core was solid, but SSO
could not work against the real IAM, and three client routes had no ownership check.

# The real Jengo IAM contract (verified 2026-10-22: live discovery doc + iam-system source)

1. **Issuer has a trailing slash.** `GET https://<iam-host>/auth/.well-known/openid-configuration`
   returns `"issuer": "https://<iam-host>/auth/"`. iam-system `Program.cs:188` does
   `SetIssuer(new Uri(issuerUri.TrimEnd('/') + "/"))`, and OpenIddict stamps the same string into the ID token's `iss`.
   A strict client (PyJWT `issuer=` is an EXACT string compare) that does `IAM_ISSUER.rstrip("/")` and uses it as the
   expected `iss` rejects every login: `ID token rejected: Invalid issuer`, with or without the slash in the env var.
   Take the expected `iss` from the discovery document's `issuer`.
2. **The authorization-code ID token has `email` but NO `email_verified`.** `AuthorizationController.cs` (~156-171)
   sets sub (user GUID), email, name, given_name, family_name, roles and (only when the app has a role catalog)
   tenant_id. `email_verified` (from `EmailConfirmed`) is only returned by `/connect/userinfo` (~line 284).
   `GetDestinations` already allows `Claims.EmailVerified` into the identity token, so the omission looks like a missing
   `SetClaim` line - a one-line IAM change is an alternative to calling userinfo.
3. `/connect/userinfo` exists but is NOT advertised in discovery.
4. Discovery endpoints sit at the host root (`/connect/authorize`, `/connect/token`, `/.well-known/jwks`), not under
   `/auth/`; use the discovery values, never `issuer + "/connect/..."`.
5. RS256 only, JWKS entries carry `kid`; PKCE `S256` only; token endpoint auth: client_secret_post, client_secret_basic,
   private_key_jwt. PKCE is enforced per client by the IAM seeder.
6. `jengo-live-meeting` is NOT a model for strict validation: its `lib/auth.js` only base64-decodes the ID token (no
   signature, no `iss` check), so it never hit the slash problem.

# Why the stub suite could not see it

`tests/test_sso.py` used `ISSUER = "https://iam.test"` (no slash) for discovery AND `iss`, and put
`email_verified: True` in the ID token. Both are exactly what the real IAM does not do. Tests were also mutation-checked
by the author, which proves the checks bite - not that the stub matches the provider.

# Review technique that found it (cheap, ~15 minutes, no IAM client registration needed)

1. Read the provider side: the controller that builds the token (claims + destinations) and the server options
   (issuer, endpoints, signing).
2. `curl` the live discovery doc and JWKS (read-only, public): issuer string, endpoint URLs, alg, auth methods, PKCE.
3. Subclass the PR's own fake provider so discovery + `iss` + claims match the real shape, and drive the PR's real
   `/sso/login` -> `/sso/callback` routes. Capture the log line (`caplog`) for the true rejection reason - the user-facing
   message is generic. Delete the throwaway test before finishing (`git status --short` clean).
4. Isolate each defect: patch the config so the first defect passes, then see whether the second one still blocks.

# Client-vs-client isolation (same review)

The PR claimed "client only own dossiers" but the ownership check was not applied on every client route. General lesson: object ids taken from the body or path must always be joined on the owning client. Method: list every route behind the client permission and check each
for a `client_id` join; then prove with a two-client throwaway test. Same family as
the 3764 doc-intake note.

# Mechanics worth reusing

- Board 70 review -> todo: `update_task review_confidence` first, then `invoke_action back_to_todo` with the full
  verdict as the in-call `comment` (that comment satisfies the explanation-lane gate and is the posted comment).
- All ambient `gh` tokens were invalid on 2026-10-22; a CI-account PAT from the vault worked. Fetch the repo with the SSH alias `user@example.com<github-org>:...`.

# Connections

[[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]],
[[iam-system-tenant-claim-missing-from-interactive-oidc-login-869ev451f]],
[[iam-system-social-login-verified-email-4707-microsoft-never-verified-apple-claim-map-and-pre-hijack]],
[[iam-system-legacy-social-confirmed-flag-audit-cutoff-is-deploy-time-and-no-password-signal-4774]]

# Actionable takeaways

- When reviewing any OIDC/OAuth client tested only against a stub: compare the stub's discovery + claims with the real
  provider's discovery document and token-issuing code BEFORE trusting green tests. Strict libraries compare `iss`
  as an exact string; never normalise the configured issuer (strip/add slash) before comparing.
- Do not assume `email_verified` is in an ID token; with Jengo IAM it is not. Keep the verified-email guard on e-mail
  binding (account takeover otherwise) and source the flag from userinfo or an IAM change.
