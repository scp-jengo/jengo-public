---
title: OpenIddict dedicated encryption cert fixes refresh-token restart survival; verify the crypto mechanism directly when the test host is broken
source: task 3314, IAM System (owner/iam-system), PR #114
type: discovery
date_integrated: 2026-09-14
tags: [openiddict, oauth, testing, webapplicationfactory, iam-system, verification-technique]
relevance_to_jengo: Corrects an earlier PR's own impact assessment using primary-source verification, and demonstrates a reusable pattern for verifying a security-sensitive mechanism when the repo's own integration-test harness is broken for unrelated reasons.
---

# OpenIddict dedicated encryption cert fixes refresh-token restart survival

## Core Claims

1. `AddEphemeralEncryptionKey()` regenerates its RSA key in memory on every process
   start. Every refresh token issued before a restart becomes permanently
   undecryptable on the very next restart — not after the token's stated lifetime,
   on the NEXT restart regardless of timing (IIS app-pool recycle, deploy, crash).
2. A prior PR's own description can be factually wrong about WHICH token types are
   affected, even when its actual code fix was correct. PR #110 (the crash fix that
   introduced the ephemeral key) claimed access/ID tokens go invalid after a
   restart — false: identity tokens are signed only, never encrypted
   (`AttachSecurityCredentials` handler). The exposure is refresh tokens and
   authorization codes only, but that's a bigger deal than the PR's own framing
   suggested (defeats a 7-day refresh-token lifetime entirely, not a 15-minute
   inconvenience).
3. A `WebApplicationFactory<Program>` + `HostFactoryResolver` test harness can be
   completely broken (119/160 tests failing with `JWT secret key not configured`)
   on an UNMODIFIED `develop` checkout, with zero relationship to the change under
   test — confirmed via `git diff origin/develop` on the affected files being
   empty. The root cause is a top-level `Program.cs` statement reading
   `builder.Configuration[...]` directly, BEFORE `builder.Build()` — a
   known-fragile pattern for `WebApplicationFactory` test-config overrides that can
   silently stop working across .NET SDK/package version drift.
4. When the standard integration-test harness for a repo is broken, the OpenIddict
   API surface and the underlying crypto mechanism (RSA-OAEP JWE encryption via
   `Microsoft.IdentityModel.Tokens`) can be exercised DIRECTLY, with no ASP.NET Core
   host at all, and still produce strong, real, falsifiable evidence for a
   restart-survival property.

## Key Concepts

- **OpenIddict EncryptionCredentials**: the single credential set used to encrypt
  BOTH refresh tokens and authorization codes (no separate opt-out) unless the app
  uses reference tokens or `UseDataProtection()`. This app (IAM.API) uses neither —
  it's on OpenIddict's default JWT+JWE format for every token type.
- **KeyEncipherment vs DigitalSignature key usage**: `AddEncryptionCertificate`
  throws `InvalidOperationException: The specified certificate is not a key
  encryption certificate.` if the cert lacks `KeyEncipherment` — confirmed directly
  against the real OpenIddict 5.9.0/6.0.0 API, not inferred from documentation.
- **`X509CertificateLoader.LoadPkcs12FromFile`**: loading the SAME on-disk PFX file
  independently in two separate calls (simulating two process instances) produces
  two DIFFERENT `X509Certificate2`/RSA key objects in memory that are
  cryptographically equivalent — this is what "restart survives" actually means at
  the mechanism level, and it's directly testable without any web host.

## Architecture / Mechanism

