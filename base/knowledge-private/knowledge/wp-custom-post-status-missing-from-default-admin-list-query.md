---
title: WordPress register_post_status() posts are invisible on the default admin "All" list screen
source: task 1292 (JengoWork board 35, ilsedelangerecords-wordpress), 2026-09-04
type: pattern
date_integrated: 2026-09-04
tags: [wordpress, custom-post-status, wp_query, admin-ui, moderation-queue, verification]
relevance_to_jengo: any Jengo-built WordPress moderation/workflow feature that uses register_post_status() for its own states (not core publish/draft/pending) will silently fail this exact way unless explicitly guarded against
---

# WordPress `register_post_status()` posts are invisible on the default admin "All" list screen

## Core claim

Registering a custom post status via `register_post_status()` (even with
`show_in_admin_all_list => true`) is NOT enough to make posts in that status appear on the
post type's default `edit.php?post_type=X` admin screen (no `?post_status=` query param). The
"Alle (N)" tab shows the correct count — that count comes from the status registry, a separate
code path — but the underlying `WP_Query` that actually fetches the rows still filters to WP
core's hardcoded default status set (`publish`, `future`, `draft`, `pending`, `private`), which
never includes a custom status. The result: a redactor/moderator opens the "queue" for the very
first time, sees a correct non-zero count badge, and an empty "Geen berichten gevonden" /
"No posts found" list right below it — maximally confusing, and easy to miss in code review
since nothing errors and `php -l` is clean.

## Where this was found

Building a fan-contribution moderation queue (`idr_proposal` CPT, 3 custom statuses:
`idr_pending`/`idr_accepted`/`idr_rejected`) for ilsedelangerecords-wordpress. Only found because
verification went past "the form submits and a post gets created" to actually logging into
wp-admin (via curl + cookie jar, see the sibling episodic pattern) and opening the list screen a
real moderator would land on. A code-only review (`php -l`, reading the CPT/status registration)
would never have caught it — the registration code is textbook-correct WordPress; the bug is in
an interaction most WordPress developers don't know about (`WP_Query`'s default status
resolution vs. the list-table's status-count computation using two different code paths).

## The fix

```php
add_action( 'pre_get_posts', function ( $query ) {
    if ( ! is_admin() || ! $query->is_main_query() ) { return; }
    if ( 'idr_proposal' !== $query->get( 'post_type' ) ) { return; }
    if ( empty( $_GET['post_status'] ) ) {
        $query->set( 'post_status', [ 'idr_pending', 'idr_accepted', 'idr_rejected' ] );
    }
} );
```

Only applies when `$_GET['post_status']` is empty — the status-specific filter links WordPress
auto-generates for each registered status (`?post_status=idr_pending`, from
`show_in_admin_status_list => true`) already work correctly without this, since they set the
`WP_Query` status explicitly via the normal request-param path. This is exactly why the bug is
easy to miss in a quick manual test: clicking the "Te beoordelen (N)" filter tab works fine: only
the DEFAULT/"All" landing view is broken.

## Generalizable takeaway

Any time a WordPress feature introduces `register_post_status()` for states that aren't core
publish/draft/pending/private, add the `pre_get_posts` guard above as a matter of course — don't
wait to discover it via live testing. And more generally: a feature with an admin-facing "queue"
or "list" UI needs verification that actually opens that list screen as the target user would
land on it by default (no explicit filter applied), not just a verification that the underlying
data got created correctly. "The record exists in the DB" and "the person who needs to act on it
can see it without extra clicks" are different claims, and only one of them was asked for.

## Cross-references

- Episodic: `episodic/2026-09-04-1292-sequence.md` — the curl+cookie-jar wp-admin verification
  technique that surfaced this bug (no browser/Playwright needed).
- [[ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336]] — same project, no-PR/direct-deploy
  convention this task's fix also had to work within.
