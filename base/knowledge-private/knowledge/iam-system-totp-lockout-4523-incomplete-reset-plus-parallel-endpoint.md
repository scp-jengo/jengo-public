---
title: iam-system TOTP lockout (4523) — incomplete success-path reset + a second parallel login-verification endpoint
source: JengoWork task 4523, PR owner/iam-system#142, review session 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [iam-system, lockout, review, bundled-pr, parallel-implementation]
relevance_to_jengo: same bundled PR as task 4479's review (PR #142 = tasks 4521/4523/4479); demonstrates a bundled security PR can correctly implement a control twice with one copy subtly incomplete.
---

# iam-system TOTP lockout (4523) — incomplete reset + parallel endpoint

## Core Claims
1. `MfaController.ValidateTotp`'s new lockout logic (added for task 4523) correctly checks
   `IsLockedOut`/`LockoutEnd` before evaluating a TOTP/recovery code, increments
   `FailedLoginAttempts` on failure, and locks after 5 — but on SUCCESS it only resets
   `FailedLoginAttempts = 0`, not `IsLockedOut = false; LockoutEnd = null;`. Every other
   success path in this codebase (`AuthService`'s password login, `VerifyLoginTwoFactorAsync`
   via `LoginBypassPasswordAsync`, `UsersController.ChangeUserPassword`, and this SAME PR's
   own new `VerifyLoginTotpAsync`) resets all three fields together. Harmless today only
   because every lockout CHECK site in the codebase already uses the conjunctive
   `IsLockedOut && LockoutEnd > UtcNow` test (an expired `LockoutEnd` makes a stale
   `IsLockedOut=true` inert) — but it's a real, one-line convention violation, exactly what
   this task's own "How to review" instruction asked to confirm.
2. The SAME PR (bundling tasks 4521/4523/4479) added a SECOND, independent login-time
   TOTP/recovery-code verification endpoint for a DIFFERENT task (4521, "enforce TOTP 2FA at
   login"): a login-completion TOTP verification method and its endpoint. This new
   endpoint re-implements the identical TOTP-then-recovery-code + lockout logic
   independently, and its success path correctly resets all three fields (via
   `LoginBypassPasswordAsync`). The shipped `admin-ui` login page (`LoginPage.tsx`) now calls
   THIS new endpoint, not the older the older validate endpoint
   that task 4523's own technical notes named as the fix target — confirmed via a full grep
   of `admin-ui` for any remaining consumer of `mfa/totp/validate`: zero hits, before and
   after this PR. The older endpoint is still real, public API surface
   (this is an IAM product with external SDK/API consumers, not just this one admin-ui), so
   fixing it was still correct and necessary — but two parallel implementations of the same
   security control now exist in the same codebase, added within the same PR, for two
   different bundled tasks.
3. Zero tests were added anywhere in the PR despite task 4523's detailed, explicit "How to
   test" section (5 wrong codes → lockout; still-locked within the window; fresh user's
   correct code succeeds) — the third instance of this exact gap across the three bundled
   tasks in this one PR (see the sibling task-4479 knowledge doc, same PR, same missing-tests
   pattern).

## Implications for Jengo
- When a bundled multi-task PR touches "the same conceptual security control" from two
  different tasks' angles, always check whether a SECOND implementation was introduced
  alongside the one the task under review names — grep for the new caller's actual endpoint
  usage in the frontend, don't assume the task's own technical-notes-named endpoint is still
  the one the shipped UI calls.
- The DOD-ASSERTS-PRE-EXISTING-PROTECTION / mirror-the-existing-convention style review check
  needs a THREE-field check for any lockout success path in THIS codebase specifically:
  `FailedLoginAttempts = 0`, `IsLockedOut = false`, `LockoutEnd = null` — resetting only the
  counter is an incomplete mirror even though it currently causes no visible bug (no consumer
  reads `IsLockedOut` independent of `LockoutEnd` yet).

## Connections to Existing Knowledge
- Sibling of `iam-system-delete-user-stateless-jwt-survives-plus-bundled-pr-missing-frontend-4479.md`
  (same PR #142, same bundled-PR-ships-partial-scope root cause, different specific task).
- Same shape as the SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG / PARALLEL-IMPLEMENTATION-PATH-UNGATED
  families of review checks already documented in the reviewer prompt/skill set, applied here
  to a "gated correctly in both places, but incompletely in one" variant rather than "gated in
  only one place."

## Actionable Takeaways
- Sent PR #142 back to `todo` (task 4523) with two concrete asks: add the missing
  `IsLockedOut`/`LockoutEnd` reset on success in `MfaController.ValidateTotp`, and add the
  test coverage the task's own "How to test" describes.
- Flagged the two-parallel-endpoints observation as a non-blocking note for awareness, not a
  fix demanded under this task (it belongs to sibling task 4521's own scope).
