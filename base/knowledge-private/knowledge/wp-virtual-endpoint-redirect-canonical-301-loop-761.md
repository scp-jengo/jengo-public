---
title: A WP virtual-rewrite endpoint (llms.txt-style) 301-loops through redirect_canonical unless explicitly exempted
source: task 761 (JengoWork board 1, a client project.com), 2026-08-27
type: pattern
date_integrated: 2026-08-27
tags: [wordpress, rewrite-rule, redirect_canonical, llms-txt, plugin-editor, archived-repo, a client project]
relevance_to_jengo: closes a gap the theme-editor/plugin-editor archived-repo workaround doc explicitly flagged as unverified for this exact task
---

# WordPress's redirect_canonical() silently 301s a virtual query-var endpoint to a trailing-slash URL

## Core Claims
1. A plugin adding a virtual endpoint via `add_rewrite_rule('^llms\.txt$', 'index.php?my_var=1', 'top')`
   plus a `template_redirect` handler checking `get_query_var('my_var')` looks complete and passes
   `php -l`, but is NOT sufficient on a site whose permalink structure ends in a trailing slash.
   WordPress's own `redirect_canonical()` (hooked to `template_redirect` at the default priority,
   registered by WP core during early bootstrap - i.e. before any plugin's own `add_action('init', ...)`
   calls run) does not recognize the virtual query var as a "real" content type and treats the request
   like a mistyped permalink, issuing a 301 to `/llms.txt/` before the plugin's own `template_redirect`
   handler (registered later, same hook/priority, loses on registration order) ever executes. The
   result: `curl -sD - https://site/llms.txt` returns `301 Moved Permanently` with
   `x-redirect-by: WordPress`, and the plain-text content is never served - an AI answer engine (or any
   non-redirect-following client) sees an HTML redirect page, not the intended file.
2. **Fix:** add a `redirect_canonical` filter that returns `false` (suppressing the redirect entirely)
   whenever the plugin's own query var is set:
   ```php
   add_filter('redirect_canonical', ['My_Class', 'skip_canonical_redirect']);

   static function skip_canonical_redirect($redirect_url) {
       if ((int) get_query_var(self::QUERY_VAR) === 1) return false;
       return $redirect_url;
   }
   ```
   This is the same class of exemption WP core grants its own special endpoints (`robots.txt`,
   feeds) internally - a custom virtual endpoint has to grant itself the same exemption explicitly,
   nothing about `add_rewrite_rule`/`query_vars` does this automatically.
3. **This bug is invisible to every check EXCEPT a live HTTP round-trip.** `php -l`, reading the diff,
   and even a `curl -sI` that follows redirects (`-L`) all look fine - the redirect target
   (`/llms.txt/`) 404s or loops depending on rewrite state, but a quick glance can still miss it if the
   verification step doesn't specifically check the FIRST hop's status code. Always `curl -sD -` (no
   `-L`) and check for a bare `200` before trusting a virtual-endpoint fix, not `-L` + eyeball the
   final body.

## Architecture / Mechanism
- Hook order on `template_redirect` at the same default priority (10) is FIFO by `add_action()` call
  time. WP core's `redirect_canonical` is wired during `wp-includes/default-filters.php`, which loads
  before any plugin file - so even though a plugin's own handler is *also* on `template_redirect`
  at priority 10, core's callback always runs first and can `exit` (via `wp_redirect()`) before the
  plugin's handler is ever reached.
- The clean fix is NOT to try to win priority ordering (e.g. `add_action('template_redirect', ...,
  -1)` firing before core) - it's to neutralize `redirect_canonical()`'s decision from inside its own
  filter contract, which WP explicitly provides for this reason.

## Implications for Jengo
- Any future "serve a virtual root-level file" task (llms.txt, ads.txt, security.txt, a custom
  robots-adjacent file) on a WordPress site needs this `redirect_canonical` filter as a REQUIRED
  part of the implementation, not an edge case to catch in review - the naive rewrite-rule +
  template_redirect pattern (which mirrors how robots.txt/sitemap.xml LOOK like they work from the
  outside) is incomplete without it precisely because WP core has already special-cased those two
  endpoints internally; a new custom one has not been.
- Reinforces [[wp-admin-theme-editor-live-content-fix-bypasses-archived-repo-789]] /
  [[wp-admin-plugin-editor-live-code-fix-bypasses-archived-repo-740]]: this task (761) was the one
  those docs explicitly flagged as "worth revisiting whether the llms.txt fix could also ship via the
  Plugin Editor" - confirmed yes, using the same b2b-knowledge.php-inlining technique (this is now the
  THIRD class inlined into that one live file, after B2BK_Organization_Schema and B2BK_SEO).

## Connections to Existing Knowledge
- [[a client project-repos-archived-read-only-741]] - the underlying archived-repo block this task hit,
  and why the fix shipped via WP admin instead of a real PR.
- [[wp-admin-plugin-editor-live-code-fix-bypasses-archived-repo-740]] - the inlining technique reused
  here verbatim (same plugin identifier, same CodeMirror recipe).
