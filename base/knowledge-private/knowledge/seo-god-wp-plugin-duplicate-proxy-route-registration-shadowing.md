---
name: seo-god-wp-plugin-duplicate-proxy-route-registration-shadowing
description: SEO God WP plugin has 3 files that can register seo-god/v1 REST proxy routes for posts/pages; 2 are dead code and the live one shadows a still-loaded sibling for the same paths
metadata:
  type: project
---

The SEO God WordPress plugin (`wordpress-plugin/seo-god/`) has **three** PHP classes that each
know how to serve `GET /wp-json/seo-god/v1/posts` and `/pages`-style content:

1. `includes/class-proxy-api.php` (`SEO_God_Proxy_API`) — hand-rolled `format_post()` mimicking
   wp/v2 shape. **Dead code**: never `require_once`'d in `seo-god.php`, never instantiated.
2. `includes/class-generic-proxy-api.php` (`SEO_God_Generic_Proxy_API`) — also **dead code**,
   same reason.
3. `includes/sync/class-wp-rest-proxy.php` (`WP_REST_Proxy`) — the one actually loaded
   (`seo-god.php` requires it and calls `WP_REST_Proxy::get_instance()`). It wraps WordPress's
   own `WP_REST_Posts_Controller` for `post`/`page`/`product`, so its responses get the full
   core REST treatment including any `register_rest_field()` additions.

`includes/sync/class-seo-god-api.php` (`SEO_God_API`) is **also** loaded and **also** registers
`/posts` and `/pages` GET/POST/PUT/DELETE routes under the same `seo-god/v1` namespace, using its
own `format_post()` (a different, third implementation, live but shadowed). Because
`SEO_God_API::get_instance()` runs before `WP_REST_Proxy::get_instance()` in `seo-god.php`'s
bootstrap (both hook `rest_api_init` at default priority), WordPress's route table effectively
serves `WP_REST_Proxy`'s registration for these paths — `SEO_God_API`'s versions of `get_posts`/
`get_pages`/etc. never actually execute for those two routes, even though the class is loaded
and would compile/run fine in isolation.

**Confirmed empirically** (not just inferred from hook order): the already-shipped
`stm_translations` field is registered via `register_rest_field('post', 'stm_translations', ...)`
in `class-wp-rest-proxy.php` and is known to work in production for the multilingual sync
feature. That field mechanism only reaches responses served by `WP_REST_Posts_Controller`
(i.e. `WP_REST_Proxy`'s routes) — `SEO_God_API::format_post()` has no field-injection hook at
all. If `SEO_God_API`'s routes were actually the ones being served, `stm_translations` could
never have worked. This is the evidence that resolved the ambiguity during
[[seo-god-faq-status-sync-869ecwc06-pr634-opened]].

**Practical implication for future edits**: to change what a `seo-god/v1/{posts,pages,product}`
GET response contains, add a `register_rest_field()` call in `class-wp-rest-proxy.php` (the
`stm_translations` block is the copy-paste template) — editing `format_post()` in
`class-seo-god-api.php` alone will compile and look correct but has **no effect** on what the
live route actually returns. When in doubt, or when the fix is user-facing/high-stakes, do both
(as this PR did) — it costs one extra line and removes the risk of guessing route precedence
wrong in a WordPress version where hook-registration order might differ.

Related: [[seo-god-faq-status-sync-869ecwc06-pr634-opened]]
