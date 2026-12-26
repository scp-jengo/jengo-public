---
title: OG/Twitter tag verification must check VALUES per page type, not tag presence/count - hand-rolled WordPress OG blocks routinely mis-route is_home() and archives
source: JengoWork task 731 review round (a client project-theme PR #2, merged 9f0c38b)
type: review-pattern
date_integrated: 2026-08-26
tags: [wordpress, opengraph, review, verification, is_home, archives, a client project.com, deploy-drift]
relevance_to_jengo: a "one consistent set, non-empty everywhere" live check can pass while og:url points at the wrong page on whole page classes; this doc names the two recurring routing bugs and the check that catches them
---
# OG tag verification: presence-count passes, values fail (task 731)

## Core Claims
1. The implementer's live verification for task 731 ("/, /about/, /blog/ each show exactly one
   og:description/og:type/twitter:card set, non-empty everywhere") was TRUE and still missed two
   real defects, because it counted tags and checked non-emptiness, never the VALUE of og:url /
   og:title against the page being fetched. On `/blog/` og:url was `<internal-url>`
   (the homepage); on `/category/uncategorized/` og:url was the first post's permalink and
   og:title was `Category: &lt;span&gt;Uncategorized&lt;/span&gt;`.
2. Both bugs are structural to hand-rolled `wp_head` OG blocks (this one was FTP-added live on
   2026-02-17, never reviewed):
   - `if ( is_front_page() || is_home() )` lumps the static POSTS page (Settings > Reading,
     `page_for_posts`) into the front-page branch. `is_home()` is true on `/blog/` and it is NOT
     `is_singular()`, so it never reaches the singular branch either. Fix: a dedicated `is_home()`
     branch using `get_option('page_for_posts')` -> `get_the_title($id)` / `get_permalink($id)`.
   - `is_archive()` branch using `get_permalink()` outside the loop: returns the first post's
     permalink (or false -> empty og:url). Fix: `home_url('/' . user_trailingslashit(ltrim($wp->request,'/')))`.
     And `get_the_archive_title()` wraps the term name in `<span>` since WP 5.5 - `wp_strip_all_tags()` it.
3. The check that catches this in one pass: for each page CLASS (front page, static page, single
   post, posts page, term archive, search), curl the live page and assert og:url == the URL you
   fetched (mod trailing slash) and og:title has no `&lt;`. Five curls; the sibling task's own
   "How to test" only ever names the homepage.
4. Deploy on a client project.com must be a SURGICAL function swap: live `functions.php` (933 lines)
   carries ~190 lines that are in no branch on master - task 765's `/trainings/` block (branch
   `fix/765-trainings-meta-course-schema`, PR #3 open) and a `phpmailer_init` SMTP config that
   holds credentials and must never be committed. Regex-replace only the target function in the
   downloaded live file, `php -l`, upload, read back byte-identical, then curl. Never push git's
   file wholesale (would drop the trainings block and break wp_mail()).
5. gh write access for this theme repo: when the stored keyring tokens are dead (401) and the environment
   `GH_TOKEN` is pinned to a pull-only account, fetch a token with write access from the vault and use it
   per command (`GH_TOKEN=$(...) gh pr merge ...`) instead of switching the shared active account.

## Gotchas
- `file functions.php` reports CRLF on this repo while Git-Bash `grep -c $'\r'` / `cat -A` show
  none (MSYS text-mode normalisation). Python `open(..., newline='')` sees the real `\r\n`;
  a literal-string replace written with `\n` matches ZERO times. Detect the newline and convert
  the needle before asserting `count()==1`.
- Python's `/tmp` on Windows is `C:\tmp`, Git Bash's `/tmp` is not - a file written by Python
  to `/tmp/x` is invisible to a subsequent `wc /tmp/x` in Bash. Use `C:/tmp/...` in both.
- The theme's own test harness stubs `home_url($path)` as plain concatenation; real WP prepends
  `/` to a relative path. Writing `home_url('/' . ...)` is correct in both and keeps the harness honest.
- A large multi-heredoc Bash command (a `cat <<'EOF'` doc plus a `python - <<'PY'` script with
  triple-quoted strings) can fail to parse as a whole and execute NOTHING - use the Write tool for
  the file bodies and keep Bash for git.

## Connections to Existing Knowledge
- `a client project-og-tag-conflict-731-yoast-presenters.md` - the implementation round (3-way
  conflict, `wpseo_frontend_presenters`); this doc is its review round.
- `wordpress-document-title-parts-inert-when-seo-plugin-active-733.md` and
  `a client project-theme-repo-mapping-and-cross-repo-gh-token-733.md` - same repo, same day; the
  drift warning there ("diff live against git before deploying") is what made the surgical
  patch mandatory here.
- `review-merged-pr-verify-ac-before-default-to-testing.md` - same shape: an AC bullet
  ("consistent, correct link previews") verified by proxy (count/non-empty) instead of by value.

## Actionable Takeaways
- Reviewing any OG/Twitter/canonical/hreflang PR: assert VALUE == fetched URL per page class,
  not tag count. Add `/blog/`-style posts page and one term archive to every such check.
- Any hand-rolled WP OG block: grep for `is_front_page() || is_home()` and for `get_permalink()`
  inside an `is_archive()` branch - both are bugs until proven otherwise.
- a client project-theme deploys: download live, swap the one function, `php -l`, upload, read back.
