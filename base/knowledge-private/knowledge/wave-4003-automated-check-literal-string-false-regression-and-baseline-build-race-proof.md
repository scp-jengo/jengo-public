# Wave 4003: "automated check failed" was a literal string match on prose; prove a race fix against a baseline build

Task: JengoWork board 76 (Wave, <github-org>/wave), task 4003, multi-timeframe signal dashboard. 2026-09-23.

## What happened
- A previous session shipped the feature straight to `develop` and tagged `main` (v0.3.0-v0.3.2). The repo has never had a PR.
- A comment then appeared: `Automated check failed (regression #1): ... did not contain expected "JSON with aggregate.score and 5 timeframes"`, followed by "Reverting to the in-progress lane". The task landed back in `todo` and was dispatched as fresh work.
- The failure comment quotes the live response, and the response DOES contain `aggregate.score` and 5 timeframes. The verifier compared the response to its own prose description as a literal substring, which can never match.

## Rules that fell out
1. When an automated regression comment quotes a response, read the quoted body against the expectation before believing the regression. A prose expectation ("JSON with X and Y") cannot be substring-matched; the comment is a false positive if the quoted body has X and Y. Re-probe the live endpoint yourself and say so plainly in one comment.
2. "Live and verified" does not mean "nothing to do". Read the shipped code against the task text and the stack rules. Here: the picker was buttons where the task said dropdown, and `SignalBoard` fetched with no cancellation, so a slow response for the old pair overwrote the new pair (BTC 84k shown under the ETH selection until the next 30s refresh). Ship the real gaps as a small PR to develop; do not rebuild the feature.
3. A repo with no PR history can still be checked via `git worktree list` + `gh pr list --state all` (empty) + `git log scp/develop`; the wave local checkout is the pre-rebuild snapshot, so read the real code with `git show scp/develop:<path>` after fetching via the SSH alias (see memory wave-board76-local-checkout-is-pre-rebuild-snapshot).

## Proving a race fix with a baseline build (reusable)
A test for a race is only worth something if it fails on the old code. Recipe used here:
- `git worktree add --detach <tmp> scp/develop`, `npm ci && npm run build` in its `frontend/` = baseline dist.
- Start two instances of the SAME backend on spare ports with different `STATIC_DIR` (`PORT=3811 STATIC_DIR=<new dist>`, `PORT=3812 STATIC_DIR=<old dist>`); the backend serves the SPA itself.
- One async Playwright script, run against both. Results: new 10/10, baseline 6/9 (dropdown missing + both race scenarios failed).
- Race scenarios: route-delay the FIRST BTC request 5s, switch to ETH at ~1s, wait for the slow response to land, assert the displayed price is ETH's. Second scenario: load BTC, delay the next ETH request 3s, assert BTC's price is not shown while ETH loads.
- Kill by the LISTENING PID from `netstat -ano` (the `$!` PID is the npx wrapper and may already be gone), never by image name.

## Driving an OIDC-gated SPA in a test without credentials
For a test run against a local instance, seed the SPA's persisted client state (zustand `persist` stores) with `context.add_init_script` and stub the session-check call with `page.route(..., fulfill json)`. Everything else (signals, Binance data) stays real. Use `get_by_text(..., exact=True)`: `text=` is a case-insensitive substring and also matched the chart footer.

## Side notes
- Node's built-in runner needs no new dependency: `tsx --test src/services/x.test.ts` (list files explicitly; glob support differs across Node 20/22). Exclude `*.test.ts` in `tsconfig` so `tsc` does not emit them into `dist`.
- `gh` keyring is dead host-wide; `GH_TOKEN` from vault entry works for <ci-account> repos. `gh pr edit` still needs REST PATCH (`gh api -X PATCH repos/o/r/pulls/N -F body=@file`); `gh pr ready` worked.
- Mistake to avoid: printing the vault-api credential output (even truncated with `[:200]`) shows the start of the `password` field. Pipe it into a variable, never to the terminal.

Related: [[a client-platform-backend-frontend-headless-verify-via-playwright-route-mock]], [[headless-verify-async-race-condition-playwright-sync-api-thread-error]], [[clickup-attachment-predates-later-pr-round-false-regression-891]].
