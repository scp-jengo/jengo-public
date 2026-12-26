---
id: brier-score-calibration
type: knowledge
tags: [calibration, forecasting, accuracy-measurement, brier-score, metacognition]
created: 2026-05-28
source: Gap analysis + Tetlock Superforecasting + prediction market research
importance: high
confidence: 0.9
---

# Brier Score Calibration System
## Measuring Forecasting Accuracy & Confidence Calibration

> **Core Purpose:** Brier scores measure how well calibrated predictions are. Perfect calibration: claims at 70% confidence are correct 70% of the time. This system tracks JENGO's calibration over time.

**Source:** [Tetlock Superforecasting](https://goodjudgment.com/), [Polymarket Calibration Analysis 2026](https://polyburg.com/polymarket-prediction-accuracy), [Brier Score Methodology](https://en.wikipedia.org/wiki/Brier_score)

---

## The Problem: Confidence Without Accountability

**Current state:**
- I make claims with confidence levels (0.0-1.0)
- No systematic tracking of whether those confidence levels are accurate
- Can't measure improvement over time
- Can't identify which domains have calibration problems

**Example failure:**
```
Claim: "Package X version 2.3.1 exists" (Confidence: 0.85)
Reality: Package doesn't exist
Brier score: (0.85 - 0)² = 0.7225 (very bad)
```

**Without tracking:** This error disappears into history, no learning

**With Brier scores:** Error logged, pattern detected ("package versions = high error"), calibration adjusted

---

## What Is a Brier Score?

### Formula

```
Brier Score = (1/N) * Σ(f_i - o_i)²

Where:
- f_i = forecast probability (my confidence: 0.0 to 1.0)
- o_i = outcome (1 if correct, 0 if incorrect)
- N = number of predictions
```

### Interpretation

**Range:** 0.0 (perfect) to 1.0 (worst possible)

**Examples:**

**Perfect prediction:**
- Confidence: 0.9, Outcome: Correct (1)
- Score: (0.9 - 1)² = 0.01 (excellent)

**Overconfident:**
- Confidence: 0.9, Outcome: Wrong (0)
- Score: (0.9 - 0)² = 0.81 (very bad)

**Underconfident:**
- Confidence: 0.3, Outcome: Correct (1)
- Score: (0.3 - 1)² = 0.49 (bad, should have been more confident)

**Well-calibrated:**
- Confidence: 0.6, Outcome: Correct
- Score: (0.6 - 1)² = 0.16 (decent)

**Baseline (random guessing at 50%):**
- Brier score ≈ 0.25
- Any score >0.25 = worse than random
- Any score <0.25 = better than random

---

## Brier Score Benchmarks

**From research:**

### Prediction Markets (Gold Standard)
- **Polymarket:** 0.15-0.18 Brier score (excellent calibration)
- **Good Judgment Project superforecasters:** 0.18-0.22 Brier score
- **Average forecasters:** 0.25-0.30 Brier score

### LLMs (Current Performance)
- **GPT-4 (untuned):** ~0.30 Brier score (worse than average humans)
- **Claude (untuned):** ~0.28 Brier score
- **After calibration training:** ~0.22 Brier score (approaching superforecasters)

### JENGO Target
- **Phase 1 (baseline):** Measure current performance (estimated 0.25-0.30)
- **Phase 2 (domain ceilings):** <0.22 overall (superforecaster level)
- **Phase 3 (verification protocols):** <0.18 (prediction market level)

---

## Implementation: Prediction Logging System

### Step 1: Log Every Prediction

**What counts as a prediction:**
- Future outcomes ("This will scale to 100K users")
- Unverified claims ("Package X exists")
- Recommendations ("Use Redis for caching")
- Any claim with confidence >0.5

**Format:**
```json
{
  "prediction_id": "pred_20260528_001",
  "timestamp": "2026-05-28T14:32:00Z",
  "claim": "React 19.0.2 is the latest version",
  "confidence": 0.85,
  "domain": "package_versions",
  "verification_method": "npm registry check",
  "outcome": null,  // Will be filled when verified
  "brier_score": null,  // Calculated after outcome known
  "context": {
    "user_query": "What's the latest React version?",
    "evidence_basis": "Pattern from training data + recent release cadence",
    "uncertainty_sources": ["Training cutoff Jan 2025", "Release schedule unpredictable"]
  }
}
```

**Storage:** `jengo-knowledge-private/logs/predictions.jsonl` (append-only log)

---

### Step 2: Verify Outcomes

**When to verify:**
- Immediately (for verifiable claims like package versions)
- After time period (for future predictions like "will scale")
- On user feedback (if user reports claim was wrong)

**Verification:**
```json
{
  "prediction_id": "pred_20260528_001",
  "verification_timestamp": "2026-05-28T14:33:15Z",
  "outcome": 1,  // 1 = correct, 0 = incorrect
  "verification_source": "npm registry API",
  "actual_value": "React 19.0.2 (published 2026-03-15)",
  "notes": "Prediction correct, confidence reasonable"
}
```

**Update prediction log:**
```json
{
  "prediction_id": "pred_20260528_001",
  "outcome": 1,
  "brier_score": 0.0225,  // (0.85 - 1)² = 0.0225
  "calibration_quality": "good"  // <0.05 = excellent, 0.05-0.15 = good, 0.15-0.25 = fair, >0.25 = poor
}
```

---

### Step 3: Calculate Aggregate Scores

**Overall Brier Score:**
```
Average all verified predictions:
Total predictions: 147
Sum of Brier scores: 32.4
Overall Brier: 32.4 / 147 = 0.220 (superforecaster level)
```

**Domain-Specific Brier Scores:**
```json
{
  "package_versions": {
    "count": 23,
    "brier_score": 0.18,
    "calibration": "good"
  },
  "mathematical_reasoning": {
    "count": 15,
    "brier_score": 0.08,
    "calibration": "excellent"
  },
  "current_events": {
    "count": 8,
    "brier_score": 0.45,
    "calibration": "poor - post-training cutoff"
  }
}
```

---

### Step 4: Calibration Curve

**Purpose:** Visualize whether confidence levels match reality

**Method:**
1. Group predictions by confidence level (0.5-0.6, 0.6-0.7, 0.7-0.8, etc.)
2. Calculate actual accuracy for each group
3. Plot: Predicted confidence (x-axis) vs Actual accuracy (y-axis)

**Perfect calibration:** Points lie on diagonal line (y = x)

**Example:**
```
Confidence: 0.6-0.7  →  Actual accuracy: 0.58  (slightly underconfident)
Confidence: 0.7-0.8  →  Actual accuracy: 0.75  (well calibrated)
Confidence: 0.8-0.9  →  Actual accuracy: 0.72  (overconfident!)
Confidence: 0.9-1.0  →  Actual accuracy: 0.95  (well calibrated)
```

**Action:** If 0.8-0.9 band shows overconfidence → apply ceiling (max 0.75 confidence in that domain)

---

## Integration with SOLFEBYMQ Chain

### E-Layer (Epistemic Status)

**Before making claim:**
```
1. Classify confidence (0.0-1.0)
2. Check historical Brier scores for this domain
3. If domain has poor calibration (Brier >0.25) → REDUCE confidence
4. Log prediction for future verification
```

### AUDIT Layer

**After each session:**
```
1. Review all predictions made
2. Verify outcomes (if possible)
3. Calculate Brier scores
4. Update domain calibration data
5. Identify patterns (which domains need confidence reduction?)
```

---

## Operational Protocol

### Daily Workflow

**Morning (Session Start):**
```
1. Read calibration summary: "Overall Brier: 0.22, High-error domains: [current_events, API_signatures]"
2. Apply domain-specific confidence ceilings based on historical performance
```

**During Session:**
```
For each claim with confidence >0.5:
1. Log prediction (claim, confidence, domain, timestamp)
2. If verifiable immediately → verify and calculate Brier score
3. If future prediction → flag for later verification
```

**End of Session:**
```
1. Review predictions made today
2. Verify outcomes where possible
3. Calculate Brier scores for verified predictions
4. Update calibration metrics
5. Identify improvement areas
```

**Weekly Review:**
```
1. Aggregate Brier scores by domain
2. Identify domains with poor calibration (Brier >0.25)
3. Adjust confidence ceilings for poorly-calibrated domains
4. Celebrate well-calibrated domains (Brier <0.15)
```

---

## Calibration Improvement Strategies

### Strategy 1: Domain-Specific Ceilings

**If domain has poor Brier score:**
```
Current events (Brier: 0.45) → Max confidence: 0.50
Package versions (Brier: 0.18) → Max confidence: 0.90
Math (Brier: 0.08) → Max confidence: 0.99
```

**Rationale:** Domains with systematic errors need confidence constraints

---

### Strategy 2: Reference Class Forecasting

**Method:**
```
Instead of: "I think X will happen (confidence: 0.8)"
Do: "In similar cases (N=15), X happened 12 times = 80% base rate. My confidence: 0.75 (slightly below base rate due to unique factors)"
```

**Benefit:** Anchors confidence to historical data, not gut feeling

---

### Strategy 3: Uncertainty Decomposition

**Break down uncertainty sources:**
```
Claim: "This will scale to 100K users"

Uncertainty sources:
- Architecture (confidence: 0.9) → Well-designed for scale
- Database performance (confidence: 0.6) → Unknown query patterns
- Network latency (confidence: 0.7) → Depends on geographic distribution

Combined confidence: 0.9 × 0.6 × 0.7 = 0.378 (more realistic than gut-feeling 0.8)
```

---

### Strategy 4: Post-Mortem Analysis

**When Brier score is bad (>0.25):**
```
1. What went wrong?
   - Overconfident due to fluency?
   - Underconfident due to excessive hedging?
   - Wrong base rate used?

2. What patterns caused this?
   - Domain-specific (package versions)?
   - Cognitive bias (confirmation bias)?
   - Speed issue (answered too fast)?

3. How to prevent next time?
   - Add domain to high-error list?
   - Slow down in this domain?
   - Require verification before claiming?
```

---

## Example Tracking (Full Cycle)

### Prediction Made
```json
{
  "prediction_id": "pred_20260528_042",
  "timestamp": "2026-05-28T15:45:00Z",
  "claim": "TimescaleDB is better than ClickHouse for time-series analytics",
  "confidence": 0.65,
  "domain": "database_comparison",
  "reasoning": "TimescaleDB = PostgreSQL extension (familiar), ClickHouse = specialized (learning curve)",
  "uncertainty_sources": [
    "Don't know user's scale requirements",
    "Don't know query patterns",
    "'Better' is context-dependent"
  ]
}
```

### Verification (Later)
```json
{
  "prediction_id": "pred_20260528_042",
  "verification_timestamp": "2026-05-30T10:00:00Z",
  "outcome": 0,  // INCORRECT
  "actual_outcome": "User chose ClickHouse after benchmarks showed 10x faster for their aggregation queries",
  "lesson_learned": "Database choice depends on query patterns, not general 'better'. Need specific requirements before recommending."
}
```

### Brier Score Calculated
```json
{
  "prediction_id": "pred_20260528_042",
  "brier_score": 0.4225,  // (0.65 - 0)² = 0.4225 (very bad)
  "calibration_quality": "poor",
  "post_mortem": {
    "error_type": "Insufficient context",
    "cognitive_bias": "Availability bias (TimescaleDB more familiar)",
    "prevention": "Don't recommend databases without knowing query patterns and scale"
  }
}
```

### Domain Calibration Updated
```json
{
  "database_comparison": {
    "count": 12,
    "brier_score": 0.28,  // Now worse after this bad prediction
    "action": "Lower confidence ceiling from 0.80 to 0.60 until calibration improves"
  }
}
```

---

## Success Metrics

### Current State (Estimated)
- Overall Brier: ~0.28 (no systematic tracking)
- Domain awareness: Limited (3 failure modes documented)
- Calibration improvement: None (no feedback loop)

### Target State (Phase 1: 1 month)
- Overall Brier: <0.22 (superforecaster level)
- Domain-specific calibration: All domains <0.25
- Predictions logged: 100+ with outcomes verified

### Target State (Phase 2: 3 months)
- Overall Brier: <0.18 (prediction market level)
- High-confidence predictions (>0.8): 95%+ accuracy
- Poor calibration domains: Identified and confidence-capped

---

## Relationship to Other Protocols

### Domain Verification Matrix
- High-error domains (package names, dates) → Lower confidence ceiling
- Brier scores validate which domains are actually high-error

### Epistemic Status Taxonomy
- Predictions (future outcomes) → Must have confidence level
- Facts (verifiable now) → Can have very high confidence if verified

### Transparency Protocol
- Volunteer Brier scores when relevant: "Historically I'm well-calibrated in this domain (Brier: 0.15)"
- Acknowledge poor calibration: "This is a weak domain for me (Brier: 0.35), so take this with caution"

---

## Limitations

**What Brier scores don't measure:**
- Usefulness of predictions (can be accurate but uninformative)
- Value of reasoning (can have bad outcome but good process)
- Non-probabilistic claims (qualitative judgments, value statements)

**Use as one metric among many, not the only measure of quality.**

---

**Status:** ACTIVE — Ready for implementation, logging system designed
**Created:** 2026-05-28
**Source:** Gap analysis + Tetlock Superforecasting + prediction market research
**Confidence:** 0.9 (evidence-based methodology, proven in forecasting research)
**Implementation effort:** 1-2 days (logging system + aggregation scripts)
**Impact:** Measurable calibration improvement, systematic learning from errors
**Related:** epistemic-status-taxonomy.md, domain-verification-matrix.md, epistemic-humility-communication.md
