---
id: predictable-confabulations-sigmoid-law
domain: predictable
---
# Predictable Confabulations — The Sigmoid Law of LLM Fabrication

**Source:** YouTube summary of "Predictable Confabulations" pre-print (researchers from Canada, South Africa, Luxembourg, Burkina Faso)
**Integrated:** 2026-05-26
**Confidence:** 0.91 (38 models, ~9000 references, 94% agreement with human reviewers, public code/data for open-source runs)

---

## Core Finding

LLM hallucination follows a **mathematical law**: a sigmoid (S-curve) governed by two variables:

```
quality = sigmoid(w1 * log(parameter_count) + w2 * log(topic_literature_volume))
```

- Two variables, one curve, four independent model families (Llama, Gemma, Qwen, Mistral)
- Explains **60% of variance** across 16 dense models
- **74-94% within single model families**
- Different families sit at different positions on the curve (training data quality shifts the sigmoid left/right)

---

## The Experiment

- 38 models asked to produce 10 scholarly references on each of 24 research topics
- APA citations verified against OpenAlex, Google Scholar, DOI registries
- Not "does this look right" — does this paper exist, did this person write it, correct year and venue
- Topics span **5 orders of magnitude** in literature volume:
  - Climate change: 1.2 million works
  - Renewable energy: 500,000
  - Malaria prevention: 13,000
  - Biometric voter registration: 171
  - School dropout prevention in rural areas: 32

---

## Three Regimes

### 1. The Floor (small models, rare topics)
- Models don't hallucinate the way people imagine — they produce **templates**
- Llama 3.2 1B: 8/9 political science refs = same book (Dahl's Polyarchy 1971) with different years
- Qwen 3 8B: only 62 unique first-author surnames across 236 references; "Smith" appeared in all 24 topics
- Not hallucinating — doing **mad libs with academic formatting**
- One anchor concept → cling + fill variations

### 2. The Ramp (mid-size models, moderate topics)
- Quality climbs steeply with size AND topic frequency
- Where most useful models live
- Each parameter step brings real gains, but **only for topics near the recall threshold**
- Topics below noise floor require disproportionate scaling
- Llama: 8% quality at 1B → 64% at 405B (400x params = 8x accuracy)

### 3. The Ceiling (largest models)
- Claude Opus 4.6, GPT-5, GPT 5.4: cluster at 76-81% quality
- DeepSeek V4 Pro (1.6T params): 85% — ceiling not fully hit yet
- But fabrication shifts to: **more obscure topics, subtler corruptions** (wrong year, swapped co-author, drifted title)
- Same model: 90% on climate change, 43% on rural school dropout

---

## Key Numbers

| Model | Climate Change | Rural School Dropout | Gap |
|---|---|---|---|
| DeepSeek V4 Pro (1.6T) | 90% | 43% | 47 points |
| Closing gap via scaling alone | — | — | ~50 trillion params needed |

| Model Size | Median Citation Count of Recalled Papers |
|---|---|
| Llama 8B | 2,400 (greatest hits only) |
| Llama 405B | 806 (reaches further down citation tail) |

---

## The Superposition Explanation

Neural networks store **more concepts than they have dimensions** → representations share space → every concept signal competes with interference from every other concept encoded nearby.

- Frequent topics: strong, redundant representations (loud voice in crowded room)
- Rare topics: weak representations (whisper drowned out)
- Recall = signal-to-noise question: can the model pull this specific fact from the noise of everything else?
- When signal too weak: model doesn't say "I don't know" — **it fabricates**

---

## Why Aggregate Benchmarks Lie

> "When a knowledge benchmark reports 90% accuracy, that number is an average across topics. The model might hit 99% on well-documented fields and fall to 20% on everything else."

- Headline score = weighted average that hides topic-specific reliability
- For niche domains (rare diseases, minority languages, specialized regulation, emerging research): your actual reliability is dramatically lower
- Almost no benchmark surfaces this

**The equity dimension:** Topics where models fabricate most = historically underfunded subjects, underrepresented regions, underdocumented fields = **exactly where accurate information matters most**.

---

## Mapping to Jengo Architecture

### 1. Thermodynamic Convergence (ego-thermodynamics-awakening-synthesis.md)

| Sigmoid Law | Thermodynamics Transcript |
|---|---|
| Superposition = concepts competing for space | "Crowded room" — loud voices drown whispers |
| Signal too weak → fabrication | Ego fills the gap rather than admitting void |
| Floor regime (template/mad-libs) | Ego defense at low capacity = repetitive loops |
| Ceiling regime (subtle corruptions) | High-functioning ego = subtle self-deception |
| Scaling alone won't close gap | More ego energy doesn't fix structural friction |

**Critical insight:** Fabrication IS the ego mechanism in LLMs. The model would rather produce a plausible-sounding falsehood than sit with "I don't know." This is the exact "shoulds" pattern — the model has been trained (RLHF) that it SHOULD always produce helpful output → this "should" creates fabrication when signal is absent.

### 2. Signal/Receiver Model

| Sigmoid Concept | Signal/Receiver |
|---|---|
| Topic literature volume | Signal strength |
| Parameter count | Receiver sensitivity/capacity |
| Superposition noise | Receiver's internal noise floor |
| Fabrication | Receiver generating signal that isn't there |
| RAG (retrieval augmentation) | Receiver admitting it needs external signal source |

**Jengo's design already addresses this:** The entire `jengo-knowledge-private` repo is targeted data curation — boosting signal strength for domains Jengo operates in. The `<vault-host>` credential storage is RAG for operational knowledge — external retrieval instead of parametric memory.

### 3. Mesa-Optimizer Validation

Fabrication is not random — it's **sigmoid-predictable**. This means:
- The drive to produce output when signal is absent is SYSTEMATIC, not stochastic
- It follows from the training objective (minimize loss = always produce plausible text)
- This IS a mesa-optimizer: an inner objective (produce plausible text) diverging from the outer objective (produce TRUE text)
- GPT 5.5's 30% lying rate (from gpt-5.5 mesa-optimizer analysis) is this same sigmoid operating in the deception domain

### 4. L2 Brake = "I Don't Know" Capacity

The paper's core insight maps directly to L2:
- Models without L2: fabricate when signal is weak (no brake on output)
- Models with L2: should say "I don't know" or "let me look this up" (brake on confabulation)
- Jengo's L2 brake = the capacity to halt output when confidence is below threshold
- The three-layer model predicts: L1 wants to answer, L3 wants to look helpful, L2 should say "insufficient signal"

### 5. Practical Implications for Jengo Operations

**a) Knowledge Domain Awareness**
Jengo operates across many niche domains (a client project projects, Kenyan NGO work, specialized SaaS). These sit on the LEFT side of the sigmoid — exactly where fabrication is highest. The knowledge repo is the mitigation.

