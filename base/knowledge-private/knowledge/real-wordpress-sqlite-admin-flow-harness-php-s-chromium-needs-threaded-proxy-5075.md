---
title: Real WordPress on SQLite for wp-admin flow tests on this host - recipe, plus php -S stalls on Chromium's idle preconnect sockets (use a threaded proxy)
source: task 5075 (Trip Planner), 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [wordpress, testing, sqlite, playwright, php-built-in-server, chromium, harness, verification-gate]
relevance_to_jengo: lets a session run REAL core code (edit_user, wp_insert_user, login_redirect) and a real wp-admin in a browser without MySQL or the live site, which most WP tasks otherwise mark "not verified: real WordPress"
---

# Recipe (about 10 minutes, nothing touches the shared MariaDB)

1. `curl -L https://wordpress.org/wordpress-6.8.3.zip` - NOTE it served **WordPress 7.1.3**; read `wp-includes/version.php` before quoting a version in a PR.
   `curl -L https://downloads.wordpress.org/plugin/sqlite-database-integration.zip` into `wp-content/plugins/`.
2. `wp-content/db.php` = the plugin's `db.copy` with `{SQLITE_IMPLEMENTATION_FOLDER_PATH}` and `{SQLITE_PLUGIN}` substituted (absolute path of the plugin folder, `sqlite-database-integration/load.php`).
3. `wp-config.php` with dummy DB constants, `WP_HOME` / `WP_SITEURL` = `http://<ip-address>:<port>`, `WP_DEBUG` on.
4. PHP flags (this host's php 8.5 has the DLLs but not enabled): `php -d extension_dir=C:/tools/php85/ext -d extension=sqlite3 -d extension=pdo_sqlite -d extension=mysqli -d extension=fileinfo -d extension=intl`.
5. Install once from CLI: `define('WP_INSTALLING', true); require wp-load.php; require wp-admin/includes/upgrade.php; wp_install('Test','admin','user@example.com',true,'','pw');`
   Copy `wp-content/database/.ht.sqlite` aside as the fresh snapshot (`ls` hides dotfiles). If a restored snapshot makes wp-admin redirect to `upgrade.php`, run `wp_upgrade()` once from CLI and re-snapshot.
6. Load only the classes under test from a `wp-content/mu-plugins/` file that `require_once`s them straight from the task worktree (the whole plugin may need a theme).
7. CLI scenarios: `wp_set_current_user(1)`, `$_POST = [...]`, call `edit_user($id)`; make `wp_die` throw via the `wp_die_handler` filter. Run a baseline BEFORE registering your hooks.

# php -S + Playwright: the first page load hangs

`php -S` is single-threaded. Chromium opens speculative idle connections; the server blocks on the first one that never sends a request, so even `curl` to the same port times out
(`Accepted` with no matching `Closing` in the server log). Symptom: `page.goto` times out at 30s while an earlier plain `Invoke-WebRequest` worked.
Fix: run PHP on port B and a ~40-line `ThreadingHTTPServer` pass-through proxy on port A (HTTP/1.0, one backend connection per request, copy headers except hop-by-hop, pass multiple `Set-Cookie`).
`WP_HOME` stays on port A. Start both with PowerShell `Start-Process -PassThru`, write the PIDs to a file, stop them with `Stop-Process -Id` (never by image name - other sessions run php/python).

# Test-script traps hit on the way

- A Bash heredoc with an odd number of single quotes in a Python file aborts the whole call (and the earlier heredoc in the same call is never written) - use the Write tool for scripts.
- After a WP save the redirect URL carries `updated=1`, not `updated=true`; assert on the page text ("User updated").
- Role ORDER depends on how the state was built (tick order vs. existing order); compare sorted unless order preservation is the thing under test.

# Update 2026-10-08 (independent REVIEW session of the same task, PR #555)

A reviewer can rebuild this harness in ~10 minutes and it is worth it for any wp-admin / login / role change: the second, independent run (own `edit_user()` script + own Playwright) reached the same verdict as the implementer's and added one finding the PR's own tests did not have.
- Install without wp-cli: `wp-config.php` with the SQLite drop-in (`db.copy` -> `wp-content/db.php`, replace the two `{...}` placeholders), then a 4-line `install.php` that sets `WP_INSTALLING`, requires `wp-load.php` + `wp-admin/includes/upgrade.php` and calls `wp_install(...)`.
- The WHOLE plugin boots on bare WP 7.1.3 with no theme: `wp-content/mu-plugins/rev.php` that just `require_once`s the plugin main file (visit-platform.php). That gives the real `login_redirect`, `admin_init` redirect and every hook, not only the classes under test.
- Calling the real `edit_user($id)` from a CLI script needs `nickname` and `email` in `$_POST` (else it returns a WP_Error and NOTHING saves, which looks like the feature failing); create test users with a per-run suffix, the SQLite file persists between runs.
- `php -S` did NOT stall in this run (13 checks, 5 fresh browser contexts, PHP 8.5.6) - the idle-preconnect hang above is intermittent. Keep the threaded proxy as the safe default, but do not conclude the harness is broken if a plain `php -S` works. Stop the server by the PID that actually listens (`Get-NetTCPConnection -LocalPort`), bash `$!` was a wrapper PID.
