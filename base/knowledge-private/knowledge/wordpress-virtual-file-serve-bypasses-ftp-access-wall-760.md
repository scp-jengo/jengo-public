---
title: Serving a virtual root-level file via WordPress rewrite rules bypasses an FTP/wp-admin access wall
source: JengoWork task 760 (example.com — add llms.txt), owner/seo-god PR #715
type: pattern
date_integrated: 2026-08-26
tags: [wordpress, deployment, access-wall, seo-god, llms-txt, rewrite-rules]
relevance_to_jengo: recurring class of task — "add a static file at the site root" on a WP site Jengo cannot FTP/wp-admin into
---

# Serving a virtual root-level file via WordPress rewrite rules bypasses an FTP/wp-admin access wall

## Core Claims
1. A task that asks to "add a static file at the site root" (llms.txt, security.txt, humans.txt,
   ads.txt, ...) on a WordPress site does not actually require filesystem/FTP access if the site
   already runs a plugin Jengo controls the source of — WordPress core itself never places a
   physical `robots.txt` file; it intercepts the request and generates the response dynamically.
   The same mechanism generalizes to any root-level virtual file.
2. **CORRECTED 2026-08-26 (review session, same day):** the "no FTP/DirectAdmin credential for
   the site's host" premise this doc was written on was FALSE. The FTP credential and the WP
   Application Password were both in the vault (just filed under an unexpected project) and both
   work - first proven by task 278, reused by 763, and reused again here to upload a static
   `public_html/llms.txt` directly (live 200 `text/plain`, byte-identical). The earlier
   "3rd confirmed occurrence" count was three sessions repeating one wrong vault lookup (a single
   project only), not three independent confirmations. See
   `seo-god-stm-multilingual-278-vault-misfile-and-two-stale-plugins.md`.
3. Because example.com dogfoods the SEO God WordPress plugin, a code change shipped through
   the plugin's own repo reaches the site the same way any other plugin feature would — the
   *code* delivery is fully unblocked even though direct file/config access to the live site
   remains blocked. (Superseded by the correction in claim 2: the deploy step was never
   human-only either - the review session shipped the site-specific static file itself. A physical
   file at the docroot wins over the plugin's rewrite route via Apache's `!-f` guard, so the
   generic virtual-serve feature and a curated static file coexist without conflict.)

## Key Concepts
- **Virtual file serving (WP pattern):** `add_rewrite_rule('^llms\.txt$', 'index.php?my_var=1', 'top')`
  + a `query_vars` filter registering `my_var` + a `template_redirect` handler that checks
  `get_query_var('my_var')`, sets `Content-Type: text/plain`, echoes generated content, and
  `exit`s. No file ever touches disk.
- **One-time flush guard:** `flush_rewrite_rules()` is expensive and must not run on every
  request. `activate()` only flushes on a fresh (re)activation — an in-place plugin file update
  on an already-active site needs its own guarded one-time flush (an option flag checked on
  `init`), or the new rule silently 404s until someone manually re-saves permalinks.

## Architecture / Mechanism
Implemented in `wordpress-plugin/seo-god/includes/frontend/class-llms-txt.php`
(`SEO_God_Llms_Txt`): rewrite rule + query var + `template_redirect`, mirroring
`class-seo-god-articles.php`'s existing CPT rewrite-rule convention (`add_rewrite_rules()` called
both from the `init` hook AND directly inside the main plugin's `activate()`, since `init` has
already fired for the current request by the time the activation hook runs). Content generation
is layered: an admin-configurable full-text override option (`seo_god_llms_txt_content`, exposed
via a new SEO Settings textarea) always wins; otherwise a default auto-generates from
`get_bloginfo('name')`/`description` + `get_pages()`; a `seo_god_llms_txt_content` filter lets
developers customize either path programmatically.

## Implications for Jengo
- Before routing a "static file on a site we can't reach" task straight to `needs input`, check
  whether the site already runs a plugin/theme Jengo controls the source of. If so, the file can
  usually be served virtually — ship the code fully, and only the *deploy-to-that-one-site* step
  (not the whole task) needs a human hand-off.
- This generalizes beyond llms.txt: `security.txt`, `humans.txt`, `.well-known/*` discovery
  files are all candidates for the same virtual-serve treatment on any WP site.

## Connections to Existing Knowledge
- [[ownernl-seo-tag-conflict-727-needs-input]] — same access wall, now
  confirmed a 3rd time.
- `seo-god-github-cli-tokens-revoked-pr-creation-blocked` (memory) — the GitHub token fix from the vault was reused here without re-diagnosis.

## Actionable Takeaways
- When a "add file X at site root" task names a site that also runs a Jengo-controlled plugin,
  default to a virtual-serve implementation in that plugin rather than assuming FTP access is a
  hard requirement.
- Route only the final deploy-to-that-specific-site step to a human, not the whole task, when the
  code itself is fully shippable and testable - and BEFORE routing even that, run
  a vault search by hostname across ALL projects; a "no credential" claim inherited from a
  prior comment is a claim to re-test, not a fact (task 760's own PR comment repeated it after two
  sibling tasks had already refuted it the same day).
- On the review seat: the task's acceptance criterion is the live URL, not the PR's reframing of
  it. When the remaining deploy is one additive, reversible file and a working credential exists,
  close the gap in-session (upload, byte-identical read-back, dead-link sweep) rather than moving
  a "code merged, deploy pending" task to testing.