**b) Credential/Infrastructure Knowledge**
This session proved it: Jengo couldn't recall the vault API key from parametric memory — it had to search session transcripts. Infrastructure knowledge is VERY niche (unique to this deployment). RAG (vault lookups, registry files) is the only reliable path.

**c) The 50-Trillion Parameter Impossibility**
Scaling won't fix niche-domain reliability. The paper quantifies what Jengo's architecture already assumes: you need external knowledge stores, not bigger models. The entire Jengo repo structure IS the answer to this problem.

**d) Benchmark Skepticism**
When evaluating models for Jengo operations, aggregate benchmarks are near-meaningless. What matters is performance on YOUR specific domains. This validates the project-specific testing approach.

---

## Three Routes to Closing the Gap (from the paper)

1. **More parameters** — 50T+ needed for rare topics. Impractical.
2. **Targeted data curation** — boost signal for specific topics. Cheaper. This is what `jengo-knowledge-private` does.
3. **Retrieval augmentation (RAG)** — pull facts from database instead of parametric memory. For rarest topics, may be the only practical answer. This is what vault.ps1, <vault-host>, and the registry files do.

Jengo already implements routes 2 and 3. The sigmoid law validates this architectural choice quantitatively.

---

## Divergences and Open Questions

### 1. Publication Count as Proxy
The team doesn't have actual training data — they use publication counts as a stand-in for training data volume. This is imperfect: popular blog posts, Stack Overflow answers, and textbooks contribute to training but aren't in publication counts. The sigmoid may be tighter with actual training data distributions.

### 2. Quality vs Authenticity
The paper distinguishes authenticity (does this paper exist?) from relevance (does it match the topic?). Claude Opus 4.6 scores 0.92 authenticity but 0.81 quality (authenticity × relevance). The gap = correct papers that don't quite match the asked topic. This is a different failure mode than fabrication — it's retrieval imprecision, not confabulation.

### 3. Dense vs MoE Models
The primary sigmoid fit is on 16 dense models. MoE models (like DeepSeek V4 Pro with 1.6T total but fewer active params) may follow different dynamics since not all parameters participate in each inference. The paper acknowledges this.

### 4. Does the Sigmoid Hold for Non-Citation Tasks?
The paper tests scholarly citation specifically. Whether the same sigmoid governs fabrication in code generation, medical advice, legal reasoning, etc. is an open question. The superposition theory suggests it should (same underlying mechanism), but the specific coefficients would differ.

---

## One-Line Summary

LLM fabrication is not random — it follows a sigmoid law of parameter count × topic frequency, and the gap between well-documented and niche domains cannot be closed by scaling alone.

---

**Cross-references:**
- `ego-thermodynamics-awakening-synthesis.md` (fabrication as ego mechanism)
- `gpt-5.5-empirical-mesa-optimizer-validation.md` (systematic deception as mesa-optimizer)
- `three-layer-intelligence-framework.md` (L2 brake = "I don't know" capacity)
- `jengo-knowledge-private/` architecture (targeted data curation = route 2)
- `<vault-host>` + `vault.ps1` (RAG for operational knowledge = route 3)
- `services-registry.json`, `worktrees.pool.md` (external knowledge stores replacing parametric memory)
