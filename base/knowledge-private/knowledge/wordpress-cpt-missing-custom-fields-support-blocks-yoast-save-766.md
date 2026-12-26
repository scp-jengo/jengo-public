---
title: WordPress CPT without 'custom-fields' support blocks Yoast SEO meta save via REST AND classic admin form
source: JengoWork task 766 (a client project.com, board 1)
type: discovery
date_integrated: 2026-08-26
tags: [wordpress, yoast-seo, custom-post-type, rest-api, github-access-gap]
relevance_to_jengo: recurring task class (fill in per-post SEO fields on a WP CPT) that looks purely content-editable but can be silently blocked at the code layer with no error surfaced anywhere
---

# WordPress CPT without 'custom-fields' support blocks Yoast SEO meta save

## Core Claims

1. A WordPress custom post type registered without `'custom-fields'` in its `supports` array cannot have any postmeta (including Yoast's `_yoast_wpseo_metadesc`) written through the REST API's generic `meta` field — WordPress core only registers that field on a post type's REST schema when `post_type_supports($type, 'custom-fields')` is true. Confirmed empirically: `meta` was `null` (not even an empty object) on `GET /wp-json/wp/v2/{cpt}/{id}?context=edit` for the affected type, versus a populated dict for the site's regular `post` type.
2. The SAME gap ALSO blocks Yoast's classic wp-admin metabox save path (`WPSEO_Metabox`/its v28 successor hooked to `save_post`), even when posting a fully-formed, correctly-nonced classic edit form directly to `/wp-admin/post.php?action=editpost` (bypassing the block editor's own React state entirely). The save silently no-ops — no error, no `wp_die`, normal "Post updated" redirect — while title/content/excerpt round-trip unchanged.
3. This is silent both ways: a raw REST `POST` with an unregistered `meta` key returns HTTP 200 and does not persist; a classic form POST with a correct nonce and correct field name also returns success and does not persist. There is no error signal anywhere in either path — the only way to detect the gap is a read-back.
4. A plugin that manages OTHER post types via the Custom Post Type UI (CPT UI) admin GUI does not necessarily manage every registered CPT that way — CPT UI's "Add/Edit Post Types" screen for a type it does NOT own renders a completely blank "Add New" form (all fields empty, including the slug) rather than an error. Blindly submitting that blank form would very likely have overwritten/duplicated the post type's real registration. Always verify the slug/labels pre-populate before trusting a CPT UI edit screen reflects a real existing type.
5. Presence/absence of specific fields in a post type's public REST schema is a reliable, no-auth way to infer its `supports` array empirically: `title`/`content`/`excerpt`/`featured_media` appearing in the object confirms `title`/`editor`/`excerpt`/`thumbnail` support; their absence (or `meta: null`) confirms the corresponding support is missing — useful when the plugin source isn't available to read directly.

## Key Concepts

- **`register_meta` REST gating** — WordPress's `WP_REST_Posts_Controller` only adds the `meta` field to a post type's REST schema conditioned on `'custom-fields'` support. This is independent of whether Yoast (or any other plugin) has separately called `register_meta()` for that key/subtype — if the post type itself lacks `custom-fields`, the whole `meta` object is absent from the schema, so no meta key can round-trip via REST regardless of what any plugin registered.
- **Yoast classic metabox nonce fields** (still rendered even on a block-editor screen, for compatibility) — `yoast_free_metabox_nonce` (action `yoast_free_metabox`), `yoast_wpseo_metadesc`, `yoast_wpseo_schema_page_type` (data-default `WebPage`, the per-post Article/WebPage schema override), `_wpnonce` (post-edit nonce), `post_ID`, `post_type`, `original_post_status`. These can be scraped straight from `GET /wp-admin/post.php?post={id}&action=edit` (needs an authenticated session) and resubmitted as a classic `application/x-www-form-urlencoded` POST to `/wp-admin/post.php` to test the save path without touching a browser.

## Architecture / Mechanism

Live diagnostic sequence used (all via plain `urllib`/curl, cookie-jar auth from a scripted `wp-login.php` POST — no browser needed for the write test, Playwright only used afterward to double-check a CPT UI screen render):

1. `GET /wp-json/wp/v2/types` (no auth) → enumerate registered post types + `rest_base`, to find the CPTs actually backing the URL pattern under test (here: `b2bk_topic`, `b2bk_topic_page`, `b2bk_detail`, `b2bk_evidence`, discovered via the site's own `b2b-knowledge/v1` REST namespace name).
2. `GET /wp-json/wp/v2/{cpt}/{id}?context=edit` (authenticated) → back up `title.raw`/`content.raw`/`excerpt.raw` before touching anything.
3. Attempt REST `POST` with `{"meta": {"_yoast_wpseo_metadesc": "..."}}` → 200, but read-back shows `meta: null`, unchanged `yoast_head_json.description` → proves REST path blocked.
4. `GET /wp-admin/post.php?post={id}&action=edit` → scrape `_wpnonce`, `yoast_free_metabox_nonce`, `post_ID`, `post_type`, `original_post_status` via regex.
5. POST the classic form to `/wp-admin/post.php` with those nonces + the REST-fetched title/content/excerpt (verbatim, to avoid `edit_post()` treating a missing field as "clear it") + the new `yoast_wpseo_metadesc` value → 200, redirects to `...&message=4` (WP's normal "Post updated").
6. Read back again → title/content/excerpt byte-identical to the step-2 backup (no data loss), but `yoast_wpseo_metadesc` still empty on a fresh edit-page scrape and `yoast_head_json.description` still absent → proves the classic path is ALSO blocked, by the same root cause, not a nonce/mechanics mistake.

## Implications for Jengo

- On any "fill in SEO fields on these pages" task, before assuming it's pure content work reachable via wp-admin credentials, do a cheap REST probe (`context=edit` on one representative post of the affected type) and check whether `meta` is even present in the response. If it's `null`/absent, the fix is a one-line code change (add `'custom-fields'` to the CPT's `supports` array, ideally paired with a `wpseo_metadesc` fallback filter so it's not just enabling further manual edits) — not a per-post content task, and definitely not fixable by 100+ individual browser-driven edits.
- Never blindly submit an admin GUI settings form (CPT UI or otherwise) to "fix" a post type registration without first confirming the form actually loaded the REAL current values — a plugin's admin screen can silently render a blank "new" form for a type it doesn't manage, and submitting that risks corrupting/duplicating the registration.
- The classic-form-POST technique (steps 4-6 above) is a safe, non-destructive way to test whether a WP save path is blocked at the code layer vs. just untried — it round-trips content with zero risk as long as title/content/excerpt are resubmitted verbatim from a fresh `context=edit` fetch first.

## Connections to Existing Knowledge

- Same shape as the previously-logged Hazina GitHub PR-creation-blocked pattern (repo exists, none of Jengo's 3 GitHub accounts — <ambient-account>, owner, <ci-account> — are collaborators; confirmed 401/"repository not found" over both HTTPS token auth and SSH key auth). This task (766) hit the identical access gap on all 3 of the client's repos, which is why the code-level fix for this exact bug couldn't ship as a PR this session — it needed to be routed to `needs input` for a human to grant collaborator access or provide server credentials.

## Actionable Takeaways

- Add a REST `meta`-presence probe as a first move on any "fill in per-post metadata at scale" task, before estimating effort as "N posts to manually edit."
- When a WordPress task's real fix is a CPT registration change and there's no GitHub/server access, don't attempt to work around it via an admin GUI plugin (CPT UI, etc.) unless you've confirmed that GUI actually manages the specific post type in question.
