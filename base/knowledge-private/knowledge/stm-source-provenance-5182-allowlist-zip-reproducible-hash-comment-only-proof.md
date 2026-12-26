---
title: STM source provenance (5182) - allowlist ZIP, reproducible hash, "comment-only" token proof, and what a copyright header is worth
source: task 5182 (JengoWork board 47, owner/simple-translation-manager PR #44), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [stm, wordpress-plugin, provenance, spdx, release, git-archive, gpl]
relevance_to_jengo: #5184 reuses this tooling for the other WordPress plugins; the same moves apply to any "make our code traceable without changing it" ticket.
---

# What the pilot settled

The ticket asked for dispersed recognition points plus a verifiable release lineage, on a public GPL repo. The pieces that generalise:

1. **A recognition point is only useful if it is ordinary engineering.** Six independent kinds went in: SPDX/copyright header, a unique `Source-Id` per file, `STM-E-<MODULE>-<FUNCTION>-<REASON>` diagnostic codes (REST errors carry them as an extra `data.stm_diag` key, `error_log` lines as a second bracket tag), `[STM-DN-nn]` design notes on real decision points, `[STM-SYM-nn]` on constants that replaced duplicated literals, and `STM-FX-*` synthetic fixtures. Nothing is hidden, nothing changes behaviour.
2. **Prove "no behaviour change" mechanically, not by reading.** Compare token streams with comments and whitespace stripped (`token_get_all`, skip `T_COMMENT`/`T_DOC_COMMENT`/`T_WHITESPACE`) between a commit and its parent: the header commit and the design-notes commit showed 0 code differences in 35 files; only the diagnostic-code commit touched code (9 files). Also diff the sorted list of `add_action|add_filter|register_rest_route|*_option` calls between master and the branch (identical, 182 entries) - this is what "public hooks, routes and options are not renamed" looks like as evidence.
3. **Build the release ZIP from an allowlist, with `git archive`.** `git archive --format=zip --prefix=<slug>/ <commit> -- <paths>` keeps tests, fixtures, `bin/` and `vendor/` out by construction; fail the build if a forbidden path shows up anyway. Same commit gives the same bytes (rebuild and compare = MATCH), but the ZIP comment embeds the commit id, so the hash is tied to the commit, not just the tree. The hash identifies that exact file only - say so in the record.
4. **No `ext-zip` on this host's PHP 8.5 CLI.** Reading entry names does not need it: find `PK\x05\x06`, read the central directory offset, walk the `PK\x01\x02` records.
5. **A kept copyright notice is not an indicator.** The GPL requires keeping it, so a comparison tool that counts it as a "verbatim marker" will classify an honest prefix-only fork as a literal copy. Report notices separately (`copyright-notice-only`), and anchor renamed-marker regexes on the header line (`Source-Id:\s*(?!stm\.)[a-z0-9]{2,8}\.cache`) or `stm.cache` will "match" `wp_cache_get`.
6. **Private outputs must refuse to land in the repo.** The manifest lists every recognition point; next to the code it is a strip-list. The tool compares `realpath` of the output directory with the repo root and throws. Squash merges rewrite commit ids, so the authoritative manifest/record is generated from master at release time; the one made on the branch is a candidate.
7. **Signing is reported, never assumed.** `gpg --list-secret-keys` empty and no `user.signingkey` means no signed tag; the record carries `signing.available=false` and the PR says so instead of creating an ad-hoc key.

# Environment facts hit on the way

- `php -I` is not an option (that is Python); use plain `php file.php`.
- The PHPUnit worktree has no phpcs/jest in `vendor`/`node_modules`: run `C:/projects/simple-translation-manager-3520/vendor/bin/phpcs --standard=phpcs.xml.dist` and `NODE_PATH=<main checkout>/node_modules node <main>/node_modules/jest/bin/jest.js --rootDir .` from the worktree.
- Pushing needs the vault PAT via `-c http.extraheader` (see the memory note on merging owner repos with the vault token); the ambient `GH_TOKEN` is <ambient-account> and cannot touch this repo.
- Open sibling PRs #43 and #39 conflict with this branch in `AGENT_PROGRESS.md` (both) and `includes/class-database.php` (#43): whichever merges second takes a merge from master.
- The dispatch prompt for this TODO run still lacked the "PUT busy first" sentence that jengo-agi PR #247 (2026-10-07) was meant to add; the todo->busy->comment->review path had to be followed from memory of [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]. The deployed dispatcher is probably older than that PR.

# Reuse

For #5184 (other plugins): copy `bin/provenance.php`, change `STM_PROV_*` constants and `STM_PROV_DIST_PATHS`, run `check` then `apply-headers`; verify the rights holder per plugin first (some plugins are client-owned). Related: [[stm-wporg-publication-5144-refined-host-cannot-run-plugin-check-hci-term-unknown]].
