---
title: Verifying a new detection/audit-checker feature against real live data via a throwaway console project
task: 961 (SEO God, Fake Localization / Hreflang Passthrough Detector)
date: 2026-08-30
---

## Problem

A new `IAuditChecker` implementation (a class whose whole job is "fetch real HTTP
responses and classify them") is backend logic, not an interactive UI flow — but
unit tests with a stubbed `IHttpClientFactory` only prove the code does what the
test author *believes* real servers do (redirect shapes, header casing, HTML
quirks). For a detector feature explicitly motivated by a real-world finding (this
task cited two live URLs as the bug), the real question is "does this actually
catch the real thing", which mocks can't answer and a full Playwright click-through
of an admin dashboard (needs auth, a seeded website record, and a live end-to-end
audit run) is disproportionate to set up.

## Fix

Write a tiny disposable console project with a `ProjectReference` to the actual
service assembly under test, `dotnet run` it directly against real production
URLs, and print the checker's real output — then delete the scratch project (never
commit it; it's not a repeatable test, it's a one-time real-world sanity check).

```
mkdir C:/temp/verify<taskId>
# verify<taskId>.csproj: <ProjectReference Include=".../SEOGod.Services.csproj" />
# Program.cs: fetch real HTML with a normal auto-redirecting HttpClient,
# build the exact AuditPageSnapshot/AuditContext shape the checker expects,
# `new LocalizationChecker(realFactory).CheckAsync(context, ...)`, print issues.
dotnet run
rm -rf C:/temp/verify<taskId>
```

This caught two things a stub-based unit test never could:
- Confirmed the checker produces **zero false positives** against the two sites'
  *current* (already-fixed by an earlier, unrelated PR) live state.
- Confirmed it **correctly flags** the originally-reported redirect-passthrough
  pattern when replayed against the real, still-live `/nl/` 301 response — not a
  hand-written mock of what a 301 "should" look like.

## Gotcha: hand-rolled `IHttpClientFactory` must return a fresh `HttpClient` every call

`LocalizationChecker.CheckAsync` sets `client.Timeout = ...` on the client it gets
from `_httpClientFactory.CreateClient(name)`. `HttpClient.Timeout` throws
`InvalidOperationException` ("already started one or more requests") if set on a
client that has already sent a request. The real ASP.NET Core
`IHttpClientFactory.CreateClient(name)` always hands back a brand-new `HttpClient`
wrapper per call (pooling only the underlying `SocketsHttpHandler`), so this is
never an issue in production. A naive scratch/stub factory that captures and
reuses one `HttpClient` instance across multiple `CreateClient()` calls will throw
on the *second* `CheckAsync` invocation — this is a bug in the scratch harness
mimicking the factory, not in the checker. Fix: `CreateClient` must `new()` a
fresh `HttpClient` every call, exactly like the real factory
(`IndexingCheckerTests`'s `StubHttpClientFactory` already does this correctly —
match that shape, don't "optimize" it by caching a single instance).

## Reuse

Any future task adding a new `IAuditChecker`/detector-style feature motivated by a
specific real-world URL/finding: after the stubbed unit tests pass, spend 5 minutes
on this real-HTTP scratch check before claiming the feature works — it's cheap,
catches real integration gaps stubs can't, and directly answers "does this catch
the thing that was actually reported" rather than "does this pass the test I wrote
based on my mental model of the bug."