Verified with a throwaway console harness before writing the permanent test:
1. `AddEncryptionCertificate(digitalSignatureOnlyCert)` → throws (regression guard
   for the PR #110 crash).
2. `AddEncryptionCertificate(keyEnciphermentCert)` → succeeds.
3. A JWE created via `X509EncryptingCredentials(certA, RsaOAEP,
   Aes256CbcHmacSha512)` and validated via `TokenDecryptionKey =
   X509SecurityKey(certB)`, where `certA`/`certB` are two INDEPENDENT
   `X509CertificateLoader.LoadPkcs12FromFile` calls against the SAME file, decrypts
   successfully.
4. The identical JWE creation/validation against two INDEPENDENTLY GENERATED
   ephemeral certs (simulating `AddEphemeralEncryptionKey()`) fails — this is the
   negative control that proves the test methodology is sound, not a tautology.

All 4 assertions were first proven in a scratch `dotnet run` console project
(deleted after use), then codified as 4 permanent xunit `[Fact]`s in
`tests/IAM.API.Tests/Security/OpenIddictEncryptionCertificateTests.cs` — no
`WebApplicationFactory`, no DB, no ASP.NET Core hosting, immune to the broken test
harness described below.

## Implications for Jengo

- **Don't trust a fix PR's own stated impact/tradeoff description as ground truth
  — re-derive it from the actual library source/behavior.** PR #110's description
  ("access/ID tokens become invalid, acceptable since 15-min lived") was wrong on
  which tokens are affected and understated the severity for the tokens that
  actually are. The code fix itself (`AddEphemeralEncryptionKey()`) was still the
  right emergency stopgap — the crash had to stop — but its own write-up
  under-sold the follow-up's urgency. Always independently verify a "this is fine
  because X" framing against primary source (library handler code, a standalone
  repro) before treating a described tradeoff as settled.
- **A broken integration-test harness is not a blocker for verification — it's a
  scope boundary.** Don't spend a task's budget trying to fix an unrelated,
  pre-existing test-infrastructure regression (that's its own task — filed as
  JengoWork task 3419 here). Instead ask "what's the smallest real mechanism I can
  exercise directly that still proves the acceptance criterion" — here, that was
  the OpenIddict API + RSA-OAEP JWE round trip, entirely bypassing
  `WebApplicationFactory`.
- **A positive-only test of a persistence fix is weak evidence; pair it with the
  negative control that reproduces the ORIGINAL bug.** Proving "cert-backed
  encryption survives a simulated restart" alone doesn't rule out "this assertion
  would pass even with a broken mechanism, because the test itself is wrong."
  Proving "ephemeral keys do NOT survive a simulated restart" using the exact same
  test methodology is what makes the positive result trustworthy.

## Connections to Existing Knowledge

- [[iam-system-openiddict-cng-keyset-blocks-token-signing-tests-1741]] — a
  DIFFERENT, narrower OpenIddict test-host limitation on this same orchestration
  host (dev-cert-store-backed `AddDevelopmentSigningCertificate`/
  `AddDevelopmentEncryptionCertificate` hits a CNG keyset error). This task's
  finding is broader and unrelated to CNG: it reproduces even in `WebApplicationFactory`
  runs that never touch the dev-cert path at all, confirmed pre-existing on an
  unmodified checkout via `git diff origin/develop`.
- [[iam-system-widespread-migration-drift-38-tables]] and
  [[iam-system-no-main-branch-develop-is-trunk]] — same repo, same pattern of
  "earlier mega-PR claimed complete but has a real, non-obvious gap discoverable
  only by independent verification against primary source, not by trusting the
  PR's own narrative."

## Actionable Takeaways

- Filed JengoWork task 3419 (IAM System board) for the `WebApplicationFactory`
  regression — investigate whether moving config reads to after `builder.Build()`,
  pinning `Microsoft.AspNetCore.Mvc.Testing`/OpenIddict package versions, or
  something else in `IAMTestWebApplicationFactory` fixes it. Until fixed, ~119/160
  of IAM.API.Tests' suite gives false host-startup failures on EVERY task touching
  this repo, not just this one.
- Reusable technique for future security-mechanism verification tasks on repos
  with unreliable test harnesses: identify the actual cryptographic/library
  primitive the fix depends on, exercise it directly via the real library API in a
  throwaway harness, then codify as a permanent, harness-independent test.
