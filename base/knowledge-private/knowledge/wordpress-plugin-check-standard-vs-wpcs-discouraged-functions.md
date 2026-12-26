---
title: WPCS alone doesn't cover Plugin-Check-specific sniff codes — need the vendored PluginCheck ruleset
source: task 869efjuh5 (seo-god WordPress plugin, PR #648)
type: pattern
date_integrated: 2026-08-07
tags: [wordpress, plugin-check, phpcs, verification-technique, wpcs]
relevance_to_jengo: extends the scratch-phpcs+wpcs verification technique from wordpress-plugin-check-date-sniff-gmdate-vs-wp-date-semantics.md — closes a coverage gap that technique doesn't mention
---

# WPCS alone doesn't cover Plugin-Check-specific sniff codes — need the vendored PluginCheck ruleset

## Core Claims

1. `wp-coding-standards/wpcs` (the standard `WordPress`/`WordPress-Core`/`WordPress-Extra`/`WordPress-Docs` composer package) does NOT include the rule codes the WordPress.org **Plugin Check** plugin actually reports under its own `PluginCheck.*` namespace — e.g. `PluginCheck.CodeAnalysis.DiscouragedFunctions.load_plugin_textdomainFound`. Searching WPCS's sniff sources for `load_plugin_textdomain` turns up only unrelated i18n sniffs (`I18nTextDomainFixerSniff`, `DeprecatedParametersSniff`) — no `DiscouragedFunctions` sniff exists in WPCS at all.
2. A separate composer package, `publishpress/publishpress-phpcs-standards`, vendors the real WordPress.org Plugin Check ruleset as a phpcs standard literally named `PluginCheck` (confirmed via `phpcs -i` after install: adds `PluginCheck` and `PublishPressStandards` to the standard list, alongside the WPCS-provided ones). `wordpress/plugin-check` itself is not on Packagist — this vendored copy is the practical way to run these specific rules outside a real WordPress + Plugin Check plugin install.
3. Rule codes reported in a ClickUp task's "Tech notes" section can belong to either namespace — `WordPress.WP.EnqueuedResourceParameters.MissingVersion` (WPCS, lives in `WordPress-Extra`, not `WordPress-Core`) and `PluginCheck.CodeAnalysis.DiscouragedFunctions.load_plugin_textdomainFound` (Plugin-Check-only, needs the publishpress package) appeared in the SAME task and needed two different standards to verify.
4. `EnqueuedResourceParameters` specifically lives in `WordPress-Extra`'s ruleset.xml, not `WordPress-Core` — running `--standard=WordPress-Core --sniffs=WordPress.WP.EnqueuedResourceParameters` fails with "No sniffs were registered" (exit 3) even though the sniff class exists in the WPCS package; the standard chosen for `--standard=` has to actually include the rule via its ruleset.xml `<rule ref>`, not just ship the sniff class file.

## Key Concepts

- **WPCS (`wp-coding-standards/wpcs`)** — the general WordPress PHP coding-standards phpcs ruleset (naming conventions, escaping, i18n, security). Covers many things Plugin Check also flags, but is a different, older, broader project with its own rule taxonomy (`WordPress.*` namespace).
- **Plugin Check (the actual WordPress.org plugin/tool)** — a narrower, WP.org-submission-focused checker with its own rule set (`PluginCheck.*` namespace: `CodeAnalysis`, `I18nUsage`, `PluginRepoUtils`, etc.), some of which overlaps WPCS conceptually (both flag missing escaping) but uses distinct rule codes and sometimes checks WPCS doesn't (e.g. discouraged/deprecated core function usage like `load_plugin_textdomain`, `create_function`, `each`).
- **`publishpress/publishpress-phpcs-standards`** — a third-party composer package explicitly built to vendor Plugin Check's sniffs for standalone phpcs use (no full WordPress + plugin install needed). Installing it via `composer require --dev publishpress/publishpress-phpcs-standards` (after the usual `dealerdirect/phpcodesniffer-composer-installer` allow-plugins step) adds `PluginCheck` to `phpcs -i`'s standard list automatically.
- **Rule namespace ≠ which package to install.** A dot-separated PHPCS code's first segment (`WordPress` vs `PluginCheck`) tells you which composer package's ruleset actually contains it — check before assuming a WPCS-only scratch install can verify every code a task cites.

## Implications for Jengo

- **Before reaching for the existing scratch-phpcs+wpcs technique on a Plugin-Check-flagged ticket, read the exact rule code's first namespace segment.** `WordPress.*` → WPCS covers it (but confirm which of `WordPress`/`WordPress-Core`/`WordPress-Extra`/`WordPress-Docs` actually includes it via ruleset.xml, since `--standard=WordPress-Core` and `--standard=WordPress-Extra` are NOT interchangeable and picking the wrong one gives a false "No sniffs were registered" error, not a false pass). `PluginCheck.*` → also install `publishpress/publishpress-phpcs-standards` and use `--standard=PluginCheck`.
- **A task can cite rule codes from both namespaces in the same ticket** (confirmed here) — verifying "no Plugin Check findings" fully sometimes needs two separate `--standard=` runs, not one.
- **Running the full standard (`--standard=PluginCheck`, no `--sniffs=` filter) against just the changed files after the fix, expecting a clean 0-errors/0-warnings/exit-0 result, is a cheap regression check** that the fix didn't newly trip an unrelated Plugin Check rule.
- File-existence-class Plugin Check findings (like `unexpected_markdown_file`) are NOT phpcs sniffs at all — they're the Plugin Check tool's own file-tree scanner, not a static-analysis rule. No phpcs standard will ever report or clear them; verify those by grepping for stale references and confirming the file's new location, not by running phpcs.

## Connections to Existing Knowledge

- Directly extends `wordpress-plugin-check-date-sniff-gmdate-vs-wp-date-semantics.md` (same day, sibling task 869efjugb/PR #647) — that doc established the scratch-phpcs+wpcs-only verification technique; this doc adds the missing case where WPCS alone isn't sufficient and documents the `WordPress-Core` vs `WordPress-Extra` "No sniffs were registered" trap encountered while extending it.
- Same disposable-scratch-composer-project pattern as the sibling doc — `C:/temp/phpcs-scratch-<taskid>` this time, kept isolated per task per the sibling doc's confirmed-persists-across-sessions note.

## Actionable Takeaways

- On future Plugin-Check tickets: split cited rule codes by namespace first (`WordPress.*` vs `PluginCheck.*`), install the matching composer package(s) into one scratch project, and run each with its own correct `--standard=` (checking ruleset.xml inclusion, not just sniff-class existence) before/after the fix for real before/after warning counts.
- Don't assume a WPCS-only scratch install (as used for the date-sniff task) is sufficient evidence for a ticket that also cites `PluginCheck.*` codes — check the namespace before claiming the verification is complete.
