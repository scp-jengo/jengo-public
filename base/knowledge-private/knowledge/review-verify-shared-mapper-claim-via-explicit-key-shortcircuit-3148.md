---
name: review-verify-shared-mapper-claim-via-explicit-key-shortcircuit-3148
description: How to actually verify a "calls the same pipeline as the live path" claim when the test caller passes a narrower candidate list than the live caller does
metadata:
  type: pattern
---

# Verifying a "shares the live mapper" claim when the test caller passes a narrower list than the live caller

## Core claim

Lango task 3148 (PR #17, `<github-org>/lango`) added `POST /identity-providers/{id}/test-claims`,
whose whole point is "uses the same mapper and normalizer as the live path, so a difference
between test and live is not possible by construction." A shallow verification (confirming the
new `ClaimsTestRunner` is DI-injected with `ITokenValidator`/`ISamlAssertionValidator`/
`IClaimsPipeline`, same interface names as `CallerResolver`) is necessary but not sufficient —
those could still be different registered implementations, or the same implementation fed
structurally different input.

Two checks actually settle it:

1. **DI lifetime + registration site.** Grep `Program.cs` for `AddSingleton<ITokenValidator>` /
   `AddSingleton<IClaimsPipeline>` etc. If both the live-path consumer (`CallerResolver`) and the
   new test-path consumer (`ClaimsTestRunner`) are constructor-injected with the same singleton
   interface, they are *provably* the same object instance, not just the same type.
2. **Structural input parity**, when the two callers pass differently-shaped arguments to the
   shared pipeline. Here, `CallerResolver.ResolveBearerAsync` passes the FULL list of a tenant's
   enabled identity providers into `ClaimsPipelineRequest.Providers`, while `ClaimsTestRunner`
   (which is testing one specific already-saved provider by id) passes a single-element list
   containing just that provider. That looks like a real divergence — `IHomeRealmDiscovery.Resolve`
   uses the `Providers` list for ambiguity detection (more than one candidate at the winning
   precedence level sets `IsAmbiguous`, which surfaces as a warning). A narrower list could hide
   a real misconfiguration (two providers claiming the same email domain) from the test panel that
   a live sign-in would flag.

   The actual answer: **read the precedence chain in the discovery function itself.** Both callers
   set `ClaimsPipelineRequest.ProviderKey` explicitly (the live path to the provider whose
   validator just succeeded; the test path to the provider being tested). `HomeRealmDiscovery.Resolve`
   checks `ProviderKey` FIRST and short-circuits to an exact key match before ever consulting realm
   hints or email domains — so as long as provider `Key` is unique per tenant (enforced elsewhere),
   filtering the candidate list to one entry before or after that short-circuit produces an
   identical result. The apparent divergence is inert given how the shared function actually
   consumes its input, not despite it.

## Actionable takeaway

When reviewing a "runs through the exact same X as production" claim and a structural difference
exists between what the test caller and the live caller pass into the shared function (a narrower
list, a different flag, an extra parameter), don't stop at "the function is literally the same
object" — read what the shared function actually *does* with the differing input. If it has an
early-exit/short-circuit branch that both callers always trigger identically (an explicit key, a
required flag), the structural difference is provably inert; if no such branch exists, the
narrower input can silently suppress a real live-path behavior (here: ambiguity warnings) and is
a genuine CHANGES REQUESTED finding, not a nitpick.

## Secondary finding: audit-write-before-body-read is a strong "not possible by construction" pattern

`EndpointHelpers.GateAsync` (the shared authorise-then-audit preamble) runs and writes its audit
record entirely from the caller's own already-resolved identity/claims and the operation name —
*before* the endpoint ever reads the request body. For an endpoint whose contract explicitly says
"the sample credential must never reach the audit log," this ordering is a much stronger guarantee
than "the audit write only serializes a few named fields" (which is what the PR's own test checks,
and is a curated subset of `AuditRecordEntity`'s real column list). Worth checking for this
ordering specifically on any endpoint claiming "X is never audited" — if the gate/audit call
happens before the sensitive body is parsed, the claim holds regardless of which fields a test
happens to assert on.

## Connections

- [[lango-secretliteralguard-token-field-false-positive-3148]] — same task, same PR, the
  implementer's own note on why `ReadGuardedAsync`/`SecretLiteralGuard` was deliberately bypassed
  for this one route. This doc covers the reviewer-side verification of the *other* two Done-when
  claims (shared mapper, no audit leak) on the same PR.
