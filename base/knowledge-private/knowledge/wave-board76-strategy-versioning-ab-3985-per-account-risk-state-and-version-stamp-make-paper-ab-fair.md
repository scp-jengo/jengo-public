# Wave (board 76) strategy versioning + A/B ticket 3985: a paper A/B is only fair if risk state is per account and every signal carries a version id, and both facts live in OTHER tickets

**Task:** 3985 "[P5] Strategy versioning and A/B performance comparison" (backlog refinement, 2026-09-24). Outcome: refined, value 8 (seed 8), effort 8 (seed 5), intent_confidence 68. Ticket text was three sentences ("Version strategies in DB. Run two variants simultaneously in paper mode to compare. Track which version produced which trades. Enable rollback."). Sequel to the 3981-3984 / 3992-3996 refinements in `wave-board76-local-checkout-is-pre-rebuild-snapshot-fetch-via-ssh-alias` (memory) and the 3983 write-up.

## Core claims

1. **The A/B feature cannot be specced from its own ticket; its fairness rules sit in sibling specs.** Reading 3996 (risk manager) showed "separate risk state per mode" (paper vs live): two variants sharing ONE paper risk state means variant A's drawdown breaker or daily-loss limit silently halts variant B, so the "comparison" measures the breaker, not the strategy. So the spec demands a separate paper balance, positions AND risk-breaker state per variant, and Technical notes tell the implementer to key 3996's state per paper account.
2. **3982's conflict rule is what makes a same-symbol A/B possible at all.** Two versions of one strategy will constantly signal opposite sides on the same symbol and candle. 3982 holds back conflicting LIVE signals but lets PAPER signals pass ("3985 needs same-symbol paper A/B" is baked into 3982's design), so A/B is paper only by construction, never live.
3. **"Track which version produced which trades" is a cross-module stamp, not a table.** 3982's signal payload lists strategy/symbol/side/mode/candle time but no version; 3994's order log and 3976's position records have no source field either. The spec makes the version id (with the strategy id) travel signal -> order -> closed trade, and says adding the field is part of 3985 if those tickets shipped without it. Done-when is a query check: by-version returns exactly that version's trades, per-version counts sum to the total.
4. **Rollback semantics needed a decision the ticket did not make.** Chosen: rollback = flip the active-version pointer at the next candle close (history never deleted, event logged, refused if the old version no longer validates under 3981's current schema); an open position keeps the exit rules of the version that opened it, new entries come only from the active version. Trades of a re-activated version stay under the same version id because rows are append-only.
5. **An A/A run is the cheapest fairness probe.** Same version twice must give identical trades: it proves the two runners share no state, get the same candles and are deterministic, with no statistics needed. Put it in How-to-test.
6. **No auto-winner.** Comparison says "not enough trades" until each variant has 30 closed trades (borrowed from 3996's half-Kelly fallback threshold) and never promotes anything; promotion stays a human action, matching 3992's "paper mandatory before live".

## Storage ("Version strategies in DB")

The live backend has no DB and no test runner (README: SQLite planned; 3971 still says Supabase, pre-rebuild wording). Same routing as 3983/3982: a `StrategyStore` interface over 3982's JSON registry until 3971 picks storage. Not a needs-input.

## Process notes

- Description came out 2808 then 2578 chars against the 2485 cap; the length assert in the PUT script blocked both before anything was written (payload built from a task-ID-namespaced file, not an inline heredoc). Final 2424.
- 5-field PUT (name, description, value, effort, intent_confidence) did NOT auto-advance to `refined` again (6th time on board 76); explicit `{"status":"refined"}` worked and a re-GET confirmed.
- The skill file `clickup-refinement.md` is ~700 KB / ~39k tokens: `Read` refuses it whole, and even `offset/limit` windows of ~100 lines can exceed the 25k-token cap because some lines are enormous. Grep for `^### Phase` first, then read 30-60 line windows.

## Connections to existing knowledge

- `wave-board76-strategy-executor-3982-conflict-semantics-and-key-custody-gap.md` (conflict rule), `wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults.md` (per-mode risk state, 30-trade threshold), `wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints.md` (CandleSource / storage routing).
- Predecessors named in the ticket: 3981, 3982, 3992, 3976, 3984. Consumers: genetic engine 3964 and agents 3970/3999 will call the same create-version service.

## Actionable takeaways

- When refining a downstream "compare X vs Y" ticket, read the sibling specs for state that is keyed too coarsely (per mode, per process, per user): shared state is what makes two "independent" runs unfair.
- For any "which version/source produced this" ask, list every record type between the origin and the reported result and require the stamp on each; a query-by-source Done-when catches a missing hop.
