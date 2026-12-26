# Legal Platform 3761 review: a branch that rewrote main.py as CRLF, a route sweep that found an ungated public route, and what breaks when two PRs' test harnesses meet

**Date:** 2026-10-22 - **Task:** 3761 (JengoWork board 70), PR #3 <github-org>/legal-platform, merged as bb2bf00 into develop, task to testing (review_confidence 78, test_confidence 62).
**Related:** [[legal-platform-multi-tenant-3761-import-time-globals-path-prefix-and-coachos-fallback-traps]], [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]]

## 1. `git diff --stat` said 5623 lines in app/main.py; the real change was 68+/267-

The implementation session had saved the whole 109 KB file with CRLF endings (develop's copy is pure LF: `git show ref:file` byte count of `\r\n` = 0 vs 2712). Detect it before reading a diff: `git diff --ignore-space-at-eol --stat base..head -- file`, or count `\r\n` in the blobs. It also turns the merge with a sibling that edited the same file into a whole-file conflict. Fix order that worked: commit "restore LF" first, THEN `git merge origin/develop`; only 4 real hunks remained. Note the repo is mixed (tests/*.py and app/tenants.py are CRLF in develop), so the rule is "do not change the endings of a file that already has a convention", not "everything LF". The Edit tool rewrites a whole mixed file to one ending (61-line churn in a develop test file); for a file you did not create, patch at byte level and check `git diff --stat` stays at the lines you meant.

## 2. A route-table sweep beats reading 54 tests

The PR's acceptance line was "/{slug}/... serves that tenant only: unknown slug = 404, deactivated = 403". Iterating `main.app.routes` for every path containing `{slug}`, calling each method with an unknown and a deactivated slug and no credentials, found `POST /{slug}/api/intake/extract` answering 200 (public route, calls the LLM, never resolved the tenant). Page routes were already 404/403 because they read the tenant config. Pattern for any slug-in-path multi-tenant app: sweep, assert the final status is the expected 404/403, allow 401 (auth guard answered first) and 422 (body validation ran first) because both serve nothing, and mutation-check by removing the guard (the sweep failed on exactly that route). Fix was one line, `get_tenant_config(slug)` at the top of the handler.

I tried the stricter variant too (resolve the tenant inside `get_current_user` so anonymous API calls get 404 instead of 401) and reverted it: the merged roles PR pins "anonymous = 401, nothing leaks" in `test_unknown_or_malformed_tenant_is_404`. Do not tighten behaviour another merged PR has a test for; name it as an uncertainty instead.

## 3. Merging two PRs that each brought their own test harness

- develop's `tests/conftest.py` has an autouse fixture that creates `tmp_path/tenants` and monkeypatches `main.TENANTS_DIR`; the PR's self-contained fixture then did `mkdir()` on the same directory -> `FileExistsError` in 100+ tests. Use `mkdir(exist_ok=True)`.
- Tests that hard-code migration numbers (`== [1, 2, 3]`, "inject migration 4 as the broken one") break the moment a sibling adds migration 4. Derive them: `LATEST = MIGRATIONS[-1][0]`, `NEXT = LATEST + 1`, and capture `REAL_MIGRATIONS = list(tenants.MIGRATIONS)` at import, because tests monkeypatch the list.
- A sibling's helper that ran "on every connection" (`_migrate_auth` inside `get_tenant_db`) became numbered migration 0004. One sibling test relied on the old semantics (insert a legacy `notaris` role row, reconnect, expect `admin`). Faithful rewrite: delete the `schema_migrations` row for 4, run `migrate_all` (what startup does), then assert. Same assertions, new mechanism.

## 4. Shell trap hit while writing this up

`git clone ... | tail -2` swallowed the clone failure, `cd "$W" && ...` was skipped, and the following `;`-separated `git sparse-checkout set ...` ran in the SHARED knowledge clone: MSYS rewrote `/events/x` into `C:/Program Files/Git/events/x` and sparse checkout was switched on (tracked files dropped from the worktree, `git status` looked almost unchanged). Recovery was `git sparse-checkout disable` (0 `S` entries in `git ls-files -v`, status line count identical, HEAD unchanged). Rule: never chain git commands after a possibly-failed `cd`/clone with `;`; use `git -C "$W"` and check `rc=${PIPESTATUS[0]}` of the clone before anything else.

## Verification record

153 pytest tests (98 roles/SSO/version + 55 tenancy), live uvicorn on a scratch DATA_DIR: CLI create/list/duplicate/reserved, two offices with their own names, unknown 404, deactivated 403, `/` redirect. Not run: real notaris.db adoption, live server, browser.
