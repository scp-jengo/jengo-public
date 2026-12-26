---
title: Polly retry pipeline reusing a captured HttpRequestMessage throws instead of retrying
source: task 570 (SEO God, PR #665, review session)
type: pattern
date_integrated: 2026-08-21
tags: [dotnet, httpclient, polly, retry, code-review-checklist, seo-god]
relevance_to_jengo: adds a new review-time check to run whenever a diff introduces (or copies) a shared Polly retry pipeline around an HTTP call — the established review protocol (jengowork task-570-style instructions) has ~50 numbered "run BEFORE forming verdict" checks for other correctness classes but none for this one yet
---

# Polly retry pipeline reusing a captured HttpRequestMessage throws instead of retrying

## Core Claims

1. .NET's `HttpClient.SendAsync(HttpRequestMessage)` throws `InvalidOperationException: The
   request message was already sent. Cannot send the same request message multiple times.`
   the moment the SAME `HttpRequestMessage` instance is sent a second time — confirmed with a
   live repro (a fake `HttpMessageHandler` returning 429, sent twice through a real
   `HttpClient`).
2. A shared Polly `ResiliencePipeline<HttpResponseMessage>` retry wrapper only re-invokes the
   caller's lambda; it has no way to give the lambda a fresh request unless the lambda itself
   builds one.
3. If the lambda closes over a `HttpRequestMessage` built OUTSIDE the lambda
   (`var request = new HttpRequestMessage(...); ... pipeline.ExecuteAsync(async ct =>
   httpClient.SendAsync(request, ct))`), the first retry attempt throws
   `InvalidOperationException` — which is NOT one of the exception types a typical
   `ShouldHandle` predicate catches (`HttpRequestException`/`TaskCanceledException`/a
   result-code predicate) — so the exception propagates immediately and the retry pipeline
   silently provides ZERO real retries instead of the configured N.
4. The correct pattern (used correctly by every sibling method in the same codebase) is to
   build the `HttpRequestMessage` — or use a helper like `PostAsJsonAsync(url, body, ct)` that
   builds one internally — INSIDE the lambda, so each retry attempt gets a fresh instance.

## Key Concepts

- **Established pattern vs. one-off divergence**: `SEOGod.Services.AI.OpenAIRetryPipeline` is a
  shared helper used by 6 services (`BlogPostGeneratorService`, `FAQGeneratorService`,
  `FaqTranslatorService`, `ImageGenerationService`, `SEOAnalysisAgent`,
  `TopicResearchService`). Five of the six correctly call
  `_httpClient.PostAsJsonAsync(url, requestBody, cancellationToken)` INSIDE the retry lambda.
  The sixth (`TopicResearchService.CallOpenAIAsync`, new in task 570) built a single
  `HttpRequestMessage` (needed a custom `Authorization` header) OUTSIDE the lambda and captured
  it — the one case that needed a header naturally reached for the "build once, reuse" shape
  that breaks under retry.
- **Why tests missed it**: the PR's own `TopicResearchServiceTests.cs` only exercises
  a 200-OK-first-try OpenAI mock. No test in the whole file sends a 429/500 followed by a
  200 to prove the retry path. The bug is invisible to every green check the PR reports.

## Architecture / Mechanism

```csharp
// BROKEN — request built once, reused across retries
var request = new HttpRequestMessage(HttpMethod.Post, url) { Content = ... };
request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", key);
var response = await _retryPipeline.ExecuteAsync(
    async ct => await _httpClient.SendAsync(request, ct), CancellationToken.None);
// 2nd attempt (after any 429/5xx) throws InvalidOperationException, not caught by
// ShouldHandle, so the pipeline aborts after 1 real attempt instead of the configured 3.

// CORRECT — fresh request built inside the lambda every attempt
var response = await _retryPipeline.ExecuteAsync(async ct =>
{
    using var request = new HttpRequestMessage(HttpMethod.Post, url) { Content = ... };
    request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", key);
    return await _httpClient.SendAsync(request, ct);
}, CancellationToken.None);
```

## Implications for Jengo

Add this as a review-time check for any PR that wraps an HTTP call in a Polly (or similar)
retry pipeline: **grep for whether the `HttpRequestMessage` (if one is built explicitly,
rather than via `PostAsJsonAsync`/`GetAsync`/etc.) is constructed inside or outside the retry
lambda.** Outside = broken, regardless of how clean the rest of the diff/tests look. This is
the same shape as several other checks already codified in the review protocol (a diff reuses
an established shared pattern in a way that looks structurally identical but silently breaks
one specific property) — verify empirically with a throwaway repro rather than reasoning about
.NET semantics from memory, since the fix is one line but the failure mode (swallowed inside a
broader try/catch, in this case `RunResearchAsync`'s per-source `catch (Exception ex)`) can be
completely invisible in normal operation and only bite in production under real rate-limiting,
which is exactly when the retry pipeline is supposed to help most.

## Connections to Existing Knowledge

- Sibling to the "NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK" and other review-protocol
  entries in `jengo-knowledge-private` documenting "an established shared pattern applied
  slightly differently in new code silently breaks one specific property nothing tests for."
- Task 570's own memory note (`seo-god-topic-research-planner-570-pr665-review.md`) — this is
  the review-round follow-up to that same task/PR.

## Actionable Takeaways

- When reviewing any new consumer of a shared retry-pipeline helper, diff its call shape
  against every existing consumer of the same helper — a lone diverging shape is the tell.
- Prefer `PostAsJsonAsync`/other request-building overloads over a hand-built
  `HttpRequestMessage` inside retry code whenever no custom header is needed; when a custom
  header IS needed, build the request inside the lambda, never outside it.
