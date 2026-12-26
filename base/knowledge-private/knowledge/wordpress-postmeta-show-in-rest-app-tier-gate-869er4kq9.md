# WordPress: `register_post_meta(show_in_rest => true)` bypasses page-template / custom-REST tier gating

**Context**: a task to add tiered visibility (anonymous / free / paying / staff) to biography, ownership and event fields on a detail page of a WordPress-based product, 2026-08-28.

## What happened

The task asked for a login/subscription access-tier scheme: anonymous visitors see a short excerpt, free users a longer one, paying/staff everything, and one sensitive field always hidden from non-privileged visitors.

Round 1 implemented this correctly in two places: the PHP page template (truncating text, slicing lists, hiding the sensitive field) and the embedded JSON payload the React soft-navigation reads (mirroring the same redaction so view-source does not leak more than the rendered page).

Round 1's review caught a real gap: the plugin's **custom** REST proxy route still returned the sensitive field unconditionally. Round 2 fixed that and verified it with a standalone harness across all tiers.

Both rounds missed a **third**, bigger leak path: WordPress's own **standard, built-in** REST API for the custom post type. A plain anonymous `GET` on the standard `wp/v2/<post_type>/<id>` endpoint with `_fields=meta.*` returned the gated meta fields unredacted: the sensitive field, the whole untruncated biography, the whole ownership list, and the event history that was supposed to be behind a login wall.

## Root cause

The plugin registered each meta key with `register_post_meta(..., ['show_in_rest' => true])` and no custom schema or `prepare_callback`.

**`show_in_rest => true` on a post meta key controls schema exposure, not reader-side auth.** For a public, REST-enabled post type, WordPress's built-in controller serves every `show_in_rest` meta value to **any** requester who can read the post, which for a published public post is everyone. `auth_callback` only gates *writes*, not reads.

Separately: if the post type `supports` the editor, `post_content` is served as `content.rendered`, and core runs the `the_content` filters for REST requests too. A content-gating filter registered inside a `template_redirect` callback never fires on a REST request (REST goes through `rest_api_init`), so that mechanism gave no protection either.

The fix mechanism already existed in the same file: a `rest_prepare_<post_type>` filter that redacted price fields. The correct fix is a sibling branch on that filter applying the same tier check to the gated meta and to the rendered content.

## Why two review rounds missed it

Round 1's reviewer looked for exactly this class of bug and found the custom proxy route, but stopped at "found the one alternate data path", not "found every alternate data path a WordPress post type can expose." The standard REST API is not a bespoke route anyone wrote; it is automatic, silent, and easy to forget once you are deep in page-template and custom-route code. The tell: the file the reviewer never opened already contained a working example of this leak class being fixed, a few dozen lines below the vulnerable registrations.

## Generalized detection recipe

Whenever a WordPress task adds visibility/access-tier gating to any custom post type field:

1. Grep the registration file for `register_post_meta('<post_type>', ...)` for every field the gating touches. Any hit with `'show_in_rest' => true` and no custom schema/`prepare_callback` override is exposed via the standard REST endpoint.
2. If the gated content includes the rendered body, check `'supports' => ['editor', ...]`: `post_content` is served as `content.rendered` and needs its own filter.
3. Grep for an existing `add_filter('rest_prepare_{post_type}', ...)` in the same plugin; if one exists, extend that established pattern.
4. **Verify live**, not by reading code: one `curl` against the deployed `/wp-json/wp/v2/{post_type}/{id}?_fields=meta.<key>` is definitive. Static reasoning about `auth_callback`/`show_in_rest` semantics is easy to get backwards (a common misconception is that `auth_callback` gates reads).

## Cross-reference

Filed as a review-protocol check ("REST postmeta bypasses application tier gate") alongside the existing parallel-implementation-path-ungated and API-key-bridge-role checks: same family of bug (a new tier/auth gate applied to some but not all reachable paths to the same data). Sibling finding from round 1: [[review-public-rest-proxy-bypasses-page-level-pii-redaction-869er4kq9]]. Together they are two instances of one lesson: when a task gates a field, enumerate every route that can return that field, not just the ones the bug report names.

## Resolution (round 3, same day)

Fixed in the PR per the recipe above: a sibling `rest_prepare_<post_type>` filter applying the tier check to the gated meta (clamping text, capping lists, hiding events for anonymous visitors) and blanking `content.rendered`/`content.raw` for non-privileged tiers, with a standalone harness (21/21 pass across all 4 tiers). The leak was reproduced live immediately before the fix, confirming the diagnosis before writing code.
