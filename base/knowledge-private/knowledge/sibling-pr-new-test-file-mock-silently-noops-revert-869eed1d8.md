---
title: Fixing a sibling-PR compile break by mocking the exact service under test silently no-ops the assertion
source: task 869eed1d8, PR #843 (a client-Insights/a client-platform)
type: pattern
date_integrated: 2026-08-06
tags: [code-review, testing, mocking, merge-conflict, a client-platform, dotnet]
relevance_to_jengo: "Extends the existing NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS review
  check with a specific failure mode: the mechanical fix for a constructor-signature compile
  break can itself defeat the very test the break came from, with a GREEN result, not a
  failure — the compiler catches the missing argument, nothing catches the wrong argument."
---

# Fixing a sibling-PR compile break by mocking the exact service under test silently no-ops the assertion

## Core Claims

1. When a PR adds a required constructor parameter to a shared service class, any test file
   that lands on the base branch *during* that PR's review window (from an unrelated sibling
   PR) will be written against the OLD constructor signature and break compilation once merged.
2. The generic, structurally-correct fix — pass `Mock.Of<TNewDependency>()` for the new
   parameter, matching the mechanical pattern the PR already applied to 40+ other test files —
   is WRONG when the test being fixed specifically exercises the behavior that new dependency
   implements. A bare mock returns default/no-op behavior for every member; if the code under
   test calls through that dependency to perform its actual effect (a DB write, in this case),
   the mock silently swallows it.
3. This produces a false negative in the reviewer's favor at first (test still compiles, review
   moves forward) and a false positive once the reviewer notices the test that was SPECIFICALLY
   designed to catch this exact bug is now failing for the wrong reason — or worse, passing
   for the wrong reason if the test's assertion happens to tolerate a no-op.
4. The correct fix mirrors whatever the PR's OWN test files already do for the real behavior
   path: if the PR added a `ChangeRevertTranslationTests.cs` that constructs a real
   `TranslationService` (not a mock) specifically because its assertions check the DB has
   actually changed, any OTHER file that also drives a translation revert through the same
   `ChangeTrackingService` needs the same real instance, not a mock — regardless of whether
   that other file's own tests "look like" they're testing something unrelated.

## Key Concepts

- **Mechanical constructor-arg fixture update**: adding a required DI parameter to a heavily-
  test-covered service forces every test file's factory/`CreateService` helper to pass
  something for the new parameter. This is usually pure plumbing (`Mock.Of<T>()` is correct
  when the test doesn't exercise that dependency's behavior).
- **Behavior-under-test dependency**: the one dependency whose real implementation the test's
  assertions actually depend on. Mocking THIS ONE specifically defeats the test's purpose,
  even though mocking every OTHER dependency in the same constructor call is fine.
- **Round-trip regression gate**: a test suite (`ChangeIntegrityRoundTripTests.cs`, task
  869eekq9t / PR #846) purpose-built to snapshot a record, apply a change, undo it, and assert
  the record deep-equals its pre-change snapshot — for EVERY supported change/proposal type in
  one parameterized theory. Its own doc comment explicitly named two scenarios as "EXPECTED TO
  FAIL on develop today ... flip green once #843 merges" — a strong, explicit signal that this
  file's non-English-translation scenarios are exactly the ones that depend on the new
  dependency's real behavior.

## Key Relations

- A sibling PR merging to the base branch while another PR is in review, touching a shared
  constructor signature, is the SAME root cause as the already-documented
  `review-verify-new-test-file-builds-and-nullable-sql-param-type.md` compile-break case — but
  here the break originates from the OTHER side (a sibling's NEW file breaking against MY
  branch's NEW signature), discovered only after merging develop into the PR branch, not from
  the PR's own new file breaking against develop.
- The fix pattern already used inside the SAME PR's own new test file
  (`ChangeRevertTranslationTests.cs`, constructing a real `TranslationService`) is the answer
  key for how to fix the sibling's file too — check the PR's own test files for the "real
  instance vs mock" convention before defaulting to `Mock.Of<T>()` everywhere.

## Architecture / Mechanism

`ChangeTrackingService.RevertTranslationFieldAsync` (the new revert path this PR adds) calls
`_translationService.SetTranslationAsync(...)` / `.DeleteTranslationAsync(...)` to perform the
actual restore. If `_translationService` is `Mock.Of<ITranslationService>()`, these calls
return `Task.CompletedTask` and touch nothing — `RevertChangeAsync` still reports
`Success = true` and adds the field to `RestoredFields` (nothing in the revert's own bookkeeping
depends on the translation service's return value), so the call site looks like it worked. Only
a later read of `EntityTranslations` reveals nothing changed — exactly what
`ChangeIntegrityRoundTripTests`'s round-trip assertion does, which is why it (correctly) failed
until fixed.

## Implications for Jengo

Extend the existing NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS review check: after merging
develop into a PR branch and finding a sibling's new test file needs the same mechanical
constructor-arg fix the PR already applies elsewhere, do NOT default to `Mock.Of<T>()` by
pattern-matching the other 40 call sites. First check: (a) does the sibling file's test
actually assert on the effect of the new dependency (a DB write, a side effect), and (b) does
the PR's OWN test suite already establish the "use a real instance, not a mock" convention for
that exact dependency. If both hold, use the real instance. Rebuild AND re-run that specific
test file after the fix — a bare "0 Errors" build is not enough; the test still needs to be
run and its specific assertions checked, since a `Mock.Of<T>()` swap compiles clean either way.

## Connections to Existing Knowledge

- `review-verify-new-test-file-builds-and-nullable-sql-param-type.md` — the mirror-image case
  (PR's own new file breaks against develop's current state).
- `mocked-service-hides-dbcontext-race.md` — same family of bug class: a mock's silent
  no-op behavior masking a real code path that was never exercised.

## Actionable Takeaways

- When a PR that changes a shared constructor lands during another sibling PR's review window,
  re-run the FULL relevant test file (not just confirm it builds) after merging develop in and
  applying the mechanical fixture fix.
- Prefer copying the PR's OWN established mock-vs-real convention for a given dependency over
  blindly repeating the mechanical `Mock.Of<T>()` pattern used for every OTHER dependency in the
  same constructor.
- A test file's own doc comment stating "expected to fail today, should flip green once PR #N
  merges" is a strong, explicit, machine-parseable signal of exactly which fixture needs the
  careful (not mechanical) fix — read those comments before choosing the fix strategy.
