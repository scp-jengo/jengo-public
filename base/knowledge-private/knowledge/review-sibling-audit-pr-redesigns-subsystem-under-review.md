---
title: Reviewing a PR whose target subsystem was redesigned by a same-day sibling PR
source: task 869ecnnya (a client Insights, PR #811 — JWT live revocation)
type: pattern
date_integrated: 2026-08-03
tags: [code-review, merge-conflict, security-audit, a client-platform, refactor-vs-concurrent-feature]
relevance_to_jengo: recurring shape in batched security-audit follow-up tasks reviewed by orchestration sessions
---

# Reviewing a PR whose target subsystem was redesigned by a same-day sibling PR

## Core Claims

1. When several ClickUp tasks come from the same security audit (companion findings filed
   together), their PRs frequently touch the exact same subsystem and can merge in any order
   within the same day — a review session dispatched to one of them may find its branch has
   gone `CONFLICTING` not because of drift, but because a sibling PR shipped a structural
   redesign of the thing this PR extends.
2. This is qualitatively different from an ordinary merge conflict (import lines, helper
   renames, additive hunks). Resolving it requires reading the sibling's *new* design end-to-end
   and re-deriving the PR's own feature on top of it — not picking a side, not combining hunks.
3. The tell: `gh pr view --json mergeable` reports `CONFLICTING` with a double-digit
   `behind_by`, and the conflicted file list includes files the PR's own diff never
   conceptually depended on (e.g. `App.jsx`, `auth.js`, `api.js` — all of the frontend session
   plumbing) in addition to the files it obviously does depend on.

## Key Concepts

- **Companion security finding**: two ClickUp tasks filed from the same audit, explicitly
  cross-referenced in each other's "Technical notes" (e.g. "rotating that secret only cuts off
  attackers if this revocation path exists too"). Cross-referencing in the ticket text is a
  strong prior that the two PRs will touch overlapping code.
- **Structural redesign vs. mechanical drift**: mechanical drift is "the base branch moved
  forward, my hunks still apply with minor massaging." A structural redesign changes the
  *transport/contract* the PR's own code assumes — here, session tokens moved from
  JSON-response-body + `localStorage` to HttpOnly cookies, so a PR built against the old
  contract (reading `response.data.token`, decoding the JWT client-side, storing a
  `refreshToken` in `localStorage`) cannot be merged by combining hunks; the equivalent
  capability has to be re-expressed in the new contract's terms.

## Architecture / Mechanism

Concretely, this instance: task 869ecnnya (JWT live revocation + refresh-token flow) predated
task 869ecnnyb (PR #822, HttpOnly session cookie migration). #822 merged into `develop` the same
day this review ran. When the review session merged `origin/develop` into #811's branch, nine
files conflicted, five of them frontend session plumbing. The redesign:
- `AuthController.Login` no longer returns `token`/`refreshToken` in the JSON body — it sets an
  HttpOnly session cookie (+ a non-HttpOnly double-submit CSRF cookie) via a new
  cookie service.
- `JwtBearerCookieFallback` (new `OnMessageReceived` handler) reads the JWT from the cookie when
  no real `Authorization` header is present.
- `authStorage` in the frontend became no-op stubs; `App.jsx` establishes the session via
  `authApi.getMe()` instead of decoding a stored JWT.

None of this touched by name in 869ecnnya's own task description — the review session had to
independently discover it by reading the develop-side versions of every conflicted file
(`git show origin/develop:<path>`) before writing a single line of resolution.

## Implications for Jengo

- **Before resolving ANY conflict in a security-audit-batch PR, check whether a same-day
  sibling PR already merged to develop and, if so, read its full diff/PR description first** —
  not just the conflicted hunks. `git log origin/develop --oneline -20 -- <touched-dir>` and
  `gh pr view <sibling> --json title,body` are cheap and reveal the redesign's shape before any
  editing starts.
- **When the conflict list includes files the PR's own diff has no obvious reason to touch**
  (a login page, a shared axios instance, an app-level auth context) — that is the signal this
  is a structural redesign, not mechanical drift. Escalate straight to "read the develop-side
  file in full" rather than attempting a hunk-by-hunk resolve.
- **The reimplementation still has to hit the SAME acceptance criteria as originally written** —
  in this case, the four DoD bullets (immediate revocation on deactivate/delete, password-change
  revocation, a real server-side logout, short-lived tokens + refresh flow) were unchanged; only
  the transport mechanism (body+localStorage → cookies) needed to change. Re-derive the feature
  against the new contract, don't shrink scope to "whatever merges cleanly."
- **New test files the PR added almost certainly assert against the OLD contract** and need
  rewriting, not just the production code — in this case `AuthControllerTests.cs` asserted on
  JSON body tokens, `Login.test.jsx` asserted `authStorage.setToken`/`setRefreshToken` calls that
  no longer exist, and `api.refresh.test.js` mocked a token-bearing refresh response. All three
  needed a full rewrite against the cookie contract, discovered only by actually running the
  suite (build succeeded first, but the pre-existing assertions failed at runtime).
- **A pre-existing test file belonging to the sibling PR can also break from your OWN signature
  change** — `AuthControllerCookieTests.cs` (869ecnnyb's own test file, not touched by this PR's
  diff) called `controller.Logout()` synchronously; this PR's redesigned `Logout()` became
  `async Task<ActionResult>`, which silently changed that call's return type. Only the full test
  run caught it. Always run the FULL suite for the touched project after a signature change to a
  shared method, not just the new/modified test file.

## Connections to Existing Knowledge

- `knowledge/review-refactor-drops-hook-reentrancy-guard-unbounded-recursion.md` and the
  "REFACTOR-VS-CONCURRENT-FEATURE-ADDITION" review-protocol check are the closest existing
  pattern — both are about a concurrent change silently invalidating an assumption baked into
  code the diff doesn't directly touch. This case is the same failure class scaled up from a
  single function to an entire subsystem contract.
- `knowledge/stacked-pr-base-deleted-auto-close-recovery.md` — same root cause class (multiple
  tasks from one batch/stack landing concurrently), different failure mode (branch deletion vs.
  contract redesign).

## Actionable Takeaways

- Treat "PR is CONFLICTING and belongs to a security-audit batch" as a cue to read sibling PRs'
  descriptions/diffs BEFORE touching any conflict marker, not after.
- A conflict touching files outside the PR's own conceptual scope is itself diagnostic — it
  means the base moved the *contract*, not just the *code*.
- After resolving, re-run the FULL test suite for every touched project (not just new/edited
  test files) — a signature change can break an untouched, unrelated sibling test file.
