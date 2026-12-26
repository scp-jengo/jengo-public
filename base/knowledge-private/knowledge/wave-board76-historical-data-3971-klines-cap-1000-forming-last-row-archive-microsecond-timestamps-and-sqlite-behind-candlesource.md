# Wave (board 76) task 3971: historical candle store - Binance klines limits, the archive's microsecond switch, SQLite behind CandleSource

**Date:** 2026-09-24. **Task:** JengoWork 3971, backlog -> refined. Value 13 (seed 8), effort 8 (seed 5), intent 66. Title rewritten.

## What the ticket said
"Pull full OHLCV history from Binance (1m/5m/15m/1h/4h/1d), store in Supabase/PostgreSQL. Provide query API for backtesting engine. Support incremental updates." (Meeting quote also says "run algorithms to exactly determine the weights" - that is 3983/3964 work, scoped out.)

## Stack drift (the pre-rebuild ticket trap)
- Live `scp/develop` has no database at all; README: "No database yet; SQLite planned". wave-1.0 (local `C:\projects\wave` snapshot) has NO candle table either (`git grep` for candle/ohlcv/kline tables in supabase/ = 0), so this is greenfield, not a port.
- Siblings 3983/3985/3982/3992/3994/3996 already wrote "JSON store until 3971 picks storage" and "read candles via a CandleSource interface". So SQLite behind a `CandleSource` interface is the consistent answer, not a needs-input decision. Swapping to PostgreSQL later = one new implementation.
- Deploy (`deploy-wave.py`) wipes `C:\stores\wave\frontend` and `backend\dist` on every deploy, `Expand-Archive -Force` leaves other `backend\` paths alone, and `nssm set AppEnvironmentExtra` replaces ALL env each deploy. So the DB must live outside `dist/` and default to a cwd-relative `data/` path that needs no env var.

## Verified live from this host, 2026-09-24 (probe scripts, not docs)
| Fact | Evidence |
|---|---|
| `/api/v3/klines` costs weight 2 | `x-mbx-used-weight-1m` rose by 2 per call |
| Budget is 6000 weight/min per IP | `exchangeInfo.rateLimits` REQUEST_WEIGHT MINUTE 6000; the dashboard proxy shares this IP |
| `limit=1500` silently returns 1000 rows | 200 OK, 1000 rows: pagination must not trust the requested limit |
| Last row of a klines call is still forming | closeTime > now on the newest row: store only closed candles |
| Future `startTime` returns `[]`; unknown symbol returns 400 | |
| Earliest 1m: BTCUSDT/ETHUSDT 2017-08-17 04:00Z, SOLUSDT 2020-08-11 06:00Z | `startTime=0&limit=1` |
| Real gaps exist: BTCUSDT 2017-09 has a 420 minute hole | monthly archive, consecutive open-time diff |
| Quiet minutes are zero-volume candles, not holes | 9420 zero-volume rows in BTCUSDT 2017-09 |
| Archive `data.binance.vision` is reachable, ~2 MB per 1m month, has `.CHECKSUM` | 7 sampled months, all sorted, no duplicates |
| **Archive open times switch from ms (13 digits) to microseconds (16 digits) in 2025** | 2024-12 file vs 2025-03 file |
| Monthly `1M` path 404s (folder is named differently); 1d/4h/1h/15m/5m/1w exist | not needed for this ticket |
| SQLite WITHOUT ROWID, PK (symbol, interval, open_time), REAL OHLCV = 63.8 bytes/row | 525,520 real rows = 33.6 MB |
| Full-year 1m read = 0.65 s (Python); `node:sqlite` on Node 24.16: 500k inserts in 0.85 s in one transaction, `INSERT OR IGNORE` re-run changes 0 rows, read-only `worker_threads` reader gets 500k rows in 1.2 s while the writer connection is open (WAL) | `sqlite_probe.mjs` |

Sizing that follows: BTCUSDT 1m ~4.8M rows ~300 MB (~400 MB with the other five intervals); 5 default pairs ~2 GB. Backfill at 10% of budget = 300 calls/min x 1000 = 300k candles/min, so 5 pairs (~28M candles across six intervals) is about **1.5 hours** (I first wrote 1 hour in the spec: wrong, caught in the pre-comment audit and corrected by a description re-PUT).

## Design choices in the spec
- REST-only, one code path for backfill and incremental (resumable because coverage is derived from stored `max(open_time)`, no in-memory state; a deploy restart mid-backfill just resumes). The archive is faster for hundreds of pairs but adds a zip path, checksums and the microsecond trap; left as a Technical-notes option, not required.
- Holes are reported, never filled (a backtest that trades on invented candles is a lie). Zero-volume candles are kept.
- Key includes `market` so USD-M futures can be added: 3994's order engine trades Futures, so Spot backtests are an approximation until then (named as an assumption in the score comment).
- Sync runs off the request path (worker thread) because `node:sqlite`/better-sqlite3 are synchronous; only the sync worker writes.
- Prod Node version is unchecked (no SSH this session): `node:sqlite` needs 22.13+ without a flag, else better-sqlite3 (needs a prebuilt binary; `npm ci --omit=dev` runs on the prod host each deploy).

## Process notes
- Length cap: the PUT script asserts `len(desc) <= 2485` before sending. It blocked an over-cap re-PUT (2488) before any write; a 5-field PUT (name, description, value, effort, intent_confidence) again did NOT auto-advance, an explicit `PUT status=refined` did.
- Re-audit every number in a spec against your own probe output before commenting: two claims (backfill time, "latest 400 candles") were wrong or loose and only the audit caught them.

## Assumptions the owner might overrule (in the score comment)
Storage (SQLite vs the ticket's Supabase/PostgreSQL), pair list (5 configurable pairs vs all 495 USDT pairs, which would be tens of GB), Spot vs Futures candles, weight-fitting scope.

## Connections
[[wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints]] (direct consumer), [[wave-board76-strategy-versioning-ab-3985-per-account-risk-state-and-version-stamp-make-paper-ab-fair]] (StrategyStore over the same store), [[wave-board76-order-execution-3994-custody-gap-lands-here-interface-lacks-getorder-and-binance-algo-endpoint]] (Futures venue), [[wave-board76-binance-ws-3977-existing-websocket-was-five-wave10-browser-hooks-live-stack-has-none-so-spec-is-a-server-side-feed]] (gap events feed the same backfill logic).
