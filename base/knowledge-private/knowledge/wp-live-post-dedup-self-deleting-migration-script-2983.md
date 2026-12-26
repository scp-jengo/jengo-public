---
title: "Live WordPress post dedup/merge via a dry-run-gated, self-deleting FTP-uploaded PHP script + native _wp_old_slug redirects"
source: "JengoWork task 2983 (board 1, SEO God), TODO implementation session, 2026-09-09"
type: "pattern"
date_integrated: "2026-09-09"
tags: [seo-god, example.com, wordpress, ftp, deploy, migration, redirect, dedup, retry-idempotency]
relevance_to_jengo: "Reusable end-to-end technique for any future 'merge N duplicate WordPress posts/pages into one, with real 301s' task on a no-SSH shared-hosting WP site — and a generalizable bug pattern (retry-without-existence-check duplicates external resources) worth recognizing in other publish/sync services."
---

# Live WordPress post dedup via self-deleting migration script + native old-slug redirects

## Core Claims

1. A publish-retry bug that duplicates external resources (here: WordPress posts) is caused by
   the create path never checking whether the target system already has a resource tagged with
   the caller's own external ID — not by the retry logic itself being wrong to retry.
2. WordPress core already has a zero-code mechanism for 301-redirecting a deleted post's old slug
   to a surviving post: the `_wp_old_slug` postmeta + `wp_old_slug_redirect()` (hooked on
   `template_redirect`, fires on any 404 whose requested `name` query var matches that meta).
   No custom redirect code, `.htaccess` rule, or reverse proxy is needed.
3. A live, destructive WordPress data migration is safely executable on a no-SSH shared host by
   uploading a single self-deleting PHP script via FTP to the WordPress webroot, running it once
   over HTTPS in a `mode=dryrun` pass first, then `mode=apply`.

## Key Concepts

**The bug pattern (generalizable):** `SEO_God_API::create_post()` (a WordPress REST endpoint) and
`WordPressService.CreatePostAsync`/`WordPressSyncService.PublishPostToWordPressAsync` (the calling
app) together implement "publish this post" as unconditional `wp_insert_post()`. When a publish
call succeeds on the WordPress side but the app never persists the returned ID (a timeout, a
`SaveChangesAsync()` that throws, a process crash), the app's retry has no way to tell the post
already exists — it just calls `create_post()` again, and WordPress auto-suffixes the slug
(`-2`, `-3`, ...) rather than erroring. Up to 6 duplicates were found for one topic. The fix is
NOT "don't retry" — it's "make the create endpoint idempotent by checking for the caller's own
external-ID tag before inserting": `get_posts(['meta_key' => '_seo_god_id', 'meta_value' =>
$id, 'post_type' => $post_type])`, and `wp_update_post()` the match instead of `wp_insert_post()`.
This generalizes to any "publish/sync to an external system, retry on failure" code path in this
codebase (or others) — always tag the created remote resource with your own ID and check that tag
before creating, not just before updating.

**The `_wp_old_slug` redirect mechanism:** After canonicalizing 26 duplicate topics on
example.com down to one post each (deleting 30 losers), each old slug needed to keep
resolving with a real 301, not a 404. Rather than writing custom redirect code (a `.htaccess`
`Redirect 301` rule, or a plugin `template_redirect` hook), `add_post_meta($canonicalId,
'_wp_old_slug', $oldSlug, false)` (unique=false — a post can carry many old slugs) on the
surviving post plus `wp_delete_post($loserId, true)` (force delete, frees the slug) is sufficient:
WordPress core's own `wp_old_slug_redirect()` queries `wp_postmeta` directly for
`meta_key='_wp_old_slug' AND meta_value=<requested slug>` on any 404 and issues the 301 itself.
Confirmed working live for `post` type; the mechanism is post-type-aware via the query-var
handling in `wp_old_slug_redirect()` so it should generalize to CPTs too (not verified this
session, only `post` was in scope).

**The self-deleting migration script pattern:** For a live, destructive, no-SSH-shared-hosting WP
data change:
1. Get an admin Application Password (WP REST Basic Auth) for read verification, and separately
   FTP credentials for the webroot.
2. Build the exact plan as data first (here: paginate `/wp-json/wp/v2/posts?status=publish`,
   group by slug minus trailing `-N`, pick a canonical per family) and validate it independently
   (a content-length check across every family caught one case where the ticket's own "keep
   earliest date" rule would have deleted a fuller post in favor of a truncated one — see the
   "adversarial validation" note below).
3. Generate a PHP script embedding that plan as a literal array (not re-derived at request time —
   removes any risk of the live script recomputing something different from what was reviewed).
4. `require_once(__DIR__ . '/wp-load.php')` — NEVER hardcode an absolute account path copied from
   an old script found on the server; shared-hosting account usernames (`/home/<acct>/domains/...`)
   can silently differ from what an old leftover script assumed, producing an opaque HTTP 500 with
   an empty body (WP suppresses `display_errors` in production) and no other diagnostic signal.
   If this happens, upload a 4-line diagnostic script dumping `$_SERVER['DOCUMENT_ROOT']` before
   assuming anything else is wrong.
5. Support `?mode=dryrun` (default) vs `?mode=apply` via query param, gated by a random secret
   generated fresh per script (`secrets.token_hex(16)`) — cheap protection since the script is
   only reachable by URL guess for the few minutes it's live.
6. Dry run first, parse the JSON response, assert every expected condition (existence, slug match,
   status) before ever calling apply.
7. Apply mode does the real work AND self-deletes (`@unlink(__FILE__)`) at the end of its own
   response — the migration cannot be re-run or discovered after it completes.
8. Verify live: re-run the original detection scan (should now show zero matches) and curl a
   handful of the affected URLs directly to confirm the real HTTP behavior (301 + Location header),
   not just that the database write "succeeded".

**Adversarial validation of the plan before executing it — this caught a real defect in the
already-reviewed plan.** The task's own refinement comment specified "keep the earliest-dated post
per topic" as the canonical-selection rule, and named exact IDs. Independently re-scanning live and
computing the same rule myself matched the refinement's list for 25 of 26 families — but for one
family, the two candidates tied on `post_date` (WordPress `DATETIME` columns are second-precision;
sub-second creation-order isn't preserved), and for a completely different family, the
"earliest-dated" post had ~5% LESS content than its duplicate (`17819` vs `18786` chars) — almost
certainly a truncated first attempt. Blindly executing the stated rule would have kept a
demonstrably worse copy and silently lost content. Fix: compare content length canonical-vs-losers
for every family BEFORE deleting anything, override the stated rule where it disagrees with the
evidence, and document the override explicitly (in the PR and the ClickUp comment) rather than
silently picking one. This is the same discipline the review protocol's "spot-check content length
before/after" instruction describes — worth doing it BEFORE the destructive step, not just after.

## Architecture / Mechanism

```
[independent live scan] -> [plan: canonical + losers per family]
        -> [content-length cross-check, override where evidence disagrees]
        -> [generate PHP script embedding the reviewed plan as a literal]
        -> [FTP upload to origin host webroot (see FTP-Cloudflare note)]
        -> [GET ?mode=dryrun&secret=... -> validate every assertion]
        -> [GET ?mode=apply&secret=...  -> add_post_meta(_wp_old_slug) + wp_delete_post(force) + self-unlink]
        -> [re-run scan (expect zero) + curl 3 sample old URLs (expect 301)]
