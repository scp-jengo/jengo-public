# seo-god: independently-correct audit checkers can double-flag the same JSON-LD node when one resolves @id references

**Task:** 1672 (SEO God, PR #854, `AuthorBylineQualityChecker`)
**Date:** 2026-09-06

## What happened

`AuthorBylineQualityChecker` (task 1672) reads an Article/BlogPosting/NewsArticle's
`author` property, and — deliberately, per its own doc comment — resolves a Yoast-style
`"author": {"@id": "..."}` reference against the page's own flattened `@graph` node list
before judging it, so a real `Person` node defined elsewhere in the graph isn't misread as
"no Person at all". This is correct and well-tested (11 new unit tests, including one
exercising exactly this resolution path).

The gap: `StructuredDataChecker` (pre-existing, task 965) already iterates the SAME
flattened node list (`StructuredDataAnalyzer.ExtractJsonLdNodes`, which recurses into
`@graph` and adds every node with an `@type`) and independently flags any `Person`/
`Organization` node with a missing/thin `sameAs` — with **no awareness that the node is
someone's author byline** vs. a standalone Organization/Person entity. When a Person
author is expressed via `@id` and resolves to a graph node with thin `sameAs`, BOTH
checkers fire for the same underlying node on the same page, in the same
`AuditCategory.StructuredData` tab: `StructuredDataChecker` emits "Person schema missing
sameAs links" (threshold: <2 links = thin) and `AuthorBylineQualityChecker` emits "Article
author is missing sameAs" (threshold: any non-empty array is sufficient). Different
titles, different thresholds, same root cause.

This is invisible to a diff-only read of the new PR: `AuthorBylineQualityChecker.cs` never
touches `StructuredDataChecker.cs`, and the new checker's own tests only exercise itself in
isolation. It surfaces only by asking "what ELSE in this codebase iterates the same
flattened node list, and what does it do with a `Person`/`Organization` type" — the same
kind of check the review protocol's `MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED` and
`STOWAWAY-SEMANTIC-DUPLICATE` entries describe, but from the opposite direction (here it's
independently-written checkers each processing the SAME shared, already-flattened node
list, not one checker leaving a shared field unread).

## Why it's proportional, not a blocker

- No crash, no data corruption, no wrong information — just two valid, differently-worded
  warnings about the same fact on the same page.
- The codebase's own UI already routinely shows multiple related findings per page (missing
  properties + thin sameAs + missing logo + freshness, all from `StructuredDataChecker`
  alone) — overlapping findings in the same category tab is consistent with existing
  design, not a new failure mode this PR introduces.
- The new checker adds genuinely new coverage the old one never had (`jobTitle`, and the
  Organization-vs-Person / placeholder-name checks), so it isn't a pure duplicate.

Approved and merged on this basis; noted as a non-blocking observation in the ClickUp
comment rather than filing a follow-up ticket.

## Generalizable check

When reviewing a NEW `IAuditChecker` (or any modular checker/analyzer pattern that shares a
common pre-parsed node/context list across independently-registered checkers) that reads a
node TYPE also checked generically by an EXISTING checker (`Person`/`Organization`,
`WebPage`, etc.), grep the existing checker family for that same `@type` and compare its
existing checks/thresholds against the new one. A real overlap is usually fine to ship
(differently-scoped, additive coverage) — but confirm it's not an EXACT duplicate (same
title, same threshold) before approving, since that would be pure UI noise with zero added
value.

## Tooling footnote

Verifying a live claim about a page's embedded multi-line JSON-LD via `curl | grep -oP`
reliably fails silently: `grep`'s default line-based scanning means `(?s)`/dotall or
`RegexOptions.Singleline`-style intent inside a PCRE pattern does NOT span the file the way
it would in a real multiline text buffer — only `grep -z` or a genuine multiline-aware tool
(or just `sed -n '<start>,<end>p'` once you've located the line number) reliably captures a
JSON-LD block that spans multiple lines (WordPress plugins frequently emit these
pretty-printed with real newlines, not minified onto one line). Don't conclude "the claimed
node doesn't exist" from a `grep -oP` miss without also trying `grep -n <opening-tag>` +
`sed -n` on the surrounding line range.
