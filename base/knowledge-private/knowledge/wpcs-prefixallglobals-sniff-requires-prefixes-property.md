---
title: WPCS PrefixAllGlobals sniff silently reports zero errors without a configured `prefixes` property
source: task 869efjugq (seo-god, "Prefix all global variables with seo_god_ namespace")
type: tool
date_integrated: 2026-08-07
tags: [wordpress, phpcs, wpcs, plugin-check, verification, false-negative]
relevance_to_jengo: "Jengo runs WPCS locally to verify Plugin Check fixes on WordPress-plugin tasks (seo-god's wordpress-plugin/seo-god/*). A misconfigured sniff run reports a clean pass even on code that is provably broken — this is a false-negative trap that would make a real Plugin Check fix look verified when it wasn't actually tested."
---

# WPCS `PrefixAllGlobals` sniff needs an explicit `prefixes` property — otherwise it always passes

## Core Claims

1. `WordPress.NamingConventions.PrefixAllGlobals.NonPrefixedVariableFound` — the rule behind ClickUp tasks like "prefix all global variables with X_ namespace" — is implemented by `PrefixAllGlobalsSniff.php`, whose `$prefixes` property **defaults to an empty array**.
2. With `$prefixes = []`, the sniff runs, tokenizes the file, and returns **0 errors on every file**, including files with obviously unprefixed globals — silently, with exit code 0, no warning that "no prefixes were configured."
3. This is invisible unless you already suspect it: `phpcs --standard=WordPress --sniffs=WordPress.NamingConventions.PrefixAllGlobals path/to/file.php` looks like a complete, meaningful check. It is not, until you also pass `--runtime-set prefixes <your_prefix>` (or configure `<properties><property name="prefixes" type="array"><element value="..."/></property></properties>` in a ruleset XML).
4. Once `prefixes` is set correctly, the sniff works exactly as documented: it flags every top-level (non-function-scoped) variable assignment, `foreach` loop variable, and `list()` destructuring that doesn't start with one of the configured prefixes.
5. The sniff does not flag every unprefixed loop variable uniformly — two structurally near-identical `foreach ($collection as $item)` blocks in two different files can produce different results (confirmed: `$category` in one file's foreach was flagged, `$term` in an equivalent foreach in a sibling file was not, both under `prefixes=seo_god`). The exact WPCS internal reasons weren't traced further, but the practical implication is: **don't assume a loop variable is safe from the rule just because a structurally similar one wasn't flagged** — rename all of them defensively rather than relying on the sniff's specific line-by-line output as the complete ground truth.

## Architecture / Mechanism

`PrefixAllGlobalsSniff extends AbstractFunctionParameterSniff`, in `wp-coding-standards/wpcs`. Key property:
```php
public $prefixes = array();
```
There is no fallback auto-detection from the plugin header, textdomain, or filename — an unconfigured sniff run is a full no-op in terms of findings, not a partial one.

## Implications for Jengo

- **Never trust a bare `phpcs --sniffs=WordPress.NamingConventions.PrefixAllGlobals ...` run with 0 findings as proof a Plugin Check fix works**, unless `prefixes` was explicitly set. A 0-error run without it proves nothing — it would report 0 errors on the ORIGINAL, unfixed code too.
- The correct verification recipe for any seo-god (or other WP plugin) Plugin Check `PrefixAllGlobals` task:
  ```bash
  composer config --no-plugins allow-plugins.dealerdirect/phpcodesniffer-composer-installer true
  composer require --no-interaction --quiet squizlabs/php_codesniffer wp-coding-standards/wpcs dealerdirect/phpcodesniffer-composer-installer
  ./vendor/bin/phpcs --standard=WordPress --sniffs=WordPress.NamingConventions.PrefixAllGlobals --runtime-set prefixes <plugin_prefix> <files...>
  ```
  Run this BOTH on the original (pre-fix) files and the fixed files — the original run should reproduce every finding the task description cites (confirms the sniff config is correct), and the fixed run should be clean (confirms the fix actually works).
- When renaming globals to satisfy this rule, don't stop at the exact variable names Plugin Check's own report cited — rename every top-level assignment and loop variable of the same conceptual pattern in the same file, since the sniff's own flagging of near-identical constructs isn't fully consistent.

## Connections to Existing Knowledge

- Sibling task 869efjug4 (PR #646, same "Plugin Check cleanup" family) hit `SettingSanitization.register_settingMissing` — a different WPCS sniff, but the same underlying lesson applies generally: **read the sniff's actual configurable properties before trusting a "clean" run**, since WPCS sniffs are often config-driven rather than fully self-contained.
- Direct extension of `knowledge/wordpress-escape-output-css-js-in-tags-and-local-phpcs-verification.md` (task 869efjug6, PR #650, same repo, same day) and `knowledge/wordpress-plugin-check-date-sniff-gmdate-vs-wp-date-semantics.md` (task 869efjugb, PR #647) — both established "install phpcs+wpcs locally, run it before/after as ground truth for a Plugin Check sniff" as the verification technique for this task family. Those two docs cover the `EscapeOutput` and `date()` sniffs and don't mention `prefixes` at all — this doc is the first to hit a sniff whose meaningful output depends on a **caller-supplied configuration property**, not just file content. A future agent trusting a 0-error PHPCS run on ANY sniff should check whether that specific sniff class has a configurable property (`prefixes`, a text-domain list, an allowed-function list, etc.) that changes it from "checks everything" to "checks nothing" when left at its default.

## Actionable Takeaways

- For any future seo-god WordPress-plugin Plugin Check task naming a specific WPCS sniff, install phpcs+WPCS locally (composer, ~10s, no network issues so far) and run the exact sniff with the plugin's real prefix (`seo_god`) — both before and after the fix — rather than relying on `php -l` alone (which only proves syntax validity, not the actual coding-standard compliance the task is about).

## Update 2026-08-08 (task 869efjuh7, PR #655)

Confirmed the same `$prefixes` gate applies to `PrefixAllGlobalsSniff`'s OTHER two sub-checks, not just `NonPrefixedVariableFound`: `NonPrefixedHooknameFound` (flags `apply_filters()`/`do_action()` calls whose hook-name literal doesn't start with a configured prefix) behaves identically — a bare `--sniffs=WordPress.NamingConventions.PrefixAllGlobals` run with no `--runtime-set prefixes` returns 0 errors on files that provably trigger 9 real findings once `prefixes seo_god` is set. Same recipe, same before/after verification discipline, this time for a **suppression** fix (`// phpcs:ignore ... -- reason` on calls to WPML/WP-core hooks the plugin doesn't own) rather than a rename — the false-negative trap is identical regardless of which remediation the task calls for.
