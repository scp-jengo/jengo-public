---
id: subq-subquadratic-llm-analysis
type: knowledge
tags: [ai-architecture, attention, llm, long-context, sparse-attention, benchmark-analysis, skepticism]
created: 2026-06-19
updated: 2026-06-19
source: video-transcript-synthesis + multi-source independent research
importance: high
confidence: 0.35 (after research — significantly revised downward)
---

# SubQ — Sub-Quadratic Sparse Attention: Full Analysis
## Initial Video Transcript + Independent Research Layer

**Source:** Video transcript (SubQ launch) + independent research (VentureBeat, Hacker News, FelloAI, Refresh Miami, DataCamp, ArXiv)  
**Date analyzed:** 2026-06-19  
**Confidence revision:** Initial 0.65 → **0.35** after research. Serious red flags found.

---

## ⚠ SUMMARY VERDICT (up front)

SubQ launched May 5, 2026 with dramatic claims: first fully sub-quadratic LLM, 12M context, 64.5× less compute, $8 vs $2,600 vs Opus. Research reveals:

- **No ArXiv paper.** Only a marketing blog post. The actual SSA mechanism is explicitly excluded: *"outside the scope of this report."*
- **No independent verification.** No external lab has reproduced any efficiency claim.
- **No model weights.** Cannot be independently tested.
- **Uses an open-source base model** (unconfirmed; CTO confirmed on X; suspected DeepSeek or Kimi family). SSA may be an attention-replacement fine-tune, not a ground-up novel architecture.
- **Outdated efficiency baseline:** FA-2 comparison, not FA-3 (which is 1.5–2× faster). Inflates the "56× faster" headline by that factor.
- **Efficiency covers prefill only**, not decode. For user-facing latency, decode often dominates.
- **Production MRCR v2 score (65.9%)** is below GPT-5.5 (74%) — their own core benchmark, on their core use case.
- **Founding team has no frontier model research background.** CEO: health-tech/insurtech founder. CTO: ex-Meta engineer, then GenAI consulting.
- VentureBeat headline: *"Researchers demand independent proof."* Circulating framing: *"AI Theranos or biggest breakthrough since the Transformer."*

**Verdict:** Plausible use-case niche. Structured to maximize headline impact while minimizing falsifiability. Not proven. The gate condition: weights or reproducible API with independent benchmarking.

---

## Company Background

- **Company:** Subquadratic (brand: SubQ). Miami, FL.
- **Launch:** May 5, 2026 (public).
- **Funding:** $29M seed at reported $500M valuation.
- **Investors:** a dating-app co-founder and an ex-SoftBank Vision Fund investor. No tier-1 ML-focused VC (no a16z, Sequoia, Khosla) named.
- **CEO:** five-time founder in health-tech and insurtech. Investor in SubQ before becoming CEO.
- **CTO:** ex-Meta software engineer, then head of generative AI at an enterprise AI consultancy. **No frontier model research credits.**
- **Research team:** 11 PhD researchers with affiliations from Meta, Google, Oxford, Cambridge, ByteDance, Adobe, Microsoft. No named senior ML researchers publicly listed.
- **Claimed development timeline:** ~5 years in stealth.

**Red flag pattern:** The people making the claims have enterprise AI implementation background, not the people who would know how to fake vs. genuinely achieve these results. A genuine frontier model research breakthrough would typically have a team with published ML research credentials.

---

## The Technical Claims — Video Transcript (What They Said)

### 0:00–1:57 — Core Claims

- First fully sub-quadratic LLM
- 12M token context window
- Outperforms Opus 4.8 on long context
- At 1M tokens: 52× faster than Flash Attention 2
- Cost: ~1/20th of Opus
- ~1,000× less compute at 12M tokens
- Use cases: entire codebases, hundreds of PRs, tens of thousands of documents in one shot

### The SSA Mechanism (Video Description)

1. In a trained model, almost all token-to-token relationships are empty
2. Each token only attends to a small group of others
3. SSA learns to *pick* for each token the small group that matters, based on **content** (not position)
4. Runs full exact attention only on that group

**Claimed differentiation:** Content-based (not position-based like Longformer/BigBird). Exact attention on selected tokens (not lossy compression like Mamba).

### Efficiency Chart Claims

| Context Length | Compute Reduction vs Dense |
|---|---|
| 128K | 8× |
| 512K | 31× |
| 1M | 64.5× |

**At 1M tokens:** 64.5× less compute than dense, 56× faster than Flash Attention 2.

---

## What Independent Research Found

### The Mechanism Is Undisclosed

The technical blog post **explicitly excludes** the SSA mechanism: *"outside the scope of this report."*

