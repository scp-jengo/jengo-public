---
title: Wave (board 76) Settings port 4037 - the wave-1.0 page only had 2 of the 4 named settings, and the paper-trading engine that 3992 asks for is already on develop
source: JengoWork task 4037 refinement (Wave, board 76), 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, refinement, port-from-wave-1.0, settings, paper-trading, risk-guards]
relevance_to_jengo: The "port from wave-1.0" ticket cluster (4030-4036 plus 4037) was written in one sitting on 2026-09-23. Each ticket's feature list may describe the intended page, not the source page. Diff the list against the snapshot before calling anything a port.
---

# Wave 4037 Settings port: a "port" ticket that is half new work

**Task:** 4037 "Settings page - port from wave-1.0" (backlog refinement, 2026-09-24). One sentence: default position size, risk % per trade, max concurrent positions, refresh intervals, wired into TradePanel as defaults/guards. Outcome: retitled, refined, value 5, effort 5 (seed 3), intent_confidence 68 (seed 85).

## Core claims

1. **wave-1.0 `src/pages/Settings.tsx` (496 lines) has account size and default risk % (slider 0.5-5, step 0.5, warning above 2%), plus theme, push notifications, alert preferences and subscriptions.** It has NO default position size, NO max concurrent positions and NO refresh intervals. A grep of the snapshot for `max_concurrent|maxPositions|refresh_interval|refreshInterval` returned zero hits outside unrelated code. So three of the four named fields are new work, and the "port" is only the layout and the risk slider. The seed intent of 85 was too high for that reason; 68 says the field shapes are inferred.
2. **The old page is not portable as code.** It sits on shadcn/ui, Supabase (`useUserSettings` reads a `user_settings` table) and sonner. The rebuild has plain Tailwind v4 tokens, zustand and no toast lib. Port the idea, not the file.
3. **Refresh intervals are five hardcoded constants in the rebuild:** SignalBoard 30s, PriceChart 30s, Watchlist 15s, OrderBook 5s, TradePanel SL/TP monitor 10s. The backend signals cache TTL is 20s, so a signals or chart interval under 20s buys nothing; that sets the minimums (20/20/10/5/5). The SL/TP monitor gets a 60s ceiling because a slow monitor lets a stop be hit late.
4. **The paper-trading engine already exists on develop (156c031, "port from wave-1.0", tags v0.5.x are on main only).** TradePanel, practice mode, `paperTrades`, SL/TP auto-close are live client-side. Ticket 3992 "[P2] Paper trading mode" is still `backlog` and predates that commit; whoever refines 3992 next should diff it against develop first. develop is ahead of main here (main lacks the paper-trading commit), so PR base develop is right.
5. **Guard semantics are the one real design call.** Chosen: hard-block a new paper position at max positions, and when size x stop distance exceeds risk % of `balance.total`; no stop = allowed with a "risk not capped" warning (a stop stays optional, matching today's form). Defaults 5 positions and 1% match risk manager 3996, which later owns server-side limits for real orders; these client settings are practice-mode guard rails only, stored in localStorage (`wave-settings`, separate from `wave-trading` so disconnect keeps them).
6. **No frontend test runner exists.** Testable logic goes in a pure `frontend/src/lib/riskGuards.ts` with `tsx --test`, mirroring the backend's `"test": "tsx --test ..."` script; the UI behaviour is checked with Playwright, seeding `wave-auth`/`wave-trading`/`wave-settings` and stubbing `/api/v1/auth/me` (the trick from 4003).

## Sequencing

No hard predecessors. Soft conflict: open branch `feature/4003-signal-dashboard-hardening` (not merged into develop) also edits SignalBoard and PriceChart, where the interval constants live; merge develop first. Not ported and left to 4031: theme, push and alert sections.

## Process notes (reconfirmed)

- The task URL slug (`rDwk91l6kA`) is not the API id: `/api/v2/task/<slug>` returns HTTP 200 with the SPA's HTML. Use the numeric id (4037).
- The 2485-char cap took five trim passes; draft the Technical notes last and count with a script before the PUT.
- Auto-advance did not fire when name+description+value+effort went together; the explicit `intent_confidence` + `status` PUT was needed and landed.

## Connections

- `wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults.md` (defaults, gate placement)
- `wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984.md` (local tree is the old snapshot; read the rebuild via `git show scp/develop:`)
- `wave-4003-automated-check-literal-string-false-regression-and-baseline-build-race-proof.md` (Playwright auth seeding)
