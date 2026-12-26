---
title: jengo-live-meeting - a merge to develop IS a deploy (deploy.yml), and a default-on feature ships before its runtime config does (task 4790 review)
source: JengoWork board 6 task 4790 review, jengo-live-meeting PR #89 merged a3d8a0d, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [jengo-live-meeting, deploy, review, merge, default-on, runtime-config, 4014, 4790]
relevance_to_jengo: a reviewer merging here is also pushing to production; check what the merged code does on a host that lacks its env before approving
---

# What changed since the 604 note

[[jengo-live-meeting-deploy-drift-604]] says production (C:\meeting) has no update mechanism. That is stale. The repo now has
`.github/workflows/deploy.yml`: every push to `develop` runs unit + Playwright tests, then `deploy_update.py` (upload, restart
the scheduled task, wait while a meeting is live, smoke-test https://<dev-host>/meeting/). The deploy step is
skipped (warning only) when the `VAULT_API_KEY` secret or the two `JENGO_VAULT_*` variables are missing, and the <ci-account> PAT
cannot read Actions runs (403), so from this host it is NOT verifiable whether a given merge actually deployed.

So a review verdict of "approved, merge" on this repo is a production change. `develop` is the deployment branch, `master` the
release line (PR #46 develop -> master exists).

# The 4790 shape worth reusing

PR #89 makes the meeting end start the Jengo run, default ON. The live tool has no `JENGO_AGI_INTAKE_URL/KEY` and jengo-agi
PR #209 (the endpoint it calls) was still open at merge time. Merged anyway, because the designed behaviour for that state is
the right one: a start that cannot happen is recorded as a Failed run on the report (nobody pressed a button, so nobody would see
a 503), the button is the retry, and nothing blocks ending the meeting. Consequence to state in the review comment: until the env
is set, every ended meeting with 30+ spoken words shows Failed.

Review checks that mattered and are cheap to repeat for any "automatic trigger replaces a button" PR:
- the duplicate guard must be stronger than the button's (any earlier run, not just a live one) and check+insert must share a tick;
- the WebSocket host `end` is not idempotent (room stays in `rooms`, second end re-saves and re-extracts), so test an end twice;
- the trigger must run after the work whose output the session reads (draft extraction), including when that work failed;
- spawn the real server and end over the real socket; unit tests on the service alone cannot see the wiring.

# Local review recipe (worked)

`node --test --test-force-exit` (706 tests; 3 files red on develop too: UV_HANDLE_CLOSING libuv assertion on Windows teardown) and
`JENGO_E2E_PORT=<free> JENGO_E2E_SCRATCH=C:/temp/<own dir> npx playwright test` (42 tests, ~1 min) - own port and scratch dir
because the scratch dir is wiped at start and other sessions share the host.

## Update 2026-10-05 (task 4878 review): a PR worktree here has no node_modules

`<jengo-root>-live-meeting-<task>` worktrees are created without `node_modules`. Tests that boot `server.js` (local-signup-allowlist, iam-only, ...) then fail with
`server did not start`, which looks like a regression but is just missing deps. Fix for a review: `New-Item -ItemType Junction -Path <worktree>
ode_modules -Target <jengo-root>-live-meeting
ode_modules`
(gitignored, `git status` stays clean), run the tests, then remove ONLY the link with `cmd /c rmdir <worktree>
ode_modules` (never Remove-Item -Recurse, it would follow into the base checkout).
For a quick look at login-page text without Apple/Google: boot the server with `AUTH_ALLOW_LOCAL=1 AUTH_ALLOWED_DOMAINS=company.com`, open `login.html?error=<code>&provider=Apple` in Playwright, and pick the
language with `localStorage['jengo.lang']` (the page ignores the browser locale). Kill only the server PID you launched.
