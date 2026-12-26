---
title: XmlWriter over a plain StringWriter always declares "utf-16" in the XML prolog, regardless of XmlWriterSettings.Encoding
source: seo-god task 1674 (example.com sitemap XML encoding mislabel, follow-up to #1321/#823)
type: discovery
date_integrated: 2026-09-06
tags: [dotnet, xml, encoding, StringWriter, XmlWriter, seo-god, sitemap]
relevance_to_jengo: recurring .NET gotcha wherever code generates XML into an in-memory string (sitemaps, feeds, API responses, config export) instead of a Stream — silent, builds/tests don't catch it, only a raw byte-level/strict-parser check surfaces it
---

# .NET XmlWriter + StringWriter: prolog always says utf-16, no matter what you configure

## Core Claims
1. `XmlWriter.Create(TextWriter, XmlWriterSettings)` ignores `XmlWriterSettings.Encoding`
   for the purpose of writing the `<?xml version="1.0" encoding="?"?>` prolog when the
   target is a `TextWriter` (as opposed to a `Stream`) — it instead reads the *TextWriter's
   own* `Encoding` property to decide what to print there.
2. `System.IO.StringWriter.Encoding` is hardcoded to return `Encoding.Unicode` (UTF-16) —
   always, regardless of any encoding you requested via `XmlWriterSettings` or anywhere
   else — because a `StringWriter` writes into a .NET `string`, which is UTF-16 internally.
3. Net effect: any code that does
   `XmlWriter.Create(new StringWriter(sb), new XmlWriterSettings{Encoding=Encoding.UTF8})`
   produces a string whose prolog claims `utf-16`, even though the string itself has no
   inherent byte encoding yet — the mismatch becomes REAL once that string is later
   serialized as UTF-8 bytes by something downstream (e.g. ASP.NET Core's `ContentResult`,
   which defaults to UTF-8 for a string content body with no BOM).
4. This is 100% silent: build succeeds, `dotnet test` on any test that inspects the
   *content* of the generated XML for a `<loc>`/element value passes fine — nothing about
   the mismatch is visible unless a test specifically asserts on the prolog text, or you
   inspect the actual response BYTES (not the string) sent to a client.
5. Confirmed empirically with a throwaway console repro (see Architecture section) before
   touching any real code — this is the standard, cheap way to validate this class of .NET
   TextWriter/encoding quirk before trusting it as the root cause of a live bug.

## Key Concepts
- **`XmlWriterSettings.Encoding`** — only takes effect when creating an `XmlWriter` over a
  `Stream`. Over a `TextWriter`, it is essentially inert for prolog purposes.
- **`TextWriter.Encoding`** — an abstract property every `TextWriter` subclass must
  implement; `StringWriter` overrides it to unconditionally return `Encoding.Unicode`.
- **The fix**: subclass `StringWriter` and override `Encoding` to return whatever you
  actually intend the final bytes to be (usually `Encoding.UTF8`), then use that subclass
  as the `XmlWriter`'s target. `XmlWriter.WriteStartDocument()` will now correctly read
  the overridden property and emit the matching prolog.

```csharp
private sealed class Utf8StringWriter : StringWriter
{
    public Utf8StringWriter(StringBuilder sb) : base(sb) { }
    public override Encoding Encoding => Encoding.UTF8;
}
```

## Key Relations
- XmlWriter prolog encoding ← reads ← underlying TextWriter.Encoding (NOT
  XmlWriterSettings.Encoding), when the target is a TextWriter.
- StringWriter.Encoding is a constant (Encoding.Unicode), independent of what you pass to
  the constructor or to any writer settings around it.
- A downstream HTTP response serializer (ASP.NET Core `ContentResult`) picks its OWN byte
  encoding (defaults to UTF-8 when no charset is specified) independently of what the
  in-memory string's *logical* prolog claims — so the prolog and the actual bytes can
  silently diverge with nothing in the pipeline ever reconciling them.

## Architecture / Mechanism
Empirical repro (ran in a throwaway `dotnet run` scratch console project):
```csharp
var sb = new StringBuilder();
var settings = new XmlWriterSettings { Indent = true, Encoding = Encoding.UTF8 };
using (var sw = new StringWriter(sb))
using (var writer = XmlWriter.Create(sw, settings))
{
    writer.WriteStartDocument();
    writer.WriteStartElement("root");
    writer.WriteEndElement();
    writer.WriteEndDocument();
    writer.Flush();
}
// sb.ToString() => <?xml version="1.0" encoding="utf-16"?><root />
// ^ WRONG — settings.Encoding = UTF8 was completely ignored.

// Same code but with `Utf8StringWriter` (above) instead of `StringWriter`:
// => <?xml version="1.0" encoding="utf-8"?><root />   ✅ correct
```

## Implications for Jengo
- Any future SEO God / sitemap / RSS-feed / XML-export code that builds XML into a
  `StringBuilder`/`string` (rather than writing straight to the HTTP response `Stream`)
  is at risk of this exact bug. Grep for `new StringWriter(` near an `XmlWriter.Create`
  call as a fast audit signal in any .NET repo.
- The VERIFICATION GATE's "clean build + tests pass" bar does NOT catch this class of bug
  by default — a dedicated prolog-content assertion (`Assert.StartsWith("<?xml ...
  encoding=\"utf-8\"?>", ...)`, `Assert.DoesNotContain("utf-16", ...)`) is needed, and/or a
  live raw-byte curl+xxd check against the actual HTTP response (single-byte-per-char =
  real UTF-8/ASCII; two-bytes-per-char with the low byte usually 0x00 for ASCII text =
  real UTF-16).
- The companion fix (explicit `charset=utf-8` on the `Content-Type` response header, not
  just fixing the prolog) closes the loop end-to-end for strict XML parsers/sitemap
  validators, which is what several search-engine sitemap processors and validators are.

## Connections to Existing Knowledge
- Sibling XmlWriter/StringWriter flush-timing bug in the SAME file
  (`SitemapService.GenerateSitemapXml`/`GenerateSitemapIndex`): `XmlWriter` buffers
  internally and only flushes to the underlying `StringWriter` on `Flush()`/`Close()` —
  `using`-declared disposal runs AFTER the method's return expression is evaluated, so
  calling `sb.ToString()` without an explicit `writer.Flush()` first reads an empty
  buffer. Fixed previously as part of task 869eebkfy (PR #638) — see that PR's own
  comment for the identical class of "the string producer's real behavior differs from
  what the surrounding code assumes" trap, just on the flush-timing axis instead of the
  encoding axis.
- [[seo-god-repo-locations-and-prod-url]] — where this repo/prod URL lives.

## Actionable Takeaways
- When reviewing or writing ANY `.NET` code that generates XML/text into a `StringBuilder`
  intending a specific charset, check whether the target writer is a `StringWriter` — if
  so, `XmlWriterSettings.Encoding` alone will NOT produce a correct prolog; use an
  `Encoding`-overriding `StringWriter` subclass instead.
- When a task reports "content is fine but the encoding declaration looks wrong" for any
  XML/text HTTP response, this .NET quirk should be the first hypothesis, not a red
  herring — confirm with a raw byte dump (`curl ... | xxd | head`) before assuming the
  bug is more exotic.
