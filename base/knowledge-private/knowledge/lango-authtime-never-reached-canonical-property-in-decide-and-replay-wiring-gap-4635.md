---
name: lango-authtime-never-reached-canonical-property-in-decide-and-replay-wiring-gap-4635
description: In Lango a canonical claim name (auth_time) is read from a typed CanonicalClaims property, never from Extra, so any path that rebuilds claims from a dictionary (POST /decide, history replay) must map it explicitly or every OlderThan/NewerThan policy sees an absent login; fixed on PR #33, with mutation-checked HTTP tests.
metadata:
  type: project
---

Task 4635 (Lango board 64, PR #33 `fix/probe-bugs`), implementation round after the CHANGES REQUESTED
review in [[lango-review-4635-olderthan-unknown-must-match-restricting-policy-fail-closed-direction-follows-effect]]
(refinement: [[lango-auth-time-freshness-needs-relative-age-operator-not-fixed-literal-4635]]).

## The gap the review list did not name
`CanonicalClaims.GetValues` answers every canonical name (`sub`, `roles`, `amr`, `auth_time`, ...) from its
typed property and never consults `Extra`. Three places rebuild a claim set from a name -> values dictionary
and each had a `switch` that mapped some canonical names and sent the rest to `Extra`:

| Path | What it did with `auth_time` | Fix |
|---|---|---|
| `DecisionInputs.From(DecideRequest)` -> `DecisionRequestBuilder` (the real `/decide`; `RemoteDecisionClient` posts `Claims.Snapshot()`, which includes `auth_time`) | fell into `default: extra[key]`, so `AuthTime` stayed null | `case Names.AuthTime` -> `ClaimMatch.TryParseInstant` -> `DecisionInputs.AuthTime` |
| `/policies/simulate` (`SimulateRequest`) | no field at all | `SimulateRequest.AuthTime` |
| `PolicySimulationService.ClaimsFromSnapshot` (history replay) | same `default:` -> Extra | `case Names.AuthTime` |

With the fail-closed `OlderThan` the effect is the worst one: **every** `/decide` call looks like a stale
session, so a "RequireStepUp when `auth_time OlderThan PT15M`" policy steps up everybody, fresh or not. The
evaluator-level unit tests (which build `CanonicalClaims` directly) all passed; only a test through the HTTP
surface sees it.

## Replay needs the decision's own instant
Even with `auth_time` restored, replaying history at replay time judges a login that was 5 minutes old at the
time as days old. Added `DecisionRequest.AsOf` (set only by replay to the audit record's timestamp, no wire
contract carries it); `PolicyEvaluator` uses `request.AsOf ?? _timeProvider.GetUtcNow()`. Side effect: time
window conditions replay as of the recorded decision too, which is what the replay docs always claimed.

## Smaller finds
- Approver-inbox eligibility (`AccessRequestService.CheckCallerEligibility`) says it checks "as though step-up
  were satisfied" but did not restamp `AuthTime = now` like the decide path does, so an approver selector
  `auth_time NewerThan PT5M` would refuse the very challenge that fixes it (deadlock). Fixed with a test.
- The PEP decision cache (ADR 0015, 30 s default, 5 min ceiling) is keyed on the claim fingerprint, which
  does not change as a login ages, so a cached Allow can outlive the threshold. Documented in ADR 0037.
- Passing `DateTimeOffset now` (not a `TimeProvider`) through `ClaimMatchSet` / `CheckEligibility` as a
  required parameter removed the `TimeProvider.System` default overloads the reviewer disliked, and made every
  caller state its instant.
- Save-time validation lives in `ClaimMatch.Validate()` and is called from `PolicyEndpoints` (create + edit)
  and `ApprovalWorkflowValidator`; mapping rules (`FederationEndpoints`) reject the age operators outright
  (no decision clock at sign-in).

## How to apply
- When a feature adds a read of an existing canonical claim in the engine, grep every `switch (key...)` over
  claim dictionaries (`DecisionInputs.From`, `ClaimsFromSnapshot`, `ClaimsSnapshotValue.ToDomain`) and add a
  test through the HTTP surface, not only the evaluator. Mutation-check it: disabling the `/decide` read made 5
  of 11 HTTP tests fail; removing `AsOf` failed the replay test.
- Test dates: derive Unix epochs with `python -c datetime...`; 1760... is 2025, 2026-10-16T09:00Z is 1792141200.
- JengoWork board 64 lane: `todo -> review` is refused (403); go `todo -> busy`, post a comment AFTER the busy
  move (else 422 gate `comment`), then `busy -> review`.
