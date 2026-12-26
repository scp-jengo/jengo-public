# WordPress `wp_delete_post( $id, false )` hard-deletes custom post types — it only auto-trashes `post`/`page`

## The gotcha

WordPress core's `wp_delete_post( $post_id, $force_delete = false )` looks like it has a
soft-delete mode built in via the `$force_delete` argument. It does not, for most content.
Core's own implementation only auto-routes to `wp_trash_post()` when `$force_delete` is
false **and** the post type is exactly `'post'` or `'page'` **and** `EMPTY_TRASH_DAYS` is
truthy. For every custom post type — anything registered via `register_post_type()`, which
is most of a real plugin's content model — `wp_delete_post( $id, false )` skips straight to
a permanent hard delete. The `$force` argument is silently a no-op for custom post types.

WordPress's **own** REST API does not have this bug: `WP_REST_Posts_Controller::delete_item()`
never calls `wp_delete_post()` for the non-force path — it calls `wp_trash_post( $id )`
directly, and only calls `wp_delete_post( $id, true )` when the caller passes `force=true`.
That is the correct pattern to copy in custom REST routes:

```php
$deleted = $force ? wp_delete_post( $post_id, true ) : wp_trash_post( $post_id );
```

not:

```php
$deleted = wp_delete_post( $post_id, $force ); // no-op for custom post types when $force is false
```

## Why this is dangerous specifically for security fixes

A security task whose acceptance criteria says "`force` defaults to `false`; the caller
must opt in to permanent deletion" can be implemented exactly as written — default the REST
arg to `false`, pass it straight into `wp_delete_post()` — and still fail that requirement
completely for every custom post type, because the framework itself silently reinterprets
"don't force it" as "force it anyway" once the post type isn't `post` or `page`. Code review
and a unit/smoke test that stub `wp_delete_post()` cannot catch this: a stub that just does
`unset($posts[$id])` regardless of post type validates that the *call* used `force=false`,
not that WordPress's *real* `wp_delete_post()` honors that argument for this post type.

Confirmed on a client-platform task 869ecnny4 (security audit finding C3, PR #812): the merged
fix correctly locked down auth (agent key rejected), added a real `post_type` allow-list, and
logged the audit entry before the delete call — all verified correct by two human reviews and
a 13/13-passing smoke test. The `force` default was still silently broken. It was only found by
live-testing against the real WordPress instance: create a disposable custom-post-type test
post, call the route with `force` omitted, and check whether the post is actually still
present/recoverable afterward (not just whether the HTTP response looked successful — the
route's own response reported `"success":true` in both the broken and fixed cases, since
`wp_delete_post()` returns a truthy value for a hard delete too).

## How to catch it

1. **Live/black-box test, not just source review**: for any WordPress delete/deactivate route
   claiming a "soft delete by default" contract, actually call it against a real WP instance
   with a disposable post of the exact post type(s) on the allow-list, then try to find that
   post afterward (`GET .../wp/v2/{type}?status=trash&include={id}`, or via `wp-admin`). A
   404/vanished result means it was hard-deleted regardless of what the request or the source
   code claimed.
2. **If you must stay in a stub-based smoke test** (no live WP test environment available),
   make the stub enforce the real post-type-gated behavior, not just record the call args —
   see `wordpress/plugins/a client-insights/modules/hazina-connector/tests/bulk-deactivate-smoketest.php`
   (a client-platform, PR #852) for a stub that hard-deletes non-`post`/`page` types when
   `$force` is false, so a regression that reintroduces `wp_delete_post( $id, $force )`
   directly fails the suite instead of silently passing.
3. When grepping a codebase for other occurrences of this pattern, search for
   `wp_delete_post(` calls where the second argument is a variable (not a literal `true`)
   and cross-check the post type(s) involved — any custom post type is at risk.

## Connections

- [[a client-bulk-deactivate-lockdown-869ecnny4-false-qa-bounce]] (jengo-agi conversational
  memory) — the same task's prior round, where a QA bounce comment's file:line claims were
  proven false against source; this is the opposite failure mode on the same task: the
  source-level claims were all true, but the framework's actual runtime behavior still didn't
  match them.
- knowledge/merged-pr-grep-verification-misses-wrong-test-assertions.md — same family
  ("merged code that reads correct and has passing tests can still have a real gap"), but that
  case was a wrong test *assertion value*; this case is a test *stub* that cannot observe the
  real framework behavior it's meant to be verifying at all.
- knowledge/live-http-forensics-before-trusting-stated-diagnosis.md — the general principle
  this instance reinforces: black-box live verification catches classes of bugs that source
  review and stubbed tests structurally cannot.
