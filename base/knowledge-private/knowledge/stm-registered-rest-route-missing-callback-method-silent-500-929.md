---
title: WordPress REST routes can be registered with a callback method that was never actually defined — silent 500 on every call, invisible until tested
source: JengoWork task 929 (board 1, example.com AI-SEO — English-only site, no hreflang)
type: discovery
date_integrated: 2026-08-29
tags: [wordpress, rest-api, simple-translation-manager, seo-god, surgical-patch, vendored-plugin, i18n, content-fabrication]
relevance_to_jengo: extends the existing "surgical patch / vendored-plugin-drift" family with a new failure signature — a route array and its class's actual defined methods can silently diverge — and confirms a safe default for i18n content tasks (reuse existing native content over authoring new copy)
---

# WordPress REST routes registered against a never-defined callback method

## Core Claims

1. `register_rest_route($ns, $path, ['callback' => [__CLASS__, 'method_name'], ...])` succeeds
   unconditionally at registration time (`rest_api_init`) even when `method_name` is never
   actually defined on the class. WordPress only discovers the gap when a request actually
   dispatches to that route — `WP_REST_Server::dispatch()` calls `is_callable($callback)`,
   finds it false, and returns a generic `{"code":"rest_invalid_handler","message":"The handler
   for the route is invalid.","data":{"status":500}}`. There is no admin notice, no PHP warning
   at plugin load, nothing in `wp-content/debug.log` — the site is otherwise fully healthy.
2. This is the exact shape a "surgical patch, not full version bump" deployment (the pattern
   already established for example.com on task 278 — see
   [[seo-god-stm-multilingual-278-vault-misfile-and-two-stale-plugins]]) can silently produce:
   copying an updated `register_routes()` method forward without also copying every method it
   now references leaves dead route registrations pointing at methods that simply aren't there.
   Confirmed live on example.com's deployed Simple Translation Manager
   (`1.0.0+seogod278`): `get_post_translations`/`save_post_translation`/`update_string`/
   `delete_string`/`get_translations`/`update_translation`/`auto_translate` were all registered
   in `register_routes()` but had zero matching `public static function` definitions anywhere
   in the file — a snapshot mismatch that had nothing to do with task 278's own patch.
3. `class-hreflang.php` (STM's `wp_head`-hooked hreflang `<link rel="alternate">` injector) was
   entirely ABSENT from the live deployment — not broken, just never shipped there, even though
   it's been in the canonical `owner/simple-translation-manager` repo for a while. The
   live main plugin file also used an OLDER architecture for `/nl/`-prefixed URLs (a
   `template_redirect`-based 301 to `?lang=nl` + session/cookie, not the canonical repo's real
   `rewrite_rules_array` filter) — but the newer `Hreflang` class's URL-building logic (`/{lang}/
   {path}`) is compatible with BOTH schemes, so it could be added without touching the
   redirect-based routing at all. Two independent staleness axes (missing file, older routing
   mechanism) turned out not to require reconciling with each other for this fix.

## Key Concepts

- **Registered-but-undefined callback**: a `register_rest_route()` call is inert config, not a
  proof the method exists. Diffing `register_routes()`'s callback array against the file's own
  `grep -n "public static function "` list is a one-command way to catch this class of drift —
  cheaper than probing every route live.
- **Version-string-as-patch-ledger**: this site's convention of suffixing `STM_VERSION`/the
  plugin header (`1.0.0+seogod278`, now `+hreflang929`) with each surgical patch's task ID is a
  lightweight audit trail future sessions can grep for before assuming a "1.0.0" label means
  genuinely stock 1.0.0 behavior.

## Implications for Jengo

- Before trusting ANY WP REST endpoint's absence-of-error as proof it works, actually call it
  once (even a GET with an existing ID) rather than assuming "it's in the canonical repo, so the
  registered route call site is fine." A byte-identical `class-database.php`/`class-settings.php`
  diff against canonical does NOT imply `class-api.php`'s registered-vs-defined methods are also
  in sync — check that file specifically, and independently, every time.
- When a surgical patch already requires touching a class file for one reason (here: adding
  `Hreflang::init()`), that's also the moment to diff that neighborhood of `register_routes()`
  against defined methods — the incremental cost of fixing an adjacent silent-500 is near zero
  once you're already validating PHP syntax and re-deploying via FTP.
- **Content-fabrication boundary refinement**: for an i18n/translation task, prefer REUSING a
  site's own already-existing native-language content (found via a normal page listing, e.g.
  `/wp-json/wp/v2/pages`) over authoring brand-new copy, wherever an equivalent page already
  exists. This example.com site had an independently-authored Dutch biography page
  (`biografie-the owner-de-jong`) that had simply never been linked into STM's
  `stm_post_translations` table for the matching English post — reusing it entirely avoided any
  translation-quality/tone risk for that page. Only the one page with no existing Dutch
  counterpart (a service/coaching page) needed a genuine new translation, and it was scoped
  narrowly: faithful translation of existing approved English copy, preserving every link and
  factual claim, adding nothing new — a materially lower risk than the testimonial-fabrication
  class flagged in [[cross-board-audit-batch-sibling-feature-task-plus-fabricated-testimonial-risk-925-931]].

## Connections to Existing Knowledge

- [[seo-god-stm-multilingual-278-vault-misfile-and-two-stale-plugins]] — same site, same
  surgical-patch convention, established the vault credential + version-suffix pattern this
  task extended.
- [[seo-god-plugin-vendored-copy-diverged-fix-landed-in-wrong-repo-661]] /
  [[simple-translation-manager-canonical-repo-vs-vendored-copies]] — the broader
  canonical-vs-deployed drift family; this is a narrower, file-internal variant (registered
  route vs. defined method) rather than the whole-file/whole-plugin drift those documents cover.
- [[cross-board-audit-batch-sibling-feature-task-plus-fabricated-testimonial-risk-925-931]] —
  the fabrication-risk boundary this task's content choices stayed inside of.

## Actionable Takeaways

- On any future STM/SEO-God-plugin live-deployment task: `grep -n "'callback' => \[__CLASS__"`
  vs. `grep -n "public static function "` in the target `class-api.php` (or equivalent) BEFORE
  relying on any REST endpoint that touches the feature under test — a 500 from
  `rest_invalid_handler` on a route that "should" exist per the canonical repo is this bug, not
  a permissions or auth problem.
- When a task needs new-language content for an existing page, check the site's own page list
  for an already-authored native-language counterpart before drafting a translation from
  scratch — reusing real existing content is both lower-risk and lower-effort than writing new
  copy, even when that copy would be faithful to established facts.
