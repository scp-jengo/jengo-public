# a client project-theme: live footer.php is a structurally different, older template than git

Task 2942 (JengoWork board 1) needed to add real Privacy Policy / Cookie Policy links to
the site footer. Every prior task on this repo (731, 765, 797, 855, 930, 1438, 1669 — see
`AGENT_PROGRESS.md`) already documented live/git drift in `functions.php` (extra, additive
blocks live that hadn't merged to git yet). This task found a different, more fundamental
kind of drift in `footer.php`: the live file isn't git's `footer.php` plus some extra
blocks — it's a **completely different, older template**. Compare:

- Repo `footer.php`: `<footer class="site-footer" role="contentinfo">`, renders
  `dynamic_sidebar('footer-1'/'footer-2'/'footer-3')` or a "Quick Links" + "Contact Us"
  fallback, footer-bottom has only a copyright line.
- Live `footer.php` (fetched via FTP, `wp-content/themes/a client project-theme/footer.php`):
  `<footer id="colophon" class="site-footer">`, hardcoded "Quick Links" (anchor links
  `#about`/`#programs`/etc.), "Programs", and "Connect With Us" columns, footer-bottom has
  `<a href="#">Privacy Policy</a> | <a href="#">Terms of Service</a>` (dead links) plus a
  "Built with ❤️" line that doesn't exist in git at all.

**Root cause context:** the site's homepage is not rendered by the theme's
`front-page.php` template — `wp-json/wp/v2/settings` shows `page_on_front: 423`, and page
423's slug is `colibri-wp` (the Colibri page-builder plugin is also installed as its own
theme folder alongside `a client project-theme` in `wp-content/themes/`). The interior pages
(`/about/`, `/trainings/`, etc.) still use the theme's real `page.php`/`single.php` and DO
render this same drifted `footer.php` site-wide — so the drifted footer is a real,
site-wide file, not a builder-only override. Its origin (an older,
pre-refactor version of this theme, never round-tripped back into git) predates the git
history this repo currently has.

**How this task handled it:** fixed `footer.php` cleanly in the repo (adds real
Privacy/Cookie links to the always-rendered footer-bottom block), then separately fetched
the *actual* live `footer.php` via FTP, applied a one-line surgical patch to just its
`<a href="#">Privacy Policy</a> | <a href="#">Terms of Service</a>` line (real hrefs +
inserted a Cookie Policy link), left everything else about the drifted file untouched, and
uploaded it back — backed up first as `footer.php.bak-task2942`, matching the established
`functions.php.bak-task<N>` convention.

**How to apply:** before touching `footer.php` (or assuming any theme template file
matches git) on this repo again, fetch the live file via FTP (see vault)
and diff it against git first — don't assume the drift is additive-only like
`functions.php`'s has been every time so far. If a future task needs a bigger footer
change, the cleanest fix is still deferred: reconcile `footer.php` properly (decide
whether the live template or the git template is the one to keep going forward) rather
than layering more one-line surgical patches onto an already-divergent file — flagged
again here, as every prior task's `AGENT_PROGRESS.md` entry already does for
`functions.php`.

See also [[a client project-homepage-meta-description-797-pr4-review]] for the same
FTP-deploy-with-backup convention on `functions.php`.
