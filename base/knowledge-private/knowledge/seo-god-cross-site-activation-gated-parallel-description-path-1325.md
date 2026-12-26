---
name: seo-god-cross-site-activation-gated-parallel-description-path-1325
description: A multi-site plugin's second raw-content-dump description path is gated by a per-site runtime condition (dedicated SEO plugin detected), not a settings toggle - looks inert on the one site you can check live, but is live-broken on every other deployment where the guard evaluates the other way.
metadata:
  type: project
---

Reviewing task 1325 / PR #825 (seo-god plugin, example.com WebPage JSON-LD schema
description raw-content-dump fix - sibling of task 1322's theme-level meta-description fix),
found the identical bug class (`wp_strip_all_tags($post->post_content)` + `mb_substr(...,0,160)`,
no entity decoding, no form/script stripping) still unfixed in a second file in the SAME plugin:
`class-meta-tags.php`'s `inject_meta_description()` and `get_description()`
(shared by `get_social_description()` for Open Graph/Twitter Card tags).

This is a variant of the existing PARALLEL-IMPLEMENTATION-PATH-UNGATED / DUAL-SYSTEM-SETTINGS-
TOGGLE-ORPHANED review checks, but the gating mechanism is different from both: it's neither an
unconditionally-open second endpoint nor an admin-configurable toggle. It's
`is_dedicated_seo_plugin_active()` - `function_exists('aioseo') || defined('WPSEO_VERSION') || ...`
- a runtime environment check that varies PER DEPLOYED SITE, not per code path. On
example.com specifically, live curl confirmed meta description/og:description/
twitter:description are all currently clean - not because this bug is fixed, but because the
theme's own already-fixed `mdj_extract_clean_description()` (task 1322) is winning that race for
an unrelated reason (AIOSEO's continued detection, or a site-specific option override - not fully
root-caused, and not necessary to root-cause to conclude the plugin-level bug is real). Since this
is explicitly a multi-site plugin (confirmed by the PR's own body: "ported here since a
multi-site plugin can't depend on a theme-specific function"), any OTHER client site with
no dedicated SEO plugin installed - the plugin's own default/primary use case - can be exposed
in three tags at once (meta description, og:description, twitter:description), not just one.

Lesson: when a "is this bug live" check depends on a cross-cutting runtime feature-detection
gate rather than a simple settings flag, verifying "not live on the one site I can curl" is not
sufficient to close the finding - the gate's OTHER branch is real production exposure on a
different, unverifiable-from-here deployment. Filed as a separate task (1328) rather than folding
into 1325's PR, since it's a different file/class with its own fix surface (and ideally should
extract a single shared `extract_clean_description()` helper instead of a third copy-paste - the
theme now has one, the schema injector now has a near-identical duplicate).

See also: [[a client-platform-dual-system-settings-toggle-orphaned]] (settings-toggle variant),
the review checklist's PARALLEL-IMPLEMENTATION-PATH-UNGATED CHECK section (a client-platform
report-controller variant) and its 2026-09-02 seo-god IWebsiteConnector update (same plugin
repo, same "grep every implementation of the shared interface/pattern" lesson).