This is extraordinary. A company claiming the biggest architectural breakthrough since the 2017 Transformer paper declines to describe the core mechanism in their technical documentation. Either:
(a) The mechanism is a straightforward application of known sparse attention techniques and describing it would reveal there's no novelty, or  
(b) It is genuinely novel and they're protecting IP before patent filing, or  
(c) Both.

**Absence of mechanism description in a "technical report" is itself a data point.**

### The Base Model Problem

The CTO confirmed on X that SubQ **does not train from scratch** — it uses open-source model weights as a starting point. The base model is unspecified. Community speculation: DeepSeek or Kimi family. Subquadratic has not denied the specific guess.

**Implication:** SSA may be an attention-replacement fine-tune applied to an existing open-source frontier model. This is a legitimate technique — and they disclosed the fine-tuning (1T tokens of long-data training, progressive context extension). But it means SSA may be much closer to "here's how we retrofit sparse attention onto an existing model" than "here's a new architecture we proved from first principles." The training methodology section of their technical report acknowledges this; the marketing doesn't.

### ML Researcher Reaction — Sharply Skeptical

**A prominent AI engineer** (widely cited):
- Initially: "almost surely a sparse attention finetune of Kimi or DeepSeek"
- Later: the O(n) scaling and speedup numbers "don't seem to line up" and are "either incredibly poorly communicated or just not real"

**Hacker News analysis:**
- Technical report promises "a full breakdown of the mechanism" but then explicitly excludes it
- Described as "second announcement without substantive technical disclosure"
- Pattern recognition: matches every prior subquadratic claim (Mamba, RWKV, Hyena, RetNet, GLA) that hit the same wall at frontier scale

**Theory researchers cited:** Conditional hardness proofs exist limiting universal subquadratic attention — any content-aware sparse selection that truly preserves full attention expressivity has theoretical barriers.

**Circulating framing (a commentator):** *"SubQ is either the biggest breakthrough since the Transformer or it's AI Theranos."*

### Benchmark Methodology — Five Specific Problems

**Problem 1: Outdated FA-2 baseline**  
Flash Attention 3 (FA-3) exists and is 1.5–2× faster than FA-2 on H100/H200. The "56× faster than Flash Attention 2" headline inflates by that factor vs. a current state-of-the-art comparison. Against FA-3, the speedup would be ~28–38×. Still significant if real, but not the marketed number.

**Problem 2: Prefill-only efficiency**  
The 64.5×/56× numbers appear to cover the **prefill phase** (processing input tokens), not the decode phase (token generation). For interactive use cases, decode latency often dominates. The cost savings claim ($8 vs $2,600) may only apply to the input processing portion. Decode costs not disclosed.

**Problem 3: Internal inconsistency on Opus comparison**  
Between SubQ's press release and their technical post, the MRCR v2 score attributed to Claude Opus differs — 32.2% vs 78.3% appear in different SubQ documents. This internal inconsistency has not been explained and was independently documented by FelloAI.

**Problem 4: Narrow benchmark selection**  
Only 3 benchmarks published: RULER, MRCR v2, SWE-Bench. No MMLU, no standard reasoning benchmarks. Companies confident in general capability publish MMLU. Selective benchmark reporting is a known marketing technique.

**Problem 5: 12M context is uncontestable**  
No competing frontier model operates at 12M tokens. The 98% needle-in-haystack claim at 12M cannot be compared against anything. This makes the claim hard to dispute but also hard to contextualize.

### The MRCR v2 Problem

**MRCR v2** (Multi-needle Retrieval and Comprehension with Reasoning v2): tests multi-hop reasoning over multiple embedded facts in very long documents. More demanding than basic needle-in-haystack — requires actual reasoning, not just string matching.

| Model | MRCR v2 score |
|---|---|
| SubQ (research model) | 83.0% |
| **SubQ (production model)** | **65.9%** |
| GPT-5.5 | 74.0% |
| DeepSeek V4 Pro | 83.5% |
| Claude Opus 4.7 | 32.2% |
| Gemini 3.1 Pro | 26.3% |

**The 17-point research-to-production gap (83.0% → 65.9%):**  
The company's explanation: research model and production model are different models (different parameter counts, different training focus). This is legitimate — but unusual. It means the headline "83%" was never the model being shipped. The production model at 65.9% is competitive but **below GPT-5.5 at 74%** on their core claimed capability.

This is the most damaging single data point: on the benchmark that most directly tests long-context multi-fact reasoning — the thing SubQ exists to do — the shipped model underperforms GPT-5.5.

---

## Prior Sub-Quadratic Art — How SSA Compares

