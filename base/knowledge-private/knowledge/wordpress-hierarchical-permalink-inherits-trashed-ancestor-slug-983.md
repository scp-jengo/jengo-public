---
title: WordPress hierarchical permalinks inherit a trashed ancestor's "__trashed" slug even on genuinely-published children
source: SEO God task 983, example.com sitemap audit (2026-08-30)
type: discovery
date_integrated: 2026-08-30
tags: [wordpress, sitemap, hierarchical-content, permalinks, status-filtering, seo-god]
relevance_to_jengo: reusable diagnosis pattern for any Jengo-maintained sync/export layer that mirrors WordPress (or any other) hierarchical content into a flat URL list
---

# WordPress hierarchical permalinks inherit a trashed ancestor's "__trashed" slug

## Core Claims

1. When WordPress trashes a page, it renames that page's `post_name` (slug) by
   appending `__trashed` (e.g. `home` → `home__trashed`), but the row itself
   stays in the page hierarchy (as the `post_parent` of its children) until
   permanent deletion.
2. `get_permalink()` for a **child** page builds its URL from the *current*
   `post_name` of every ancestor in the hierarchy. If an ancestor is trashed,
   every still-*published* descendant's own permalink silently starts
   carrying the `__trashed` fragment — even though the descendant's own
   `post_status` is `publish` and was never touched.
3. Consequence for any external system that mirrors WordPress content by
   status filter alone (`post_status == 'publish'`) on the ITEM ROW: that
   filter is necessary but not sufficient. A hierarchy-inherited artifact in
   the rendered URL/permalink is invisible to any check that only looks at
   the item's own row.
4. Confirmed root cause of SEO God task 983: the generated sitemap for
   example.com leaked 4 URLs (`/home__trashed/mission/`,
   `/home__trashed/faq/`, ...) even though `SitemapService.GenerateAsync`'s
   existing Page/BlogPost/Product status filters were already correct and
   already excluded every row whose OWN `WordPressStatus`/`Status` was
   trash/draft — the leaking pages were genuinely `publish` children of a
   trashed `home` parent.

## Key Concepts

- **Item-level status filter**: `WHERE post_status IN (...)` — checks the
  ROW's own state. Correct, necessary, but structurally blind to inherited
  hierarchy artifacts.
- **Hierarchy-inherited artifact**: a data quality problem that originates
  on an ANCESTOR node but only becomes visible on a DESCENDANT's derived
  output (its rendered URL/permalink/breadcrumb/full-path), because the
  derivation walks the hierarchy chain.
- **URL-level defensive filter**: a second filter pass over the FINAL
  rendered output (not the source row), catching artifacts that no
  per-row status check can see. In SEO God's case: `entries.RemoveAll(e =>
  e.Url.Contains("__trashed"))` after all entry types are built.

## Key Relations

- Item-level status correctness DOES NOT imply hierarchy-derived-output
  correctness, whenever the output (URL, breadcrumb, full path) is a
  function of an ANCESTOR chain rather than just the item's own fields.
- The fix belongs at the OUTPUT layer (the rendered URL string), not by
  trying to push the check further up into every possible source of
  hierarchy corruption — the sync layer would need to walk and re-verify
  the ENTIRE ancestor chain of every item on every sync to catch this
  proactively, which is much more expensive than a cheap string check on
  the final output.

## Architecture / Mechanism

`SitemapService.GenerateAsync` (`backend/SEOGod.Services/SEO/SitemapService.cs`)
builds `SitemapEntry` objects for Pages/BlogPosts/Products, filtering each
content type independently by its own status field. `Page.Slug` can hold
either a bare relative slug (raw wp-json sync) or the FULL permalink URL
(`WordPressService.MapProxyPageToPage`, plugin-proxy sync) — see
`PageUrlResolver`. For plugin-proxy-synced sites, WordPress's own
`get_permalink()` output is proxied verbatim into `Page.Slug`, so the
`__trashed` artifact rides along exactly as WordPress itself would render
it in a browser.

## Implications for Jengo

- Any future Jengo-built sync/export/mirror of hierarchical CMS content
  (WordPress categories, nested taxonomies, folder-structured CMSs) needs
  BOTH an item-level status filter AND a final output-level defensive
  filter for known corruption artifacts in the rendered path — do not
  assume item-level correctness composes upward through a hierarchy.
- When investigating a "shouldn't this already be filtered?" bug report
  where the obvious status filter already looks correct in code, check
  whether the affected items are actually CHILDREN of a state-changed
  ancestor before concluding the filter itself is broken — read the
  reported URLs literally for a parent/child path structure (a leaked
  fragment appearing as a PATH SEGMENT, not the final slug, is the tell).

## Connections to Existing Knowledge

- Companion pattern from the same codebase:
  `seo-god-repo-locations-and-prod-url.md` and other SitemapService-related
  memory entries (`seo-god-*sitemap*`) — see the SEO God project's ongoing
  sitemap-generation gotchas (doubled-domain URLs, background-regen
  DbContext disposal) in `PageUrlResolver.cs`'s own doc comment, which
  already documents the raw-slug-vs-full-permalink duality this bug builds
  on.

## Actionable Takeaways

- When a status filter already looks structurally correct but a bug report
  names URLs bearing a state-artifact suffix, check for hierarchy
  inheritance before assuming the filter itself has a bug.
- Prefer a final output-level defensive filter (cheap, catches the whole
  class of artifact regardless of which ancestor or sync path produced it)
  over trying to prove ancestor-chain correctness at sync time.
