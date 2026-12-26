---
title: Adding CreatedBy/owner scoping to a shared query helper silently breaks sibling tests that reuse its fixture
source: task 869eha70q (a client Insights, PR #949)
type: pattern
date_integrated: 2026-08-12
tags: [testing, ef-core, authorization, role-scoping, a client-platform]
relevance_to_jengo: recurring pattern across a client Insights role-scoping tasks (869eckp84, 869eh9tm6, 869eha70q) — worth checking every time before shipping the next one
---

## Pattern

`BuildExtractionChangesQuery` was shared by `GetAllExtractionChanges` (the list endpoint) and
the Admin-only approve-all/reject-all bulk actions. Adding `User`-role `CreatedBy` scoping to it
(mirroring the already-shipped `GetExtractionChangesStats` scoping from PR #948) is a one-line,
clearly-correct fix for the reported gap — but it also silently changed behavior for every
EXISTING test that calls the same endpoint with role=`User` and no matching `CreatedBy`/username,
because the shared query is not private to the new caller's test file.

`TimelineControllerPriceRedactionTests.GetAllExtractionChanges_RedactsPrices_ForNonPrivilegedOrAnonymousCaller(role: "User")`
seeded a `Change` with `CreatedBy = "AI Agent"` and authenticated the test caller with a `Role`
claim only, no `Name` claim. Before the scoping fix, that's fine — the query ignored `CreatedBy`
entirely. After the fix, `CallerAttribution.Resolve` falls back to `""` for that principal, and
the new `ec.Change.CreatedBy == currentUser` filter excludes the seeded row — the list returns
zero items and `.Single()` throws `InvalidOperationException: Sequence contains no elements`.
This is not a real regression in the endpoint; it's the test's fixture reusing a role/claim
combination the code path now treats differently.

## Why this matters to Jengo

a client Insights has shipped at least three of these ownership-scoping tasks in sequence
(869eckp84 → `/changes`, 869eh9tm6 → `/changes/stats` + `/timeline/changes/stats`, 869eha70q →
`/timeline/changes`), and the pattern will likely recur on any remaining unscoped
`[AllowAnonymous]` extraction/timeline endpoint. Each one adds a `User.IsInRole(UserRoles.User)`
branch to a controller method or shared private query helper. The gate to check every time:
before shipping, run the FULL test suite (not just the new task's own new tests) and grep any
failure for a `role: "User"`/`role: UserRoles.User` theory case on the SAME endpoint/query — the
fix is almost always to give that test principal a `Name` claim matching whatever `CreatedBy`
value its own fixture seeds, not to touch the production scoping logic (which is correct).

## How to apply

1. After adding `CreatedBy`/owner scoping to any shared query helper, run the full test project
   for that controller, not just a filtered run of the new test file.
2. Any failure shaped like "0 items returned, `.Single()`/`.First()` throws" on a `role: User`
   theory case is very likely this exact class of break, not a logic bug in the new scoping.
3. Fix by adding a `Name`/username claim to that test's principal matching the fixture's
   `CreatedBy` value (or vice versa) — keep the test's original intent (e.g. redaction) separate
   from the new scoping concern, don't conflate them into one assertion.
