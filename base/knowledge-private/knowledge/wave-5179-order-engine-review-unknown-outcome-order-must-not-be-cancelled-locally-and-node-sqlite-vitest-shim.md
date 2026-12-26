---
title: Wave order engine review (5179, PR #18) - an order with an unknown outcome must not be marked cancelled locally, and how to test better-sqlite3 code on a host that cannot build it
source: task 5179 (<github-org>/wave PR #18), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [wave, trading, order-state, review, vitest, better-sqlite3, node24, node-sqlite]
relevance_to_jengo: any review of order/payment/side-effect code with a "pending, error, cancel" state machine; any session that must run better-sqlite3 code on this host
---

# 1. A network error is not a failed order

`OrderExecutor.place()` stores `status = "error"` when the Binance call throws (timeout, DNS, bad JSON). The
request may still have reached Binance. The merged-forward branch let `cancel()` take any order without a
`binanceOrderId` (pending, rejected, error) and write `cancelled` locally, with **zero Binance calls**. Confirmed
with a mocked fetch: timeout, then cancel returned 200 `cancelled`, 0 exchange calls; the order could still be live.
Same hole rewrote `rejected` rows to `cancelled`, which breaks an append-only audit trail.

**Rule for review:** in any state machine over an external side effect, split "definitely did not happen"
(local validation reject, exchange 4xx) from "unknown" (timeout, 5xx, unparseable body). A local action that asserts
the opposite of the exchange state (cancelled, refunded, deleted) on an unknown row is a bug. Until a client order id
exists to look the order up, the only honest answer is to refuse and say the outcome is unknown.
Fix applied in review: terminal states (filled, cancelled, rejected, expired) are never rewritten; `error` refuses
cancel with an explicit message; sync maps `EXPIRED`. The real fix (idempotent `newClientOrderId` = the local UUID,
36 chars fits Binance's limit; look up by `origClientOrderId`) went to follow-up task 5197 because it cannot be
verified without a Futures testnet key.

Also seen: `req.body` destructured without a null guard (POST with no body gives 500), `qty` accepted as a string
and stored in a REAL column, `parseInt("abc")` into `LIMIT ?` gives an SQLite datatype mismatch (500). Spec said
"400 on invalid input".

# 2. Running better-sqlite3 code on this host (Node 24)

`user@example.com` has no prebuilt binary for Node 24 on win32 and `node-gyp` has no Visual Studio here
(`prebuild-install` with and without `-r napi` both say "No prebuilt binaries found"). `tsc` still works, tests that
import the store do not. Workaround that exercised the **real** route + executor + store SQL in vitest:

- `vi.mock("better-sqlite3", ...)` with a tiny class over Node's built-in `node:sqlite` `DatabaseSync` (`pragma`
  no-op, `exec`, `prepare().run/get/all`). Get the module with `process.getBuiltinModule("node:sqlite")` - a static
  `import "node:sqlite"` is rewritten by Vite to `sqlite` and fails to load.
- `vi.stubGlobal("fetch", ...)` to script Binance responses and record URL/method/body.
- `vi.mock("./routes/auth.js", ...)` to stub `getSession` (sessions live in a non-exported Map).
- Fastify `app.inject(...)` for the routes.

Do not commit this shim as a repo test (`node:sqlite` needs Node >= 22.5, repo `engines` says >= 20); use it as a
throwaway review harness and delete it. See the related note on better-sqlite3 13 prebuilds:
[better-sqlite3-13-npm-ci-ignore-scripts-prebuilds-host-has-no-visual-studio](better-sqlite3-13-npm-ci-ignore-scripts-prebuilds-host-has-no-visual-studio.md)
(v13 ships prebuilds; the Wave backend pins ^11.10, so bumping it is part of follow-up 5197).

# 3. Reconciliation verification trick

For "deleted branch tip == PR head" on branches already deleted: `gh api repos/<o>/<r>/events` keeps `PushEvent`s
for ~90 days; the last push per ref equals the PR head for 8 of 13 branches here; older ones have no event and cannot
be re-verified. A `git bundle list-heads` / `git bundle verify` on the recovery bundle confirms saved SHAs.

# 4. Context

Merge to `develop` does not deploy Wave (no build agent on the dev server, the deploy script is manual).
Auth for the repo: <ci-account> PAT from the vault (see vault); the keyring accounts are all revoked and
the ambient `GH_TOKEN` (<ambient-account>) cannot see <github-org>/wave.
