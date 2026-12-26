# SEO God: a narrowly-scoped hardening fix left an identical sibling method unfixed

## What happened

Task 869d7xr01 (PR #605, commit `ce8b4b3`) hardened `SEOAnalysisAgent.AnalyzeWebsiteAsync`
against malformed/truncated AI JSON: it extracted a `ParseAnalysisJson(response, logger)`
helper that catches `JsonException` and rethrows a diagnosable `InvalidOperationException`,
and `SEOController.AnalyzeWebsite`'s catch block was split into `InvalidOperationException`
→ 503 + correlation id vs generic `Exception` → 500 + correlation id.

`SEOAnalysisAgent.AnalyzePageAsync` — a sibling method in the *same class*, calling the
*same* `CallGPT4oAsync` helper, producing the *same* shape of AI JSON response — still did
`JsonDocument.Parse(response).RootElement` directly, with no error handling, and still used
the default 2000-token cap instead of the 3000-4000 used everywhere else in the class. Its
callers (`SEOController.AnalyzeURL`, `SEOController.AnalyzePage`) still had the old
generic-500-no-correlation-id catch block. The result: per-page SEO analysis (run from a
website's "Website" page list) could fail with an undiagnosable generic error, while the
functionally identical site-wide analysis had already been fixed months earlier — reported
as a fresh, separate bug (task 869ecw88a) rather than recognized as leftover scope from the
original hardening task.

## Why it matters to Jengo

This is a distinct failure mode from the already-documented "cross-task symptom check"
(a sibling *ClickUp task* already fixed the exact bug) — here there was no sibling task at
all. The fix landed cleanly, verified, tested, reviewed — but scoped only to the one call
site the original bug report named. Nobody grepped the same class for other places using the
same raw `JsonDocument.Parse(response)`/default-`maxTokens` pattern before closing the task.

Any time a fix extracts a shared helper (or otherwise hardens one call site of a
previously-unsafe pattern) inside a class with multiple structurally similar methods, the
unfixed siblings are a near-certain future bug report. This applies well beyond SEO God:
duplicated request/response handling within one service class, one controller with several
actions hitting the same external API, or several near-identical DTO-mapping methods are all
shapes where "fix one, forget the rest" recurs.

## How to apply

When implementing or reviewing a hardening fix (error handling, input validation, a new
retry/timeout policy, a security check) inside a class or controller:
1. Before closing the task, grep the *same file* (and ideally the same namespace) for other
   call sites of the exact unsafe pattern being replaced (e.g. `JsonDocument.Parse(` without
   the new helper, or the specific try/catch shape being introduced).
2. If sibling call sites share the same shape (same helper method called, same response
   format expected), harden them in the same PR — it is a few extra lines, and it forecloses
   an entire class of future "why does X work but not Y" bug reports.
3. If scope constraints mean you deliberately leave a sibling unfixed, say so explicitly in
   the PR/task description (name the sibling method/file) rather than silently limiting the
   fix to the one call site in the bug report — an unnamed gap is invisible to the next
   person reading the code, but a named one becomes a quick, obviously-related follow-up.

## Reuse

Confirmed on: task 869ecw88a (seo-god, PR #636) — `AnalyzePageAsync` reused the exact
`ParseAnalysisJson` helper `AnalyzeWebsiteAsync` already had, and `SEOController.AnalyzeURL`/
`AnalyzePage` were aligned to `AnalyzeWebsite`'s existing 503-with-correlation-id pattern.
