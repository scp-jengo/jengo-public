---
title: Assistant Gateway - a device token is a Bearer JWT, so "devices see agi only" was documented but not enforced
source: task 5195 (<github-org>/jengo-assistant-gateway PR #7)
type: discovery
date_integrated: 2026-10-10
tags: [jengo-assistant-gateway, auth, device-token, lango, capability-discovery, cache, verify-claims-with-tests]
relevance_to_jengo: Any gateway that mixes caller token kinds and forwards "the caller's token" upstream needs the forwarding rule and the cache key tested per token kind, not just described in docs.
---

## What happened

Task 5195 ("make capability discovery use the auth layer's identity") was already ~70% shipped: the PR #3 reviewer had moved the
capability endpoints onto `GatewayIdentity` before merging (tenant from token only, scopes after the channel ceiling, no-scope-claim
token = read + write, helpers deleted). The task text was written before that review. Checking the Done-when list against
`origin/develop` first (grep + read) showed which items were open, so no work was duplicated.

## The real gap

The docs and progress log both said "device tokens are not valid at Lango, so voice devices get agi only". The code did not do that:

- `AuthSetup` routes tokens by issuer, but BOTH kinds arrive as `Authorization: Bearer <jwt>` (no separate "Device" scheme on the wire).
  `CapabilityCaller.Create` used `CallerClaims.BearerToken(request)` for everyone, so the gateway-signed device JWT was sent to
  Lango's `tools/list` (a credential for this gateway sent to another service; always refused there).
- The per-caller catalogue cache key was `(source, tenant, user)`. A phone and the same person's web session share it, so the
  device's `unauthorized` entry (FailureTtl 15 s) turned the web session's good MCP list into stale/unavailable, and a web list could be
  served to the device.

Fix: device identity => no token (the MCP source then throws `unauthorized` without a request), and the key gains a "token / no-token"
segment. Tests use the real pipeline (`AuthGatewayFactory.IamToken(scope: null)`, `LinkDeviceAsync`) with the capability sources'
HTTP handlers stubbed via `WithWebHostBuilder`, so the stub records the Authorization header Lango would have received.

## Token exchange decision (Lango)

No exchange for now: IAM's RFC 8693 endpoint (`POST api/service-accounts/exchange`) only accepts a token IAM issued; the gateway has
no IAM token for a device (IAM has no device flow). Smallest later options: Lango accepts the gateway service key + principal for
`tools/list` (same trust model as `/api/v1/decide`), or IAM on-behalf-of for a linked device. Written in the repo's
docs/capability-discovery.md.

## Reusable lessons

1. When a doc or review comment states a security/behaviour rule ("X never goes to Y"), write the test that observes the OUTBOUND request
   (stub handler recording headers) - the claim in prose had survived a full review round while the code did the opposite.
2. A cache keyed by person is only safe if every caller of that key gets the same upstream answer. Different credential kinds =
   different key.
3. Approve flow detail: a device can never be linked without `assistant.read` (approve is refused with 403), so "device without read"
   is not a testable state.
4. `WebApplicationFactory.WithWebHostBuilder` on a sealed test factory lets a new test file add stubs without editing a shared
   test host that other open PRs are changing (PR #5 edits AuthTestHost.cs).
5. Process slip worth remembering: while checking the shape of a vault credential I printed it. My redaction regex covered
   `gho_`/`ghp_` but not fine-grained `github_pat_` tokens. Parse vault output into a file and print only keys/lengths, and include
   `github_pat_` in any sed redaction.

Related: [[jengo-assistant-gateway-4198-capability-discovery-pr3-merged-identity-fix]], [[jengo-assistant-gateway-4199-auth-layer-pr2-stacked-on-pr1-lango-decide-contract]].
