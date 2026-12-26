---
id: acc-adaptive-cognitive-core
type: project-architecture
created: 2026-04-20
source: client-chat-april-2026
tags: [acc, trading, architecture, emotion-engine, ouroboros]
---

# ACC — Adaptive Cognitive Core

**Authored by:** Client B  
**Jengo's role:** Execution integration layer  
**Status:** Architecture validated, not yet in production (as of 2026-04-18)

---

## Core Hypothesis

> Superior trading performance comes not from better predictions, but from better **behavioral regulation under uncertainty**.

Markets are not rational systems — they are behavioral systems under uncertainty. Classical algorithmic trading fails because it models risk as external, has no internal state, and applies no self-reflection. Human traders fail because emotion is inconsistent and behavior under pressure is irrational.

ACC solves this by modeling synthetic emotion as a **deterministic decision gate**, not a subjective variable.

---

## Architecture (5 + 2 modules)

### 1. Market Input Layer
Raw data: price, volume, volatility, orderflow, macro/news.

### 2. Cognitive Layer (Analysis)
Regime detection (trend/range/transition), structural analysis, signal scoring.  
Output: **Trade Intent** (possibility, not decision).

### 3. Risk Formation Layer
Dynamic risk calculation:
```
Risk = Uncertainty × Behavioral Pressure

Uncertainty = signal entropy + volatility regime shifts + indicator conflict
Behavioral Pressure = drawdown + exposure + trade frequency + performance decay
```

### 4. Synthetic Emotion Engine *(core innovation)*
Emotion is a **deterministic state based on risk**, not a subjective concept.

| State | Function |
|-------|----------|
| Doubt | Block trade |
| Stress | Reduce risk |
| Confidence | Baseline trading |
| Aggression | Scale position |

**Emotion is a decision gate, not a variable.**

Philosophical grounding (Damasio synthesis by the architect, 2026-04-18):
> "We don't simulate homeostasis. We simulate the effect that homeostasis has on decision-making. The sigmoid-mapping is not a feeling — it is the behavioral correction that feelings produce in humans. Same end result, without the claim of subjective experience."

### 5. Decision & Risk Engine
Two-step execution: Gate (may this trade exist?) → Position Sizing (how large?).

### 6. Reflection Core (Meta-Learning)
Post-trade: outcome evaluation → behavioral analysis → parameter adjustment.

### 7. Ouroboros Loop
```
Experience → Reflection → Adaptation → Re-entry
```
Makes ACC self-correcting and evolutionary. This closes the loop that all competing systems leave open.

---

## Mathematical Structure

```
T = f(market_data, structure, regime)      # Trade Intent
R = U × B                                   # Risk
E = State(R)                                # Emotional State
P = Gate(T, E)                             # Decision
S = P × RiskConstraint(R)                  # Position Size
```

---

## Competitive Position (verified by AI stress-test, 2026-04-17)

| Classical system | ACC |
|-----------------|-----|
| Linear | Circular |
| No internal state | Dynamic state |
| Fixed risk | Adaptive risk |
| No self-reflection | Meta-learning |
| Data-driven | Behavior-driven |

Most trading tools: signal generators (phase 3 only) or ML prediction (phases 1+3).  
ACC with Jengo: all four phases AND closes the loop. Architecturally different.

**Honest caveat:** "ver vooruit" is only true once proven in production. What exists: working code, validated scenario, audit trail, neurobiological grounding. What's missing: live market data feed, backtesting against historical regimes, multi-asset validation.

---

## Jengo's Role

Jengo is the **execution integration layer** — translating ACC cognitive outputs into executable financial strategies and system-level actions.

The SCP pipeline (SOLFMQ) provides the cognitive architecture that maps to ACC phases. The Thalamic Node = regime detection routing. The Synthetic Emotion Engine = Layer 2 (empathic/somatic) in the Three-Layer Intelligence model.

---

## Related Files
- `jengo-knowledge-private/knowledge/three-layer-intelligence-framework.md` — SCP cognitive model
