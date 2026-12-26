---
title: XmlWriter + StringWriter + using-declaration silently returns empty string
source: seo-god task 869eebkfy, SitemapService.cs
type: pattern
date_integrated: 2026-08-05
tags: [dotnet, csharp, xmlwriter, using-declaration, silent-bug, testing-gap]
relevance_to_jengo: recurring .NET code-generation pattern Jengo writes/reviews often (XML export, sitemap/feed generation, config serialization) — the bug produces no exception, no warning, just silently wrong output, and only a test that asserts on actual STRING CONTENT (not just "no exception thrown" or entry counts) catches it
---

# XmlWriter + StringWriter + using-declaration silently returns empty string

## Core Claims

1. `XmlWriter` (as created by `XmlWriter.Create(TextWriter, XmlWriterSettings)`) buffers written
   content internally and only pushes it to the underlying `TextWriter` on `Flush()`/`Close()`/
   `Dispose()` — not on every `Write*` call.
2. A C# `using var writer = ...;` (using-DECLARATION, not a using-BLOCK) disposes at the end of
   the *enclosing scope* — which, for a `return expr;` statement inside that scope, happens
   **after** `expr` has already been evaluated. The compiler lowers this to
   `try { ...; return expr; } finally { writer.Dispose(); }` — the return value is computed and
   captured before the finally block (and hence the flush-on-dispose) ever runs.
3. Combining the two: `using var writer = XmlWriter.Create(sw, settings); ...; return sb.ToString();`
   reads the `StringBuilder` **before** the writer has flushed anything into it. For a document
   small enough to never overflow the writer's internal buffer on its own (true for almost any
   sitemap/feed/config-sized XML document), the result is a **completely empty string** — not
   truncated, not malformed, just `""`. No exception is thrown anywhere in this path.
4. This is silent at every layer that would normally catch it: the method compiles clean, returns
   a non-null `string`, callers that only check "is it null" or "did an exception happen" see
   nothing wrong, and even a test that only asserts on parallel state (e.g. `entries.Count`,
   `UrlCount`) rather than the actual XML string content passes anyway.

## Key Concepts

- **using-declaration vs using-block scoping.** `using var x = ...;` is NOT equivalent to wrapping
  the rest of the method visually — it disposes at the *end of the block it's declared in*, but
  the ordering relative to a `return` inside that same block is easy to get backwards intuitively.
  A `return` statement's expression is always evaluated to a value first; disposal (the `finally`)
  runs during the subsequent stack unwind, strictly after.
- **XmlWriter's internal buffering.** The concrete writer returned by `XmlWriter.Create` (an
  `XmlEncodedRawTextWriter` under the hood for text output) accumulates writes in its own internal
  char buffer and only writes through to the wrapped `TextWriter` when that internal buffer fills,
  or on an explicit `Flush()`/`Close()`. Most generated documents (sitemaps, RSS feeds, small
  config exports) never fill that buffer on their own.

## Architecture / Mechanism

```csharp
// BROKEN — always returns "" for small documents:
private static string Generate(List<Entry> entries)
{
    var sb = new StringBuilder();
    using var sw = new StringWriter(sb);
    using var writer = XmlWriter.Create(sw, settings);
    writer.WriteStartDocument();
    // ... writes ...
    writer.WriteEndDocument();
    return sb.ToString();   // <-- reads sb BEFORE writer.Dispose() flushes anything into it
}

// FIXED — explicit Flush() before reading the buffer:
private static string Generate(List<Entry> entries)
{
    var sb = new StringBuilder();
    using var sw = new StringWriter(sb);
    using var writer = XmlWriter.Create(sw, settings);
    writer.WriteStartDocument();
    // ... writes ...
    writer.WriteEndDocument();
    writer.Flush();          // <-- forces the buffered content into sb NOW
    return sb.ToString();
}
```

## Implications for Jengo

- **When writing or reviewing any C# method that builds XML/text via `XmlWriter` + `StringWriter`/
  `StringBuilder` and returns the accumulated string, always check for an explicit `Flush()` (or a
  using-BLOCK `{ }` that visibly closes before the `return`) immediately before the final
  `.ToString()` read.** The `using var` pattern reads as "this closes before I use the result" but
  does not, when the result-producing statement and the declaration share the same enclosing scope.
- **Test assertions on entry counts / non-exception / "no crash" do NOT catch this class of bug.**
  Only a test that asserts on the actual STRING CONTENT (`Assert.Contains("<loc>...", xml)`) would
  have caught it — and even then, a lazy `Assert.DoesNotContain("xhtml", xml)`-style negative
  assertion passes vacuously on an empty string, giving false confidence. Always pair a negative
  assertion (feature X absent) with at least one positive assertion (real content present) in the
  same test, especially for a "should be unchanged from before" baseline case.
- **This is a real, live, silent bug class — it shipped and stayed shipped.** In `SitemapService.cs`
  (SEO God), this exact pattern existed since the sitemap generator's original implementation
  (PR #171/#206) with zero unit test coverage on the actual XML output, meaning `SitemapXml` had
  been persisted empty on every single generation, in production, since the feature first shipped.
  Nobody noticed because nothing throws, and no automated check reads the persisted string content.
  Lesson: a merged PR's own "N/N tests pass" claim proves nothing about content the tests never
  actually asserted on — see also `merged-pr-grep-verification-misses-wrong-test-assertions.md` for
  the sibling pattern (tests exist but assert the wrong thing, vs. here: tests exist but assert
  nothing about the thing that matters).

## Connections to Existing Knowledge

- [[merged-pr-grep-verification-misses-wrong-test-assertions]] — same root lesson (a green test
  suite doesn't mean the specific claim you care about was ever actually checked), different
  mechanism (wrong assertion vs. no assertion on the string that mattered).
- Related but distinct finding from the same PR: SEO God's `Product.Status` is a different literal
  string per source connector (`"publish"` for WordPress, `"published"` for Medusa, `"active"` for
  Shopify — see `MedusaService.MapToProduct`, `ShopifyService.MapToProduct`,
  `WordPressImportService`). A naive single-literal status filter silently drops every published
  product for two of the three connectors. Worth checking on any future SEO God task that filters
  `Product` by `Status` — grep all three `MapToProduct`/product-creation sites before assuming one
  connector's convention is universal.

## Actionable Takeaways

- Add a checklist item for C# code review (self or others): "does this StringBuilder/StringWriter
  + XmlWriter/other buffered-writer method call `Flush()` (or dispose via an explicit block) before
  reading the buffer?"
- When writing a test for "output should be unchanged from before a new feature" (a common shape
  for additive/opt-in changes), always pair the negative assertion with a positive one proving the
  baseline content is genuinely present — not just absent-of-new-stuff.
