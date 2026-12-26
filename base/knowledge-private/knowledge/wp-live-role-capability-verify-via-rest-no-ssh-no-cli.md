---
title: Verifying a live WordPress role-capability change with no SSH/WP-CLI, using only the core REST API
source: Task 869ecnnyg (a client Insights) — strip manage_options from a plugin API-user role
type: pattern
date_integrated: 2026-08-03
tags: [wordpress, rest-api, verification, security, no-ssh, shared-hosting]
relevance_to_jengo: Several a client Insights test/prod sites are DirectAdmin shared hosting with no SSH — this is the repeatable playbook for verifying role/capability changes without WP-CLI or a browser tool.
---

# Verifying a live WordPress role-capability change with no SSH/WP-CLI

## Core Claims

1. A WordPress role's live capabilities can be proven present/absent via the core REST API alone, with no WP-CLI, no SSH, and no browser tool — by using a *capability-gated core route as an oracle*, not by trying to read the role object directly.
2. `/wp/v2/roles/{role}` is NOT always available (absent on this site, likely an older WP core version or a restricted REST config) — do not rely on it as the verification method; always have a fallback.
3. Role capabilities are read live from the role definition on every request (not cached per-user) — regenerating a role via `add_role()`/`remove_role()` in an activation hook takes effect immediately for any application password created *before* the regeneration, no new credential needed.
4. WordPress's REST plugin-management endpoint (`/wp/v2/plugins/{plugin}`) can force an activation hook to re-run on an *already-active* site (deactivate then reactivate via `PUT status`), which is exactly what's needed when a role's capabilities are "cached at activation, not recomputed on every load."
5. A vault-stored secret can be stale even with no formal rotation event, if a human changed the value directly through the site's own admin UI — always verify a fetched credential against the live system before trusting it for a regression check.

## Key Concepts

- **Capability-gated core route as oracle**: pick a WordPress core REST route whose `permission_callback` checks exactly the capability under test. `GET /wp/v2/settings` requires `manage_options` specifically (`WP_REST_Settings_Controller`) — perfect for proving/disproving that one capability without needing a roles-listing endpoint at all. The same trick generalizes: pick any core route gated on the capability you're testing.
- **Probe user**: a temporary WP user created with *only* the role under test (no other role), so any capability check against that user is unambiguously about the role, not inherited/administrator capabilities.
- **Basic Auth vs Application Passwords**: WordPress's REST API does NOT authenticate Basic Auth with a real account password — only with an Application Password (the "xxxx xxxx xxxx xxxx xxxx xxxx" format, created via `POST /wp/v2/users/{id}/application-passwords`). Using the real password returns a silent 401 that looks like "not allowed" rather than "bad credentials," which is easy to misdiagnose as a permissions failure instead of an auth-method failure.
- **Un-encoded slash in REST plugin route**: `PUT /wp/v2/plugins/{plugin}` expects `{plugin}` as `folder/file` — many servers 404 if the slash is percent-encoded (`%2F`). Use `curl -g` and pass the literal slash unescaped, not `%2F`.
- **Non-REST-exposed options**: a plugin's own settings (e.g. an API-key option registered via `register_setting()` without `show_in_rest`) are invisible to `/wp/v2/settings`. When you need the *current* value of such an option and only have API access, log into wp-admin the old-fashioned way: POST credentials to `wp-login.php` with a cookie jar (`curl -c/-b jar.txt`), then GET the admin page that renders the value and scrape the HTML input's `value=` attribute. This works with a curl-only, browser-less session.

## Key Relations

- Task DoD requiring "deactivate/reactivate the plugin so the live role actually loses the capability" ⇒ requires a *forcing* mechanism, because activation hooks don't re-run on code deploy alone; the REST plugins endpoint status toggle is that forcing mechanism when there's no WP-CLI (`wp plugin deactivate && wp plugin activate`) available.
- Sync/automation REST routes gated by a custom `X-API-Key` check (not by `current_user_can()`) ⇒ the account role's capabilities are provably irrelevant to that code path; tracing the `permission_callback` chain is what proves a capability-removal PR is safe, rather than just hoping the smoke test doesn't break something.

## Architecture / Mechanism

Full verification sequence used (a test site on DirectAdmin shared hosting, no SSH):

