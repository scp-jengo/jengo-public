---
title: Wave (board 76) risk manager 3996 - the gate belongs at the order-execution entry, closing orders must bypass a tripped breaker, and the ticket's "X%" needs shipped defaults
source: JengoWork task 3996 refinement (Wave, board 76), 2026-09-23
type: discovery
date_integrated: 2026-09-23
tags: [wave, board-76, trading, risk-management, refinement, circuit-breaker, kelly]
relevance_to_jengo: Every autonomous-trading ticket on board 76 that touches order flow (3992 paper, 3994 execution, 3999 agent trading mode, 3970 evolving agents) inherits the gate placement and the "agents may not edit risk limits" boundary decided here.
---

# Wave risk manager 3996: gate placement, reduce-only exemption, defaults

**Task:** 3996 "[P2] Risk management: drawdown limits, position sizing" (backlog refinement, 2026-09-23). Outcome: retitled, refined, value 13 (seed 8), effort 8 (seed 8), intent_confidence 70. One-paragraph ticket: five rules (drawdown breaker, Kelly/fixed-fractional sizing, max concurrent positions, per-symbol exposure, daily loss) plus "risk manager must approve every order before execution". Fifth board-76 refinement of the day; siblings: `wave-board76-strategy-executor-3982-conflict-semantics-and-key-custody-gap.md`, `wave-board76-strategy-dsl-3981-json-only-params-block-is-the-genetic-contract.md`, `wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints.md`.

## Core claims

1. **"Must approve every order" is a placement decision, not a feature.** Order flow is signal (3982) -> risk gate (3996) -> execution entry (3994) -> paper interceptor (3992) or live Binance. The gate has to sit at the entry of 3994, upstream of the paper/live split, so paper trading exercises the same rules as live and there is no route around it. Spec'd as: execution accepts only risk-approved orders, enforced by the entry point (or a branded type), with a review item "not by convention". Hard predecessors: 3976 (equity, positions, P&L: the gate's inputs) and 3994 (the consumer). The gate itself is one pure module (state in, verdict out) so backtester 3983 can reuse it later.
2. **A circuit breaker that blocks ALL orders traps open positions.** After a drawdown trip, the only way to reduce risk is to close, so orders that only close or reduce a position always pass. New entries are rejected until a signed-in user resets. The breaker does not auto-flatten (left as a stated follow-up, not silently decided).
3. **Fail closed.** Missing or stale equity/position data rejects the order. Otherwise a data-feed outage (3977 WebSocket reconnect) silently turns the gate off exactly when things are going wrong.
4. **Two layers of risk config, one authority.** Rule format 3981 already carries per-strategy sizing and risk limits. Those are requests; 3996 limits are account-level ceilings a strategy can never override, and only a signed-in human can change them (`getSession()`, 401 otherwise). This matters for 3964/3970/3999 (genetic engine, evolving agents, Jengo AGI trading mode): they may mutate strategy `params`, never risk limits.
5. **The ticket's "X%" needed shipped defaults, not a needs-input bounce.** Chosen and made configurable: drawdown 10% from peak (manual reset, latched across restarts), daily loss 3% of start-of-day equity (self-lifts 00:00 UTC), max 5 concurrent positions, 20% of equity per symbol, fixed fractional 1% of equity between entry and stop (an entry with no stop is rejected, consistent with 3981's "risk-based sizing needs stop-loss"). Kelly is optional: half Kelly, capped at the fixed-fractional size, and only with 30+ closed trades, else it falls back. These are the owner-changeable and flagged in the confidence comment (the honest uncertainty behind 70).
6. **Separate risk state per mode.** 3992 says paper balance is tracked separately, so a paper drawdown must not trip the live breaker and vice versa.

## Facts checked (scp/develop, head b0b3d8a, 2026-09-23)

- Backend has no DB, no tests, no order/position/equity code; deps are fastify + cors + static only. So state goes in a JSON file until 3971 picks storage (same convention as 3982), and vitest is added by whichever of 3981/3982/3983/3996 lands first.
- `routes/auth.ts` exports `getSession(authHeader)`; the natural guard for limit-change and reset endpoints.
- Legacy wave-1.0 (`scp/feature/connect-page`): `src/hooks/usePortfolioRisk.ts` and `src/lib/trading/positionManager.ts` are browser-side, Supabase-bound and advisory (they compute risk levels/warnings, they do not block orders). Not reusable as a server-side gate; a client-side check is bypassable by definition.
- Drawdown definition should match 3984 (peak-to-trough %); the gate uses live high-water-mark equity, 3984 uses the equity curve.

## Process notes

- Task URL `/board/<hash>/task/<hash>` is not an API id: `GET /api/v2/task/<hash>` returns the SPA index.html with HTTP 200. The numeric id (3996) is the API id (documented from another angle in `jengowork-comment-crossrefs-task-by-frontend-url-slug-resolve-via-list-dump-1628.md`).
- Description drafted 2665 -> 2530 -> 2464 CRLF-inflated chars against the 2485 cap using one script with a `--dry` mode (length assert + live-status guard, exit before any PUT), then the same script without `--dry`: no payload file, no collision window. Task server returned one 503 on the first GET; a 20 s wait and retry was enough because the write had not happened yet.
- Auto-advance did NOT fire on the PUT of description+value+effort (status stayed `backlog` in the response); a second PUT of `{intent_confidence, status:"refined"}` landed cleanly with no 422. Same as the 3054 finding.

## Actionable takeaways

- On 3994, 3992 and 3999: the risk gate is their shared upstream; when refining them, name 3996 as the thing that must approve, and 3994's Done-when should say its entry point takes only approved orders.
- When a risk/limit ticket gives a bare "X%", write configurable defaults and list them in the confidence comment rather than escalating; escalate only if a limit change would touch live money without a human in the loop.
- Any later "agent improves trading logic" ticket: confirm the agent has no write path to risk limits.
