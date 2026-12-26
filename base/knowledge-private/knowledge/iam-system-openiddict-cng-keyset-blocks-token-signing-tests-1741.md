---
title: iam-system OpenIddict token-signing tests hit a CNG keyset limitation on this orchestration host
source: task 1741 (JengoWork board 44, IAM System)
type: discovery
date_integrated: 2026-09-07
tags: [iam-system, openiddict, testing, windows, cng, playwright-alternative, headless-verify]
relevance_to_jengo: this host runs many .NET repos that use OpenIddict for OAuth2/OIDC — any future test attempting a real /connect/token round-trip in-process will hit the same wall
---

# iam-system: OpenIddict `AddDevelopmentSigningCertificate`/`AddDevelopmentEncryptionCertificate` fails on this host

## Core Claims

1. A `WebApplicationFactory`-based integration test that drives the REAL `/api/auth/login` →
   `/connect/authorize` → `/connect/token` OIDC flow (not a hand-built JWT) is otherwise fully
   achievable in-process against an EF Core InMemory provider — OpenIddict's `.AddCore()` stores
   applications/authorizations/tokens through the same `DbContext` the test factory already swaps
   to InMemory, so no real Postgres/SQL Server is needed for the OIDC plumbing itself.
2. On THIS orchestration host, that test fails with
   `System.Security.Cryptography.CryptographicException: Keyset does not exist` deep inside
   `CngKey.Open`, triggered by OpenIddict's `AddDevelopmentSigningCertificate()`/
   `AddDevelopmentEncryptionCertificate()` when it tries to sign the very first issued token.
   Confirmed even though the calling account (`Administrator`) has a normal, loaded user profile
   — this is not the usual "no profile / service account" explanation for CNG failures.
3. This is a pre-existing HOST limitation, not a bug introduced by the change under test: no
   other test in `iam-system`'s `IAM.API.Tests` suite drives a real OpenIddict token issuance
   either. The sibling `ServiceAccountProvisioningTests` uses `TestAuthenticationHelper`'s
   hand-built HMAC-signed JWTs (a completely separate `JwtBearer` scheme), which never touches
   OpenIddict's own signing path at all.
4. The failure happens strictly AFTER the application code under test (in task 1741's case: the
   federated app-role gate + the new `tenant_id` claim resolution in `AuthorizationController.
   Authorize()`) already executed without error — confirmed via server logs showing "the
   authorization request was successfully validated" and no app-role-gate warning, immediately
   followed by the crash inside `GenerateIdentityModelToken.HandleAsync`. So a failure here is
   NOT evidence against the application logic; it only proves this host can't finish signing a
   token in-process right now.

## Key Concepts

- **`AddDevelopmentSigningCertificate()`/`AddDevelopmentEncryptionCertificate()`**: OpenIddict
  helper methods that generate ephemeral self-signed X509 certificates for dev/test signing and
  encryption, persisted (transiently) via Windows CNG key storage under the hood.
- **CNG (Cryptography Next Generation)**: Windows' modern crypto API. `CngKey.Open` failing with
  "Keyset does not exist" typically means the process can't access/create the key container the
  certificate's private key needs — historically tied to missing user profiles or restricted
  service accounts, but reproduced here under a normal `Administrator` account too, so the exact
  root cause on this specific Windows Server image is still open (FIPS mode? a machine-key-store
  permission/GPO restriction? worth investigating if this blocks a HIGHER-priority task later).

## Implications for Jengo

- Before attempting a real in-process `/connect/token` round-trip test on ANY OpenIddict-based
  repo on THIS host, expect the same crash. Don't burn time re-diagnosing it as a code bug.
- The mitigation used on task 1741: write the test correctly and completely (so it's valid,
  reviewable, and runnable on a normal dev machine or CI), but mark it
  `[Fact(Skip = "<reason>")]` with an in-file comment explaining the host limitation — rather
  than deleting a structurally sound test or lying about verification coverage.
- If a future task's DoD genuinely REQUIRES this specific host to execute a live OIDC round trip
  (not just "some environment can"), that becomes its own infra investigation — this doc is the
  starting point, not the fix.

## Connections to Existing Knowledge

- Same family as the many `headless-verify-*` patterns already catalogued in
  `jengo-system-private/CLAUDE.md`'s tools section (transient Playwright install,
  `python -c "import fitz"` for PDF rendering, etc.) — this is the OpenIddict/CNG-specific entry
  in that same "verify without the obvious tool/environment" catalogue, except here the honest
  conclusion is "not verifiable on this host" rather than "verifiable via workaround X".

## Actionable Takeaways

- Added a one-line pointer to `jengo-system-private/CLAUDE.md`'s headless-verify list so future
  sessions on OpenIddict-based repos find this before re-deriving it.
- If this blocks a future higher-priority task, escalate as its own infra ticket rather than
  routing around it silently task-by-task.


## Update 2026-10-09 (task 5156 refinement): the host limit has an in-repo workaround

The conclusion above ("not verifiable on this host, mark Skip") only holds for tests that rely
on `AddDevelopmentSigningCertificate()` / `AddDevelopmentEncryptionCertificate()`. iam-system's
own tests `tests/IAM.API.Tests/Security/AccessTokenFormatTests.cs` (task 3481) and
`RefreshTokenRoleRecheckTests.cs` (task 4096) already drive the REAL pipeline in-process
(login -> /connect/authorize -> /connect/token -> refresh) by replacing the dev certificates:
`services.PostConfigure<OpenIddictServerOptions>` clears `SigningCredentials` /
`EncryptionCredentials` and adds static in-memory `RSA.Create(2048)` keys (RsaSha256 /
RsaOAEP + Aes256CbcHmacSha512). No CNG keyset is touched. Their class doc-comment names the same
"Keyset does not exist" failure as the reason.

Takeaway: before routing an OIDC token test to `[Fact(Skip)]`, check for that factory
(`IAMTestWebApplicationFactory` + the `PostConfigure<OpenIddictServerOptions>` override) and reuse
it. Not re-run on this host in the 5156 session (refinement only, no build); the claim rests on
the repo's own merged tests.
