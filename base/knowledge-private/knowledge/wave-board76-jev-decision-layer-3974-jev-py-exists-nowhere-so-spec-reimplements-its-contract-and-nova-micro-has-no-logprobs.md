---
title: Wave 3974 - JEV decision layer - the script Jengo AGI "already uses" exists nowhere, and the cheap model has no logprobs
source: JengoWork task 3974 (board 76, Wave), backlog -> refined, 2026-09-24; meeting transcript C:\meeting\transcripts\meeting-282RHT-2026-09-23.md
type: discovery
date_integrated: 2026-09-24
tags: [wave, board76, jev, jengo-agi, llm-decision, trading, refinement, stt-slip, openrouter]
relevance_to_jengo: A meeting claim ("we already use it for Jengo AGI") was only half true - the C# client is deployed but the script it calls was never committed, so it silently does nothing. Also: how to get a trustworthy confidence number out of a cheap classifier model.
---

# Wave 3974 - JEV fast buy/sell/hold decision layer

## Core Claims

1. **The seed was a meeting quote with speech-to-text slips.** In the 2026-09-23 transcript the owner spells "G-E-V", then "JEV", and says "Jeff is extremely good at making decisions quickly" (lines ~295-303). GEV, JEV and Jeff are all JEV. "Django AGI" in the same transcript is Jengo AGI (same slip family as "Jengo HCI" in 3999).
2. **JEV is real but only half there.** `jengo-agi/Services/JevPreflightService.cs` (PR #206, task 3760, merged 2026-09-19; the string is present in the deployed `C:\deployed\jengo-agi\JengoAGI.dll` built 2026-09-24) shells out to `jengo-system-private/tools/jev.py` before dispatch. `jev.py` is in no repo, no git history (`git log -S"jev.py"` empty) and on no disk under C:\scripts, C:\tools, C:\deployed, C:\projects. `Jev:Enabled` defaults to true, and a missing script returns null, so the classifier is a silent no-op. The meeting claim "we already use it" is therefore only true for the client code.
3. **Contract recoverable from the C# client:** `jev.py --context <text> --question <text> --choices a,b,c --json` prints `{top, top_probability, confident}`; exit 0 = confident, exit 2 = low confidence (both valid JSON); default timeout 8000 ms. Task 3760 describes it as "TypeSafe AI via OpenRouter, interim model amazon/nova-micro-v1". No other doc on this host explains "TypeSafe AI".
4. **The cheap interim model cannot give a real probability.** OpenRouter's public `/api/v1/models` lists `amazon/nova-micro-v1` (in $0.035 / out $0.14 per M tokens) with supported parameters max_tokens, stop, temperature, tools, top_k, top_p - no `logprobs`, no `response_format`. `openai/gpt-4o-mini` ($0.15 / $0.60) has `logprobs`, `top_logprobs`, `structured_outputs`; `anthropic/claude-haiku-4.5` has no logprobs either. So "confidence" from nova-micro is model-stated, not a token probability, and must be measured (3988) before anything trusts it.
5. **Spec choice:** re-implement the jev.py contract in TypeScript inside Wave (Fastify, Node-only), over OpenRouter, behind a small interface so a subprocess adapter can be added if the real script turns up. JEV = decision layer downstream of 3986's blend (reads its aggregate + per-timeframe scores + position), publishing to 3982's signal bus as an external strategy kind (same precedent as 3991's TradingView webhook). Hard predecessors 3986 and 3982 only; 3996 risk gate and 3994 execution sit behind the bus.

## Key Concepts

- **Hold is the failure value.** Provider error, timeout (3 s), bad JSON, missing key, low confidence (floor 60) all return hold; nothing on a failure path may produce an order.
- **No network inside the pure evaluator.** 3982 requires "same strategy + same candles gives identical signals (no clock or network inside the evaluator)" so 3983 can replay it. JEV needs a network call, so it cannot live inside that evaluator; instead every decision is stored keyed by hash(input) + model + prompt version, so a replay can reuse stored answers.
- **One call per symbol per closed candle**, cached; the endpoint spends money so it needs a session (401 otherwise), like 3986.
- **Autonomy ceiling stays paper**, per 3999/3965: live promotion is a human step, every order passes 3996.

## Architecture / Mechanism

Aggregate signal (3986) + timeframe scores + open position -> `decide(context)` (pure, provider injected) -> {decision, confidence 0-100, reason} -> decision log -> if enabled and above floor, publish buy/sell to the 3982 bus (paper by default). A sell with nothing held is logged and publishes nothing (Wave's live routes are Spot, no shorting) - my assumption, named in the ticket comment.

## Implications for Jengo

- Before accepting "we already use X" from a meeting, check that the thing X calls exists. Here the wiring was shipped and reviewed while the payload was never committed; a "done" ticket (3760) hid that.
- Any spec that needs a probability from a cheap LLM must check the model's supported parameters first; a "confidence" field is a claim about calibration, not a number the model owns.
- A deployed optional integration that returns null on any failure is indistinguishable from a working one in the logs at debug level - it needs an info-level "unavailable" line or a health probe.

## Connections to Existing Knowledge

- [[jev-preflight-classifier-reintroduces-zero-work-loop-count-bug-3760]] - the PR #206 review; noted the script was missing ("DORMANT") and warned whoever deploys it. Still true 5 days later.
- [[wave-board76-trading-agent-3999-limits-live-in-the-api-not-the-prompt]] - lists 3974 as a kept-separate overlap; "Jengo HCI" = STT slip.
- [[wave-board76-ai-signal-aggregator-3986-aiAnalysis-ts-only-in-wave10-no-live-route-is-session-gated-and-ict-has-no-direction]] - the blend JEV consumes; same session-gate rule.
- [[wave-board76-tradingview-webhook-3991-tradingview-cannot-sign-so-proof-is-a-body-secret-and-time-is-bar-open-not-fire-time]] - precedent for an external strategy kind on the 3982 bus.
- [[wave-board76-economic-calendar-4030-source-is-news-not-calendar-substring-tagger-invented-schedule-and-nssm-env-wipe]] - deploy-wave.py replaces all NSSM env each deploy, so the OpenRouter key must be added there.

## Actionable Takeaways

1. If the owner has the real `jev.py` (probably on his own machine), it should be committed to `jengo-system-private/tools/`; until then Jengo AGI's preflight does nothing. Asked in the task comment.
2. Draft with a length check that counts CRLF: the description went 2646 -> 2454 chars in four trims; the guard items (401 on the paid endpoint, hold on failure, no order import) survived because each has its own Done-when line.
3. Reconfirmed: description + value + effort + intent_confidence in one PUT did not auto-advance; explicit status PUT worked. Task 3974 was seeded with value 8 / effort 5 and null intent; kept both after my own estimate agreed.

## Knowledge Graph Additions

- JEV (jev.py) -> called_by -> JevPreflightService (jengo-agi) -> status -> dormant, script uncommitted
- task 3974 -> depends_on -> 3986, 3982 (chains 4033, 3981, 3977)
- amazon/nova-micro-v1 -> lacks -> logprobs, response_format (OpenRouter models API, 2026-09-24)

## Update 2026-10-14 (task 5398 review)

- Claim 2 ("`jev.py` is in no repo") is stale: `jengo-system-private/tools/jev.py` was committed on 2026-10-14 (`1573755`, with a prioritize mode), and the `openai` package is installed. It still has no reachable key (no env var, no key file, vault `openrouter` entry commented out).
- jengo-agi PR #275 (task 5398) added the OpenRouter backend inside `JevPreflightService`; when `jev.py` exists the script wins and `Jev:ApiKey` is ignored. OpenRouter now also lists `typesafe/jev-router` (variable pricing, a router rather than a logprob classifier). See [[jev-5398-script-backend-wins-over-apikey-merge-comment-claimed-timeout-test-and-3760-loop-bug-still-live]].
