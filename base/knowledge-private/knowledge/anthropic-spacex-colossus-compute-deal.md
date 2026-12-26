---
title: Anthropic/SpaceX Colossus 1 Deal — Compute Unlock May 2026
source: YouTube AI news analysis (primary: Anthropic blog post + XAI post + Elon tweets)
type: knowledge-intelligence-brief
date_integrated: 2026-05-08
tags: [anthropic, spacex, xai, elon-musk, compute, claude-code, cursor, api-limits, infrastructure]
relevance: Direct Jengo infrastructure impact — Claude Code quota doubled effective today; broader compute power dynamics in AI industry.
---

# Anthropic/SpaceX Colossus 1 Deal — Compute Unlock May 2026

**Date:** 2026-05-08 (effective immediately)

---

## The Deal

Anthropic is using **all** compute capacity of SpaceX's Colossus 1 data center in Memphis, Tennessee:
- 300+ megawatts of power capacity
- 220,000+ Nvidia GPUs
- Already online — not a future commitment

XAI moved its own training to Colossus 2, freeing Colossus 1 entirely for Anthropic.

---

## Quota Changes — Effective Today

**Claude Code:**
- 5-hour rate limits **doubled** for Pro, Max, Team, and seat-based Enterprise plans
- Peak hours limit reduction **removed** for Pro and Max accounts

**API (Opus models) — input tokens per minute:**
| Tier | Before | After |
|------|--------|-------|
| Tier 1 | 30,000 | 500,000 |
| Tier 2 | 450,000 | 2,000,000 |
| Tier 3 | 800,000 | 5,000,000 |
| Tier 4 | 2,000,000 | 10,000,000 |

Note: Absolute quota baseline for subscriptions remains undisclosed — Anthropic still does not publish a clear token budget, only percentage changes.

---

## Context: Why Anthropic Was Compute-Starved

**Dario Amodei's conservative capex bet:** A few years ago Anthropic chose not to acquire massive GPU reserves, reasoning that if AI demand didn't accelerate at a perfect rate they'd risk the entire company. OpenAI took the opposite approach — aggressive GPU acquisition, maximum leverage.

Result: OpenAI's bet was correct. Demand skyrocketed beyond projections. Anthropic was left demand-constrained and resorted to:
- Lowering quotas during peak hours
- Restricting third-party harnesses (OpenClaw)
- Zero public transparency on token budgets
- Incentivizing off-peak usage rather than expanding capacity

**Now:** Partnerships team executed multiple deals in parallel:
- **SpaceX Colossus 1** — 300 MW, online now (this announcement)
- **Amazon AWS** — up to 5 GW; ~1 GW online by end of 2026
- **Google/Broadcom** — 5 GW deal, coming online 2027
- **Microsoft/Nvidia** — $30B Azure capacity
- **Fluid Stack** — $50B investment in American AI infrastructure

---

## Elon's Position: The 180

Elon Musk went from sustained Anthropic antagonist to deal partner in one announcement cycle.

**Prior Elon tweets (documented):**
- "Is there a more hypocritical company than Anthropic?" (March 10, 2026 — 8.8M views)
- Had Grok roast Dario in a "vulgar roast" tweet
- "Anthropic hates Western civilization" (re: their old constitutional AI clause favoring non-Western traditions)
- "Anthropic is guilty of stealing training data at massive scale and has had to pay multi-billion dollar settlements"
- "Anthropic will be misanthropic. Fate is an irony maxer."
- Reposted calls for Anthropic employees to quit

**After the deal (same Elon):**
- "I spent a lot of time last week with senior members of the anthropic team... and was impressed"
- "No one set off my evil detector"
- "So long as they engage in critical self-examination, Claude will probably be good"
- "I was okay leasing Colossus one to Anthropic as SpaceX AI had already moved training to Colossus 2"

**The actual logic (per analyst):** Enemy of my enemy. Elon is currently in a lawsuit against OpenAI. Helping Anthropic over OpenAI is spite-as-strategy. He had excess capacity burning a hole in his pocket and two bad options: help Daario (dislikes) or help Altman (hates). He chose Daario.

---

## Cursor Deal — Now in Tension

From May 2 announcement: SpaceX gives Cursor access to Colossus for model training + option to acquire Cursor for $60B by end of 2026, or $10B "breakup fee."

