---
title: WordPress strips <script> from page content (kses), so JSON-LD for a theme-built page must be emitted from wp_head
source: task 5347 (a client project, AI readability), 2026-10-12, owner/rijschool-deluxe PR #5
type: pattern
date_integrated: 2026-10-12
tags: [wordpress, kses, json-ld, structured-data, wp_head, llms-txt, robots-txt, sandbox]
relevance_to_jengo: any static-HTML-to-WP-theme pipeline that pushes the body into post_content via wp_insert_post/wp_update_post silently loses inline scripts
---

- The a client project pipeline pushes the static body into `post_content` (`dx_setup_homepage`, `update-wp-homepage.py`, `sync-wp-pages.py`) from contexts with no `unfiltered_html` user. kses removed the `<script type="application/ld+json">` block: the homepage in a local WordPress sandbox served zero JSON-LD although index.html had it. No error anywhere.
- Fix used: generate the JSON-LD from the visible FAQ/tariffs (`_ai_schema.py`, `--check` mode), strip the block from the body in the shared `rewrite_links()`, and echo it from `wp_head` (front page only) with a nowdoc built into functions.php.
- Same pass: `robots_txt` filter appends AI-crawler Allow rules only when `$public`; `/llms.txt` served from an early `init` hook (no file in docroot, no FTP step); no prices in llms.txt so it cannot drift.
- Traps: `build-wp-theme.py` functions.php is a Python f-string, so `\n` becomes a real newline (CRLF on Windows output; use `\n` for PHP escapes) and `\'` loses its backslash (apostrophe breaks PHP; `php -l` catches it). Bash heredocs on this host halve backslashes and turn `\r` into a raw CR (use the Edit tool for lines with escapes).
- Verify recipe: SQLite WordPress sandbox from [[rijschool-deluxe-5346-plango-enrollment-main-develop-diverged-sandbox-verify]]; to re-test a homepage created by the theme's init hook, delete the `dx_homepage_created` option and page first. blog_public toggles staging vs public behaviour.
