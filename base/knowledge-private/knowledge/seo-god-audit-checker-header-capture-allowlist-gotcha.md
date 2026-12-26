---
title: SEO God audit checkers can only see headers TechnicalAuditService explicitly allow-lists
task: 1670
date: 2026-09-06
---

## The gotcha

`SEOGod.Services.Audit.TechnicalAuditService` (the orchestrator behind every `IAuditChecker`,
including `SecurityChecker`) fetches each crawled page itself and populates
`AuditPageSnapshot.ResponseHeaders` from a **hardcoded allow-list**:

```csharp
private static readonly string[] HeadersToCapture = { "Strict-Transport-Security", "Content-Security-Policy", ... };
...
foreach (var headerName in HeadersToCapture)
{
    if (response.Headers.TryGetValues(headerName, out var values))
        snapshot.ResponseHeaders[headerName] = string.Join(",", values);
}
```

A checker (e.g. `SecurityChecker`) can correctly call
`page.ResponseHeaders.ContainsKey("X-Frame-Options")` and the logic will look perfectly right in
review — but if `"X-Frame-Options"` isn't also added to `TechnicalAuditService.HeadersToCapture`,
that key will **never** exist in the dictionary regardless of what the live site actually sends,
so the checker will always report the header as missing (a silent false-positive, not a crash).

**Any new response-header check added to any `IAuditChecker` must also add that exact header name
to `TechnicalAuditService.HeadersToCapture`** — two files, one PR, easy to miss since the checker
file alone looks complete and its own unit tests (which construct `AuditPageSnapshot` directly,
bypassing the real crawl) won't catch the gap either.

## Also confirmed this session: "Well-Known X Checker" tasks are often not standalone classes

Task 1439 ("Well-Known Trust-File Checker") is frequently referenced by name in later task
descriptions (as it was in task 1670) as if it were its own file/class. It is not — it's two
extra check methods (`CheckSecurityTxtAsync`, `CheckSoftNotFoundAsync`) bolted onto the
pre-existing generic `SecurityChecker`. Before assuming a named prior feature is a standalone
class worth creating a sibling class for, `grep -rl "<FeatureName>"` across the repo first —
`SecurityChecker.cs` was the only hit for "WellKnown"/"TrustFile", immediately showing the correct
extension point instead of a wrong new-class implementation.

## Where this lives

- Checker: `backend/SEOGod.Services/Audit/Checkers/SecurityChecker.cs`
- Capture allow-list: `backend/SEOGod.Services/Audit/TechnicalAuditService.cs` (`HeadersToCapture`)
- Reused for task 1670 (Security Headers Checker: X-Frame-Options/X-Content-Type-Options/
  Permissions-Policy added to both the checker and the allow-list, plus a
  `SecurityHeaderRemediation` static helper for per-platform copy-paste snippets) — PR #853.

## Related

See [[seo-god-directorycitation-catalog-adapter-is-the-template-for-presence-checkers]] for when
a *different* shape (N-external-targets catalog/adapter) is the right template instead — that
pattern does NOT fit a single-domain header/config checker like this one.
