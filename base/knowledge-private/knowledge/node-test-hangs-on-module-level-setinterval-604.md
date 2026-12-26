---
title: "node --test hangs forever when the required module has a top-level setInterval — use --test-force-exit, and guard server.listen behind require.main"
source: task 604 (jengo-live-meeting), 2026-08-25
type: pattern
date_integrated: 2026-08-25
tags: [node, testing, node-test-runner, express, technical]
relevance_to_jengo: applies to any Express/WS single-file server in this ecosystem that gets a first unit-test file added — jengo-live-meeting, jengo-web, and similar Node services all have module-scope timers/intervals
---

# `node --test` hangs when it requires a server.js with a module-level `setInterval`

## Core claims

1. `node --test some.test.js` normally exits once all tests finish, but it does
   NOT force-exit the process — if a `require()`d module leaves an open handle
   on the event loop (a `setInterval`, an open listening socket, etc.), the test
   run completes and prints results, then the process just hangs indefinitely.
2. A single-file Express/WS server (this repo's `server.js`) commonly has
   module-scope housekeeping timers (here: a 60s `pkceStore` cleanup interval
   for OAuth PKCE state) that exist purely for the long-running production
   process and were never meant to interact with a short-lived test run.
3. Node 22+'s `--test-force-exit` flag is the correct fix — it force-exits once
   the test run itself is done, regardless of what else is still on the event
   loop. It does not affect which tests run or their results, only whether the
   process exits afterward.
4. A complementary, often better structural fix for THIS class of file (a
   server whose `server.listen(...)` call is unconditional at module scope): gate
   the listen call behind `if (require.main === module) { server.listen(...) }`
   and add a `module.exports = { ...internals }` at the end. This makes the
   file both a normal CLI entry point (`node server.js` in production — where
   `require.main === module` is true) and a requireable module for deterministic
   unit tests of its internal functions, without ever starting a real listener
   or needing a live LLM/API key for logic that doesn't depend on one.

## Failure signature

`node --test test/foo.test.js` prints all test results (pass/fail counts,
`duration_ms`) and then the tool call itself times out / never returns control —
easy to misdiagnose as "a test is hanging" when actually every test already
finished; the hang is post-test-run process exit, not test execution.

## Implications for Jengo

- Before assuming a hung `node --test` run means an async test never resolved,
  check whether the required module has any `setInterval`/`setTimeout`/open
  socket at module scope — if the printed summary already shows `pass`/`fail`
  counts before the hang, it's this issue, not a real stuck test.
- When adding the FIRST unit test file that `require()`s a project's
  single-file server for the first time, add `--test-force-exit` to that
  project's `test`/`test:unit` npm scripts as part of the same change — don't
  leave it as a one-off local workaround, since CI/future sessions will hit the
  exact same hang.
- The `require.main === module` + `module.exports` pattern is worth applying
  proactively to any other single-file Express/WS server in this ecosystem the
  first time it needs real unit coverage of internal (non-HTTP-route) logic —
  it's a 3-line, zero-risk change (production entry point behavior is
  unchanged) that unlocks deterministic testing of logic otherwise only
  reachable through a live LLM tool-call decision or a full browser E2E flow.
