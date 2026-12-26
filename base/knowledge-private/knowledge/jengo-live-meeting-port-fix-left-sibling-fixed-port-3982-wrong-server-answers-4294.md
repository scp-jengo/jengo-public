# jengo-live-meeting: the "3981" port fix (PR #73) left a second shared fixed port behind: 3982 (task 4294 review)

Task 4294 asked for "no two test files in test/ bind the same fixed port". PR #73 (merged 2026-09-27) replaced 3981 in `folders-api` and `calendar-endpoints`, its own how-to-test (those two files together) went green 18/18, and the task sat in `review` looking done. It was not.

## What was still wrong

- `calendar-endpoints.test.js` restarts its server mid-file (the "still there after the server restarts" test) on a hard-coded `startServer(3982)`. PR #73 only touched the *first* `startServer(3981)` call.
- `meeting-control.test.js` (landed via PR #54, after the task was written) binds `PORT = 3982` for its whole run, plus `PORT2 = 3983` for its 502 test. `iam-only.test.js` binds 3979 (no clash, but "any other fixed-port test" was in the task text).
- Run together: 24/26, failing 3 of 3 times. The symptom is NOT `EADDRINUSE`: the restarted child fails to bind, but the test's `fetch` still gets an answer - from the *other file's* server - so the assertion reads `[undefined, undefined]` instead of `[true, true]`. Silent wrong-app, same family as `dual-bind-scope-port-collision-0000-vs-127001-silent-wrong-app-1303`.
- The full `node --test` run did NOT show it (timing), so a full-suite green is not proof. Only the pair (or a held port) shows it.

## Cheap proof recipe (deterministic)

1. `grep -rnE "PORT\s*=\s*[0-9]{4,5}|startServer\(\s*[0-9]{4,5}|listen\(\s*[1-9][0-9]{3,4}" test/*.js` - list EVERY fixed port, not just the one in the ticket title.
2. For any port that appears in two files (or twice in one file at different steps), run those two files together: `node --test --test-force-exit a.test.js b.test.js`.
3. Or hold the port yourself (`node -e "require('net').createServer().listen(3982,'<ip-address>')"`) and run the one file alone: its restart test then fails after ~52 s.

## Rules of thumb

1. A "fix the shared port" PR must be checked against a repo-wide sweep of fixed ports after it merges, not against the two files named in the ticket. A collision fix that only replaces the named number leaves the next-numbered port to collide (3981 -> the neighbour 3982).
2. Look at *every* call site of the port helper in a file, not just the one in `test.before` - restart/second-server steps are where the leftovers hide.
3. Files added to develop after a ticket was written (here meeting-control) are exactly where the ticket's own list of "both files" goes stale.

## What was done

Fresh PR #87 (merged, CI green): calendar-endpoints restart, meeting-control (both servers) and iam-only now use the inline `freePort()` the other six files already carry. Pair 24/26 x3 -> 26/26 x3; develop tip: 4 port-sharing files 40/40.

## Unrelated, left alone

`api-no-store.test.js` and `past-meetings-tenant-isolation.test.js` (added 2026-09-29/30 by tasks 4457 / 4343) crash on the same Windows libuv teardown assertion as `iam-only` (`UV_HANDLE_CLOSING`, `src\win\async.c:94`), intermittently, with all their assertions passing. So "full suite passes on Windows apart from iam-only" is no longer literally true. Likely the 8.3-tmpdir/fswatch issue in `jengo-live-meeting-windows-8dot3-tmpdir-crashes-spawned-server-libuv-fswatch` (meeting-control avoids it with `fs.realpathSync.native`) - not verified.

## Process slip worth remembering

A status PUT that returns HTTP 422 must be read once, not retried: I looped it six times before reading the body. The body was `{"gate":"comment","missing":["comment"]}` - the JengoWork comment gate wants a comment on the task posted BEFORE the status move; `review_confidence` had already landed on its own PUT (200).

Related: `jengo-live-meeting-folders-api-red-is-a-deterministic-port-3981-clash-not-a-flake-3549`.
