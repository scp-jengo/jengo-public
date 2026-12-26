---
title: Wave (board 76) evolution pool 3970 - the loop must own the holdout and a seeded ranking, the operators belong to 3964, and postMessage of a candle series costs ~2 s per worker
source: JengoWork task 3970 backlog refinement (board 76, <github-org>/wave), 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [wave, board-76, trading, genetic-algorithm, worker_threads, overfitting, refinement]
relevance_to_jengo: Second half of the P5/P7 chain (3981 format, 3983 backtest, 3985 versions, 3964 operators, 3999 AI proposals). A spec that ignores selection-on-noise or worker completion order produces a loop that "works" and finds nothing real.
---

# Wave 3970: evolutionary strategy pool

**Outcome:** refined (was `backlog`, seed value 8 / effort 8 kept, intent_confidence 60). Title rewritten to "Add an evolution run that breeds, backtests and culls a pool of strategy variants in parallel". Description 2455 chars (drafts: 2869 -> 2629 -> 2516 -> 2488 -> 2455 against the 2485 cap; the `assert len <= 2480` in the builder gated the PUT). The name+description PUT left status at `backlog`; one combined PUT `{status, value, effort, intent_confidence}` returned `refined` with all three scores echoed and no 422. A GET afterwards confirmed both comments landed (score rationale on 3970, scope-split heads-up on 3964).

## Core claims

1. **"Agents" in the meeting note are strategy versions (data), not processes or generated code.** With the 3981 format, every variant is a JSON document whose tunable numbers live in a bounded `params` block. So no code is ever executed from a genome, no sandbox is needed, and the 3981 validator is the police for offspring. The spec says so in the Solution line because the title's word "agents" reads like autonomous processes.
2. **Best-of-N ranked on the same data is selection on noise.** 20 variants x 10 generations = ~200 evaluations on one window; the top Sharpe of that many candidates is inflated by chance alone. The loop therefore owns a chronological training/holdout split (proposed 70/30): selection only sees the training window, the champion is re-tested once on the holdout and saved only if it beats the starting version there, and the result reports how many variants were tried. Same idea as 3999's "beat the active version on data excluding the trades that inspired it".
3. **Worker finish order is nondeterministic, so ranking and breeding must not depend on it.** Results are collected, sorted by (fitness, genome hash) on the main thread, and only then handed to selection/crossover with a seeded RNG. Done-when: same seed + data + config = identical rankings. This is design, not measured here.
4. **Genome = the `params` block only.** Risk limits, symbols and timeframe are excluded (3996: genetic engines may mutate strategy params, never risk limits). Unchanged elites are carried, not re-run; identical genomes in one generation are deduplicated (saves evaluations, and evaluations are the budget).
5. **Scope split with 3964.** Both tickets came from the same meeting and both describe "spawn variants, evaluate on history, select survivors, run as Node workers". Chosen split: 3964 = pure seeded operators (DNA encode/decode, mutate, crossover), 3970 = the generation loop (worker pool, ranking, culling, holdout, run storage, saving the champion as a candidate version through 3985). 3970 is blocked by 3964. A heads-up comment on 3964 states this; the owner may prefer one merged ticket.
6. **"AI just changes the code a little bit" was read as small bounded parameter changes.** LLM-written changes are 3999's job (candidate versions, ledger). This is the largest interpretation risk and the reason intent is 60.
7. **Nothing here trades.** The champion is a NEW candidate version, never activated; promotion stays with a signed-in person (3965 / 3996 / 3999 all say the same).

## Measured (this host, Node v24.16.0, 6 CPUs, 2026-09-24)

Handing a worker 1.58M candle objects (3 years of 1m, `{t,o,h,l,c,v}`) with `postMessage` took 2082 / 2027 / 2094 ms per call. The same data as 6 Float64 columns in one `SharedArrayBuffer` (76 MB) took 4.1 / 3.0 / 19.9 ms. At ~200 evaluations that is ~400 s of pure copying (and one full copy of the series per worker in memory) versus effectively zero. The spec's Technical notes require one shared buffer loaded once.

## Not verified

- Core count of the prod box and whether it is shared: taken from earlier refinements (Wave runs as NSSM `WaveBackend` on the shared prod host, which TaskManager also uses). I did not probe it, so the default pool size `min(4, cores-1)` is a proposal.
- Prod Node version (engines says >=20; `worker_threads` and `SharedArrayBuffer` are fine there).
- Defaults 30 closed trades, 30% max drawdown, Sharpe fitness, 70/30 split are my proposals, flagged as such in the ticket.
- No code exists on `scp/develop` for any of this (`git grep worker_threads|genetic|crossover|evolv` = 0 hits; backend has no test runner yet, 3981 adds vitest).

## Connections

[[wave-board76-strategy-dsl-3981-json-only-params-block-is-the-genetic-contract]] (params block = mutation contract), [[wave-board76-backtest-3983-prerebuild-ticket-stack-drift-and-replay-design-constraints]] (worker_threads, health under 1 s), [[wave-board76-strategy-versioning-ab-3985-per-account-risk-state-and-version-stamp-make-paper-ab-fair]] (create-version service), [[wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults]] (genetic engines never touch risk limits), [[wave-board76-trading-agent-3999-limits-live-in-the-api-not-the-prompt]] (LLM route).

## Actionable takeaways

- For any "evolve / optimize on history" ticket: name the holdout, the tried-count and the tie-break rule in Done-when; they are each one fixture test.
- When two tickets from one meeting describe the same loop, split by "pure operators" vs "the loop that calls them" and say it on both tickets, before the second one gets refined into a duplicate.
- Before spec'ing worker_threads over a large series, measure the clone cost; sharing one buffer is the requirement, not an optimization.
