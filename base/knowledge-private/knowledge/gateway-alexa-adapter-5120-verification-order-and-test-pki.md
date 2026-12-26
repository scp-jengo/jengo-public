---
title: Assistant Gateway - Alexa adapter (task 5120): verification order, shared pipeline, test PKI
source: task 5120 (<github-org>/jengo-assistant-gateway PR #8)
type: framework
date_integrated: 2026-10-10
tags: [jengo-assistant-gateway, alexa, request-signing, x509, account-linking, testing]
relevance_to_jengo: How to add a voice channel that is called by a third party without a bearer token, without a second copy of the auth rules, and how to test Amazon-style signing offline.
---

## Shape

- `POST /api/alexa` is `[AllowAnonymous]` at the HTTP layer (Amazon sends no bearer). Authentication = Amazon's RSA signature over
  the exact body bytes (header `Signature-256`, cert URL in `SignatureCertChainUrl`), THEN the IAM access token that account linking
  puts in `context.System.user.accessToken` (validated with the "Bearer" scheme's own `TokenValidationParameters` + the
  `ConfigurationManager` keys, via `JsonWebTokenHandler`). `IdentityResolver.Resolve(principal, "alexa")` gives the voice ceiling
  (read+write, never approve/devices); a token from an IAM client mapped to `web` in `Auth:ChannelClients` is refused.
- The body of `POST /api/assistant/message` moved into `AssistantMessagePipeline` so both channels share one copy of the rules.
- Order matters: URL shape (no download for bad URLs) -> cert fetch (rate limited, cached, bounded, no redirects) -> chain + SAN
  `echo-api.amazon.com` -> signature -> only then parse JSON -> timestamp (150 s) -> skill id in EVERY place it appears -> locale
  allow-list -> request-id replay. Refusal audit rows are budgeted per minute so anonymous floods cannot grow the audit table.

## Testing without Amazon

`AlexaPki` builds a throw-away root CA + leaf with SAN `echo-api.amazon.com`; the verifier takes `IAlexaTrust.CustomRoots`
(`X509ChainTrustMode.CustomRootTrust`) and `IAlexaCertificateSource`, both swapped in the test host. Real IAM tokens come from
`AuthGatewayFactory.IamToken`, and the capability/AGI/Lango stand-ins from the existing fakes, via
`AuthGatewayFactory.WithWebHostBuilder` (the factory class is sealed and another open PR edits its file). Gotchas found:
`X509SubjectAlternativeNameExtension.EnumerateDnsNames()` exists on net10; `Uri` normalises `..` and `%2e%2e` so test both;
a quoted heredoc halved backslashes in a Python mutation script (use the Write tool for scripts containing `\u...`).

## Not covered / follow-ups

Real Echo + Amazon account + IAM client, Dutch on the device, async result delivery (needs the AGI job contract, task 5122),
shared (multi-instance) rate-limit / replay stores, adoption of the anonymous rate limit from PR #5.

Related: [[jengo-assistant-gateway-5195-discovery-identity-pr7-review-device-token-not-forwarded-to-lango]], [[jengo-live-meeting-alexa-5123-refined-skill-is-remote-control-amazon-dev-account-shared-with-5120-5121]].
