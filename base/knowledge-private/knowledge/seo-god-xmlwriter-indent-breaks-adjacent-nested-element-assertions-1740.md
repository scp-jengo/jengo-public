---
title: XmlWriter with Indent=true inserts whitespace between nested (non-text) element tags
source: task 1740, SEO God sitemap image extension implementation
type: discovery
date_integrated: 2026-09-06
tags: [dotnet, xmlwriter, testing, seo-god, sitemap]
relevance_to_jengo: SEOGod.Services.SEO.SitemapService (and any other .NET XmlWriter-based
  generator in this or other repos) uses XmlWriterSettings.Indent = true. A naive test
  assertion that checks for two adjacent element tags as one contiguous substring will fail
  even when the generated XML is completely correct — this is a test-writing trap, not a
  production bug, and it will recur on any future XmlWriter-based feature in this codebase.
---

# XmlWriter Indent=true and nested-element adjacency assertions

## Core Claims

1. `System.Xml.XmlWriter` with `XmlWriterSettings.Indent = true` inserts a newline + indentation
   between a parent element's start tag and a CHILD ELEMENT's start tag (element content), but
   NOT between a start tag and TEXT content written via `WriteElementString` (mixed/text content)
   — `<loc>text</loc>` stays on one line, but `<image:image><image:loc>...` does not.
2. This means `Assert.Contains("<image:image><image:loc>...</image:loc></image:image>", xml)`
   fails on genuinely correct output the moment the writer nests one element inside another,
   even though the exact same writer's `<loc>text</loc>` pattern (a leaf element with only text
   content) passes fine.
3. SitemapService.cs (SEO God) already had this exact shape for the existing hreflang feature
   (`<xhtml:link .../>` is a leaf/self-closing element, so it was never bitten by this) — the new
   image sitemap extension (task 1740) is the first place in this file where one element
   (`<image:image>`) wraps another (`<image:loc>`), and hit this immediately on first test run.

## Key Concepts

- **Mixed content vs. element content**: `WriteElementString(name, text)` produces mixed
  content (text is a child of the element) — the indenting writer keeps this on one line.
  `WriteStartElement` followed by another `WriteStartElement`/`WriteElementString` produces
  element content — the indenting writer inserts newline+indent before each child.

## Architecture / Mechanism

`XmlWriter.Create(textWriter, new XmlWriterSettings { Indent = true })` wraps the writer with
an internal state machine that tracks whether the current element so far contains only text.
The FIRST child call after `WriteStartElement` decides the element's content model for
indentation purposes: if that first child is itself `WriteStartElement`, the writer treats the
parent as having element content and indents; if it's `WriteString`/`WriteElementString` text,
the writer treats it as mixed content and suppresses indentation for that element.

## Implications for Jengo

When writing tests against ANY `XmlWriter`-produced string (not just SEO God's sitemap XML —
this applies to RSS/Atom feeds, OPML, custom XML APIs, anywhere `Indent = true` is set) and the
generated shape includes one element nesting another (not just leaf/text elements), do NOT
assert on the nested pair as one contiguous substring. Instead assert on:
- The parent open tag's presence (`Assert.Contains("<image:image>", xml)`)
- The child element's full tag+text separately (`Assert.Contains("<image:loc>URL</image:loc>", xml)`)
- Or parse the XML and query it structurally (`XDocument`/`XPathSelectElement`) if the assertion
  needs to prove nesting relationship, not just presence.

## Connections to Existing Knowledge

- Related to the broader "test framework's own serialization/formatting quirks look like
  production bugs" class of issue — same family as CRLF-vs-LF diff-base confusion, minified
  JS grep patterns, etc. documented elsewhere in this knowledge base for other stacks.

## Actionable Takeaways

- Before writing a `Contains`-style assertion against any indented XmlWriter output that nests
  elements, either split the assertion into separate leaf-level `Contains` calls, or parse and
  query structurally. Caught and fixed within the same session on task 1740 (3 failing tests →
  all green after splitting the assertions), cost ~2 minutes; documenting so a future SEO God
  (or any XmlWriter-based) session doesn't rediscover this from scratch via a confusing "the XML
  looks right when I print it, why does Contains fail?" moment.
