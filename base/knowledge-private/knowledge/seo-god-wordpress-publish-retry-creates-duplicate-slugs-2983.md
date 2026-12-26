---
name: seo-god-wordpress-publish-retry-creates-duplicate-slugs-2983
description: SEO God's WordPress auto-publisher re-creates a post (instead of updating it) whenever a retry fires after the app lost track of the post's WordPress ID - WordPress then appends -2..-6 to the slug, producing self-canonicalized duplicate content.
metadata:
  type: project
---

## What was found (task 2983, 2026-09-09, example.com)

A live-symptom bug report claimed example.com had 26 blog topics duplicate-published under
incrementing slugs (56 posts total across those topics, out of 445 - ~13% of the site). A fresh
live re-scan (paginate `/wp-json/wp/v2/posts?per_page=100`, group by slug with trailing `-\d+`
stripped) independently reproduced the exact same numbers, and confirmed each duplicate carries
its own self-referencing `<link rel="canonical">` (WordPress/Yoast never deduplicates - both URLs
compete for the same query).

## Root cause (confirmed via code, not just symptom)

Repo: `C:/projects/seo-god`. Two independent .NET publish paths -
`backend/SEOGod.Services/WordPress/WordPressService.cs` (`CreatePostAsync`) and
`WordPressSyncService.cs` (`PublishPostToWordPressAsync`) - both guard against re-publishing only
via `if (!string.IsNullOrEmpty(post.WordPressId)) -> update instead of create`
(`WordPressSyncService.cs:224`). This only protects a post whose ID was **successfully persisted**
after WordPress created it. If the HTTP call to WordPress succeeds but the app crashes/times out
*before* `SaveChangesAsync` runs (line ~296), `post.WordPressId` stays null forever from the app's
point of view - even though the post now genuinely exists in WordPress.

`SyncRetryService.ProcessPendingFailuresAsync` (`Background/SyncRetryService.cs`, `MaxAttempts = 5`,
backoff 5m/15m/1h/6h) then re-invokes the same create call on that same "failed" post up to 5 more
times. Since `WordPressId` is still null every time, each retry POSTs the same title again -
WordPress's own slug-uniqueness logic appends `-2`, `-3`, ... `-6`. **5 retries + 1 original = 6
attempts, matching the observed "up to topic-name-6" pattern exactly.**

Separately, `AutoPublishScheduledPostsJob.ProcessAsync` calls `SaveChangesAsync()` once after the
whole batch loop, not per-post - a mid-batch crash after WordPress creation but before that single
save reproduces the identical failure mode for a whole batch, not just one retried post.

The WP-side handler `create_post()` (`wordpress-plugin/seo-god/includes/sync/class-seo-god-api.php:506`)
calls `wp_insert_post()` unconditionally with zero existence check - even though it already tags
every created post with a `_seo_god_id` post-meta (line ~539) that could be queried back first. A
lookup-by-`_seo_god_id` pattern already exists elsewhere in the same file
(`delete_post_by_seo_god_id`, ~line 1075) - the fix is to reuse that pattern before insert, not
invent a new one.

## Why this matters beyond this one ticket

Any .NET service in this codebase (or others with the same "local FK column decides create-vs-update"
pattern) that persists a foreign correlating ID *after* a remote side-effect, rather than checking
the remote system's own idempotency key first, has this exact failure class: a lost local write
after a successful remote write causes unbounded duplication on retry. The general fix shape is
"check the remote system for an existing correlating record before creating," not "trust the local
id column was always saved" - the local column can silently desync from remote reality on any
partial failure between the two writes.

## Cross-references

Sibling example.com SEO God ticket from the same day: `ownernl-kvk-naw-gbp-2940-pr9-needs-input.md`
family and the general example.com SEO God cluster in `MEMORY.md`. See also
`a client-insights-prod-migration-dry-run-first-policy.md` for the general "dry-run before live-prod
data cleanup" policy that applies to the 30-post redirect/delete remediation this ticket also asks for.
