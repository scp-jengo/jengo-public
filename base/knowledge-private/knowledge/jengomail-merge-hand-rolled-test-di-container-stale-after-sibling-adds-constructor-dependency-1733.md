---
title: Merging a sibling PR that adds a constructor dependency breaks a hand-rolled test DI container silently until the tests actually run — task 1733 (jengomail)
source: Task 1733 (JengoWork board 37, JengoMail), PR #10, review-time merge conflict resolution
type: pattern
date_integrated: 2026-09-09
tags: [dotnet, dependency-injection, testing, merge-conflict, review-protocol, stowaway-family, jengomail]
relevance_to_jengo: generalizes to any .NET repo where a unit/integration test builds its own
  ServiceCollection (rather than going through the app's real Program.cs registration list) to
  DI-construct the class under test
---

# Merging develop into a PR whose service-under-test gained a new constructor dependency from a sibling PR breaks the PR's own hand-rolled test DI container — build stays clean, only running the tests catches it

## Core Claims

1. Task 1733 (jengomail, "Process mailbox" button) added `AgentService.StartMailboxProcessorAsync`
   plus 4 new xUnit tests (`AgentServiceMailboxProcessorTests.cs`) that construct `AgentService`
   via a hand-built `ServiceCollection` (`BuildProvider()`), not through the app's real
   `Program.cs` DI graph. The PR sat open in review long enough for two sibling PRs to merge to
   `develop` first: task 1455 (background sync/cache) and task 2180 (email-craft modules), the
   latter of which added a brand-new `EmailCraftService` constructor parameter to `AgentService`
   itself.
2. Merging `develop` into the PR branch produced real, expected conflicts (both PRs added new
   properties to the `AgentRun` entity and new self-heal `ALTER TABLE` statements in `Program.cs`,
   right next to task 1733's own additions — classic "two PRs touch the same growing list"
   shape, mechanically resolved by keeping both sides). `dotnet build` on the merged tree was
   clean, 0 warnings/errors — because `JengoMail.Api.Tests`'s own `BuildProvider()` method,
   unlike `Program.cs`, was never touched by either sibling PR's diff, so nothing there
   *conflicted*. It just went silently stale: `AgentService`'s constructor now required
   `EmailCraftService`, but the test project's own service registration list didn't know that.
3. This is invisible to `dotnet build` because DI resolution is a *runtime* concern in
   Microsoft.Extensions.DependencyInjection — a missing registration is not a compile error, it's
   an `InvalidOperationException` thrown the first time `GetRequiredService<AgentService>()` (or
   an ASP.NET Core request pipeline) actually tries to construct the graph. Running
   `dotnet test` immediately after the merge surfaced it: 2 of the task's own 4 tests failed with
   `Unable to resolve service for type 'JengoMail.Api.Services.EmailCraftService' while
   attempting to activate 'JengoMail.Api.Services.AgentService'`.
4. The fix was a single line — `services.AddSingleton<EmailCraftService>();` added to
   `BuildProvider()`, next to the other already-registered singletons — because
   `EmailCraftService` itself has zero constructor dependencies (just loads markdown files from
   disk by convention). No test logic needed to change; the test's own assertions about the
   mailbox-processor cap/no-repeats behavior were already correct once the DI graph could
   resolve again.
5. This is the same underlying class of bug as
   `[[merge-conflict-resolution-new-warnings-are-findings-869enr72r]]` (a sibling PR's
   hand-built template-render test fixture going stale when another sibling PR adds a new
   required template variable neither PR's own test file knew about) — both are "a test file
   builds its own miniature copy of production wiring, and a concurrently-merged sibling PR
   silently grows what that wiring needs to provide." The jengomail instance is specific to
   .NET constructor injection rather than a PHP template's local variable scope, but the
   detection method and fix shape are identical: git's conflict detector cannot see it (the
   test file isn't in either PR's diff, so there's no conflict to flag), and only *actually
   running the tests* on the post-merge tree — not just building — catches it.

## Key Relations

- `[[merge-conflict-resolution-new-warnings-are-findings-869enr72r]]` — the PHP/WordPress
  sibling of this exact bug shape (stale hand-built test fixture vs. a sibling PR's new
  required input), reached independently in a different repo and language.
- `[[di-registry-map-vs-container-registration-drift]]` — a related but distinct DI bug class:
  that one is a *production* logical-registry-vs-container mismatch (two separately-maintained
  lists in the real app); this one is a *test-only* hand-rolled container going stale relative
  to the real class's evolving constructor signature. Both share the root cause "DI resolution
  failures are invisible to `dotnet build`, only to actually running the code path."
- `[[jengomail-mailbox-processor-proposal-cap-empty-tools-pattern-1733]]` — the same task's own
  implementation-time knowledge doc, documenting why `LlmClient.CompleteAsync` was made
  `virtual` to enable exactly this style of hand-rolled-ServiceCollection test. That doc
  predates the develop-merge this review session performed; this doc picks up where it left
  off, at review time, after two sibling PRs landed in between.

## Implications for Jengo

Whenever a review session resolves a merge conflict for a .NET PR that changes a class's
constructor signature (directly, or via a sibling PR merged in), and that PR's own tests
construct the class through a hand-built `ServiceCollection` rather than the app's real
`Program.cs` registration list: a clean `dotnet build` on the merged tree is NOT sufficient
verification. Always re-run `dotnet test` on the merged/rebuilt tree specifically for any test
project whose target class gained a new dependency from either side of the merge — the STEP 4
review protocol's own "NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK" already covers a
version-skew variant of this same principle (rebuild+retest the specific project, don't trust a
green full-solution build); this is the DI-constructor-drift variant of the identical lesson,
specific to merge-time rather than PR-authoring-time.

## Actionable Takeaways

- After resolving ANY merge conflict on a .NET PR (even one where the conflict itself was
  purely mechanical/additive, like two sibling PRs both extending the same entity), run
  `dotnet test` on the merged tree before pushing — never assume a clean `dotnet build` alone
  proves the merge is safe when a test project constructs its subject via hand-rolled DI.
- If a test's `ServiceCollection` throws `Unable to resolve service for type 'X' while
  attempting to activate 'Y'` right after a develop-merge, the fix is almost always a one-line
  `services.AddSingleton<X>()` (or `AddScoped`, matching the real `Program.cs`'s lifetime for
  that type) added to the test's own registration list — check the new dependency's own
  constructor for further transitive dependencies before assuming a single line suffices.
- This bug class is a strong argument, independent of this specific fix, for test projects that
  construct their subject through the SAME registration helper the real `Program.cs` uses
  (e.g. an extracted `AddJengoMailServices(IServiceCollection)` method) rather than a
  hand-duplicated list — but matching this repo's existing convention (a small, explicit,
  test-local `BuildProvider()`) was the right proportionate fix for this task, not a
  refactor unrelated to task 1733's own scope.
