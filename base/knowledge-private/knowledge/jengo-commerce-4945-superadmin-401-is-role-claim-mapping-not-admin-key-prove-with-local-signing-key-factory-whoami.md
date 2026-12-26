---
title: Jengo Commerce 4945 - "401 after IAM login as SuperAdmin" is JwtBearer claim mapping hiding the role claim, not the admin key; prove it with a local-signing-key WebApplicationFactory
source: JengoWork task 4945 (board 68, <github-org>/jengo-commerce PR #23), TODO dispatch 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [jengo-commerce, jwtbearer, claim-mapping, superadmin, iam, webapplicationfactory, diagnostics, root-cause]
relevance_to_jengo: any .NET API that accepts IAM access tokens and checks IsInRole; shows how to reproduce a login bug without a real login and how to make 401s explain themselves.
---

# Root cause

`RequireAdminKey` accepts a bearer token only if `User.IsInRole("SuperAdmin")`. With JwtBearer's default inbound claim mapping the token's `role` claim is renamed to the long SOAP URI while the app declares role claim type `role`, so a **valid** SuperAdmin token is authenticated but not in the role, and the filter answered a plain 401 for every admin call. Signing in again gives the same token, hence "sign-out/in does not help". Fix on develop: `MapInboundClaims = false` (f15703c, PR #18) plus no audience validation while the deployed IAM issued no `aud` (53df1b9).
The ticket's other hypotheses fail on the symptom itself: an empty `Commerce:AdminApiKey` gives 501 "not configured", not 401; a stale key is irrelevant to the bearer path.

# Reusable technique (no real login needed)

- `WebApplicationFactory<Program>` + `services.PostConfigure<JwtBearerOptions>` setting `Configuration`, **and** `ConfigurationManager = new StaticConfigurationManager<OpenIdConnectConfiguration>(config)` (the framework already built the manager from Authority before your post-configure runs), `ValidIssuer`, and an RSA key you also sign test tokens with (`JsonWebTokenHandler.CreateToken` with a `Claims` dictionary: string for one role, array for several, no `aud`, like IAM). Real filters, routing and claim mapping are exercised.
- **Negative control proves the test**: flip `MapInboundClaims` back to true and exactly the SuperAdmin tests fail with 401.
- Make refusals explain themselves: `JwtBearerEvents.OnAuthenticationFailed` stores a reason code in `HttpContext.Items` (token_expired, invalid_audience, invalid_issuer, invalid_signature, token_encrypted for JWE access tokens, token_invalid); the filter returns 401 with the reason for a rejected token, 403 `not_superadmin` for a valid token without the role, 501 only for an unconfigured key with no bearer. A `GET /admin/auth/whoami` that is anonymous-callable (a diagnostic must answer when the token is bad) reports only the caller's own claims.
- Register such wiring as a static extension in its own file plus one line in Program.cs, to avoid textual conflicts with sibling PRs editing the same JwtBearer block (here PR #21, task 4992).

# Live-state inference worth keeping

The deployed admin page can tell which build is live: hash/diff the served page against `git show <commit>:<path>/index.html` over history. Hand-patched production edits that are not in git show up this way and are overwritten by the next deploy. See [[jengo-commerce-4993-admin-ui-iam-token-refresh-superadmin-offline-access-500-5002-opt-in-flag]] (same admin UI, expiry/refresh side) and [[jengo-commerce-source-repo-exists-<github-org>-pricing-engine-4367-pr15]].