| Architecture | Core Approach | Fate |
|---|---|---|
| Hyena | Long convolution operators | Recall degradation on associative tasks |
| RWKV | Recurrent with linear attention | No random-access retrieval |
| Mamba | Selective state-space (S6) | Recall/copying underperforms transformers at frontier scale |
| RetNet | Retention mechanism (decay) | Positional bias limits arbitrary retrieval |
| GLA | Gated linear attention | Better recall than pure linear, still below dense |
| BASED | Local + linear attention hybrid | Hybrid helps; still can't match dense at scale |
| Hedgehog | Polynomial kernel approximation | Quality degrades |
| DeepSeek Sparse | Fixed-pattern sparse attention | Positional (not content-adaptive) |
| **SubQ SSA** | Content-adaptive sparse selection | **Mechanism undisclosed; base model unspecified** |
| Flash Attention 1/2/3 | IO-aware dense attention kernel | Still O(n²) in FLOPs; just memory-efficient |

**The pattern:** Every prior sub-quadratic claim either (a) didn't generalize to frontier scale, or (b) turned out to be a hybrid (mixing dense attention layers), losing the pure scaling benefit. SubQ has not demonstrated it avoids this. The mechanism disclosure required to assess this is explicitly withheld.

---

## Access Status

- **API:** Private beta / waitlist. Not publicly available.
- **Weights:** Closed. Not released.
- **Products:** SubQ API (OpenAI-compatible), SubQ Code (CLI coding agent), SubQ Search (free tier, land-and-expand strategy).
- **Pricing claim:** $8 per long-context task vs $2,600 for Opus — company cost modeling only, not independently verified.

---

## Revised Epistemic Scoring

| Claim | Initial Confidence | Post-Research Confidence | Reason for Change |
|---|---|---|---|
| SSA architecture is technically sound | 0.85 | **0.55** | Mechanism undisclosed; may be existing technique |
| 64.5× compute reduction at 1M tokens | 0.60 | **0.25** | Prefill-only, FA-2 baseline 2 years old, no external verification |
| 98%+ needle-in-haystack at 12M | 0.55 | **0.30** | No competing models to compare; no external verification |
| $8 vs $2600 cost comparison | 0.50 | **0.20** | Prefill-only suspected; methodology not disclosed |
| General capability competitive with frontier | 0.70 | **0.50** | Production MRCR v2 at 65.9% is below GPT-5.5 (74%) |
| Will survive enterprise deployment | 0.45 | **0.35** | Private beta; no independent results yet |
| Genuine architectural novelty | — | **0.30** | Open-source base model + withheld mechanism = suspicious |
| "Biggest breakthrough since Transformer" | — | **0.10** | All evidence points against this framing |

**Overall: SubQ may have a real product with genuine (if modest) capability. It is very unlikely to be the breakthrough being marketed.**

---

## What Would Change This Assessment

**Gate condition for upgrading confidence:**
1. ArXiv preprint with full SSA mechanism description
2. Independent reproduction of efficiency numbers (any external lab, any hardware)
3. Model weights released (enables community benchmarking)
4. MRCR v2 score improvement in production model
5. FA-3 comparison published by SubQ

Until then: the structure of the evidence — no weights, no paper, no mechanism, outdated baseline, selective benchmarks, withheld comparisons — matches a company managing perception, not a team confident in what they've built.

---

## What Is Still True

Even if SubQ specifically fails to deliver:

1. **The quadratic scaling problem is real.** O(n²) attention is genuinely the bottleneck for long-context inference.
2. **Content-adaptive sparse attention is a valid research direction.** The idea of selecting relevant tokens by content (not position) is conceptually stronger than positional methods.
3. **Long-context enterprise use cases are real and underserved.** The market SubQ is targeting exists.
4. **The cost gap between long-context inference and the use cases it enables is real.** Someone will close it.

SubQ may just not be that someone yet.

---

## Key Sources

- SubQ 1.1 Small Technical Report (subq.ai)
- VentureBeat: "Researchers demand independent proof" (May 2026)
- Hacker News thread: SubQ 1.1 Small (hn item 48556163)
- FelloAI SubQ Review (independent benchmark discrepancy documentation)
- Refresh Miami: "$29M and the hard part" (team background)
- SiliconAngle: Subquadratic $29M launch
- DataCamp: SubQ AI Explained (MRCR v2 table)
- TheOutpost: Researchers skeptical
- Hazy Research: BASED/Zoology papers (prior sub-quadratic survey)
- Spheron: FlashAttention 2 vs 3 H100/H200 guide
- ArXiv: Sub-Quadratic Architecture survey (2510.05364)
