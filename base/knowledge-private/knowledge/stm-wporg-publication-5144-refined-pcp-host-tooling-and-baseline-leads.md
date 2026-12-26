---
title: STM WordPress.org publication (JengoWork 5144) - refined; what this host can and cannot run for Plugin Check, and the verified baseline leads
source: task 5144 (JengoWork board 47, Translation Manager WP plugin), BACKLOG refinement, 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [wordpress, plugin-check, wordpress-org, simple-translation-manager, host-tooling, refinement]
relevance_to_jengo: the implementer of 5144 (and every later "scan a WP plugin with the official Plugin Check" task, SEO Guard next) starts from this host; knowing up front what is missing saves a discovery cycle
---

# STM WordPress.org publication (5144): host tooling and baseline leads

## Core Claims

1. **This host cannot run the official Plugin Check out of the box.** No `wp`/WP-CLI on PATH,
   the default PHP loads curl, mbstring, PDO, mysqlnd and openssl but NOT mysqli, zip, sqlite3
   or pdo_sqlite; Docker CLI is installed but `docker info` fails with "failed to connect to the
   docker API ... dockerDesktopLinuxEngine" (daemon down, verified 2026-10-09). What IS present:
   PHP 8.5.6, Node, Composer, MariaDB 12.3 and the PHP extension DLLs in `C:\tools\php85\ext`
   (`php_mysqli.dll`, `php_zip.dll`, `php_openssl.dll`, `php_sqlite3.dll`). So a throwaway WP is
   reachable with `php -d extension=mysqli -d extension=zip -d extension=openssl` plus a
   temporary MariaDB datadir on a free port plus `wp-cli.phar`, or with SQLite/Playground via
   Node. Same "DLL present but not loaded" trick as the GD note in the operational manual.
2. **The official CLI surface (docs/CLI.md on trunk, fetched 2026-10-09):** `wp plugin check
   <plugin>` with `--format` (table, csv, json, ctrf and strict-* variants), `--checks`,
   `--exclude-checks`, `--categories`, `--severity`, `--error-severity`, `--warning-severity`,
   `--ignore-codes`, `--exclude-directories`, `--exclude-files`, `--use-pcpignore`, `--mode`
   (new or update), `--slug`, `--include-experimental`, `--ai`. The page does not describe
   runtime-check preparation, so that must be verified against the installed plugin version
   (the ticket asks for it explicitly).
3. **STM release line:** `master` is the default branch and trunk (v1.3.2 on origin/master;
   see simple-translation-manager-master-is-trunk-not-develop-3047). `develop` only carries the
   Pods feature commit from PR #40. Open PRs #39 (Pods) and #43 (stale detection) target
   master. Earlier Plugin Check cleanup PRs #23 and #30 are already merged.
4. **Verified baseline leads (greps on master, not scan results):** public REST GET routes use
   `permission_callback => __return_true` (languages, strings, translations, post translations,
   slugs) while all writes use `check_permissions`; `class-auto-translate.php` posts to
   api.openai.com and api.deepl.com but readme.txt has no "External services" section;
   readme changelog tops out at 1.2.1 while Stable tag is 1.3.2; "Tested up to" is 6.7;
   several `$wpdb->get_var/get_results` calls interpolate table names without prepare()
   (likely constant-only false positives, judge individually); no ZIP build script exists and
   tests/, docs/, phpunit/jest/composer configs, AGENT_PROGRESS.md and test-bulk-api.php are
   tracked, so the ZIP needs an allowlist builder.
5. **"Jengo HCI" is not a code term.** `git grep -w HCI` over jengo-agi, jengo-desktop and
   taskmanager returns nothing, and no knowledge note defines it. The ticket's "Check WordPress
   plugin" action target is therefore unconfirmed; the refined spec leaves its home to phase C.

## Process lessons (refinement)

- The task arrived pre-seeded with value 8 / effort 8 / intent_confidence 98 and a 4423-char
  Dutch description, i.e. provisional numbers set by the ticket author ("value/effort are
  preliminary"). Honest re-estimate after reading the repo: value 21, effort 55 (about 7x),
  intent_confidence 80. A pre-seeded score is a prior, not a result; overwrite it with this
  session's judgement and say so in the comment ("98% -> 80%").
- A description over the 2485 cap with a Dutch original: attach the original body as a file
  (`POST /api/items/{id}/attachments`, then re-list to confirm) instead of a verbatim Dutch
  comment, which keeps the English-only comment rule and still preserves the source.
- Git Bash rewrites `git show origin/master:dir/file` into a Windows path list
  (`origin\master;dir\file`) and fails with "ambiguous argument"; set `MSYS_NO_PATHCONV=1`
  for that call. Root-level files (`origin/master:VERSION`) happen to survive.
- I ran `git checkout --detach origin/master` in the shared base clone to read files, then had
  to restore `master`; use `git show REF:path` or `git ls-tree` instead of switching a base repo.

## Connections

- simple-translation-manager-master-is-trunk-not-develop-3047
- simple-translation-manager-canonical-repo-vs-vendored-copies
- plugin-check-finding-cites-files-only-in-deployed-copy-not-canonical-repo
- abspath-guard-task-description-undercounts-full-plugin-check-scope
- review-done-when-sniff-not-covered-by-repo-ci-ruleset
