---
title: "Two definitions of one Person @id (homepage Person vs Article.author) stay latent until the live hand-patched plugin catches up"
source: "JengoWork task 5697 (board 1), BACKLOG refinement, 2026-10-17"
type: "discovery"
date_integrated: "2026-10-17"
tags: [wordpress, example.com, seo-god, json-ld, person-schema, article-author, deploy-ordering, refinement]
relevance_to_jengo: "Schema follow-ups to task 4133: the contradiction is real in code but invisible on the live site until the current plugin file is patched in, so deploy order matters more than the fix."
---

# Article.author re-defines #person with the raw settings

## Core claims

1. After task 4133 (seo-god #902 + theme #23, both merged to develop 2026-10-17) the theme reshapes
   the standalone Person through `seo_god_person_schema` (jobTitle "AI Implementation Consultant",
   a client project as `affiliation`). `get_article_schema()` (task 1601) builds its own author node
   for the configured owner (@id `#person`, jobTitle and worksFor straight from the plugin
   settings) and never calls that filter. Two definitions of one @id with different jobTitle.
2. The clash is LATENT on the live site: a read-only fetch of example.com showed the old
   hand-patched plugin (Person without @id, Article.author = name + archive url only, no @id or
   jobTitle). So it only goes live when the current plugin file is patched in. The fix must ride
   in the same plugin deploy as #902, not after it.
3. Chosen design (b'): build the owner's Article.author from `get_person_schema()` (which applies
   the filter) instead of applying the filter to the partial author node, because the partial node
   has no specialties, so `knowsAbout` would shrink to the theme's 3 additions only.
   Option (a), changing the plugin settings, is wp-admin only, changes the visible
   `[seo_god_person_bio]` text and keeps worksFor vs affiliation different.
4. The theme harness `tests/test-schema-identity.php` already supports a `post` view
   (`$GLOBALS['_view'] = 'post'`, Part C needs `SEO_GOD_PLUGIN_DIR`), so the machine check is a new
   Part C case, not a new harness.

## Gotchas

- `gh` default token and `GH_TOKEN` from the vault lookup both returned 401 here; PR state
  was inferred from `git branch -r --contains <sha>` on a fresh `origin/develop` fetch instead.
- The local `jengo-knowledge-private` clone is 633 ahead / 1271 behind with uncommitted edits and
  conflict markers in `logs/reflection.log.md`; wrap-up was pushed from a scratch clone.

## Cross-links

[[ownernl-person-jsonld-4133-two-emitters-plugin-owns-person-and-website-theme-owns-professionalservice]],
[[seo-god-person-schema-single-source-of-truth-728]],
[[ownernl-4166-biography-blocked-on-4133-person-id-pr22-rebuild2026-base-drops-develop-fields]]
