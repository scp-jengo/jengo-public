---
title: Hardening a previously-optional gate parameter into "required only when it would create a new row/record" — which existing tests need updating
source: JengoWork task 1650 (Password Manager board), passwordmanager PR #75
type: pattern
date_integrated: 2026-09-06
tags: [passwordmanager, credentialapprovalservice, test-update-heuristic, breaking-change-rollout]
relevance_to_jengo: reusable disambiguator for any task that tightens an existing optional parameter's validation, when the validation is scoped to "only on the create/fresh-state path" rather than unconditional.
---

# Disambiguating which existing tests break when a validation gate moves from "always allowed" to "required only on the create path"

## Core Claims

1. Task 1650 required `CredentialApprovalService.CheckAsync`'s `reason` parameter to become
   mandatory, but ONLY at the moment it would otherwise create a brand-new
   `CredentialAccessRequest` row — an existing pending/still-valid-approved/sticky-denied/
   exempt-grant read never re-creates a row, so it never needed to re-validate reason either.
2. This meant the existing test suite split cleanly into two groups by inspection of each
   test's OWN seeded state, without needing to run the suite first to find out:
   - Tests that seed a PRE-EXISTING request (any status: pending, still-valid-approved,
     recently-denied) and assert on ITS OWN early-return branch: untouched, `reason: null`
     stays valid, because `CheckAsync` returns before ever reaching the new check.
   - Tests that assert a BRAND-NEW row gets created — either because none existed yet, or
     because the existing one's window had elapsed (approved-but-consume-window-expired,
     denied-but-past-the-sticky-window) — all needed a real, non-blank `reason` added, because
     they now exercise the exact code path the new validation guards.
3. This is a completely mechanical audit once framed this way: grep every call site of the
   method being tightened, and for each one ask "does this test's OWN assertions require a NEW
   row to be created?" — if yes, it needs the new required parameter; if no, it's exercising an
   early-return path that predates and bypasses the new check.
4. Two additional call sites shared the exact same gate — `ShareLinksController.CreateShareLink`
   (task #488's share-link create path) and 4 more of its own test file's call sites — because
   both controllers call the identical `CheckAsync`/status-code-mapping pattern. A grep for
   `CheckAsync(` across the WHOLE test project (not just the file that owns the method under
   test) is necessary to find every test that needs the same treatment; scoping the search to
   only the primary test file being touched would have missed 2 real, unrelated test failures
   (`CredentialAccessGrantTests.cs`, `CredentialApprovalServiceNotifyTests.cs`).

## Implications for Jengo

- When hardening a previously-optional parameter's validation and the new check is gated on
  "only reachable on the fresh-creation branch" (not every call), don't assume the blast radius
  is limited to the file/class where the validation itself lives — grep the WHOLE test project
  for every call site of the method being changed before running the suite, and pre-classify
  each hit as "early-return path (untouched)" vs. "reaches the new check (needs updating)". This
  turns a build-fail-then-fix-then-rebuild loop into a single correct pass.

## Connections to Existing Knowledge

- Builds on [[passwordmanager-mandatory-approval-reason-breaks-unattended-callers-1650]] (the
  refinement-time finding that flipping this validation on is a cross-repo breaking change for
  unattended CALLERS of the endpoint) — this doc covers the parallel, narrower blast radius
  within the passwordmanager repo's OWN test suite once the fix actually landed.

## Actionable Takeaways

- Grep `CheckAsync(` (or the equivalent method name) across the entire test project before
  editing, not just the file already open. Classify each hit by whether its OWN seeded state
  reaches the new-row-creation branch.
