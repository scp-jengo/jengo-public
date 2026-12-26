---
title: SEO God audit checkers — established pattern for extending an existing checker with a new signal (bounded live fetch, suggest-only fix, constructor DI)
source: task 1099 (JengoWork board 5, SEO God), 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [seo-god, audit-checkers, structured-data, testing-pattern, csharp]
relevance_to_jengo: reusable architecture note for every future SEO God Audit/Checkers/*.cs task — cuts investigation time from "read 3 sibling files to infer the convention" to "check this doc first"
---

# SEO God Audit Checkers — extend, don't duplicate; bounded live fetch; suggest-only fix

## Core Claims

1. When a new audit signal is closely related to an existing checker's own entity-type loop
   (e.g. task 1099's "logo missing" check vs. task 965's "sameAs missing" check, both keyed on
   Organization/Person JSON-LD nodes), the established convention is to **extend the existing
   checker class**, not create a sibling `IAuditChecker` — reuse the same node/type iteration,
   same category constant, same `AuditIssueDraft` construction style. `StructuredDataChecker.cs`
   now carries both signals.
2. Any checker that needs to validate something about a live resource (oversized image bytes —
   `ImageChecker`; sitemap URL reachability — `IndexingChecker`/task 747; now logo image pixel
   dimensions — task 1099) follows the SAME three-part shape:
   - Constructor takes `IHttpClientFactory` + `ILogger<T>` (both already globally registered via
     `builder.Services.AddHttpClient()` in `Program.cs` — no DI wiring needed for a new checker).
   - A `const int MaxXChecksPerRun` budget (10-20, matching sibling checkers) decremented once
     per attempted live check, NOT once per entity found — so entities the checker can already
     resolve without a network call (e.g. "logo is entirely absent, no URL to check") never
     consume budget meant for genuinely ambiguous cases.
   - A fetch failure (`HttpRequestException`, `TaskCanceledException`, or — new for image reads —
     `SixLabors.ImageSharp.UnknownImageFormatException`/`InvalidImageContentException`) is
     swallowed and returns null/no-issue, same as `ImageChecker.TryGetContentLengthAsync` — a
     failed fetch is NOT evidence the resource fails the check, just evidence it couldn't be
     checked this run.
3. `SixLabors.ImageSharp` (already a `SEOGod.Services` dependency, used by `ImageOptimizationService`
   for resize/reencode) has `Image.IdentifyAsync(Stream, CancellationToken)` — reads just the image
   header for width/height without decoding pixel data. Combine with
   `HttpCompletionOption.ResponseHeadersRead` on the `HttpClient.GetAsync` call so the stream itself
   isn't buffered into memory before `IdentifyAsync` needs it. This is the cheap way to validate an
   image dimension/size constraint (Google's structured-data logo minimum: 112x112px, confirmed via
   https://developers.google.com/search/docs/appearance/structured-data/logo) without a full decode.
4. A checker whose "fix" is really just a **suggestion** (not a live push to the connected site) —
   task 965's `SuggestSameAsFromBusinessProfile`, now task 1099's `SuggestLogoFromSiteAssets` — is
   still routed through the normal `AuditFixService.ApplyFixAsync` switch and marked
   `issue.FixedAt`/`Applied: true`; "Applied" means "the suggestion was generated and returned to
   the user", not "a live site mutation happened". `AuditFixService`'s doc comment already names
   this distinction for `GenerateFaqSchemaFromContent`/`GenerateSameAsSuggestion` — the same
   reasoning applies to any future suggest-only fix action.
5. **Test-file consequence of adding a constructor dependency to an existing, heavily-tested
   checker:** every existing `new XChecker()` call site in the test file needs updating to a
   `NewChecker()` factory returning `new XChecker(mockFactory.Object, NullLogger<XChecker>.Instance)`
   — mirror `ImageCheckerTests`' `StubHttpMessageHandler` pattern (a private `HttpMessageHandler`
   subclass keyed on a URL substring, wired via `Mock<IHttpClientFactory>.Setup(f =>
   f.CreateClient(It.IsAny<string>()))`). For an image-dimension checker specifically, the stub
   should return a REAL encoded image (`new Image<Rgba32>(w, h)` + `SaveAsPng()`), not a fake byte
   array — `Image.IdentifyAsync` needs real format bytes to parse, unlike a plain `Content-Length`
   check which only reads the HTTP header.
6. **Existing tests for the entity-type loop that don't care about the new signal will break
   silently on issue COUNT, not on their own assertions**, if the new signal's trigger condition
   (e.g. "no logo present") is also true in their fixture HTML. `Assert.Single(issues)` /
   `Assert.Empty(issues)` assertions written for the OLD single-signal checker will start failing
   once a second signal is added to the same entity type, unless every affected fixture is updated
   to satisfy the new signal too (e.g. add a `"logo": "..."` property to every sameAs-focused test's
   JSON-LD). Do this deliberately per-test — it isolates each test back to testing ONE concern, and
   documents (via the added fixture property) that the new signal was consciously accounted for
   rather than accidentally suppressed.

## Key Relations

- `StructuredDataChecker` (task 965 + task 1099) is-a template for any future "does this
  Organization/Person entity have property X" audit signal — the entity-iteration scaffolding
  (type resolution, `SameAsEntityTypes.Contains(type)` gate) is already shared infrastructure.
- `ImageChecker.TryGetContentLengthAsync` (bytes-only, HEAD request) and this task's
  `CheckLogoSizeAsync` (full GET + `Image.IdentifyAsync`, dimensions) are siblings under the same
  "bounded live check, silent-skip-on-failure" shape — a future checker needing BOTH byte size and
  dimensions should compose both patterns, not invent a third.

## Implications for Jengo

- Before writing a new `IAuditChecker`, grep `backend/SEOGod.Services/Audit/Checkers/*.cs` for an
  existing checker that already iterates the same entity/element type the new signal cares about —
  extending it is very likely the right call, not a new file.
- Before adding ANY constructor dependency to an existing checker class, `grep -rn "new
  <ClassName>(" backend/tests` first — the blast radius on the test file is the main cost of this
  otherwise-cheap architectural choice, and it's mechanical (a `NewChecker()`-style factory + a
  `sed` pass), not a reason to avoid extending.

## Connections to Existing Knowledge

- [[seo-god-single-provider-searchservice-di-recurring-fallback-gap]] — a different recurring SEO
  God pattern (constructor-injected fallback list), same "grep for the established shape before
  reinventing" lesson.
- Sibling checkers already following the bounded-live-fetch shape: `ImageChecker` (oversized image
  bytes), `IndexingChecker`/task 747 (sitemap reachability), `AiCrawlerChecker` (llms.txt content).

## Actionable Takeaways

- Reuse `MinLogoDimensionPx = 112` / `MaxLogoSizeChecksPerRun = 10` constants and the
  `CheckLogoSizeAsync` shape verbatim if a future task needs to validate ANY other structured-data
  image property (e.g. a Product's `image` field, an Article's `thumbnailUrl`) against a Google
  minimum-size guideline — just retarget which JSON-LD property/entity type triggers it.
- When a sibling one-off site-fix task (here: 1097/1098) exists alongside a "build the reusable
  checker" task (1099) for the same underlying gap, they are NOT duplicates — implement both,
  crediting the site fixes in the checker's PR description (and vice versa) rather than treating
  either as redundant. This is the third confirmed instance of this exact "site fix + generalized
  checker, same audit-run finding" shape after the sameAs lineage (963/980 site fixes vs. 965/998
  checker).
