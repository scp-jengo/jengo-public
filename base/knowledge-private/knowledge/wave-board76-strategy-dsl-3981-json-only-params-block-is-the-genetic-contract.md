# Wave (board 76) strategy DSL 3981: JSON-only, and a bounded `params` block is what makes the format safe for the genetic engine

**Task:** 3981 "[P5] Strategy DSL: JSON schema for trading rules" (backlog refinement, 2026-09-23). Two-line seed ticket, value 8 / effort 5 pre-set. Fourth board-76 P5 refinement of the day after 3984, 3983, 3982; see `wave-board76-strategy-executor-3982-conflict-semantics-and-key-custody-gap.md` and `wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints.md`.

**Outcome:** refined, value 13 (seed 8), effort 5 (seed 5), intent_confidence 68; status PUT returned `refined`, follow-up GET confirmed it, description 2472 chars with no mojibake. The task server was down (503) between the score PUT and the comment POST, so the comment landed ~5 minutes late.

## Core claims

1. **3981 is the hub of the P5 chain, and its consumers were already specified before it.** 3982 (executor) and 3983 (backtester) both cite "3981 rule format" as a hard predecessor and both require that evaluation is a pure function of (strategy, candles). So the format's own validator must be pure and deterministic (no clock, network, file access); that is a Done-when item, not a style preference. Order of refinement matters: the consumers' Done-when lists were the best available requirements document for the format.
2. **JSON only, not "JSON/YAML".** The ticket allowed both. The DB (3971/3985), git, the executor's JSON state file and the genetic engine (3964) all consume JSON; a second syntax adds a parser and a round-trip-equivalence test for no consumer. Recorded as an inferred assumption in the confidence comment, not as needs-input (cheap to reverse: YAML can be added later as a converter to the same schema).
3. **The genetic-engine hook is a `params` block with min/max/step, referenced from rules.** "Genetic modification" (ticket) + 3964 ("serialize strategy config as DNA, crossover, mutation") only work safely if every tunable number is addressable and bounded. Rules reference `params` by name instead of embedding literals, so a mutation operator can only touch declared numbers and the validator rejects any out-of-bounds offspring (param outside min/max is a named error class).
4. **Multi-timeframe indicators are a format feature, because the live dashboard (4003) and 3982 already assume 1h/1d values inside a shorter-timeframe rule.** An indicator may declare its own timeframe (never below the strategy's); the executor exposes those bars only after they close. The validator rejects a lower timeframe, since a sub-strategy-timeframe indicator has no closed bar to read.
5. **Risk-based sizing needs a stop distance.** "Risk X% of equity per trade" is undefined without a stop-loss, so the validator rejects that combination; account-level limits and Kelly stay with 3996, per-strategy limits are only carried in the format.
6. **Indicator catalogue mirrors what exists.** `services/indicators.ts` on scp/develop has ema, rsi, macd, roc and `scoreTimeframe` (-100..+100 composite from the 4003 dashboard); launch catalogue = those plus SMA, ATR and highest/lowest-N (breakout examples need them). New indicators need a catalogue entry, so the schema cannot silently accept an unknown name.

## Facts checked on scp/develop (2026-09-23, head b47aa98)

- Backend deps still fastify, @fastify/cors, @fastify/static only; no vitest, no `npm test`, no ajv. 3981 adds vitest, so 3982's "add vitest" becomes "already there" whichever ticket lands first.
- No `strategy` code, no `docs/` folder, no test files anywhere on develop.
- Board 76 has 41 tasks; no duplicate of 3981 (3985 versioning, 3964 DNA, 3996 risk, 3998 trade suggestion are adjacent, not overlapping).

## Process notes

- **A pre-set non-null value/effort does not auto-advance on a description+name PUT.** Task was `backlog` with value 8 / effort 5 already set; the name+description PUT returned status `backlog`. Score PUT (value, effort, intent_confidence together, no description) also stayed `backlog`. Both responses were read for `.status.status`, never assumed.
- Description drafts against the 2485 cap: 2880 -> 2660 -> 2538 -> 2505 -> 2472 chars; the `assert len(desc) <= 2485` in the builder script gated every PUT. Trim How to review / Technical notes first, keep Done-when whole.
- **The task server (tasks.a client project.com) returned HTTP 503 (IIS "Service Unavailable" HTML) for every call, GET included, right after the description and scores had landed.** The comment POST failed with an HTML body, not JSON. Before retrying a failed POST, confirm it did not land (GET comments) so a retry cannot double-post; here the GET also 503'd, so the outage was total, not a bad request.

## Actionable takeaways

- For a "define the format" ticket whose consumers are already refined, mine the consumers' Done-when items for hard requirements (purity, determinism, closed-bar-only) before designing the format.
- Any format meant to be mutated by a genetic/optimizer component needs a declared, bounded tunable-parameter table; without it the validator cannot police offspring.
- After a 503 mid-refinement, re-GET the task and comments before re-sending anything: fields that already landed stay landed.
