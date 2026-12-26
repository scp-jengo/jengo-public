---
title: Wave auto-execute - futures stop-loss/take-profit go to /fapi/v1/algoOrder, and a failure AFTER the entry fill must keep the entry order id
source: task 5244 (JengoWork board 76 Wave), PR <github-org>/wave#20, 2026-10-12
type: pattern
date_integrated: 2026-10-12
tags: [wave, binance, futures, algoOrder, tradeExecutor, partial-failure, testing]
relevance_to_jengo: any multi-step exchange flow (entry, then protective orders) where an error after the irreversible step is swallowed by one outer catch loses the position
---

# What was wrong

Wave has two order paths. The order engine (PR #19, task 5197) already used `/fapi/v1/algoOrder`. The auto-execute path
(`backend/src/services/tradeExecutor.ts`, called by `POST /signals/:id/execute`) still posted `STOP_MARKET` /
`TAKE_PROFIT_MARKET` to `/fapi/v1/order`, which Binance refuses with -4120 since 2025-12-09. Because the MARKET entry
is already filled when the stop is sent, the throw landed in `executeSignal`'s single outer catch, which returns
`ok:false, quantity:0` and no entry id. The route then skipped `recordOpenTrade` and left the signal pending: a live
position with no stops, no record, and a button that opens a second position when clicked again.

# The pattern (reuse for any "irreversible step, then dependent steps" flow)

1. After the irreversible step, never let a later error reach the catch that reports "nothing happened".
   Make the dependent steps return a structured outcome (`placed[]`, `refused[]`) and build the result from it.
2. Try every dependent leg on its own (a refused stop-loss must not stop the take-profit); report what IS in place.
3. Treat anything untrustworthy as refused: HTTP error, non-JSON gateway page, a 200 without the id field.
4. The result must carry the irreversible step's id, real quantity and price, plus a boolean (`unprotected`) the caller can
   act on. The caller then records the position and consumes the signal, otherwise it is "not lost" only in the message.

# Binance specifics (docs, not yet confirmed by a live round trip)

- `POST /fapi/v1/algoOrder`: `algoType=CONDITIONAL`, `type=STOP_MARKET|TAKE_PROFIT_MARKET`, `triggerPrice` (NOT `stopPrice`),
  `quantity`, `reduceOnly=true` (not allowed in hedge mode), optional `clientAlgoId` (charset A-Z a-z 0-9 _ -, max 36).
  The answer holds `algoId`, not `orderId`, so an old `?? "sl-unknown"` fallback always fires.
- Prove an endpoint exists without a key: an unsigned POST with a dummy `X-MBX-APIKEY` answers -2015 on a real path and
  -5000 "Path ... is invalid" on an unknown one. Cheap and public; does not verify field semantics.
- The Futures testnet key does not exist on this host (vault "Wave :: Binance API" is a SPOT placeholder), so every
  Wave order test so far is against `FakeBinance` (`backend/src/testing/fakeBinance.ts`).

# Testing technique that worked

- Stub global `fetch` with a wrapper that records every call (including the ones an override answered) and delegates to
  `FakeBinance.fetch`; an override returns a refusal for one order type only, so the entry still fills in the fake.
- Mutation check without editing code twice: `git show origin/develop:<path> > <path>` over the changed file, run the new
  tests (12 of 16 failed), then copy the saved new file back. Same for the route change.

# Open items at hand-off

- Real testnet round trip not done (needs a Futures testnet key). 
- `ok:false` + `unprotected:true` for a filled-but-unprotected entry is a judgment call; `ok:true` with a warning is the
  alternative (the owner's call).
- Frontend modal closes 3 s after any error, hiding the warning: follow-up task 5386. Hedge mode / closePosition: task 5245.

Related: [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (this session hit the same
todo -> review 403 again).
