# SEO God Plugin Check, 111 warnings (task 5699): ignores that name the wrong sniff, and a one-line way to re-run the sandbox

Task 5699 (JengoWork board 1, follow-up of 3372 / PR #904, refined 2026-10-17, intent confidence 78, effort 8).
Official Plugin Check 2.1.0 on WordPress 7.1.3 over the shipped `wordpress-plugin/seo-god` tree (tests/ excluded):
0 errors, 111 warnings in 20 files.

## 1. A `phpcs:ignore` is only as good as its sniff code

The plugin already carries comments like `// phpcs:ignore WordPress.DB.PreparedSQL.NotPrepared -- $table is built from
$wpdb->prefix`. Plugin Check reports those lines as `WordPress.DB.PreparedSQL.InterpolatedNotPrepared`,
`PluginCheck.Security.DirectDB.UnescapedDBParameter`, `WordPress.DB.DirectDatabaseQuery.DirectQuery` and `NoCaching`,
so the existing ignore suppresses nothing (11 + 5 + 19 + 19 of the 111). When refining or fixing a Plugin Check list,
read the `code` field of the JSON rows and put exactly that code in the ignore. Plugin Check does honour inline
ignores: the two OutputNotEscaped errors in 3372 went away that way (run 2: 0 errors).

`%i` (identifier placeholder) needs WordPress 6.2; this plugin declares `Requires at least: 5.8`, so table names built
from `$wpdb->prefix` stay interpolated and get a justified ignore instead of a prepare().

## 2. Counts in a ticket can come from a different run than the headline

The 3372 first run had 117 findings (4 errors + 113 warnings) including 2x `PrefixAllGlobals.NonPrefixedClassFound`
(`WP_REST_Proxy`, `FAQ_Meta_Helper`). The final run and a fresh re-run for 5699 had 111 warnings and no class finding,
although both classes are still unprefixed in the source (74 non-test references to the two names together). The ticket's group list
added up to 113, the PR body said 111. Rule: re-run before writing the baseline into Done-when, and keep a note on
anything that appeared once. `wp_` is a reserved prefix, so `WP_REST_Proxy` is a plausible reviewer comment even when
the tool is silent.

## 3. Re-running the sandbox in 22 seconds, and the PHP CLI trap

The 3372 sandbox is still on disk (`C:/temp/pcp-3372`, a local MariaDB, `dl/wp-cli.phar`, plugin folder under
`wordpress/wp-content/plugins/seo-god`). This host's PHP CLI has no php.ini, so wp-cli stops with "missing the MySQL
extension". Pass the extensions on the command line:

    php -d extension_dir=C:/tools/php85/ext -d extension=mysqli -d extension=curl -d extension=fileinfo
        -d extension=zip -d extension=gd -d extension=intl -d memory_limit=1G
        dl\wp-cli.phar --path=wordpress plugin check seo-god --format=json

(`mbstring`/`openssl` are already built in; loading them again only prints a warning.) Strip the "PHP Warning" lines
before parsing. The output is `FILE: <path>` lines each followed by one JSON array; split on the FILE lines.

## 4. Smaller traps

- PR #904's branch is not an ancestor of develop, and develop uses squash merges, so `merge-base --is-ancestor` cannot
  prove "not merged". Check for the PR's files on develop instead (`LICENSE` and `.wordpress-org/` were absent).
- The default `gh` token sees `owner/seo-god` as "could not resolve repository"; the <ci-account> token
  returns 401. PR state could not be read from the API, the git evidence above was enough.
- Task descriptions on JengoWork are capped at 2485 characters; a complete spec for 111 warnings needed three
  trimming passes. Put the per-file detail in the knowledge note, keep the ticket to groups and decisions.

Related: [[seo-god-plugin-provenance-5183-five-release-paths-and-local-plugin-check-sandbox]],
[[seo-god-wordpress-plugin-already-built-wordpressorg-submission-3372-needs-input]],
[[wp-plugin-check-nonce-verification-per-function-false-positive]],
[[plugin-check-offloaded-content-fix-and-phpcs-baseline-diff-verification]].
