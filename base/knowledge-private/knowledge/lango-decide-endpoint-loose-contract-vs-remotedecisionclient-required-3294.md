---
title: Lango's raw POST /api/v1/decide binds a fully-nullable DecideRequest, not RemoteDecisionClient's required-field RemoteDecisionRequest
source: task 3294 (JengoWork board 64, Lango), 2026-09-16/17
type: discovery
date_integrated: 2026-09-17
tags: [lango, wire-contract, decide-endpoint, remote-pep, review-technique]
relevance_to_jengo: prevents a future reviewer/implementer from over-building a remote PEP payload, or wrongly flagging a lean payload as non-compliant with the wire contract
---

# Lango `/api/v1/decide` has two distinct request shapes — don't confuse them

## Core Claims

1. `src/Lango.Enforcement/RemoteDecisionClient.cs` defines `RemoteDecisionRequest`, the wire
   shape the IN-PROCESS .NET `RemoteDecisionClient` (used by `.NET` PEPs going through
   `EnforcementPoint`) sends. Several of its properties are C# `required`: `TenantId`,
   `PrincipalId`, `PrincipalSubject`, `PrincipalRealm`, `PrincipalKind`, `Claims`, `TargetId`,
   `Action`.
2. The actual HTTP endpoint (`src/Lango.Api/Endpoints/DecideEndpoints.cs`, `POST
   /api/v1/decide`) does **not** bind to `RemoteDecisionRequest` at all — it binds to
   `Lango.Api.Contracts.DecideRequest` (`Contracts.cs`), a completely separate record where
   every field is nullable (`string?`) and nothing is `required`. `DecisionRequestBuilder.
   DecisionInputs.From(DecideRequest, defaultTenantId)` fills in sane defaults for anything
   missing (`TenantId` falls back to the configured default tenant; `TargetId`/`Action` fall
   back to `string.Empty` and fail later via a null-target lookup, not a deserialization error).
3. `DecideEndpoints.cs`'s own doc comment says this explicitly: *"The wire shape is
   RemoteDecisionClient's, reproduced exactly rather than tidied, because a deployed
   enforcement point is a caller we do not get to update in the same release."* — i.e. the
   loose `DecideRequest` is a DELIBERATE compatibility shim mirroring the STRICT internal
   contract's field names, not identical to it in strictness.
4. Practical consequence: an external, non-.NET PEP (a Node.js portal, a Python script, any
   remote caller hitting the raw HTTP endpoint) only needs to send `targetId` + `action` at
   minimum (the endpoint 400s if either is blank/whitespace) — `tenantId`, `principalId`, and
   `claims` are all optional and safely omittable. Reading only `RemoteDecisionClient.cs`
   would incorrectly suggest a remote caller must also supply `tenantId`/`principalId`/`claims`
   or risk a JSON deserialization failure — it will not, because that class's `required`
   modifiers only bind C# callers of `RemoteDecisionClient` itself, never anything hitting the
   raw endpoint.

## Verification Technique (reusable)

To prove a seeded `Target`/`Endpoint`/`ApiKeyEntity` is genuinely live (not just present in a
unit test), curl the raw endpoint directly with the real vault-stored PEP key:

```bash
curl -s -X POST http://<host>/api/v1/decide \
  -H "Content-Type: application/json" \
  -H "X-Lango-Api-Key: <key>" \
  -d '{"version":"lango.decide.v1","targetId":"<target key or id>","action":"<action>","endpointPattern":"<action>","principalSubject":"user@example.com","principalRealm":"realm","principalKind":"Human"}'
```

A well-formed `{"effect":...}` response (regardless of Allow/Deny — the policy verdict itself
doesn't matter for this check) proves: the API key resolved to an enabled principal, the target
was found by key-or-id match, the endpoint pattern matched, and the decision+audit pipeline ran
end to end — all without needing a bearer token, a browser, or touching the live consuming
application (portal) at all.

## Implications for Jengo

- When reviewing or implementing ANY new Lango PEP integration (a new target, a new remote
  caller), read `Contracts.cs`'s `DecideRequest` for the actual wire contract, not
  `RemoteDecisionClient.cs`'s `RemoteDecisionRequest` — the latter is the .NET-internal
  strict shape, useful for understanding field NAMES and semantics, but misleading about
  which fields are mandatory over raw HTTP.
- The live-curl verification technique above is cheap (one HTTP call, no test harness) and
  should be the default way to confirm a Lango target/endpoint/key seed actually works,
  mirroring the existing "headless verify via curl" pattern family already documented
  extensively in `jengo-system-private/CLAUDE.md`.

## Connections to Existing Knowledge

- `lango-3139-redirect-heredoc-deny-ambiguous-not-decide-as-action.md` — a prior finding about
  the `/decide` action-naming convention; this doc adds the payload-shape half of the same
  contract.
- Sibling of the many `headless-verify-*` patterns in `jengo-system-private/CLAUDE.md` — this
  is the Lango-specific instance of "prove a live seed/config actually works via a direct API
  round trip, not just a passing unit test."

## Actionable Takeaways

- Future Lango PEP-integration tasks (any repo, any language) should design their `/decide`
  payload against `Contracts.cs`, not `RemoteDecisionClient.cs`.
