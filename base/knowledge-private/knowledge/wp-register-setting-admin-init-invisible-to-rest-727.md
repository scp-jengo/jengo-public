---
title: A WordPress register_setting() hooked on admin_init is invisible to /wp/v2/settings, even with show_in_rest — plus a live-deploy pattern for removing one system without exposing the next
source: JengoWork task 727 (board 1), TODO implementation session, 2026-08-27
type: discovery
date_integrated: 2026-08-27
tags: [wordpress, rest-api, register_setting, seo-god, meta-tags, opengraph, deploy-drift, example.com]
relevance_to_jengo: seo-god is the owner's own product; this bug class (a plugin's own settings silently unreachable via REST) will recur on any WordPress plugin whose settings page was written admin-first and later needs remote/headless control
---

# register_setting() on admin_init never reaches /wp/v2/settings

## Core Claims

1. Adding `show_in_rest => true` to a `register_setting()` call is NOT sufficient to make that
   setting appear in `GET/PUT /wp-json/wp/v2/settings`. WordPress core's REST Settings Controller
   only sees settings that have actually been *registered* (the `register_setting()` call has
   executed) by the time the REST request is dispatched. A setting registered inside a function
   hooked to `admin_init` never gets there — `admin_init` fires only when WordPress is loading a
   `wp-admin/*` page; it does not fire during a REST API request (REST requests go through the
   normal front-controller `index.php`, not the admin bootstrap). The fix is to hook the
   `register_setting()` call on `init` instead — `init` fires in every request context (front-end,
   admin, REST, cron) — while anything that's genuinely admin-UI-only (`add_action('admin_menu', ...)`)
   can stay wherever it already was, since `admin_menu` itself only ever fires inside `wp-admin`
   regardless of when the enclosing class is instantiated.
2. A class instantiated only `if (is_admin())` (a common pattern for an "_Admin"-named settings
   class) compounds the same bug at a different level: even if you fix the internal hook to
   `init`, the whole class — and therefore that `add_action('init', ...)` call itself — never runs
   during a REST request unless the `is_admin()` gate around instantiation is also removed (or an
   equivalent always-on instantiation path is added). Both fixes are needed together.
3. Removing a system in a symptom (here: deactivating AIOSEO because the owner said "the aioseo
   plugin can be removed, we're rebuilding the site anyways") does not automatically resolve a
   3-way tag conflict down to 1 — it resolves it down to however many OTHER systems still emit the
   same tags unconditionally. This plugin's own `SEO_God_Meta_Tags` only deferred when a dedicated
   SEO plugin (AIOSEO/Yoast/Rank Math/...) was *detected active*; once AIOSEO was deactivated, that
   detection would have gone false and the plugin's own generic output would have resumed clashing
   with the theme's hardcoded, correct block — the conflict just moves, it doesn't disappear. The
   fix needed an INDEPENDENT off-switch (a per-feature site setting), not a bigger detection list.
4. A "surgical single-file deploy" to a live, credential-reachable-but-drifted WordPress site (per
   the earlier `seo-god-stm-multilingual-278` pattern) must diff EVERY file being touched against
   the live copy before uploading, not just the one file the task is nominally about. Doing so on
   `class-optimizer-admin.php` here surfaced that the LIVE file already has a whole Person Schema
   admin UI (task 764) with option keys (`seo_god_optimizer_person_name`, etc.) that do not exist
   ANYWHERE in current `develop` — a real, separate deploy-drift that a wholesale file replace would
   have silently deleted. Patching in-place (editing the downloaded live file directly, uploading
   that) instead of pushing the branch's version preserved it.

## Key Concepts

- **REST settings visibility requires the setting to be registered by REST-dispatch time, not just
  declared `show_in_rest`.** The two are independent conditions that both have to hold.
- **`admin_init` vs `init`:** `admin_init` = "a wp-admin page is loading, right before it renders."
  `init` = "WordPress has finished loading, on every single request type." Settings registration
  belongs on `init` as a general rule whenever there's any chance the setting needs to be REST- or
  front-end-visible; `admin_init` is correct only for things that must run once per admin pageload
  specifically (nonce checks tied to a specific admin form submission, for example).
- **Symptom-removal vs root-cause-removal:** removing ONE of N systems emitting the same
  conflicting output reduces the conflict by one, not to zero — always check what's left after the
  removal, not just what's gone.

## Key Relations

- Builds on `seo-god-stm-multilingual-278-vault-misfile-and-two-stale-plugins.md` (surgical
  single-file live patch technique, same host/plugin) and
  `ownernl-triple-seo-plugin-tag-conflict-727.md` (this task's own round-1 diagnosis: 3
  independent tag sources, not 2).
- Same deploy-drift class as `jengoagi-deploy-drift-gap.md` — code live on a server that doesn't
  match what's in the git history for that server, just discovered on a WordPress plugin instead
  of a .NET service.

## Implications for Jengo

- Before adding `show_in_rest` to any existing WordPress `register_setting()` call to make it
  remotely controllable, check what hook it's currently registered on — `grep -n "register_setting\|add_action.*register"`
  the file, don't assume `admin_init` is harmless just because it's the common WordPress-Codebase-
  example default.
- When a human says "just remove system X" to resolve a conflict between X, Y, and Z, verify Y and
  Z don't ALSO need to be reconciled with each other once X is gone — a 3-way conflict resolved by
  removing one party is a 2-way conflict, not a solved one, unless the remaining two already agree.
- When patching a live file that's already known to have drifted from develop (per the STM
  precedent), diff the WHOLE file being touched, not just search for the one function the task
  cares about — a wholesale replace can silently delete unrelated already-shipped functionality
  that never made it back into git history.

## Connections to Existing Knowledge

- `seo-god-stm-multilingual-278-vault-misfile-and-two-stale-plugins.md`
- `ownernl-triple-seo-plugin-tag-conflict-727.md`
- `jengoagi-deploy-drift-gap.md`

## Actionable Takeaways

- example.com's live `class-optimizer-admin.php` has a Person Schema admin UI (option prefix
  `seo_god_optimizer_person_*`) that does not exist on `develop` at all — flagged in PR #705's body
  as a follow-up, not fixed there. A future task should either find where task 764's actual PR
  landed (if anywhere) and reconcile, or treat the live file as the source of truth and port it
  back into develop.
- General lesson: one-off maintenance PHP scripts left in a webroot after a session are an attack-surface risk;
  follow the "self-deleting temporary script" convention and sweep for leftovers after any live-patch session.
