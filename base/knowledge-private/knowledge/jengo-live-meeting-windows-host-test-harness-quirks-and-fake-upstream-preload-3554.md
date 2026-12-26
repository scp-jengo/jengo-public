---
title: jengo-live-meeting on the Windows orchestration host - which test failures are pre-existing, and how to test a real server against a faked upstream
source: task 3554 (PR <github-org>/jengo-live-meeting#51) verification, 2026-09-24
type: tool
date_integrated: 2026-09-24
tags: [jengo-live-meeting, playwright, node-test, windows, testing, fetch-fake, github-auth]
relevance_to_jengo: a session verifying ANY jengo-live-meeting change on this host hits the same two red results before touching anything; knowing they are pre-existing saves the diagnosis, and the preload pattern is the way to cover server glue without a real third-party account
---

# What is already red on this host, and the preload-fake pattern

## Pre-existing failures (both reproduce on a pristine `origin/develop`)

1. **`npx playwright test` dies with `EPERM ... \Temp\jengo-e2e` before any spec runs.**
   `playwright.config.js` (added by #45) does `fs.rmSync(SCRATCH)` at module load. Playwright
   loads the config again in every worker, by which point the web server it started holds the
   SQLite file open, and Windows refuses the delete. Linux CI is fine, which is why nothing
   caught it. Filed as JengoWork task 4038. Workaround used: an untracked copy of the config
   that wipes only when `process.env.TEST_WORKER_INDEX === undefined`, with its own scratch dir
   and port (`os.tmpdir()/jengo-e2e` and port 34577 are also shared by concurrent sessions on
   this host, so a shared config would clobber another session's run). Delete the copy before
   committing.
2. **`test/iam-only.test.js` reports a file-level failure** with
   `Assertion failed: !(handle->flags & UV_HANDLE_CLOSING), file src\win\async.c, line 94`
   at process teardown, while its 5 tests pass. A libuv teardown flake with
   `--test-force-exit` killing the child; identical on untouched develop. Do not chase it.

To prove "pre-existing", check out `origin/develop` detached, junction `node_modules` in
(`cmd //c mklink /J`), run the one test, then **`rmdir` the junction before**
`git worktree remove --force` so git cannot walk into the real `node_modules`.

## Other facts worth not rediscovering

- `node --test` (Node 22+) runs every `.js` under any `test/` directory, so a fixture or
  preload placed there gets executed as a test file. Write such helpers into a temp dir at
  runtime from the test itself.
- Repo trunk is **`develop`**. GitHub's default branch is `master`, and the task's technical
  notes said "branch master", but every feature PR merges into develop and `master` only
  receives release merges. Base PRs on develop.
- The ambient `GH_TOKEN` on this host is the <ambient-account> account, which gets a 404 on
  <ci-account> repos (looks like "repo missing"). Use the <ci-account> token inline as
  `GH_TOKEN=...` for `gh`; `git push` works through the `github.com-<github-org>` SSH alias.
  Extract the token with a small script that prints nothing, never the
  whole credential record.
- Fresh worktree needs `npm ci --ignore-scripts`
  ([[better-sqlite3-13-npm-ci-ignore-scripts-prebuilds-host-has-no-visual-studio]]).
- Playwright's own browsers are in `C:\ms-playwright` (`PLAYWRIGHT_BROWSERS_PATH`), not under
  the user profile.

## Pattern: real server, faked upstream, no test-only seam in the product

Pure-logic tests cannot cover server glue (does page 2 re-send the same query? does saving a
preference touch Google?). Boot the real server with a preload that replaces `globalThis.fetch`
for the upstream host only:

- The test writes `fake.js` into its temp dir (`(${fn.toString()})()`), and spawns
  `server.js` with `NODE_OPTIONS=--require <tmp>/fake.js`. Other URLs pass through to the real
  fetch. The feed comes in via an env var (JSON), calls are appended to a log file the test
  reads to assert on count and parameters.
- Make the fake **enforce the upstream's real rules** (here: a page token is only valid for
  the query that issued it). A permissive fake tests nothing.
- Seed a fake credential file in the place the server reads it and point the DB and transcripts dirs at temp. Use a port no other test uses.
- Assert the negative too: "saving a preference makes no Google call" is a log-length check.
- Prove the test can fail: mutate the server (send a drifting `timeMin`) and confirm red,
  then restore from a saved copy and re-check the original line is back.
- Restart the server in the same test to prove persistence across a restart.

## Connections to Existing Knowledge

- [[google-calendar-events-paging-cursor-must-carry-the-query-window-3554]]
- [[jengo-live-meeting-mcp-server-4002-built-key-on-redirect-and-e2e-two-run-trick]]
- [[jengo-live-meeting-calendar-toggles-3554-scope-split-hard-predecessor-vs-policy-reversal]]

## Actionable Takeaways

- On this host, expect 2 red results in jengo-live-meeting before your change; compare against
  a detached pristine develop before spending time on them.
- Reach for the preload-fake pattern whenever a server's outbound call is the thing under test
  and no real third-party account is available.

## Update 2026-09-24 (task 3553 review): a hung `node --test` leaves orphan workers that lock the worktree

- Use `npm run test:unit` (`node --test --test-force-exit`). Plain `node --test "test/*.test.js"` (Node 24
  wants a glob, a bare `test/` directory is treated as a module path) never exits here because of the
  iam-only teardown crash above; when the tool timeout kills it, the spawned test workers survive.
- Those orphans keep `node_modules\better-sqlite3\prebuilds\win32-x64.node` and `jengo.db*` open in the
  review worktree, so `git worktree remove --force` fails with "failed to delete ... Invalid argument" and
  leaves half a directory behind. Find them with
  `Get-Process node | % { $_.Modules | ? FileName -like '*<worktree>*' }`, confirm the parent/start time is
  your own run, `Stop-Process -Id <pid>` (never by image name: other sessions run node here), then
  `Remove-Item -LiteralPath <dir> -Recurse -Force` and `git worktree prune`.
- The unit tests and the e2e both create `jengo.db` in the worktree root when no `JENGO_DB_PATH` is set.
- Verified result for reference: task 3553 merged state (PR + develop) = unit 347/348 (only iam-only),
  Playwright 26/26 with the temp config on port 34677.