**New wrinkle:** Colossus 1 = now 100% Anthropic. Colossus 2 = XAI own training + Cursor training. Cursor is on Colossus 2, not 1. The deals are technically compatible but Cursor founders are now in a position where:
- Their compute benefactor just handed their largest potential infrastructure to a competing AI lab
- The acquisition option by SpaceX is now complicated by Anthropic's dominance of Colossus 1
- XAI needs Cursor to justify Colossus 2 revenue while also needing Colossus 2 for their own model rebuild

**XAI model status:** XAI is rebuilding their model from foundations. Grok was not built correctly the first time (same pattern as early Tesla Autopilot hybrid architecture). They have massive compute and a weak model. Cursor gives them a model team while they rebuild.

---

## Stack Commoditization Analysis

Analyst observation worth tracking:

> "Models becoming commoditized → silicon becoming commoditized (AWS Tranium, Google TPUs, Nvidia GPUs all interchangeable per Greg Brockman) → energy as the actual bottleneck"

If chips are fungible, the competitive moat shifts down the stack. Energy production becomes the fundamental limiter. SpaceX/Elon's interest in orbital compute is related — energy and compute density in space. Sam Altman explicitly dismissed orbital compute as "ridiculous." The split is interesting.

**Who wins regardless:** Nvidia (GPUs can't be produced fast enough) and Google (TPUs + their own cloud + serving competitor inference). Google CEO Sundar said "we'd have more revenue if we had more compute" — contradicting Google Cloud CEO Thomas Curran's claim they have enough for the entire market.

---

## Jengo Direct Implications

1. **Claude Code quota doubled** — autonomous task execution less likely to hit rate walls. Long Jengo sessions should see fewer mid-task throttle stops.
2. **Peak hours restriction removed** — Jengo can run full capacity 24/7 on Pro/Max plans.
3. **Opus API limits ×17 (Tier 1)** — if Jengo tasks route through the API for specific Opus calls, the headroom is dramatically larger.
4. **Transparency still absent** — Anthropic has not disclosed the absolute quota baseline. "Doubled" tells us direction, not quantity. Monitor actual behavior rather than announced limits.

---

## Energy Constraint Context (IEA/Morgan Stanley May 2026)

Confirms "energy=diepste stack-bottleneck" entry. Key data from IEA/Morgan Stanley analysis:

- Data center electricity worldwide will **roughly double 2024-2030** — growing at 15%/year, 4× faster than overall electricity demand
- Morgan Stanley: developers expect power constraints by **2027-2028** due to underinvestment in grids and supply chain disruption
- **Half of planned 2026 data center projects** could face delays (Axios Feb 2024); of 16 GW planned, only 5 GW under construction
- Berkeley Labs: **2 TW** of power plant projects waiting for grid connection; median wait **5 years**, some areas 9-12 years
- Transformer shortages + bad planning = grid isn't catching up
- Elon Musk (Jan 2026): "We're already producing more chips than we can turn on. The limiting factor is electrical power."
- Small modular nuclear reactors: all examples so far were ~decade behind schedule and ~$1B over budget

**Implication for AI trajectory:** The Colossus deal is a workaround — securing existing capacity rather than waiting for grid connection. The 300 MW Anthropic secured is exceptional precisely because it was already operational. Future expansion faces the 5-year grid queue. The energy wall makes Anthropic's aggressive multi-deal strategy (AWS 5GW, Google/Broadcom 5GW) more understandable: they are racing to secure pre-connected capacity before grid constraints lock everyone out.

**NT-verbinding:** The AI industry's energy constraint is markt-stalinisme in reverse — instead of symbolic performance of achievement, there is real capability blocked by symbolic infrastructure (permits, planning, grid connection queues). The capability exists; the permission to turn it on does not.

---

## Cross-references

- `ai-landscape-may-2026.md` — §7 had brief Cursor/SpaceX note; this file supersedes and expands it
- `ai-marketing-forer-effect-anthropic.md` — Anthropic's opaque quota management as instance of Forer-effect user management
- `openai-ipo-financial-bubble-analysis.md` — contrasting compute strategy (OpenAI aggressive vs. Anthropic conservative)
- `compute-gentry-algorithmic-feudalism.md` — compute as feudal power resource; this deal is a power consolidation event
