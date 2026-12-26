---
title: Sibling PRs adding the same schema mechanism to the same shared file can be non-duplicate if they land on mutually-exclusive WordPress conditional branches
source: JengoWork task 1122 (SEO God plugin, a client project.com Speakable schema), review session, 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [code-review, wordpress, seo-god, merge-conflict, stowaway-duplicate, verification]
relevance_to_jengo: extends the existing STOWAWAY-SEMANTIC-DUPLICATE review check family (jengo-agi AgentCoordinator review prompt) with a real counter-example where two independent same-file additions are NOT a duplicate
---

# Sibling PRs on the same shared WordPress file, different conditional branches — not always a stowaway duplicate

## Core Claims

1. The SEO God WordPress plugin's `class-schema-injector.php` dispatches JSON-LD schema
   generation for a page via a single `if/elseif` chain in `inject_schema()`:
   `is_singular('post')` → Article, `is_singular('page')` → WebPage,
   `elseif (is_home() || is_front_page())` → WebSite, `is_singular('faq')` → FAQ.
2. Because it's `if/elseif` (mutually exclusive) rather than independent `if` blocks, a
   given homepage request executes **exactly one** of these branches, decided entirely by
   the site's WordPress Reading settings (a static page assigned as front page →
   `is_singular('page')` wins even though `is_front_page()` is also true; "your latest
   posts" as homepage → falls through to the `is_home()`/`WebSite` branch).
3. Two sibling ClickUp tasks (1122: a client project.com, 1121: example.com) independently
   added a `SpeakableSpecification` mechanism to this same file — but task 1121's
   implementer added it to `get_website_schema()` (the WebSite branch) while task 1122
   (this task) added it to `get_webpage_schema()` (the WebPage branch), because each site
   uses a different WordPress Reading configuration.
4. Git auto-merged both additions with zero conflict markers (non-overlapping functions in
   the same file) — the standard STOWAWAY-SEMANTIC-DUPLICATE check would flag this as
   "two definitions of the same capability in one file, collapse to one" on a shallow read,
   which would be **wrong** here.
5. Task 1121's own implementer had already anticipated this and left a disclosure comment
   in the merged code ("Speakable schema (task 1121) — #811/task 1122 added the same
   capability to [WebPage] ... kept separately from #811's get_speakable_schema() rather
   than shared, since the dispatch is mutually exclusive per request") — a good practice
   worth recognizing and replicating when two sibling tasks are known to touch the same file.

## Key Relations

- STOWAWAY-SEMANTIC-DUPLICATE (existing review check) assumes two same-purpose definitions
  in non-overlapping code both *execute* for the same request, so the first one wins by
  execution order and the second is dead. That assumption fails when the two definitions
  sit behind a mutually-exclusive dispatch — both are live, on different inputs.
- The only way to tell which case you're in is to identify the dispatch mechanism (grep
  the call site, here `inject_schema()`'s if/elseif) and determine, for the SPECIFIC site
  under review, which branch its live homepage actually uses.
- Live JSON-LD `@type` on the rendered page is a cheap, definitive oracle for this: curling
  the site's homepage and checking whether the plugin's own (non-Yoast) schema block reads
  `"@type": "WebPage"` or `"@type": "WebSite"` tells you immediately which function fired,
  with no code tracing needed.

## Architecture / Mechanism

`inject_schema()` → one of 4 mutually-exclusive private methods → each builds its own
`$schema` array → `wp_json_encode()`+echo. A shared filter name
(`seo_god_schema_speakable_selectors`) was reused by both siblings' `apply_filters()` calls
inside their respective (non-overlapping) functions — this is fine and intentional (lets a
theme's `add_filter()` callback, itself guarded by `is_front_page()`, work correctly
regardless of which backend branch actually invokes it).

## Implications for Jengo

- When reviewing a PR that touches a shared, multi-branch dispatch file, and a merge
  conflict/co-touch is found with a sibling task's already-merged PR in the SAME functionish
  area: before assuming duplication, find the dispatch/gating condition and check whether
  the two additions are reachable simultaneously or are mutually exclusive per request.
- For any WordPress plugin with per-page-type branching (a common pattern — Article vs
  WebPage vs WebSite vs custom-post-type schema), the site's own Reading settings
  (Settings → Reading → "Your homepage displays") decide which branch a given site's
  homepage hits — don't assume it's always the same branch across sites using the identical
  shared plugin.
- Cheapest verification: curl the live homepage, grep for the plugin's own JSON-LD block's
  `@type` (careful to distinguish it from a co-installed SEO plugin's own separate JSON-LD
  graph, e.g. Yoast — the SEO-God-owned block here had no `class="yoast-schema-graph"`
  attribute and no `@graph` wrapper).

## Connections to Existing Knowledge

- Sibling/parent check family in the review protocol: STOWAWAY-SEMANTIC-DUPLICATE,
  CROSS-TASK-CONVERGENT-PR-SUPERSET, SIBLING-GATE-COUPLING-STALE-ON-DELETION. This is a
  new counter-example variant: two same-file, same-purpose additions that are BOTH correct
  and BOTH necessary, distinguished only by a runtime dispatch condition invisible to a
  pure diff read.
- `wordpress-document-title-parts-inert-when-seo-plugin-active-733.md` — same family of
  "verify which code path actually renders on THIS site, don't assume from the diff alone."

## Actionable Takeaways

- Before declaring a same-file sibling addition a duplicate, grep for the dispatch/gate
  condition deciding which branch executes, and check whether it's mutually exclusive.
- A disclosed "kept separately, mutually exclusive dispatch" code comment from a sibling
  implementer is a strong, trustworthy signal — verify it (as done here, live JSON-LD
  check + both test suites green) rather than either blindly trusting or blindly
  overriding it.
- Separately (deploy-verification note, not the main insight): for these WordPress deploys,
  use the current FTP credential from the vault (check which of several similarly named
  entries is the live one); when the live file is
  significantly older/behind `develop` (confirmed here — missing an entire `$post_id`
  variable and several filters other merged tasks had already added on `develop`), verify
  every dependency the patch references (helper classes, CSS selectors, filter names)
  actually exists in the LIVE file tree before uploading a surgical patch, not just in the
  reviewed PR's target branch.
