# Lango: freshness in a stored policy needs a relative-age operator, not a numeric comparison (task 4635)

**Date:** 2026-09-30 - **Project:** Lango (JengoWork board 64) - **Type:** refinement of a scan finding

## What the finding said vs. what was actually true
The scan reported: `CanonicalClaims.GetValues("auth_time")` returns an ISO-8601 "o"
string, `ClaimMatch.Compare` uses `double.TryParse` and `continue`s on failure, so
`auth_time LessThan <epoch>` never matches. Verified live in the code, and it is real. Two things the
finding did not say:

1. **The same numeric-only `Compare` is duplicated** in `Lango.Federation/ClaimsPipeline.cs`
   (claims-mapping `ClaimCondition`). Fixing only `ClaimMatch` leaves a second silent-never-match path;
   the OIDC raw claim is Unix seconds (works) but the SAML one is ISO-8601 (does not).
2. **A timestamp-aware GreaterThan/LessThan is not enough to express freshness.** A stored policy holds a
   *fixed* literal, so `auth_time LessThan 1790000000` cannot mean "older than 15 minutes"; the threshold
   has to move with the decision clock. Freshness needs a *relative* operator (`OlderThan PT15M`) evaluated
   against the PDP's injected `TimeProvider`. `ClaimMatch.Evaluate` currently has no clock at all, so `now`
   must be threaded through `ClaimMatchSet` (call sites: `PolicyEvaluator` subject match,
   `ApprovalWorkflow` approver selector).

## Why the finding's "MaxAuthAge condition" alternative was not chosen
ADR 0002 (conditions gate matching, never flip the effect): a `MaxAuthAge` on an Allow means a stale
session makes the Allow stop matching, so the request hits **default deny, not step-up**. The step-up
behaviour needs a *subject-side* predicate on a RequireStepUp policy that matches exactly when the session
is stale. A condition would also need an EF migration, DTO, mapping and admin-UI field. Note
`StepUpChallenge.MaxAuthAge` exists and the HTTP PEP renders `max_age=`, but `DefaultStepUpChallengeIssuer`
never populates it (optional follow-up).

## Reusable pattern
When a security-scan finding proposes "make comparison X understand type Y" for a *stored* policy language,
ask whether the stored value can even be right: any time-dependent predicate (freshness, expiry, "within N")
must be relative to the decision clock, and fail closed on unknown (an absent/unparsable timestamp must never
count as fresh). Also grep for a second copy of the evaluator (here: pipeline vs. policy) before scoping.

## Process notes
- JengoWork `GET /api/v2/task/{id}` returned an empty body twice this session (transient, not auth). A
  `&&`-chained live-status check + PUT stopped safely; a 3-try retry loop on the GET then succeeded.
  Never chain a destructive PUT with `;` after such a check.
- Description hit the 2485 hard cap on the first draft (2604 chars); gate the payload build on a length
  assert chained with `&&` before the PUT.

Related: [[lango-adr-numbering-collision-on-develop-merge-3150]], `jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150.md`.
