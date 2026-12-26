---
title: WordPress owner-write REST API review - language-map payload cast to "Array", self-publish bypass, route/ownership type confusion
source: JengoWork review session 2026-10-02 (a WordPress tourism-platform PR adding an owner edit mode)
type: pattern
date_integrated: 2026-10-02
tags: [code-review, wordpress, rest-api, ownership, approval-workflow, i18n]
relevance_to_jengo: Every "owner can edit X" task on a WordPress REST write layer tends to reuse the same handler class; the same three defect classes recur in sibling PRs unless checked explicitly.
---

# WordPress owner-write REST API review checklist

Reviewed an inline edit-mode PR that bundled a React edit panel on top of a PHP REST write class. Three defects survived a clean `vite build` and a PR body claiming "saves to API, toast shows". None needs a live WordPress to prove: load the real handler class under a ~60-line stub-WP PHP harness and feed it the exact JSON the React `save()` builds.

## 1. UI language-map payload vs scalar-only handler -> literal "Array"

- Client: the edit context stores translatable fields as `{ title: { nl: "..." } }` and always returns a language (falls back to a default), so even single-language sites send maps.
- Server: the handler does `sanitize_text_field( (string) $r->get_param('title') )`. The `(string)` cast on an array yields `"Array"` (PHP warning only) BEFORE the sanitizer runs; the sanitizer itself would have returned `''` for an array, the cast hides that. The same holds for content passed through `wp_kses_post((string)...)`.
- Result: an owner edit saves the literal text "Array" as title and content. The default-language value is never saved separately.
- Check: for every field the client marks translatable, trace the exact request shape to the handler's cast. Grep handlers for a bare `(string) $r->get_param(` - a string cast on request input is the tell. Fix shape: plain string for the default language, map only for other languages, 422 on non-string.

## 2. A `status` field accepted from the owner = approval bypass

`wp_update_post()` does not check capabilities; a REST handler that forwards a `status => publish|draft` parameter lets the owner publish their own record. When "approved" is represented by `post_status`, a "Publish" button that sends `status: publish` silently defeats the approval gate. Check: any owner-facing write route that forwards post_status must be limited to admins, or clamp to draft/pending for non-admins. Harness test: draft record + `status=publish` must not become `publish`.

## 3. Route id not type-checked; ownership check spans several post types

An ownership helper that returns true for several post types (organisation, location, offering, product, attachment) means a route `PUT /organizations/{id}` whose permission_callback only calls that helper also runs the organisation update on the owner's other post types. Attachment ids in image/gallery fields are likewise unchecked. Check: the permission_callback must also assert `get_post_type($id)` equals the route's entity type; media ids need an ownership check.

## Also seen (same PR)

- `sanitize_text_field` is not validation: invalid emails and `javascript:` URLs were stored; rendering `<a href={website}>` unescaped then yields a stored `javascript:` link. Validate with `is_email`, `esc_url_raw` plus an http/https allow-list; return a per-field 422 map.
- The client `save()` ignored non-OK responses (no message) although a Toast component existed - silent failure.
- `vite build` does not type-check; run `tsc -p tsconfig.json --noEmit` (check the tsconfig has `include`, otherwise the root-references no-op trap applies).
- Redirecting a role to a new page slug with no deploy step that creates the page = 404 for every owner after login.

## Verification recipe

Stub `WP_REST_Request` (ArrayAccess + get_param), `sanitize_text_field` (array -> ''), `wp_update_post`/`update_post_meta` into arrays, then `require` the real class file. The output of the harness runs is the evidence; takes minutes.

## Related

- review-child-id-not-scoped-to-parent-idor-562.md (same family: an ownership gate proves less than it looks)
- review-new-record-producer-json-shape-mismatches-consumer-contract-569 (client/server shape contract)
