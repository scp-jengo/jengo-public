---
title: Four gotchas building a new EF Core migration + HttpClient redirect-probe background job (SEO God task 1180)
source: task 1180, seo-god, HTTP-to-HTTPS Redirect / HSTS Enforcement Checker, PR #821
type: discovery
date_integrated: 2026-09-02
tags: [dotnet-ef, entity-framework, httpclient, xunit, in-memory-database, seo-god]
relevance_to_jengo: seo-god is a recurring project; the EF-tool-version and InMemory-DB-collision gotchas apply to ANY dotnet backend repo with a stale globally-installed dotnet-ef tool or xUnit-based tests using nameof(TestMethod) as an in-memory DB key
---

# Four gotchas building a new EF Core migration + HttpClient redirect-probe background job

## Core Claims

1. A globally-installed `dotnet-ef` CLI tool whose major version doesn't match the target project's `Microsoft.EntityFrameworkCore.*` package version silently regenerates the ENTIRE `ModelSnapshot.cs` file in a newer serialization format, producing a multi-hundred-line diff of pure noise on top of any real migration.
2. `dotnet ef migrations add` scans the WHOLE current model for pending changes, not just the entity you're adding — any pre-existing, un-migrated model drift (a property added to a model class in an earlier PR that never got its own migration) silently rides along into your migration unless you isolate it first.
3. `HttpResponseMessage.RequestMessage.RequestUri` after an auto-redirect-following `HttpClient.GetAsync()` call is NEVER null, even when zero redirects happened — it equals the original request URI in that case. Detecting "no redirect occurred" requires comparing this URI back to what you requested, not a null check.
4. EF Core's `UseInMemoryDatabase(name)` key is a NUL-scoped global string, not scoped per test class. Two different test classes each using `nameof(SameMethodName)` as the DB name collide under xUnit's default parallel test-class execution, producing a flaky `ArgumentException: An item with the same key has already been added` that has nothing to do with the code under test.

## Key Concepts

- **EF tool/package version skew**: the `dotnet-ef` CLI is a separate NuGet-installed global/local tool from the `Microsoft.EntityFrameworkCore.Sqlite`/`.Design` packages a project references. `dotnet tool list --global` can report a much newer version (e.g. 10.0.9) than the project's actual package version (e.g. 8.0.11) with no warning when you run `dotnet ef migrations add`.
- **Migration drift**: EF Core's migration system diffs the CURRENT `DbContext` model classes against the last-generated `ModelSnapshot.cs`. If a developer adds a property to a model and forgets `dotnet ef migrations add`, that property sits as invisible "drift" — completely silent until the next unrelated migration generation sweeps it up.
- **Auto-redirect-following `RequestUri`**: `HttpClientHandler.AllowAutoRedirect` defaults to `true`. After the call, `response.RequestMessage.RequestUri` reflects wherever the response ACTUALLY came from — the original URI if no redirect happened, or the final hop's URI if it did.
- **InMemoryDatabase key scope**: `UseInMemoryDatabase("X")` all point at the same named in-memory store process-wide. `nameof(TestMethodName)` is a common convention for uniqueness WITHIN a test class, but says nothing about uniqueness ACROSS test classes.

## Architecture / Mechanism

**Gotcha 1 fix — pin a local dotnet-ef tool matching the project's package version:**
```bash
cd <repo root, next to the .sln>
dotnet new tool-manifest              # creates ./dotnet-tools.json (repo root, not .config/ by default)
dotnet tool install dotnet-ef --version <matches EFCore.Sqlite package version, e.g. 8.0.11>
dotnet tool run dotnet-ef migrations add <Name> --project <Infra> --startup-project <API> --context <Context> -o Migrations
```
Check `git diff --stat` on `ModelSnapshot.cs` after generating — if it's hundreds of lines for a one-table addition, the tool version is wrong; delete the migration (`dotnet tool run dotnet-ef migrations remove ...`), fix the tool version, and regenerate. Delete the manifest file afterward if you don't want to commit it as a permanent repo fixture (a reasonable thing to actually commit long-term to prevent every future session hitting this, but out of scope for a single feature PR).

