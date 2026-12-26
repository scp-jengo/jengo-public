---
title: A "deterministic" pre-existing test failure can mean the test is stale, not the code — always git-blame the assertion before fixing the controller
source: JengoWork task 573 (SEO God, 2026-08-21)
type: pattern
date_integrated: 2026-08-21
tags: [testing, test-isolation, hangfire, xunit, git-blame, baseline-exclude]
relevance_to_jengo: reusable diagnostic step for any "fix this pre-existing/baseline-excluded test failure" task, plus a copy-pasted landmine bug pattern to watch for in any test class touching a global static
---

# Stale test assertion vs. intentional product change + Hangfire JobStorage.Current test isolation

## Core Claims

1. A test failure described as "deterministic" (not flaky) is not automatically evidence the
   *production code* is wrong — it can just as easily mean the *test's expected value* went
   stale after a deliberate, correct product change that nobody updated the test for.
2. `git log -p --follow -- <controller file> | grep "<the literal line under test>"` finds the
   exact commit, author, and message that produced the current behavior in seconds — enough to
   tell "accidental regression" (fix the code) apart from "intentional change, stale test" (fix
   the test) with high confidence, without guessing.
3. Hangfire's `BackgroundJob.Enqueue<T>(...)` static helper reads the process-wide static
   `Hangfire.JobStorage.Current` — there is no DI-injectable alternative available to code that
   uses this static helper (vs. `IBackgroundJobClient`, which is mockable). Any xUnit test class
   whose constructor sets `JobStorage.Current` therefore MUST reset it fresh **every** test
   instance, not just once per test run — xUnit creates a new class instance per `[Fact]`, and a
   "only initialize once" static-flag guard leaves every instance after the first sharing one
   never-cleared in-memory job queue.

## Key Concepts

- **Baseline-excluded test**: a test added to a deploy-gate's exclude list because it fails on a
  clean checkout independent of the change being deployed — buys time, but the failure still
  needs a real fix eventually (task 573 was exactly that follow-up).
- **Stale test assertion**: the test's expected value was correct when written, but a later,
  deliberate product commit changed the behavior it asserts on, and the test was never updated
  in the same PR. Distinguishable from a real regression by git-blaming the exact production
  line: a deliberate, well-described commit message (not an accidental side-effect of an
  unrelated refactor) is the tell.
