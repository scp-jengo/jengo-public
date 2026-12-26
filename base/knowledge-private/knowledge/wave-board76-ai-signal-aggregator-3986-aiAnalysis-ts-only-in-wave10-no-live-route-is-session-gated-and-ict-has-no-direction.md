# Wave (board 76) task 3986: AI signal aggregator - `aiAnalysis.ts` only exists in wave-1.0, no live route is session-gated, ICT has no direction yet

**Date:** 2026-09-24. **Task:** JengoWork 3986, backlog -> refined. Value 13 (seed 8), effort 8, intent 65.

## What the ticket said
"Extend aiAnalysis.ts: aggregate signals from Claude structured output, OpenAI structured output, technical indicators (RSI, MACD, EMA cross), ICT pattern detector. Produce unified confidence-weighted buy/sell/hold signal."

## What the live stack actually has
- `aiAnalysis.ts` exists only in the wave-1.0 snapshot (`backend/src/lib/aiAnalysis.ts`, 832 lines). It picks ONE provider through `config.aiProvider`, uses `response_format: json_object` + prompt-described schema (not real structured output), has a module-level 2 s global call spacer, a `claude-cli` spawn provider, and old model IDs. `scp/develop`, `scp/main`, `scp/rebuild/core` have no such file and no config module. So "extend" is wrong: write a new service, port ideas not code.
- The snapshot's `confidence.ts` blends rule score and AI score as `0.3 * aiConfidence` weight - the only prior art for weight x confidence; live has nothing.
- Technical source is already there: `services/indicators.ts#scoreTimeframe` (EMA20/50 trend incl. the cross, MACD, ROC, RSI -> -100..+100). Reuse, do not re-derive.
- ICT source is NOT a direction yet: 4033's `ict.ts` returns zones, liquidity and structure breaks; its Entries tab (the only directional part) was deliberately not ported and "belongs with 3998/3986". So the ICT vote is a new rule owned here (latest structure break + nearest fresh zone). This is why 4033 is a HARD PREDECESSOR.
- The aggregate endpoint spends money per call, so it must be session-gated; the SPA must send its Bearer token.

## Decisions in the spec
- Open source list + per-call weight overrides, because 3987 (sentiment) says "feed into signal aggregator" and 3988 (accuracy tracking) says "auto-reduce weight of underperforming providers".
- Under 2 available sources => hold, confidence 0. Otherwise an AI outage would silently turn "consensus" into indicators-only while still labelled aggregated.
- Cost control: one AI call per provider per symbol per closed candle, in-flight de-dup, 15 s timeout. Missing key/429/bad JSON => source `unavailable`, never a client error.
- Real structured output: Anthropic forced tool call, OpenAI strict `json_schema`, then validate anyway.
- Keys: README says vault only; 3967 (vault) is backlog, so env vars for local dev only, 3967 named as a dependency of live AI, not of the code.
- Weights (.30/.20/.25/.25) and thresholds (+-25, conf 40) flagged as judgment calls in one config object; API only, dashboard display left to 3989.

## Process notes
- Description was 2839 chars on the first draft (cap 2485); three trim rounds. Assert length in the payload builder (same lesson as 3995, 4035).
- The 5-field PUT (name, description, value, effort, intent_confidence) again did NOT auto-advance; the explicit status PUT worked. Fourth Wave ticket in a row.
- Ticket URL hash (aWiu86zDzl) is not the API id; numeric id 3986 works.

Related: [[wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984]], [[wave-board76-ict-panel-4033-source-is-real-but-replay-found-unreachable-branch-constant-flags-and-repaint]], [[wave-board76-ml-prediction-4034-the-ml-is-five-hand-written-rule-sets-fold-two-into-signal-score]], [[wave-board76-structured-logging-3993-pino-multi-target-worker-transport-with-word-levels]]
