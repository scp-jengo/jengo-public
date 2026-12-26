---
title: WP_Filesystem's suggested fclose() fix doesn't apply to php://output streams
source: task 869efjuhy (simple-translation-manager, PR #32)
type: pattern
date_integrated: 2026-08-08
tags: [wordpress, plugin-check, wpcs, phpcs, wp-filesystem, php-streams, csv-export]
relevance_to_jengo: recurring Plugin Check remediation batch across multiple STM tickets (869efjuha/b/d/f/j/p/r/u/x/j2 and likely more); this exact fclose/fopen rule will resurface on other WP plugin repos too
---

# WP_Filesystem's suggested fclose() fix doesn't apply to php://output streams

## Core Claims

1. Plugin Check / WPCS's `WordPress.WP.AlternativeFunctions.file_system_operations_fclose`
   sniff flags `fclose()` (and `fopen()`/`fwrite()`) purely by function name — it has no
   semantic understanding of *what* the stream handle points to.
2. The generic remediation template (`global $wp_filesystem; WP_Filesystem();
   $wp_filesystem->put_contents($file_path, $content, FS_CHMOD_FILE);`) assumes the code is
   writing a real file on disk. It is frequently pasted into tickets without checking that.
3. A common WordPress pattern this rule mis-targets: streaming a CSV/text export directly to
   the HTTP response via `fopen('php://output', 'w')` + `fputcsv()`/`fwrite()` + `fclose()`.
   `php://output` is a runtime stream tied to the current response, not a filesystem path.
4. Routing a `php://output` write through `WP_Filesystem` is not just semantically wrong, it
   is a real functional risk: `WP_Filesystem()` can initialize the FTP or SSH2 filesystem
   method instead of Direct (common on shared hosting where file ownership doesn't match the
   web server user). Those methods write over a remote FTP/SSH connection — which cannot
   reach a local PHP runtime stream at all. The export would silently break on exactly the
   hosting environments where WP_Filesystem indirection is most likely to be needed.
5. The correct fix is to eliminate the fopen/fwrite/fclose calls entirely, not relocate them:
   build the CSV content as a plain string (a small RFC-4180 row formatter is ~10 lines) and
   `echo` it once headers are sent. No file handle of any kind is created, so the sniff has
   nothing to flag.
6. This trades the `file_system_operations_fclose` WARNING for a new
   `WordPress.Security.EscapeOutput.OutputNotEscaped` ERROR on the `echo` line — expected,
   since the sniff can't tell CSV data from HTML. `esc_html()` would corrupt the CSV (escapes
   commas/quotes into entities), so the correct resolution is a scoped `// phpcs:ignore
   WordPress.Security.EscapeOutput.OutputNotEscaped -- reason` comment, not escaping the
   output. Net result should be fewer total findings than before the fix, not a lateral trade.

## Key Concepts

- **Plugin Check** — WordPress.org's official static-analysis tool (wraps WPCS/phpcs rules)
  used to gate plugin submissions and flag coding-standard violations.
- **WP_Filesystem** — WordPress's abstraction over local-direct, FTP, and SSH2 filesystem
  access, intended for writing/reading real files on the server's disk.
- **php://output** — a PHP stream wrapper that writes directly to the current response body;
  not a file, not addressable by any filesystem method.

## Architecture / Mechanism

`WordPress.WP.AlternativeFunctions` (the sniff family behind this rule) is a token-based
static check: it matches on the literal function name (`fopen`, `fwrite`, `fclose`, etc.)
anywhere in the file, with no data-flow analysis of the file handle's origin. It cannot
distinguish `fopen('/some/real/path.csv', 'w')` from `fopen('php://output', 'w')`. Both this
rule and the generic ticket-writing process that generates remediation tasks from Plugin
Check output inherit that blindness — the suggested fix snippet is a template, not a verified
match for the flagged code.

## Implications for Jengo

- Before applying a Plugin Check ticket's suggested fix verbatim, read the actual flagged
  lines. If the target is `php://output`, `php://memory`, `php://temp`, `STDOUT`, or any other
  stream wrapper (not a real path), do not route it through WP_Filesystem — eliminate the
  file-handle pattern instead (build a string, echo/return it).
- When a fix trades one phpcs finding for another (here: fclose warning → EscapeOutput
  error), verify with the real sniff before/after, don't just trust that removing the
  originally-cited function name means the ticket's "Done when" criterion plus general
  cleanliness are both satisfied. A scoped `phpcs:ignore` with a one-line reason is the
  correct, sanctioned resolution when the underlying output genuinely isn't HTML (CSV, JSON
  already handled by `wp_send_json_*`, binary downloads) — this mirrors the exact
  test-file `phpcs:ignore` exception the tickets in this batch already grant.
- If a repo has `composer.json` requiring `wp-coding-standards/wpcs` (check even if
  `vendor/bin/phpcs` isn't present yet — a sibling PR may add it mid-session, as happened
  here), `composer install` gives you the *actual* Plugin Check sniff to verify against
  instead of reasoning from the rule name alone. Always prefer running the real sniff
  (`vendor/bin/phpcs --standard=WordPress-Extra --sniffs=<rule>`) over guessing whether a fix
  satisfies it.

## Connections to Existing Knowledge

- Same family of "the automatically-generated ticket's suggested solution doesn't match the
  actual flagged code" issue as other stale/mismatched-description tasks — verify against the
  real file before implementing.

## Actionable Takeaways

- For every remaining Plugin Check `file_system_operations_*` ticket in this batch (or any
  future WP plugin repo): grep the flagged lines for the stream target before choosing
  WP_Filesystem vs. eliminate-the-handle. Only real on-disk paths belong in WP_Filesystem.