- **Shared-static-state test isolation bug**: N tests in one class share one mutable global
  (here, Hangfire's `JobStorage.Current`) because only the *first* test instance initializes it;
  every later instance reuses the same object without resetting it, so state (enqueued jobs)
  leaks from an earlier test into a later test's assertions. Manifests as "a different single
  test fails each run" — not always the same one — because whichever test happens to run last
  and do an exact-count assertion is at the mercy of whatever every earlier test in the class
  already enqueued.

## Architecture / Mechanism

For task 573 (SEO God), two unrelated root causes were bundled under one "fix pre-existing
failures" task:

1. `UrlsControllerTests.GetUrls_PageSizeAboveMax_ClampsTo100` asserted a `pageSize` clamp of
   100. `UrlsController.GetUrls` actually clamps to 2000 (`PagedResult<T>.ClampPageSize(pageSize,
   2000)`). `git log -p --follow` on the controller surfaced commit `15cef452` by the owner himself:
   *"fix(urls-page): fetch all URL records for FAQ map (raise pageSize cap to 2000)"* — a real,
   deliberate product decision from 2026-08-06, landed without updating this test. Fix: rewrite
   the test to assert the real 2000 cap (renamed to `...ClampsTo2000`), not revert the
   controller — reverting the controller would have broken the FAQ map feature the commit
   shipped.
2. `MediaControllerAutoOptimizeTests`'s 3 methods all shared:
   ```csharp
   private static readonly object HangfireInit = new();
   private static bool _hangfireInitialized;
   public MediaControllerAutoOptimizeTests() {
       lock (HangfireInit) {
           if (!_hangfireInitialized) { JobStorage.Current = new InMemoryStorage(); _hangfireInitialized = true; }
       }
       ...
   }
   ```
   Only the first test instance in the class actually assigns a fresh `InMemoryStorage()`; the
   next two reuse it untouched, so jobs enqueued by test 1 are still sitting in the queue when
   test 2 or 3 runs its own `enqueued.Count.Should().Be(before)` exact-count assertion. Fix:
   drop the flag/lock, unconditionally `JobStorage.Current = new InMemoryStorage();` in every
   constructor call.

**Same copy-pasted pattern found (not yet buggy) in two sibling test classes** in this same
project — `ImageOptimizationControllerTests` and `PaymentControllerTests` — both use the
identical static-flag-guarded `JobStorage.Current` init. They aren't flaky *today* only because
neither does an exact-count assertion across multiple tests in the class (one uses
`.Should().Contain(...)`, resilient to extra leftover jobs; the other only needs `JobStorage.Current`
to be non-null for `BackgroundJob.Enqueue` not to throw, never reads counts back). This is a
latent landmine: the same fix should be applied there too the moment a future test in either
class adds an exact-count Hangfire assertion.

## Implications for Jengo

- On any "fix this pre-existing/deterministic test failure" task: before touching the production
  code, `git log -p --follow` the exact line/method the test asserts on. A deliberate,
  well-described commit that changed the behavior is strong evidence the *test* is what's stale
  — confirm by reading the commit message for intent, not just the diff.
- On any xUnit (or similar) test class that assigns to a framework's process-wide static
  (`Hangfire.JobStorage.Current`, or any equivalent) guarded by a "only initialize once" static
  bool/lock pattern: treat that pattern itself as a code smell needing verification — check
  whether every test method in the class does an *exact*-count/equality assertion (breaks) or
  only a *contains*/non-null-style assertion (tolerates leftover state). If any test in the class
  does exact-count, the fix is to always reassign a fresh instance per test constructor, never
  gate it behind "only the first test."
- When fixing one instance of a copy-pasted bug pattern, grep the whole test project for the
  same literal snippet (`JobStorage.Current`, `_hangfireInitialized`, etc.) — sibling classes
  sharing the same landmine are worth naming in the PR/knowledge doc even when out of this
  task's literal scope, so a future session doesn't have to re-discover the pattern from
  scratch.

## Connections to Existing Knowledge

- Sibling pattern to `merged-pr-grep-verification-misses-wrong-test-assertions.md` (task
  869ec3cqh) — both are cases where the test's own assertion, not the production code, was the
  actual defect. That case was a copy-paste-wrong-expected-value bug in a brand-new test; this
  case is a test that was correct when written but never updated after a later, deliberate
  product change.

## Actionable Takeaways

- Git-blame/git-log the literal line under test before assuming a "deterministic" pre-existing
  failure means the production code regressed.
- Any Hangfire `JobStorage.Current`-touching xUnit test class needs per-test-instance
  reassignment, never a static-once guard, if any test in that class does exact-count monitoring
  API assertions.

## Update 2026-08-22 (task 566 round 2) — the landmine this doc called "latent" went off, from a NEW class

The per-test-instance reassignment fix above (each constructor does its own fresh
`JobStorage.Current = new InMemoryStorage()`) is necessary but not sufficient. It only protects a
test class from *itself* — it does nothing about xUnit's default behavior of running **different
test classes in parallel**. `MediaControllerAutoOptimizeTests`, `PaymentControllerTests`, and
`ImageOptimizationControllerTests` all independently reassign the same global static in their own
constructors; adding a 4th class doing the same thing
(`AIContentControllerGenerateFromBriefTests`, testing task 566's page-assembly enqueue) was enough
to flip `MediaControllerAutoOptimizeTests.Upload_NoSettingsRowYet_DoesNotEnqueueOptimizationJob`
from always-green to intermittently-red: two classes' constructors interleaved on the shared
static mid-test-run, so a job enqueued by one class's test showed up in another class's
before/after count assertion. Confirmed by running the full suite twice in a row after adding the
4th class — same failure both times, different from the "different single test fails each run"
signature the intra-class version of this bug produced (this one consistently hit the same
exact-count assertion, since it's now a fixed 4-vs-N-class race rather than N-tests-in-1-class).

**The actual fix is at the collection level, not the constructor level:** define one shared,
non-parallelized xUnit collection and opt every `JobStorage.Current`-touching class into it —
```csharp
[CollectionDefinition("Hangfire JobStorage", DisableParallelization = true)]
public class HangfireJobStorageCollection { }
```
then `[Collection("Hangfire JobStorage")]` on each of the (now 4, likely more later) test classes.
xUnit still parallelizes this collection against every OTHER collection in the assembly; it just
stops parallelizing the Hangfire-touching classes *against each other*, which is the only
interaction that actually races.

**Revised actionable takeaway:** the per-constructor reassignment fix from the original doc above
only defers this bug, it doesn't close it — the real fix needs the collection-level
`DisableParallelization` from the moment a *second* class touches the same global static, not only
once an exact-count assertion collides. Any future new test class that calls
`BackgroundJob.Enqueue<T>(...)` (or reassigns any other global static shared with existing test
classes) must join the SAME shared collection immediately, not wait for a flake to prove it's
needed — by definition a global-static race is invisible until an unlucky interleaving happens to
land on an exact-count assertion, so "no flake seen yet" is not evidence of safety.

## Update 2026-08-22 (task 571 review) — reproduced again, same day, fix still not applied

Confirmed a THIRD time, same calendar day as the task 566 update above:
`MediaControllerAutoOptimizeTests.Upload_AutoOptimizeDisabled_DoesNotEnqueueOptimizationJob` (a
different one of the class's own exact-count assertions than the 566 update hit) failed with
"Expected after to be 0, but found 2" when running `dotnet test SEOGod.sln` (both `SEOGod.Tests`
and `SEOGod.Tests.Unit` in one invocation) during PR #664's review, then passed cleanly both in
isolation (`--filter FullyQualifiedName~MediaControllerAutoOptimizeTests`, 3/3) and when
`SEOGod.Tests` was run alone excluding `SEOGod.Tests.Unit` (802/802). Checked
`MediaControllerAutoOptimizeTests.cs` directly on develop at the time: still no
`[Collection("Hangfire JobStorage")]` attribute — the collection-level fix this same document
recommended earlier the same day has not been applied anywhere.

New data point the original 566 update didn't have: two OTHER `JobStorage.Current`-touching
classes now exist in a **different test project** — `SEOGod.Tests.Unit`'s
`BrokenLinksControllerCrawlTests` and `WordPressControllerFullCrawlTests` — alongside the
original three in `SEOGod.Tests` (`MediaControllerAutoOptimizeTests`, `PaymentControllerTests`,
`ImageOptimizationControllerTests`). The 566 update's proposed fix (one shared xUnit
`[CollectionDefinition(DisableParallelization = true)]`) only disables parallelization *within
one assembly* — it cannot govern ordering between classes in two separate test *projects*, since
xUnit collections don't span assemblies. Whether `dotnet test SEOGod.sln`'s two test hosts
actually share the static in-process, or whether the failure here has a different proximate cause
(e.g. shared disk/temp-file contention from the two hosts running concurrently) was not
conclusively isolated this session — but the reproducibility is real and repeatable: fails
together, passes apart, three times now, always on this same test class.

**Escalation, not just another confirmation:** this is now flaking across three independent
review sessions (573's own fix, 566 round 2, 571) without the recommended fix landing. Any future
session touching this test class, or fixing "pre-existing/baseline" SEOGod.Tests failures, should
apply the `[Collection]` fix directly rather than re-diagnosing from scratch — and if the
cross-project reproduction above turns out to require a broader fix (e.g. `[assembly:
CollectionBehavior(DisablesTestParallelization = true)]` in `SEOGod.Tests`, or simply never
running the two test projects in one `dotnet test` invocation on CI), that's worth a dedicated
ClickUp/JengoWork task rather than a fourth silent re-diagnosis.
