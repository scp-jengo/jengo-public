---
title: WebAuthn challenge-reissue shadowing DoS + unscoped bootstrap kill-switch lockout
source: JengoWork task 914 (passwordmanager PR #41 review, 2026-08-29)
type: discovery
date_integrated: 2026-08-29
tags: [security-review, webauthn, fido2, availability, dos, race-condition, review-checklist]
relevance_to_jengo: two confirmed, exploit-in-scope availability bugs found in a security-critical
  feature whose whole design goal was "unforgeable even with full UI/API control" — the crypto
  held, but the surrounding control-flow (challenge lookup, bootstrap-flag scoping) didn't.
  General enough to apply to any future fresh-challenge-then-assert control (OTP, magic-link,
  any single-use server-issued token).
---

# WebAuthn challenge-reissue shadowing + unscoped bootstrap kill-switch

## Core Claims

1. A "request a challenge, then submit a signed assertion over it" security gate can have
   airtight cryptographic binding (the assertion genuinely can't be forged, replayed across
   requests, or replayed across verdicts) while still being defeated at the *availability* layer
   by two control-flow bugs that live entirely outside the crypto.
2. **Challenge-reissue shadowing:** if the challenge-issuing endpoint stays reachable by the
   lower-trust caller the feature exists to stop (rationale: "this endpoint has no side effect on
   the resource itself"), and the server picks the *most recently issued unused* challenge for a
   given (resource, verdict) key rather than the *specific* challenge row the legitimate caller
   was given, the lower-trust caller can silently invalidate the legitimate approver's in-flight
   ceremony by requesting a fresh challenge a second time. The real approver's correctly-signed
   assertion then fails verification against the *new* (unknown to them) challenge.
3. **Unscoped bootstrap kill-switch:** a pre-registration fallback flag ("before ANY passkey is
   registered, allow the old auth path") is dangerous if its underlying query is `AnyAsync()`/
   `COUNT(*)` across ALL credentials rather than scoped to the privileged role the feature's own
   doc comment claims ("before *the owner* registers..."). Paired with a registration endpoint
   that has no privilege check, any unprivileged self-registered account can permanently close
   the real owner's bootstrap window before the owner has registered anything — a lockout, not a
   privilege escalation, but a real denial of the exact control being hardened.
4. Neither bug is catchable by reading the crypto/verification code in isolation — both require
   tracing the *selection query* (which unused row wins) and the *scope of the gating flag*
   (which rows count) as separate correctness properties from "is the signature valid."

## Key Concepts

- **Challenge-shadowing**: creating a second, unconsumed single-use token for the same logical
  action, such that a lookup keyed by "most recent" or "first match" silently prefers the new one
  over the one the legitimate actor was actually given.
- **Unscoped kill-switch**: a global boolean/count gate (e.g. "has WebAuthn been set up at all")
  that should be scoped to a specific privileged actor but isn't, so any actor satisfying the
  unscoped condition flips behavior for everyone.

## Key Relations

- Correct cryptographic verification (signature valid, origin/rpId correct, sign-counter checked)
  is necessary but not sufficient for a challenge-response control's *availability* guarantee.
- A "no side effect on the resource" justification for leaving an endpoint reachable by a
  lower-trust caller only accounts for effects on the RESOURCE — it doesn't account for effects
  on OTHER IN-FLIGHT STATE (a sibling challenge row) that a concurrent legitimate caller depends
  on.
- A bootstrap/rollout fallback flag is a security boundary the moment the feature it gates
  matters — its scoping needs the same rigor as the feature's main gate, not "whatever query was
  easiest to write" (`AnyAsync()` on the whole table vs. a role-filtered query).

## Architecture / Mechanism

Confirmed in `owner/passwordmanager`, `WebAuthnService.cs` (task 914, PR #41,
JIT credential-access approvals hardened with WebAuthn/passkey enforcement):

- `TakeDecideChallengeAsync` filtered `WebAuthnChallenges` by
  `(Purpose=Decide, !Used, ExpiresAt>now, RequestId, Verdict)`,
  `OrderByDescending(CreatedAt).FirstOrDefault()` — no client-echoed nonce/challenge-id in
  `DecideRequest` to pin the lookup to the exact row issued. `POST
  /api/access-approvals/{id}/decide/challenge` stayed reachable by a global-admin API key
  (comment: "no side effect on the request itself"). A live xUnit reproduction (issue a second
  `BeginDecideAssertionAsync` for the same `(requestId, verdict)` before the first assertion is
  submitted) confirmed the first, correctly-signed assertion then fails verification.
- `AnyCredentialsRegisteredAsync()` was `_context.WebAuthnCredentials.AnyAsync()` — unscoped by
  user/role. `WebAuthnController`'s registration endpoints had only a bare `[Authorize]` (JWT
  session, any role), and account self-registration (`AuthController.Register`) had no admin
  gate and always created non-admin accounts. Any self-registered account completing passkey
  registration flips the global flag, closing the pre-registration fallback branch
  (`AccessApprovalsController`'s `DecideChallenge`/`DecideAuthenticated`) for the real admin
  before they've registered their own device.

## Implications for Jengo

- When reviewing ANY fresh-challenge-then-assert control (WebAuthn, OTP, magic-link, CSRF-style
  single-use tokens bound to a specific action), explicitly trace: (a) the challenge SELECTION
  query at verification time — is it scoped to the exact issued token, or "most recent
  match"?; (b) who can call the ISSUING endpoint, and does calling it twice for the same pending
  action have a side effect on a DIFFERENT in-flight ceremony, even if it has none on the
  resource itself; (c) any bootstrap/pre-setup fallback flag's scoping — global existence check
  vs. role-scoped existence check.
- Added as a new numbered CHECK ("CHALLENGE-REISSUE-SHADOWING + UNSCOPED-BOOTSTRAP-KILLSWITCH
  CHECK") to `jengo-agi/Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt`, following the
  repo's existing pattern of appending a new named check per confirmed finding class. Build
  verified clean (`dotnet build -c Debug`, 0 errors) before pushing.

## Connections to Existing Knowledge

- Same general family as `review-idempotency-gate-tied-to-record-not-action-success-474.md`
  (a gate keyed to the wrong condition) and the `ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE` /
  `FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS` checks already in the review checklist — all are
  instances of "the crypto/logic core is correct but the surrounding scoping/selection logic
  reintroduces the exact failure mode the feature exists to prevent."
- Distinct from a privilege-escalation finding: both bugs found here are availability/DoS, not
  unauthorized approval — worth noting explicitly in any writeup so severity isn't overstated.

## Actionable Takeaways

- Fix direction for shadowing: bind the assertion request to a client-echoed opaque
  challenge/nonce id, or key the lookup on the exact challenge bytes present in the assertion's
  `clientDataJson`, not "most recent unused."
- Fix direction for the kill-switch: scope `AnyCredentialsRegisteredAsync()`-equivalent checks to
  the privileged role the fallback's own doc comment claims to protect, and/or require the same
  privilege check on registration that the feature's main decide-gate already requires.

## Update 2026-08-29 (same task 914, fix implemented — commit 3f307a0)

Both fixes shipped exactly along the recommended fix directions, not a variant:

- **Shadowing**: `BeginDecideAssertionAsync` now returns the challenge row's own `Id` alongside
  the options; the client (taskmanager PR #20, commit 4e0af50) echoes it back as `ChallengeId` in
  `DecideRequest`; `TakeDecideChallengeAsync`/`CompleteDecideAssertionAsync` resolve by that exact
  id (plus the existing requestId/verdict/expiry/used checks) instead of `OrderByDescending
  (CreatedAt).FirstOrDefault()`. A second challenge issued for the same `(requestId, verdict)` is
  now a fully independent, separately-addressable row — it can no longer shadow an earlier one.
- **Kill-switch**: `AnyCredentialsRegisteredAsync()` now joins against `Users.IsGlobalAdmin`
  instead of an unscoped `AnyAsync()`. `WebAuthnController`'s two registration endpoints also
  gained an explicit `isGlobalAdmin` claim check (defense in depth, per the doc's own "and/or"
  suggestion) — a self-registered non-admin can no longer even acquire a credential that would
  matter.

Both fixes were proven with real regression tests reproducing the exact exploit shape described
above (not just "the new code path returns the right type"): a second-challenge-issued-mid-ceremony
test asserting the FIRST challenge still verifies, and a non-admin-registers-a-passkey test
asserting the kill-switch stays off until an admin registers one too — at both the service layer
and the HTTP-controller layer. 62/62 tests pass (was 55/55 pre-fix, +7 new). Confirms the general
lesson in Implications for Jengo above is actionable, not just diagnostic: tracing the selection
query and the flag's scope as separate correctness properties led directly to fixes that a
signature-only re-review would not have produced.

## Update 2026-08-29 (round-2 REVIEW verdict — independent re-verification, all 3 PRs merged)

A separate review session (round 2, this task's own live dispatch) independently re-derived both
fixes from the raw diff (not the round-1 writeup above) before trusting them: read
`WebAuthnService.cs`/`IWebAuthnService.cs`/`AccessApprovalsController.cs`/`WebAuthnController.cs`
line by line, confirmed the JWT claim (`isGlobalAdmin`) the new admin-gate checks is actually
issued at login (`JwtTokenService.cs`) and by the API-key auth handler, and independently rebuilt
+ reran both repos' test suites from a clean worktree rather than trusting the "62/62"/"50/50"
claims: vault confirmed (needed `DOTNET_ROLL_FORWARD=LatestMajor` — the worktree's installed
SDK is 9.0/10.0 only, project targets net8.0), taskmanager 50/50 backend + 5/5 frontend + `tsc -p
tsconfig.app.json --noEmit` clean (this repo's root `tsconfig.json` is a `"files": []` +
`"references"` shell — bare `tsc --noEmit` silently no-ops here, see the
TSC-NOEMIT-ROOT-PROJECT-REFERENCES-SILENT-NOOP check in the review checklist). No new findings —
verdict APPROVED, no third review round needed.

**Merge topology note (distinct insight, not security):** this repo's PR chain (`#40` base
`rescue/staged-approval-gate-20260828`, `#41` stacked on `#40`'s head) does NOT target `master`
(the GitHub default branch) — `rescue/staged-approval-gate-20260828` was deliberately created
2026-08-28 from an uncommitted working-tree snapshot "presumed to match the deployed build" (PR
#40's own body), because `master`/`develop` had independently diverged (`compare master...rescue`:
ahead_by 9, behind_by 4 — genuinely diverged, not just behind) after an earlier integration attempt
(PR #38, "Approval gate integrated with master") was abandoned (CLOSED, never merged). Reconciling
`rescue/*` back to `master` is explicitly named in PR #40's own body as "a separate cleanup task" —
correctly treated as out of scope for this review (same shape as the DOD-ASSERTS-PRE-EXISTING-
PROTECTION / ORTHOGONAL-DEFERRED-DECISION checks: a real, named, pre-existing gap that isn't this
PR's job to fix). Merged along the existing intentional stack rather than force-reconciling:
`gh pr merge 40 --merge` (no `--delete-branch`, since #41 was still based on #40's head branch —
deleting immediately would auto-close #41 per the existing stacked-PR-base-deleted gotcha), then
`gh pr edit 41 --base rescue/staged-approval-gate-20260828` (retarget while #40's old head branch
still existed — came back CLEAN, diff correctly collapsed to just #41's own 3 commits), then merged
#41 and deleted both now-empty head branches. This is the exact "either omit `--delete-branch` ...
or retarget that dependent PR's base to the merge target before merging this one" technique the
review checklist's STACKED-CHAIN CHECK already prescribes — confirms it works cleanly even when
the merge target is a non-default, deploy-only branch rather than `develop`/`main`. Registry
updated: `jengo-registry-machine/pr-dependencies.md`.
