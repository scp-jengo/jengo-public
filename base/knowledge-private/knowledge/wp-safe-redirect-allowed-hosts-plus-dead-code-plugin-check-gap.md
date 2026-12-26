---
title: wp_safe_redirect() + allowed_redirect_hosts pattern, and Plugin Check flags dead code identically to live code
source: task 869efjugn (seo-god WordPress plugin), PR #653
type: pattern
date_integrated: 2026-08-08
tags: [wordpress, security, open-redirect, plugin-check, dead-code]
relevance_to_jengo: recurring WP-plugin security-cleanup task class (this repo alone has 6+ sibling ClickUp tasks: 869efjug6/b/h/n/x, 869efjuh5) — this is the pattern for the open-redirect variant, and the dead-code gap generalizes to any Plugin Check DoD.
---

# wp_safe_redirect() + allowed_redirect_hosts, and the dead-code verification gap

## Core Claims

1. `wp_redirect()` → `wp_safe_redirect()` is a pure drop-in rename for same-site redirects (`admin_url()`, `home_url()`, relative paths) — no other change needed, `exit;` requirements are usually already satisfied by existing code.
2. For the one case that legitimately redirects to a different host (a SaaS platform's own dashboard/app), `wp_safe_redirect()` silently downgrades to its `$default` (usually `wp_login_url()`/`admin_url()`) unless that host is added via the `allowed_redirect_hosts` filter — there is no error, no warning, just a wrong destination.
3. Plugin Check's static SafeRedirect rule flags `wp_redirect(` textually, regardless of whether the surrounding method is ever actually called at runtime. A "Done when: Plugin Check reports no warnings" DoD can be satisfied while the method itself is dead code.

## Key Concepts

- **`allowed_redirect_hosts` filter**: WordPress core filter consulted by `wp_validate_redirect()` (which `wp_safe_redirect()` calls internally). Default allow-list is the current site's own home/site URL host. Any other host must be added explicitly, per-request, via `add_filter('allowed_redirect_hosts', fn($hosts) => [...$hosts, 'other-host.com'])`.
- **Host source of truth**: don't hardcode the SaaS platform's host as a string literal — read it from the same WP option the plugin already uses to build the redirect URL (e.g. `get_option('seo_god_app_url')`), so the filter and the redirect target can never drift apart even if the plugin is white-labeled or pointed at a different backend later.
- **Dead-code-vs-Plugin-Check gap**: a method whose `add_action(...)` hook registration is commented out is fully invisible at runtime but fully visible to a static analyzer. The task's own "Test:" instructions (e.g. "walk through all redirect flows") can be structurally impossible to satisfy for the dead branch — that's not an agent failure, it's a fact to surface, not silently skip past.

## Architecture / Mechanism

```php
// In the constructor, register once:
add_filter('allowed_redirect_hosts', array($this, 'allow_platform_redirect_hosts'));

public function allow_platform_redirect_hosts($hosts) {
    foreach (array(get_option('platform_app_url', ''), get_option('platform_api_url', '')) as $url) {
        $host = wp_parse_url((string) $url, PHP_URL_HOST);
        if (!empty($host)) { $hosts[] = $host; }
    }
    return $hosts;
}
```
Then every `wp_redirect($x); exit;` in the file becomes `wp_safe_redirect($x); exit;` unchanged otherwise.

## Implications for Jengo

- When a task says "N calls need wp_safe_redirect()", grep the exact call sites first and check what each argument actually is — `admin_url()`/`home_url()` sites need zero extra work; only literal external-URL arguments need the filter.
- Before implementing, `git log`/comment-grep the calling method's own hook registration (`add_action(...)`) to check reachability. If commented out or absent, the fix is still correct to make (static tooling doesn't care), but say so explicitly in the PR/ClickUp comment rather than implying full behavioral verification happened — this is a `feedback`-vs-`review` honesty call, not a blocker.
- For behavioral verification without a live WP environment: mirror the redirect logic (real `wp_validate_redirect()` semantics: exact host match against home_url + allowed_redirect_hosts filter results, case-insensitive) in a standalone PHP test script, per the established `tests/test-<taskid>-*.php` convention in this repo (see `test-869efjugh-wp-unslash.php`) — assert a legit host passes through unchanged AND an attacker host is rejected, not just that the function name changed.

## Connections to Existing Knowledge

- General pattern of "static analyzer clean ≠ behaviorally verified" — same family as the merged-PR-grep-verification-misses-wrong-test-assertions insight (grep/lint passing is necessary, not sufficient).

## Actionable Takeaways

- Reuse this exact filter pattern for any future SafeRedirect-class Plugin Check task in a plugin that talks to an external platform.
- Always state reachability findings (dead vs. live code paths) plainly in the PR body's test plan — don't let a clean static-tool pass imply a live walkthrough happened.