```

## Implications for Jengo

- When a future task needs to merge/dedupe live WordPress content (posts, pages, any CPT) into
  fewer canonical URLs with working redirects, use `_wp_old_slug` + `wp_delete_post(force=true)`
  first — it's zero custom code and a documented WordPress core mechanism, not a project-specific
  hack. Only reach for `.htaccess`/custom redirect code if the target isn't a WordPress `post`-type
  object the core mechanism can resolve (e.g. redirecting between two entirely different domains).
- When any publish/sync integration in this codebase (or a reviewed one) shows a duplicate-on-retry
  symptom, check whether the create path tags the created remote resource with the caller's own ID
  and checks that tag before creating — this is the general shape of the bug, not specific to
  WordPress.
- Before executing ANY plan a refinement/prior comment already worked out for a live destructive
  change, re-derive it independently and diff — trust file:line-cited, freshly-reproduced evidence
  over a stated rule, even when that rule came from a careful prior investigation. A stated
  selection heuristic ("keep earliest") is a good default, not a substitute for checking the
  specific data before deleting it.

## Connections to Existing Knowledge

- [[orchestration-host-ftp-ports-unreachable-2026-09-04]] — the FTP-reachability fix
  (the origin host, not the Cloudflare-proxied apex domain) this migration script relied on;
  this is the 4th confirmed successful use.
- [[ownernl-team-testimonials-925-pr865-elementor-claim-wrong-ftp-stale-again]] — prior
  "surgical FTP live patch" convention, previously used only for single-string edits to a
  git-untracked theme file; this task's script is a different sub-pattern (a literal-embedded
  bulk data migration with a dry-run gate) rather than a direct source-file patch.

## Actionable Takeaways

- Reusable script skeleton: dry-run-gated, secret-protected, self-deleting, `__DIR__`-relative
  `wp-load.php` bootstrap. Copy this shape for the next live WP data-migration task rather than
  re-deriving it.
- Always cross-check a stated canonical-selection rule against real data (content length, row
  counts, whatever is cheap to compare) before trusting it for a destructive action.
