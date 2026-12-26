---
title: "SEO Guard" is the SEO God backend contract, not a WordPress plugin - provenance task 5183 targets wordpress-plugin/seo-god
source: JengoWork task 5183 (board 5), refinement 2026-10-09
type: discovery
date_integrated: 2026-10-09
tags: [seo-god, seo-guard, wordpress-plugin, provenance, license, release-build, refinement]
relevance_to_jengo: any ticket that says "SEO Guard" plus plugin vocabulary (seo_god_ contracts, Plugin Check, install/update) means the SEO God WordPress plugin; the backend SEO Guard (task 5014, PR #898) is out of scope for plugin work
---

# What "SEO Guard" is, and what the plugin provenance task really touches

## Core Claims

1. **SEO Guard is not a plugin.** `docs/SEO_GUARD_CONTRACT.md` (branch `feature/5014-seo-guard`, PR #898, unmerged on 2026-10-09) opens with "SEO God is the one SEO Guard": a deterministic HTTP evaluate endpoint in the SEO God backend (SeoGuardService, SeoGuardController, migration AddSeoGuard). There is no repo, folder or plugin called SEO Guard on this host. The only WordPress plugin in `owner/seo-god` is `wordpress-plugin/seo-god` ("SEO God", prefix `seo_god_`, REST namespace `seo-god/v1`).
2. **The plugin is MIT, not GPL.** Header and readme.txt both say MIT; there is no LICENSE file in the repo. MIT is GPL-compatible, so WordPress.org distribution is fine, but a provenance task must keep MIT and add the missing LICENSE file rather than "apply GPL" as the ticket text suggests.
3. **Two release builds disagree.** `wordpress-plugin/build-plugin.ps1` rewrites `seo-god-config.php` and drops `includes/tests` (but not the 40-file top-level `tests/`); `.github/workflows/release-wp-plugin.yml` zips the whole `seo-god/` folder (tests included, config untouched) and then deploys to WordPress.org. A "SHA-256 of the exact ZIP" is meaningless until one canonical build is named.
4. **The only systematic marker is a replaceable prefix.** `seo_god_`/`SEO_GOD_`/`SEO_God_` is everywhere; `@package SEO_God` is in 15 of 90 PHP files; nothing else identifies the source. That is why the ticket asks for several independent kinds of markers.
5. **Rights holder is not one name.** Commits are the owner (about 180), the Jengo agent account (3) and one team member's account (1). Say so in the PR instead of naming a single holder blindly; keep a client project out until its legal status is confirmed.

## How it was found (reusable recipe)

- `git ls-remote origin 'refs/pull/N/*'` plus `git ls-remote --heads` located the unmerged guard branch without GitHub API access (the vault PAT lookup returned nothing; SSH alias worked).
- `git grep -il "seo.\?guard" origin/<branch>` showed the guard is C#/docs only; the plugin tree has no hit.
- `MSYS_NO_PATHCONV=1 git show "origin/develop:.github/workflows/x.yml"` - without it Git Bash rewrites the `ref:path` argument and git reports a bogus revision.
- Plugin header, readme.txt and `git ls-tree` for LICENSE answered the licensing question in one call each.

## Implications for Jengo

- When a ticket names a product that matches nothing locally, search the doc/contract text of the sibling projects for the phrase before declaring it missing; here the answer was one sentence in a contract file.
- Provenance/licence tickets must verify the declared licence in the repo before accepting the ticket's licence wording.
- "Exact ZIP hash" acceptance criteria need a stated canonical build; check every build path (script, CI) for what it includes.

## Connections to Existing Knowledge

- [[seo-guard-sticky-prior-decision-overrides-fresh-safety-verdict-5014]] - the backend guard review (PR #898).
- [[wp-plugin-check-nonce-verification-per-function-false-positive]] - earlier Plugin Check series on the same plugin.
- Sibling tasks: 5182 (STM pilot, draft PR #44), 5184 (reusable provenance check), 5144 (WordPress.org release parent).
