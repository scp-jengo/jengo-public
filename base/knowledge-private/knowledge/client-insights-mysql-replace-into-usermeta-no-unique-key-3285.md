---
name: a client-insights-mysql-replace-into-usermeta-no-unique-key-3285
description: MySQL REPLACE INTO against wp_usermeta (or any table with no UNIQUE key on the lookup columns) silently inserts a duplicate row instead of updating — caught live via a never-before-executed test
metadata:
  type: project
---

Task 3285 (a client Insights, automated prod-to-test restore + account
normalization) shipped a WordPress token-secured PHP migration script whose
account-demotion step used `REPLACE INTO wp_usermeta (user_id, meta_key,
meta_value) VALUES (...)` to overwrite a disabled account's `wp_capabilities`
and `wp_user_level` rows. This silently did nothing: MySQL's `REPLACE INTO`
only replaces a row when a `PRIMARY KEY`/`UNIQUE` constraint collision
occurs — real WordPress's own `wp_usermeta` schema (confirmed against
`wp-admin/includes/schema.php`) has NO unique key on `(user_id, meta_key)`,
only an auto-increment `umeta_id` primary key plus plain (non-unique)
indexes on `user_id` and `meta_key`. So every `REPLACE INTO` call just
INSERTed a brand-new duplicate row; the original admin-capabilities row
stayed first and kept winning any single-value `get_user_meta()`-style
lookup — a disabled account's demotion silently never took effect.

**Why:** A live end-to-end test (`wp-migrate-token-livetest.php`) already
existed in the repo from a prior session's WIP but had never actually been
executed — this session ran `php -d extension_dir=... -d extension=php_mysqli.dll`
against it for the first time and 3 of 25 assertions failed
("demoted to subscriber-only"). Fixed with an explicit delete-then-insert
helper (`set_usermeta()`): `DELETE FROM wp_usermeta WHERE user_id=? AND
meta_key=?` then `INSERT`. This is the same pattern WordPress core's own
`update_user_meta()` effectively achieves via its own lookup-then-branch
logic — `REPLACE INTO` is not a safe drop-in substitute for it on any table
without a real unique constraint on the natural key.

**How to apply:** Before trusting any `REPLACE INTO` against a WordPress
core table (`wp_usermeta`, `wp_postmeta`, `wp_options` is the one common
exception — `option_name` IS unique there) or any other table without a
verified `UNIQUE`/`PRIMARY KEY` on the exact columns being "replaced" by,
check the schema first. More generally: a WIP test file sitting in a repo
that was clearly written but never run (no CI reference, no "ran and
passed" claim in AGENT_PROGRESS.md/PR body) is not evidence the code it
tests actually works — run it before trusting the surrounding claims, even
when the code otherwise reads as careful and well-commented. See
[[jengo-agi-worktree-self-report-2976-pr172-review]] for the general
"verify, don't inherit a prior session's confidence" pattern.
