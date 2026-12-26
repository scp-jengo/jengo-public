---
title: Verifying an internal (non-HTTP) startup/migration method via a throwaway console harness with a ProjectReference
type: pattern
date_integrated: 2026-08-08
tags: [verification, headless, dotnet, migration, review]
relevance_to_jengo: extends the existing headless-verification catalog (curl/cookie-jar/seeded-DB patterns) to the case where the code under review is never reachable through HTTP at all — it only runs as an internal startup step
---

# Verifying an internal startup/migration method via a throwaway console harness

## Core Claims

1. Some review-worthy logic (a tenant-startup data-backfill, a one-time migration routine, an
   internal reconciliation step) is never called from an HTTP endpoint at all — it runs once at
   process startup, invoked from `Program.cs` or an equivalent bootstrap path. The existing
   headless-verification patterns in this knowledge base (curl a real endpoint with a cookie jar
   or JWT, seed a throwaway DB and hit the API) all assume an HTTP entry point exists. When there
   isn't one, spinning up the whole app (auth, JWT issuance, JSON config, DataProtection keys)
   just to exercise one static method is disproportionate effort for what the method actually does.
2. If the method (or the class containing it) is `public`/`public static`, it can be invoked
   directly from a throwaway console project that adds a `<ProjectReference>` to the target
   project (even a `Microsoft.NET.Sdk.Web` project — a console app can reference a web project's
   public types without needing to host it). No mocking framework, no DI container, no HTTP
   pipeline required.
3. Seed the synthetic input to reproduce the EXACT reported scenario from the task/bug report
   (same shape of pre-existing "bad" data), not a generic happy-path input — this is what makes
   the check a real falsification test rather than a smoke test.
4. Call the method under review TWICE in the harness when the PR/task claims idempotency — this
   is a one-line addition that directly tests a claim the PR description makes but that a single
   run cannot verify.
5. Read the result back through the SAME persistence layer the real consumer uses (here: the
   same SQLite file + EF DbContext + `JsonSerializer.Deserialize` with the SAME
   `JsonSerializerOptions` the production endpoint uses) — not a hand-rolled string match — so
   the check proves what the real consumer will actually see, including case-sensitivity of JSON
   property names (`JsonSerializerOptions.Web` is camelCase; a raw string search would miss a
   casing mismatch bug entirely).

## Architecture / Mechanism

```
<throwaway-dir>/
  verify.csproj   — <ProjectReference Include="ABS/PATH/TO/Target.csproj" />
  Program.cs      — top-level statements:
                      1. Create a scratch temp data root (Guid-suffixed, deleted at the end)
                      2. Manually construct/seed the "before" state directly via the project's
                         own factory/DbContext types (EnsureCreated + a few .Add()/.SaveChanges())
                      3. Call the PUBLIC method under review directly — twice if idempotency is
                         claimed
                      4. Re-open the DB and assert on the persisted result via the same
                         deserialization path the real consumer uses
```

Run with `dotnet run` from the throwaway directory. No solution file needed — a bare `.csproj`
with one `ProjectReference` is enough; `dotnet run` restores and builds it standalone.

## Implications for Jengo

- Before defaulting to "no test project exists, therefore unverifiable → feedback status" on a
  backend-only migration/startup task, check whether the method under review is `public`
  (directly) or `internal` (via `InternalsVisibleTo`, less common) — if so, this harness pattern
  usually costs less than 10 minutes and produces a real, falsifiable pass/fail, which is strictly
  stronger evidence than "build succeeded" alone (a clean build only proves the code compiles, not
  that the migration logic is correct).
- This sits one level below `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md`
  in the same family: that pattern still goes through a real HTTP endpoint with a real JWT; this
  one skips HTTP entirely because the method under review has no HTTP entry point to go through.
  Use the HTTP version when the task's AC is itself an API response; use this direct-call version
  when the task's AC is about data state that a downstream (already-reviewed, unrelated-to-the-PR)
  endpoint merely reads back.
- Delete the scratch temp directory at the end of the harness. A lingering SQLite file handle from
  the harness's own last-used `DbContext` can make `Directory.Delete(..., true)` throw on Windows
  (file still "in use") — harmless (it's a throwaway temp-dir cleanup, not the reviewed code), but
  don't mistake that harness-cleanup exception for a bug in the PR itself.

## Connections to Existing Knowledge

- `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` — sibling pattern,
  one layer up the stack (through a real HTTP endpoint + JWT instead of direct method call)
- `headless-full-stack-curl-crud-round-trip-plus-worktree-port-squat.md` — same family, further up
  the stack still (background job + polling)
- `live-test-env-synthetic-drift-reproduction-verify-sync-fix.md` — same "synthesize the exact
  reported bad state, then exercise the real fix path" principle, applied to a live shared
  environment instead of a throwaway one

## Actionable Takeaways

- When reviewing a PR whose changed method is `public static` and has zero HTTP surface, reach for
  a `ProjectReference` console harness before concluding "unverifiable, no test project."
- Always seed the harness's "before" state to match the task's own reported scenario shape, and
  always run twice when idempotency is an explicit claim in the PR body.

## Update 2026-08-22 (task 391, same repo) — instance methods needing constructor-injected interfaces

The class under review doesn't have to be `static` for this pattern to apply. `KennisbankService`'s
constructor takes `(IConfiguration config, IWebHostEnvironment omgeving)` via DI. Rather than
standing up a DI container or `WebApplicationFactory`, a `sealed class FakeEnv : IWebHostEnvironment`
implementing just the 6 interface properties (`ContentRootPath` pointed at the real worktree's
`backend/Coach.Api` folder, the rest cosmetic) plus `new ConfigurationBuilder().Build()` for the
empty `IConfiguration` was enough to construct the real service directly and call its real public
methods (`PromptDriehoek(doel)`, `ZetVlag(...)`, `AlleBestanden()`) against the real on-disk data
files — no mocking framework needed, `Microsoft.Extensions.FileProviders.PhysicalFileProvider` from
the already-referenced ASP.NET Core packages covers the `WebRootFileProvider`/`ContentRootFileProvider`
properties. This proved, end-to-end against real data: default-all-true, chat-only filtering leaves
trainingen/motivationals prompts untouched, and — by constructing a SECOND fresh instance mid-harness
— that flags persist correctly across what simulates an app restart (the exact "overleven herstart"
requirement the task's own "How to review" section named). Same principle as the static-method case:
seed/exercise against the real data shape, not a synthetic stand-in, and use the harness to prove the
specific claim the review needs (here: restart-persistence and per-function isolation), not just that
the code runs.
