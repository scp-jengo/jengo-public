---
title: WordPress Edit User's single Role dropdown silently deletes every role but the first on save - fix with a checklist plus user_profile_update_errors / profile_update
source: task 5075 (Trip Planner / Visit Platform, PR #555), 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [wordpress, roles, users, edit_user, set_role, wp-admin, visit-platform, multi-role]
relevance_to_jengo: any WP project where accounts get a second role via add_role() (onboarding tools, passport/owner roles) is one admin save away from losing that role; a ticket saying "the UI only lets me pick one role" is this bug, not a UI nicety
---

# The bug is in core, and a save is destructive

Task 5075 symptom (meeting 9GBVCQ): "it has given you multiple roles here, but I can only select one in the interface."
Real cause, confirmed on a real WordPress core (7.1.3), not a stub:

- `wp-admin/user-edit.php` renders ONE `<select name="role">` and pre-selects only the first of the user's roles that the admin may grant.
- Every Update posts that value. `edit_user()` sets `$user->role`, `wp_update_user()` -> `wp_insert_user()` calls `WP_User::set_role()`, which unsets every role
  the user holds (it only early-returns when the user has exactly one role and it is the same).
- Result: `[subscriber, visit_platform_manager, visit_ondernemer]` + a first-name change => `[subscriber]`. Any save, not just a role change.

So "multiple roles" is a legitimate data state (`add_role()` in an onboarding tool creates it), but the stock UI cannot represent it and destroys it on the next save.

# The fix that worked (visit-platform `VISIT_Admin_UserRoles`)

1. Checklist in the Role row: render a `<tr>` on `edit_user_profile` (edit) and `user_new_form` (`'add-new-user'`, single-site only: multisite create does not go through `edit_user()`),
   a 10-line inline script moves it before the stock row, hides that row and sets `select#role.disabled = true` (so `role` is not posted). Without JS both show and server logic must still pick the checklist.
   A hidden `..._present` marker distinguishes "nothing ticked" (= no role) from "form had no checklist".
2. Save: hook `user_profile_update_errors` (fires inside `edit_user()` after `$user->role` is built, BEFORE `wp_update_user`; `$user` is a stdClass passed by reference):
   compute the target roles and `unset( $user->role )` so core never calls `set_role()`; on a NEW user set `$user->role = $roles[0]`.
   Apply the difference in `profile_update` / `user_register` (they fire AFTER core's `set_role`) with `remove_role()` / `add_role()` only for what differs.
   `edit_user_profile_update` is too early: it fires before `edit_user()`, so core's `set_role` would still run after it.
3. Keep core's rules: gate on `current_user_can('promote_users')` and `promote_user`, 403 when a submitted role is not in `get_editable_roles()`,
   keep roles the admin cannot grant (final = current roles that are not editable + ticked editable ones), never let someone remove their own `promote_users`.
4. Safety net for a dropdown-only post: if `$user->role` equals what the dropdown would have pre-selected (first editable role of the user) and the user has >1 role, `unset( $user->role )`.
   Without it any stale form or other plugin screen still wipes roles.
5. Do not unset `$user->role` and rely on the apply step alone for the no-JS case: `set_role($first)` then re-adding the rest gives the same final roles but fires `remove_user_role` / `add_user_role`
   for roles that never changed. A test with an event log on the stub user caught this (mutation test passed until the "no set_role ran" assertion was added).

Users list > bulk "Change role to..." (`users.php`) also uses `set_role()`; left alone on purpose (it means "make it exactly this role").

# Verification pattern that gave real evidence

Run real `edit_user()` / `wp_insert_user()` in a CLI script on a throwaway real WordPress (see [[real-wordpress-sqlite-admin-flow-harness-php-s-chromium-needs-threaded-proxy-5075]]),
with `$_POST` set as the form would post it, plus a baseline run BEFORE registering the hooks that shows the wipe. Then Playwright on the real wp-admin for the DOM move and the no-JS path.

# Redirect side (same task)

`login_redirect` only treated the owner role (`visit_ondernemer`) specially. An owner-without-organisation who was also a platform manager landed on the homepage; a pure platform manager
went to wp-admin first and was bounced to the dashboard by the `admin_init` hook. Fix: platform manager (and no admin/editor role) -> dashboard in `owner_landing_url()`,
same destination as `wp_admin_redirect_target()`. Compare BOTH resolvers in one matrix test for every role combination - they had silently diverged.
Could not reproduce why a team member first saw the Dutch page (no login on the live site); the homepage landing was the likeliest cause.

Related: [[wordpress-add-role-noop-on-existing-slug-rename-self-heal-4428]] (same plugin, roles that already exist on live sites).

# Review result (2026-10-08, PR #555 approved and merged as abc88d47)

Independent real-core run (own harness, WP 7.1.3 + SQLite, see [[real-wordpress-sqlite-admin-flow-harness-php-s-chromium-needs-threaded-proxy-5075]]): all save paths behave, including order stability, "nothing ticked", dropdown-only unchanged vs explicit change, self-lockout, forged role (403), non-editable role kept, new user with 1/2/0 roles.
One non-blocking finding, a general trap for this hook shape: state captured on `user_profile_update_errors` (static `$pending`) and applied later on `user_register` / `profile_update` survives a REFUSED save. `edit_user()` returns the WP_Error after the hook ran, so a later `wp_insert_user()` in the same PHP request gets the stale role set. Unreachable in wp-admin (nothing registers a second user after a failed create), but it is a one-line close: skip capturing when `$errors->has_errors()`.
Merge note: a develop merge touches only AGENT_PROGRESS.md for this PR (both entries kept); the 3 red CI jobs (Docker image, k6, Playwright smoke) are red on develop too and are unrelated to WordPress-only changes.
