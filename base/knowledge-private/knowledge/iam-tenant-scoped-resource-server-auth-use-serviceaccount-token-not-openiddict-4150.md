---
title: A new resource server wanting tenant-scoped IAM auth should validate ServiceAccountService tokens (HS256, shared secret), not IAM's generic OpenIddict client_credentials flow
source: task 4150, jengo-agi Management API
type: pattern
date_integrated: 2026-09-30
tags: [iam-system, jwt, tenant-scoping, openiddict, service-account, resource-server]
relevance_to_jengo: applies to any NEW service that needs to authenticate a machine caller against IAM AND enforce per-tenant access — not just jengo-agi
---

# For tenant-scoped resource-server auth against IAM, use ServiceAccountService tokens, not OpenIddict client_credentials

## Core Claim

Building task 4150's Management API needed a JwtBearer scheme that validates an IAM-issued
token AND reads a `tenant_id` claim for per-resource tenant scoping. The obvious-looking design
— `AddJwtBearer` with an `Authority` pointing at the IAM host, validating the
generic OpenIddict `/connect/token` client_credentials flow via JWKS — is wrong for this purpose
even AFTER task 3481/PR#128 fixed the encryption problem documented in
[[iam-jengo-agi-svc-access-tokens-are-jwe-blocks-local-jwt-bearer-validation-3231]]: those tokens
are now signed (validatable), but they STILL carry no `tenant_id` and no `aud` distinguishing
which resource server they're for (IAM task #4099, audience/role design, is separately
unresolved). A stock Authority/JWKS JwtBearer scheme against that flow can authenticate a
CALLER's identity but has nothing to scope a per-tenant authorization decision on.

The token type that DOES carry `tenant_id` today is one minted by
`src/IAM.Infrastructure/Services/ServiceAccountService.cs`
(`POST /api/service-accounts/token`) — HS256, symmetric, signed with IAM's own `Jwt:SecretKey`
config value, conditionally including `tenant_id` when the service account has one assigned.
Validating THIS token type in a new resource server means configuring a symmetric
`TokenValidationParameters.IssuerSigningKey` from the SAME shared secret — not an
Authority/metadata-discovery setup at all — with `ValidateAudience = false` (IAM issues one
global audience value today, not per-resource-server) and `ValidateIssuer` set according to
whatever `Jwt:Issuer` IAM's own config holds.

## Key Concepts

- **IAM has (at least) three distinct token-issuance paths with different validation
  mechanics**, per [[iam-openiddict-introspection-only-presenter-or-audience-3481-granting-permission-alone-is-not-enough]]:
  the OpenIddict flow (`/connect/token`, now signed RS256 post-PR#128, no tenant_id/aud), the
  ServiceAccountService flow (`/api/service-accounts/token`, HS256 symmetric, has tenant_id),
  and the RFC 8693 exchange flow (`/api/service-accounts/exchange`, also HS256, audience = named
  target service). A task naming "IAM auth" without specifying which of these it means is
  underspecified in a way that matters architecturally, not just cosmetically — they need
  completely different resource-server-side validation code.
- **Symmetric (HS256) validation means the resource server must hold the SAME secret IAM signs
  with** — this is a real credential-sharing/provisioning step (via Vault), analogous to any
  other shared-secret integration, not something a resource server can self-service by only
  knowing IAM's public JWKS endpoint (which only helps for the OpenIddict RS256 path).
- **A "deliberately invalid placeholder when unconfigured" pattern applies here too**: default
  the signing-key config value to something that will never validate (e.g. a random GUID
  generated at startup) rather than an empty string or a weak default, so an unprovisioned
  deployment fails closed (every call 401s on signature mismatch) instead of accepting anything.

## Implications for Jengo

Before wiring ANY new "validate an IAM token" resource-server auth scheme, first ask "which of
IAM's three token paths will the real caller actually present?" — driven by what claims the
scoping/authorization logic needs (a plain identity check needs nothing more than the OpenIddict
flow; anything needing `tenant_id` needs ServiceAccountService or the exchange flow). Don't
default to the Authority/JWKS pattern just because it looks like the "standard" OAuth resource-
server setup — it is the CORRECT pattern only for the specific claims the OpenIddict flow
actually carries, and IAM's OpenIddict flow is unusually thin on claims (no tenant, no audience,
no role — see task 3481's own findings) compared to a typical Duende/IdentityServer deployment.

## Connections to Existing Knowledge

- [[iam-jengo-agi-svc-access-tokens-are-jwe-blocks-local-jwt-bearer-validation-3231]] — the
  original discovery that OpenIddict access tokens were unvalidatable at all (JWE); this doc's
  finding is the natural next question once that got fixed ("OK, so which token do I actually
  validate for tenant-aware auth?").
- [[iam-openiddict-introspection-only-presenter-or-audience-3481-granting-permission-alone-is-not-enough]]
  — the decision-proposal analysis (option B, disable encryption) that PR#128 implemented; this
  doc's claim that post-fix tokens still lack tenant_id/audience follows directly from point 3
  there ("Today's client_credentials tokens have no audience and no role").

## Actionable Takeaways

- For any new service needing tenant-scoped IAM auth: use `ServiceAccountService`-issued tokens
  (symmetric HS256, shared `Jwt:SecretKey`), not the generic OpenIddict `client_credentials`
  flow.
- Provision the shared secret via Vault as a real credential-sharing step between IAM and the
  new resource server — don't invent a placeholder value that would accidentally validate
  anything.
- Re-check this guidance once IAM task #4099 (audience/role design) ships — it may add
  tenant/role claims to the OpenIddict flow too, which would change this recommendation.