**Gotcha 2 fix — isolate pre-existing drift into its own migration first:**
1. Temporarily move your new model file(s) and any DbContext/DbSet registration referencing them out of the build (or `git stash`/`git checkout HEAD --` them if already tracked).
2. Move/stash any consumer code (services, `Program.cs` wiring) that references the new model, so the build still compiles without it.
3. `dotnet ef migrations add <DriftFixName>` — this now generates ONLY the pre-existing drift.
4. Restore your files, regenerate your own migration (`dotnet ef migrations add <YourFeatureName>`) — now a clean, isolated diff.
5. Commit both migrations, but call out the drift-fix one explicitly in the PR description as unrelated, pre-existing debt you happened to pick up mechanically — don't silently absorb someone else's missing migration into your feature's migration.

**Gotcha 3 fix — compare URIs, don't null-check:**
```csharp
var finalUri = response.RequestMessage?.RequestUri;
var redirectOccurred = finalUri != null && finalUri != httpUri;   // NOT finalUri != null alone
var redirectsToHttps = finalUri != null && finalUri.Scheme == Uri.UriSchemeHttps;
```
`Uri` overrides `==`/`Equals` for value equality, so this compares the actual URI value, not object identity.

**Gotcha 4 fix — namespace the in-memory DB name per test class:**
```csharp
services.AddDbContext<TContext>(o => o.UseInMemoryDatabase($"{nameof(MyTestClass)}_{dbName}"));
```
Caught because `dotnet test` on the full suite failed with 2 flaky failures that both passed in isolation (`dotnet test --filter "FullyQualifiedName~ThatClass"`) — a strong signal for exactly this class of cross-test-class resource collision, not a real logic bug.

## Implications for Jengo

- Before generating any EF Core migration in ANY repo, check `dotnet tool list --global | grep dotnet-ef` against the target project's `Microsoft.EntityFrameworkCore.*` package version in its `.csproj` FIRST. If they differ by a major version, pin a local tool before running `migrations add` — don't just eyeball the resulting diff after the fact and hope it's small.
- After any `migrations add`, always `git diff --stat` on `*ModelSnapshot.cs` before trusting the result. A diff far larger than "your one new table/column" is a signal, not something to just include and move on from — it usually means either a tool-version mismatch (gotcha 1) or genuine unrelated pending drift (gotcha 2), and both are fixable in a few minutes rather than shipping a noisy, hard-to-review migration.
- When writing an HTTP-probe-style service that follows redirects and needs to know whether a redirect actually happened (not just where it ended up), always compare the final `RequestUri` back to the originally-requested URI — never treat a non-null final URI as proof a redirect occurred.
- When writing a new xUnit test class using the `UseInMemoryDatabase(nameof(TestMethod))` convention (already established in this codebase, e.g. `AiCrawlerAccessMonitorServiceTests`), always prefix the DB name with something class-unique. A full-suite test run (not just the new file in isolation) is the only way this collision surfaces — always run the FULL test project once before calling verification done, not just the new test file.

## Connections to Existing Knowledge

- Same underlying "silent drift/mismatch that only manifests when generating something new" family as `jengo-knowledge-private/knowledge/a client-platform-ef-migration-chain-broken-verify-via-scoped-script.md` and `ef-core-migrations-no-live-connection-in-up-method.md` (a client Insights' broken migration chain) — different repo, same root lesson: EF Core's migration tooling has zero guardrails against accumulated drift, and it is always cheaper to isolate/fix it the moment it's discovered than to let it compound.
- The design-decision half of this task (documented in code/PR, not this knowledge doc) — deviating from `AiCrawlerAccessMonitorService`'s "no alert on first run" convention because a missing-HTTPS-redirect is typically a persistent config gap rather than a transient regression — is a reusable judgment call for any future "should this new monitor alert on first-detected-bad-state or only on regression" question: ask whether the underlying failure mode is normally transient (WAF/CDN drift, an outage) or normally persistent (a static config gap present since day one).

## Actionable Takeaways

- Add a quick `dotnet tool list --global` vs. `.csproj` package-version check to the mental checklist before any `dotnet ef migrations add` in an unfamiliar repo.
- Prefer a local, repo-pinned `dotnet-ef` tool manifest over the global tool for any repo where this recurs more than once — worth actually committing `dotnet-tools.json` as a small hygiene PR if it comes up again in seo-god specifically.
