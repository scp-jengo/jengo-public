---
name: a client-insights-category-sibling-list-hardcoded-topleft-allowlist-3274
description: a client Insights taxonomy-bcc_category.php's "Explore Other Categories" sibling list is hardcoded to the 5 top-level heritage categories regardless of whether the current term is a subcategory
metadata:
  type: project
---

Task 3052 shipped a "sibling categories" card section at the bottom of category pages
(`taxonomy-bcc_category.php` ~L285-320, `$related_cats`). It only ever computes siblings from
`bi_heritage_category_slugs()` — the 5 allow-listed TOP-LEVEL categories — minus whichever one
(or its top-level ancestor, via `get_ancestors()`, if the current page is a subcategory) is
active. A subcategory page (e.g. `/grand-prix-thoroughbreds/`) therefore always shows the other
4 top-level eras instead of its real siblings under the same parent, even though the exact
sibling-fetch pattern needed already exists 130 lines earlier in the same file for the
Subcategories bar (`$subcats = get_terms(['taxonomy'=>'bcc_category','parent'=>$term_id,...])`,
~L152-162) — it just was never reused with `$term->parent` instead of `$term_id`. Filed as
task 3274 (the other half of 3052, caught by a live Playwright integration test against
the owner's 2026-09-10 meeting spec, not by the original 3052 review).

**Why:** the allow-list (`bi_heritage_category_slugs()`) exists specifically to keep the
homepage/nav's top-level category set fixed and small — it was never meant to gate what counts
as a "sibling" everywhere. A same-parent sibling fetch and a top-level-allow-list fetch are two
different concepts that happened to share one variable name (`$related_cats`) here.

**How to apply:** before trusting any "siblings"/"related items" section on this taxonomy is
correct at every tree depth, check whether its sibling query is scoped by the CURRENT term's
own parent, or by a fixed allow-list/root-level query — the two look identical in the rendered
UI until a nested/child case is actually tested. Same pattern to watch for on `single-bcc_type.php`
(type page sibling-types list, from the same task 3052) if the type/category tree ever grows a
similar nested layer.

**Single-source-of-truth detail worth reusing:** `$related_cat_cards` feeds BOTH the PHP-rendered
section (~L780-822) AND the `bi-category-data` JSON script tag (~L604-609) that `CategoryPage.tsx`
(React soft-nav mirror) reads — so a PHP-only fix to `$related_cats` automatically fixes both
render paths with no `CategoryPage.tsx` change needed. Don't assume every dual-render a client-platform
page needs a matching React-side edit (contrast with the homepage's genuinely-dual-owned
`front-page.php`/`HomePage.tsx` pattern, `jengo-knowledge-private/knowledge/headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention.md`)
— check whether the React side actually recomputes the data itself, or just renders what PHP
already sent down, before assuming a two-file fix is needed.

**Stale-claim caught during refinement:** the same ticket's cosmetic claim ("the heading lives
outside the section wrapper") did NOT reproduce against current code in either render path — both
already nest `<header class="bdb-era-section__head">`/`<header className="bdb-era-section__head">`
inside `<section>`. `git log -S` on the introducing string traced it to 3052's own original PR
(040def8d), never touched since. Likely the integration test evidence (`E:\temp\bi-integration-test-20260911\`,
unreachable from this host) caught a stale deploy or a different selector, not a real structural
gap. Refined the ticket noting this as "verify live, don't assume broken" instead of dropping it or
silently rewriting it away.