1. FTP-download the live plugin file first — confirm current deployed state before touching anything.
2. `POST /wp/v2/users` (admin Basic Auth via Application Password) with `roles: ["target_role"]` — if the role doesn't exist yet, WP returns `400 rest_user_invalid_role` (this itself is informative: it means the activation hook that creates the role hasn't fired on this install yet).
3. If needed, force-create the role first: `PUT /wp/v2/plugins/{plugin}` with `status: inactive`, then `status: active` (un-encoded slash, `curl -g`).
4. Now create the probe user with the target role (should succeed), then `POST /wp/v2/users/{id}/application-passwords` to get Basic-Auth-usable credentials for it.
5. Call the capability-gated oracle route (`GET /wp/v2/settings`) as the probe user → 200 = capability present, 403 = absent. This is the **before** baseline (old code still live).
6. Deploy the fix via FTP, `PUT` deactivate + `PUT` activate again (forces the plugin's activation hook to re-run with the new code, which does `remove_role()` then `add_role()` fresh).
7. Re-call the same oracle route with the **same** application password (no need to regenerate — capabilities are read from the live role definition on each request) → confirms the **after** state.
8. Clean up: `DELETE` the probe user (`?force=true&reassign=<admin_id>`) — the deletion response body echoes the user's full `capabilities` map at time of deletion, which is a nice final piece of hard evidence to quote in the PR/ClickUp comment.

For the regression check (does removing this capability break the automation account's actual job): call the real sync endpoints (with the real, LIVE `X-API-Key` — fetched via cookie-session HTML scrape when the vault copy proved stale) and confirm they still return 200 with the expected side effect, then delete the test artifacts created.

## Implications for Jengo

- This is the go-to playbook for verifying WordPress role/capability tickets on any a client Insights (or similar shared-hosting WP) environment where SSH/WP-CLI is unavailable and a browser tool isn't available in a headless orchestration session — no need to fall back to a human-only hand-off for this class of DoD item.
- When a task's "how to test" section says "check via WP-CLI" but the environment has no SSH, don't treat that as a hard blocker — translate the WP-CLI check into an equivalent REST-API oracle-route check.
- Always sanity-check a vault-stored operational secret (API keys, not just passwords) against the live system before using it in a verification step — a vault entry can go stale from an out-of-band UI change with zero rotation event and zero error surfaced, it just silently 401s and looks like the wrong thing is broken.

## Connections to Existing Knowledge

- Complements `dual-vault-desync-prod-credential-rotation-not-propagated.md` (that one is about two DIFFERENT vault *systems* diverging; this one is a single vault entry going stale against the live site with no rotation event at all — a narrower but related trust-the-vault-blindly trap).
- Complements `signalr-hub-auth-verify-via-negotiate-endpoint-no-browser-needed.md` (same underlying principle — "is this actually a UI render or just an authorization gate on a well-defined HTTP entry point" — applied here to WP REST capability checks instead of a SignalR negotiate call).
- Relevant to any future a client Insights security-audit follow-up task (869ecnny1 through 869ecnnyg series) that needs live before/after proof of a permissions change on shared hosting.

## Actionable Takeaways

- Reach for a **capability-gated core REST route as an oracle** before assuming a role-capability check needs WP-CLI, SSH, or a browser.
- Remember Application Passwords, not real account passwords, for any WP REST Basic Auth — a silent 401 there is an auth-method bug, not a permissions verdict.
- Use `curl -g` with a literal (non-percent-encoded) slash for `/wp/v2/plugins/{folder/file}`.
- Treat any vault-stored API key used by a live sync/automation path as *possibly stale* — verify against the live value (via an authenticated admin surface) before trusting it in a regression check, especially when the key hasn't been touched by this session before. Confirmed a second time on a sibling task: the vault credential 401'd on the live sync endpoint; the real key only turned up by cookie-scraping the plugin's admin settings page.
- `python deploy-wordpress-plugin.py --target test --yes` (repo root of a client-platform) can throw `UnicodeEncodeError` on this host's default cp1252 console because the plugin's `Version:` header string carries a leading BOM character — prefix the run with `PYTHONIOENCODING=utf-8` rather than treating it as a deploy failure.
