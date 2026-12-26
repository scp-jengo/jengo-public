---
title: SEO God's BlogPost.Slug field actually holds the full WordPress permalink, not a bare slug
source: SEO God task 2986 (Duplicate/Slug-Collision Post Scanner), PR #870, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [seo-god, wordpress, blogpost, slug, permalink, code-review, independent-verification]
relevance_to_jengo: landmine for any future SEO God feature that reads BlogPost.Slug expecting a bare URL segment; also documents a cheap, high-confidence review technique (exact-count test re-run + live ground-truth curl) worth reusing on any review where a PR claims a specific test count or a specific live state
---

# BlogPost.Slug holds the permalink, not a bare slug

## Core Claims

1. `WordPressService.MapProxyPostToBlogPost` (`backend/SEOGod.Services/WordPress/WordPressService.cs:1325-1349`)
   sets `Slug = dto.Permalink ?? ""` — every `BlogPost` object produced by
   `FetchBlogPostsAsync`/`FetchAllPagesAsync` carries the FULL permalink URL in its `Slug`
   property, never a bare last-path-segment slug. This is easy to assume otherwise from the
   property name alone.
2. Any new feature reading `BlogPost.Slug` expecting a bare slug (for grouping, comparison, or
   display) must extract the last path segment itself — confirmed correct in PR #870's own
   `DuplicateSlugScanService.ExtractSlug()`, which explicitly documents and works around this.
3. `status=any` is baked into `FetchBlogPostsAsync`'s own REST call (line ~168) — any consumer
   reusing this method (as the task's own technical notes directed) gets drafts/scheduled/private
   posts mixed in with published ones, not just live content. Not a bug in PR #870 (it correctly
   pushes non-published posts to the end of a duplicate-family ordering via `PublishedAt ??
   DateTime.MaxValue`), but worth knowing before reusing this method elsewhere.

## Architecture / Mechanism

`FetchBlogPostsAsync` pages a WordPress site's `/wp-json/wp/v2/posts` endpoint and maps each
`WpProxyPostDto` to a `BlogPost` via `MapProxyPostToBlogPost`. That mapper's `Slug` assignment
is `dto.Permalink`, not `dto.Slug` (the DTO does carry a real `.Slug` field on the wire, it's
simply not the one written into the domain object). Any code path that needs the WordPress
platform-level slug from a `BlogPost` must derive it from the permalink's last path segment.

## Implications for Jengo

- Before trusting a PR's inline comment describing what an existing shared method/field
  "actually holds," verify it by reading the method body directly rather than accepting the
  comment as fact — in this case the comment was accurate, and reading the source confirmed it
  rather than merely repeating it.
- Any future SEO God task touching `BlogPost.Slug` (canonical-tag generation, redirect
  matching, sitemap building, etc.) should assume it needs the same `ExtractSlug`-style
  last-path-segment extraction PR #870 introduced — check whether that helper can be reused
  before writing a second copy of the same logic.

## Review Technique Worth Reusing

This review independently re-ran the PR's own claimed backend test counts from a fresh
`dotnet build`/`dotnet test` (not just trusting the PR body) and got the exact same numbers
(1082/1082, 1000/1000) — a strong signal the PR's own verification wasn't fabricated. Separately,
the PR's explanation for why its literal "scan example.com" acceptance criterion couldn't be
re-run (a sibling task had already live-deleted the duplicates) was independently checked with a
plain anonymous `curl`/Python pagination loop against example.com's live WP REST API —
confirmed 415 posts, 0 duplicate families, matching the PR's own stated numbers exactly. Both
checks are cheap (a few minutes each) and turn a PR's self-reported evidence into independently
reproduced evidence before merging.

## Connections to Existing Knowledge

- Sibling pattern to other "read the actual code behind a comment/claim before trusting it"
  findings across the review checklist (e.g. `review-prior-verification-claim-ground-truth-not-rederived-869ehd2c5.md`),
  but here the claim held up rather than being wrong.

## Actionable Takeaways

- When reviewing or extending SEO God's WordPress-content features, grep
  `MapProxyPostToBlogPost` before assuming any `BlogPost` field name matches its literal
  WordPress REST API counterpart.
