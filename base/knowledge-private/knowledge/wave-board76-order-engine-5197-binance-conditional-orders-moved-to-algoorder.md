# Wave order engine gaps (5197): conditional order types moved to Binance's Algo Service, merged code still posts them to /fapi/v1/order

Task 5197 (JengoWork board 76, refined 2026-10-09) is the follow-up filed by the 5179 branch-reconciliation session for PR #18 (task 3994 order engine, merge bd08a7f on `develop`).

## Core Claims
- PR #18 is a first layer of 3994, not all of it. Verified against `backend/src/routes/orders.ts`, `services/orderExecutor.ts`, `services/orderStore.ts` on origin/develop:
  - No client order id: `bFetch` never sends `newClientOrderId`, so a timed-out `place()` ends as status `error` and a retry places a second order. `cancel()` refuses `error` orders for the same reason.
  - Orders are not yet scoped per user (session identity is available, so per-user scoping is feasible).
  - `OrderStore.update()` overwrites the row, so the order log is not append-only.
  - Route is `POST /api/v1/orders`; the 3994 spec says `/orders/execute`. Nothing else in the repo calls the old route, so renaming is free.
  - Only vitest file is `lib/strategyDna.test.ts`; no order tests.
- NEW (not in the 3994 spec as a defect): `STOP_MARKET` and `TAKE_PROFIT_MARKET` are sent to `POST /fapi/v1/order`. Since 2025-12-09 Binance USDS-M Futures moved conditional types (STOP, STOP_MARKET, TAKE_PROFIT, TAKE_PROFIT_MARKET, TRAILING_STOP_MARKET) to the Algo Service: `POST/DELETE/GET /fapi/v1/algoOrder` (algoType=CONDITIONAL, triggerPrice, status and cancel by algoId). The old endpoint answers error -4120 ("Order type not supported for this endpoint. Please use the Algo Order API endpoints instead."). So the two stop types in the merged engine most likely never worked on the live API. Source: Binance derivatives changelog + New Algo Order doc (developers.binance.com). Not re-run on testnet in this session (no testnet key) - the task keeps that as a manual Done-when item.

## Actionable Takeaways
- Any Binance Futures code written from pre-December-2025 examples that places or cancels conditional orders needs the algoOrder endpoints; cancel/query use `algoId`, not `orderId`, and rejection reasons arrive in the ALGO_UPDATE user-stream event.
- Two order paths exist on develop (`orderExecutor.ts` and `tradeExecutor.ts`, tasks 4527/4028 autoExecute). `tradeExecutor.ts` futures brackets (lines ~202-233) post `STOP_MARKET`/`TAKE_PROFIT_MARKET` to `/fapi/v1/order` too - same -4120 exposure on the autoExecute path (verified in code; spot uses `/api/v3/orderList/oco`, unaffected). Out of scope for 5197; flagged in a task comment, natural home is 3995 (exchange interface).
- Refinement of a pre-written follow-up spec: the spec was 2557 chars (cap 2485). Capture-then-PUT (`BODY=$(python build.py) && [ -n "$BODY" ] && ...`) stopped the over-cap payload twice before any request; trim wording, not content. Decisions that were left as "X or Y" in the spec (route name, per-user vs single-tenant) were resolved in the spec with a comment instead of bouncing to needs input.

## Connections to Existing Knowledge
- `wave-board76-*` notes (same board); jengo-agi shared-key and v1 prefix trap note for the tools gateway.
- Memory: wave-5179-branch-reconciliation-pr18-3994-merged-forward-3974-abandoned-bundle.md (origin of 5197).
