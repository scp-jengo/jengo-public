---
title: Playwright config module scope runs again in every worker - gate destructive setup on TEST_WORKER_INDEX (task 4038, jengo-live-meeting)
source: JengoWork task 4038 (backlog refinement), <github-org>/jengo-live-meeting playwright.config.js
type: discovery
date_integrated: 2026-09-24
tags: [playwright, windows, eperm, e2e, config, worker, jengo-live-meeting, concurrent-runs]
relevance_to_jengo: This host runs several agent sessions on Windows. A Playwright config with side effects at module load breaks the whole e2e suite here while Linux CI stays green, and two runs at once trample each other.
---

# Playwright config with side effects at module load

## What was wrong
`playwright.config.js` (PR #45) ran `fs.rmSync(SCRATCH)` at module scope. Playwright loads the config in the runner AND again in every worker process (`workerProcessEntry` -> `_loadIfNeeded` -> `configLoader.deserializeConfig`). By the time a worker loads it, the runner's `webServer` already holds `jengo-e2e.db` open, and on Windows deleting an open SQLite file is `EPERM`. Result: `npx playwright test` dies before any spec on the Windows host; Linux CI unlinks open files happily, so nothing caught it.

## Non-obvious facts (verified in the installed playwright 1.62 source)
1. **`TEST_WORKER_INDEX` is set in the worker's constructor, before the config is loaded.** So `if (!process.env.TEST_WORKER_INDEX)` is a reliable "am I the runner" guard for wipe/mkdir/port-picking code in the config file. Anything that must be identical in both (`process.env.X = SCRATCH`) stays unconditional.
2. **Workers inherit the runner's env**, so an env override (`JENGO_E2E_SCRATCH`, `JENGO_E2E_PORT`) set by the user propagates without extra plumbing.
3. **Secondary trap on this host:** `os.tmpdir()` is an 8.3 short path (`ADMINI~1`); jengo-live-meeting's server `fs.watch`es the transcripts dir and libuv can assert on it. A scratch path built from `os.tmpdir()` should be `fs.realpathSync.native`-resolved after `mkdirSync`. Confirmed for unit tests (see [[jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash]]); NOT yet confirmed for the e2e suite, so the refined ticket says so.
4. Two concurrent runs with a fixed scratch dir and fixed port (34577) delete each other's folder and fight over the port; per-run env overrides are the fix, default-vs-default still collides.

## Reuse
Any repo whose Playwright config does `rmSync`/`mkdirSync`/port allocation/temp DB creation at top level: gate it on `!process.env.TEST_WORKER_INDEX`. When a Windows-only `EPERM ... Temp\...` shows up before the first spec, suspect config-load side effects in workers before suspecting the specs.


## Update 2026-09-24 (task 4014 implementation session): 8.3 temp path CONFIRMED to break the e2e suite; the same guard already sits on PR #47
- Fact 3 above is no longer "unconfirmed for e2e": with the default TEMP (`ADMINI~1` short path) 25 of 26 Playwright specs failed at `page.goto('/')`; with `TEMP=C:\temp\e2e-4014 TMP=C:\temp\e2e-4014` set for the `npx playwright test` process all 26 passed (no config change). A `realpathSync.native(os.tmpdir())` in the config would therefore fix local Windows runs; CI on Linux is unaffected either way.
- jengo-live-meeting PR #47 (task 4014) already contains the `if (!process.env.TEST_WORKER_INDEX)` guard around `fs.rmSync(SCRATCH)` in `playwright.config.js`, written by an earlier 4014 session. Whichever PR merges second will conflict on those lines: reconcile by keeping one guard.
