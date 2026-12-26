---
title: WordPress plugin dual-auth — custom routes vs. wp/v2 core routes need different headers, sent together
source: ClickUp 869eedgx2 (a client Insights, a client-platform), PR #842
type: pattern
date_integrated: 2026-08-06
tags: [wordpress, rest-api, authentication, http-client, a client-platform]
relevance_to_jengo: recurring integration shape (a .NET/Node service pushing to a WordPress site via both a custom plugin route AND WordPress core's own wp/v2 routes) — the auth mistake here is easy to reintroduce anywhere a single HTTP client mixes plugin-custom and WP-core endpoints
---

# WordPress plugin dual-auth: custom routes vs. wp/v2 core routes need different headers, sent together

## Core Claims

1. A WordPress site that exposes both a plugin's own custom REST routes (`namespace/v1/...`) and WordPress core's standard `wp/v2/...` routes has TWO independent auth systems, not one — a single "API key" concept does not cover both.
2. Plugin-custom routes typically check whatever the plugin author wired into `permission_callback` — often a shared-secret header like `X-API-Key` read straight from `$_SERVER`.
3. Core `wp/v2` routes (posts, terms/taxonomies, media) use WordPress core's own permission system (capabilities, cookie auth, or HTTP Basic via Application Passwords) — a custom header is invisible to them; they see an unauthenticated request and reject it as anonymous (401), even with a perfectly valid `X-API-Key`.
4. Reads on public taxonomies/post types often work through this exact same broken client because GET routes with `permission_callback: __return_true` (or public visibility) don't require any auth at all — this masks the auth bug for a long time, since only writes fail.
5. The fix is additive, not either/or: send BOTH the custom header AND HTTP Basic (Application Password) on every request. Neither route family inspects the other's header, so there's no conflict — an `if (apiKey) ... else if (basicAuth) ...` mutual-exclusion is the actual bug, not a design need.

## Key Concepts

- **Custom plugin route**: a REST route the plugin itself registers (`register_rest_route('myplugin/v1', ...)`), with its own `permission_callback` — commonly a shared-secret header check.
- **WP core route**: `wp/v2/...` — WordPress's own built-in REST API for posts, taxonomies, media, users. Its permission callbacks are WordPress core code, unaware of any plugin's custom auth scheme.
- **Application Password**: WordPress core feature (5.6+) letting a real WP user generate a per-application password, sent as `Authorization: Basic base64(username:app_password)`. This is what authenticates `wp/v2` writes as that user, subject to their capabilities.

## Key Relations

- Custom route auth (X-API-Key) is-checked-by ⟶ the plugin's own PHP, not WP core.
- Core route auth (Basic/cookie) is-checked-by ⟶ WordPress core's REST permission system, not the plugin.
- A single HTTP client hitting both route families needs-both ⟶ headers sent unconditionally whenever configured, not selected by an if/else on which credential happens to be set.
- Public GET routes masking-broken-write-auth ⟶ is why "reads work, writes silently fail" is the reported symptom, not "everything is down."

## Architecture / Mechanism

In the confirmed case (`WordPressApiClient.ConfigureAuth`, a client-platform):
```csharp
if (!string.IsNullOrEmpty(config.ApiKey))
    _httpClient.DefaultRequestHeaders.Add("X-API-Key", config.ApiKey);
else if (!string.IsNullOrEmpty(config.Username) && !string.IsNullOrEmpty(config.ApplicationPassword))
    _httpClient.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Basic", credentials);
```
Once `ApiKey` was set (the "preferred" branch, per its own comment), Basic Auth was never sent again — silently breaking every `DeleteTermAsync`/`CreateTermAsync`/`UpdateTermAsync` call (`wp/v2/{taxonomy}/{id}`), while `SyncCategoryAsync`/`DeactivateCategoryAsync` (custom `a client-insights/v1/sync/*` routes, X-API-Key-checked) kept working — so only some of the site's "push to WordPress" actions failed, and the ones backed by public GETs (the read/compare view) looked completely fine, delaying diagnosis.

Fix: set both headers whenever both credentials are configured — remove the `else`.

## Implications for Jengo

- When diagnosing "some WordPress sync actions silently fail, others work, reads are fine" on ANY project with a custom WP plugin + core REST usage, check the auth-header wiring for exactly this either/or bug before looking anywhere else — it's cheap to grep (`ConfigureAuth`-style method, one `if/else if` on two credential types) and explains the exact symptom shape (partial write failure, full read success).
- When writing or reviewing this class of dual-route HTTP client, treat "one auth branch excludes another" as a smell whenever the two routes it's meant to cover are provably different route families (a plugin's own vs. platform-core).
- Structural insight, not tool-specific: this generalizes beyond WordPress to any product exposing both custom-plugin API routes and a platform's own built-in REST layer (Shopify apps + Admin API, WooCommerce custom endpoints + wp/v2, etc.) — the same dual-header-additive fix applies.

## Connections to Existing Knowledge

- [[aspnetcore-class-plus-method-authorize-attributes-and-not-or]] — a different "auth is AND, not OR" family of bug (ASP.NET Core class+method `[Authorize]`), same root shape: developer assumed one gate replaces another instead of composing.
- a client WordPress sync code path also touched by `a client-undo-in-wp-869eduvat-deployed-and-verified.md` and `a client-translation-revert-869eed1d8-refined.md` — same `WordPressApiClient`/sync surface, worth checking this fix's interaction if either resurfaces.

## Actionable Takeaways

- Grep any `ConfigureAuth`/`SetupAuth`-style method for `else if` between two DIFFERENT credential types before trusting it — additive is almost always correct when the two credentials protect two different route families.
- When a task's technical notes already state a root cause with file:line precision and "confirmed live", trust it and verify via a targeted unit test (assert both headers present on the outgoing `HttpRequestMessage`) rather than re-deriving the diagnosis from scratch or requiring a live write against production WordPress to prove the fix.
