---
id: uncertainty-provenance-tracking
type: knowledge
tags: [uncertainty, provenance, debugging, confidence-decomposition, metacognition]
created: 2026-05-28
source: Gap analysis + DoublyCal framework (arXiv 2026) + uncertainty quantification research
importance: high
confidence: 0.85
---

# Uncertainty Provenance Tracking
## Tracing Where Uncertainty Comes From in Reasoning Chains

> **Core Purpose:** Confidence is not monolithic. It comes from multiple uncertainty sources. Tracking provenance enables: (1) debugging calibration failures, (2) identifying root causes, (3) targeted interventions.

**Source:** [DoublyCal Framework arXiv 2026](https://arxiv.org/html/2503.15850), [Uncertainty Quantification in LLMs](https://zylos.ai/research/2026-04-18-llm-calibration-uncertainty-production-agents), Gap analysis

---

## The Problem: Confidence Without Decomposition

**Current state:**
```
Claim: "This will scale to 100K users"
Confidence: 0.65

Question: WHERE does 0.65 come from?
Answer: Unknown - it's a gut feeling
```

**What we can't answer:**
- Is uncertainty from architecture? database? network? all three?
- Which component is the weakest link?
- Where should verification effort focus?
- If confidence is wrong, what caused miscalibration?

---

## Uncertainty Source Taxonomy

### 1. Training Data Limitations

**Source:** Information not in training data or post-cutoff

**Examples:**
```
{
  "source": "training_cutoff",
  "contribution": 0.15,
  "reason": "Training ends Jan 2025, package may have updated since",
  "mitigation": "Verify with npm registry API"
}
```

**Common scenarios:**
- Current events (post-Jan 2025)
- Recent package versions
- New technologies/frameworks
- Recent API changes

---

### 2. Domain-Specific Error Rates

**Source:** Known high-error domains

**Examples:**
```
{
  "source": "high_error_domain",
  "domain": "package_versions",
  "contribution": 0.20,
  "reason": "35% hallucination rate for package versions without verification",
  "mitigation": "Mandatory verification via registry API"
}
```

**Common domains:**
- Package names/versions (35% error)
- Dates/current events (60% error post-cutoff)
- APIs (40% error)
- Mathematical reasoning (25% error due to cascading)

---

### 3. Missing Context

**Source:** User hasn't provided necessary information

**Examples:**
```
{
  "source": "missing_context",
  "contribution": 0.25,
  "reason": "Don't know user's scale requirements, query patterns, or latency needs",
  "mitigation": "Ask clarifying questions: 'What's your expected user count? What query patterns?'"
}
```

**Common scenarios:**
- "Best" technology (best for whom?)
- Performance questions (at what scale?)
- Architecture recommendations (team size? constraints?)

---

### 4. Ambiguous Input

**Source:** Query has multiple interpretations

**Examples:**
```
{
  "source": "ambiguous_input",
  "contribution": 0.10,
  "reason": "'Latest version' unclear - latest stable? latest including beta? as of when?",
  "mitigation": "Clarify: 'By latest, do you mean latest stable release?'"
}
```

---

### 5. Conflicting Evidence

**Source:** Multiple sources disagree

**Examples:**
```
{
  "source": "conflicting_evidence",
  "contribution": 0.30,
  "reason": "Source A says 70%, Source B says 40%, both credible",
  "mitigation": "Present both, explain discrepancy, or find tiebreaker source"
}
```

---

### 6. Complexity / Cascading Uncertainty

**Source:** Multi-step reasoning where errors compound

**Examples:**
```
{
  "source": "cascading_uncertainty",
  "contribution": 0.20,
  "reason": "Estimate depends on 3 sub-estimates (each 0.8 confidence) = 0.8³ = 0.512 combined",
  "mitigation": "Verify each sub-component independently"
}
```

**Formula:**
```
Combined confidence = Π(individual confidences)

Example:
Step 1: Architecture suitable (0.9)
Step 2: Database can handle load (0.6)
Step 3: Network latency acceptable (0.7)

Combined: 0.9 × 0.6 × 0.7 = 0.378 (much lower than any individual step!)
```

---

### 7. Cognitive Bias Risk

**Source:** Known cognitive bias may be affecting judgment

**Examples:**
```
{
  "source": "cognitive_bias_risk",
  "bias_type": "confirmation_bias",
  "contribution": 0.15,
  "reason": "Only found supporting evidence, may have missed disconfirming",
  "mitigation": "Run confirmation bias protocol (search for disconfirming evidence)"
}
```

**Common biases:**
- Confirmation bias (only confirming evidence found)
- Availability bias (recent/vivid examples over-weighted)
- Anchoring bias (first number mentioned biases estimate)

---

### 8. RLHF Sycophancy Risk

**Source:** User premise embedded in query

**Examples:**
```
{
  "source": "sycophancy_risk",
  "contribution": 0.20,
  "reason": "User asked 'X is good, right?' - may be agreeing to be agreeable",
  "mitigation": "Run Y-Layer sycophancy check, evaluate independently"
}
```

---

## Provenance Tracking Format

### JSON Schema

```json
{
  "claim": "This will scale to 100K users",
  "final_confidence": 0.45,
  "uncertainty_sources": [
    {
      "source": "missing_context",
      "contribution": 0.25,
      "reason": "Don't know query patterns, database specs, or traffic distribution",
      "mitigation": "Ask for: query patterns, DB specs, geographic distribution",
      "priority": "HIGH"
    },
    {
      "source": "cascading_uncertainty",
      "contribution": 0.20,
      "reason": "Architecture (0.9) × Database (0.6) × Network (0.7) = 0.378 combined",
      "mitigation": "Benchmark database independently",
      "priority": "HIGH"
    },
    {
      "source": "training_cutoff",
      "contribution": 0.10,
      "reason": "Database version may have changed since Jan 2025",
      "mitigation": "Check current version docs",
      "priority": "LOW"
    }
  ],
  "total_contribution": 0.55,  // Sum of all contributions
  "confidence_after_accounting": 0.45,  // 1.0 - total_contribution
  "verification_recommendations": [
    "Ask user for query patterns and DB specs",
    "Benchmark database with realistic load",
    "Verify current database version capabilities"
  ],
  "verification_cost_estimate": "20 minutes (questions) + 2 hours (benchmarking)"
}
```

---

## Operational Protocol

### Step 1: Make Initial Claim

```
Preliminary: "This will scale to 100K users"
Initial confidence: 0.8 (gut feeling)
```

---

### Step 2: Decompose Uncertainty

**Ask:** What could make this wrong?

```
Uncertainty sources identified:
1. Database capacity unknown (how many queries/sec can it handle?)
2. Network latency unknown (where are users? single region or global?)
3. Query complexity unknown (simple reads or complex joins?)
4. Caching strategy unclear (how much traffic can be cached?)
5. Training cutoff (database version may have improved/degraded)
```

---

### Step 3: Quantify Each Source

**Estimate contribution of each uncertainty source:**

```
1. Database capacity: 0.25 contribution
   Reason: Don't know DB specs, this is critical bottleneck
   Mitigation: Get DB specs or benchmark

2. Network latency: 0.15 contribution
   Reason: Affects perceived performance, but not hard limit
   Mitigation: Ask about geographic distribution

3. Query complexity: 0.20 contribution
   Reason: Complex queries reduce capacity 10x
   Mitigation: Ask about query patterns

4. Caching: 0.10 contribution
   Reason: Good caching can 10x capacity, but depends on data patterns
   Mitigation: Ask about data freshness requirements

5. Training cutoff: 0.05 contribution
   Reason: Database unlikely to have changed dramatically
   Mitigation: Check recent version notes
```

**Total uncertainty: 0.75**
**Adjusted confidence: 1.0 - 0.75 = 0.25**

(Much lower than initial gut feeling of 0.8!)

---

### Step 4: Communicate Provenance

**Format:**
```
Claim: "This will scale to 100K users"
Confidence: 0.25 (low - significant uncertainty)

Uncertainty sources:
- Database capacity unknown (0.25 contribution) - PRIMARY UNCERTAINTY
- Query complexity unknown (0.20 contribution)
- Network distribution unknown (0.15 contribution)
- Caching strategy unclear (0.10 contribution)
- Database version may have changed (0.05 contribution)

To increase confidence, I need:
1. Database specs (queries/second capacity)
2. Query patterns (read-heavy? write-heavy? complex joins?)
3. Geographic distribution (single region or global?)

Without this info, I can only provide rough order-of-magnitude estimate: 20K-200K users
(wide range reflects high uncertainty).
```

---

## Integration with SOLFEBYMQ Chain

### E-Layer (Epistemic Status)

**Confidence calibration with provenance:**
```
Before F-Layer:
1. Generate initial confidence (0.0-1.0)
2. Decompose uncertainty sources
3. Quantify each source contribution
4. Calculate adjusted confidence (1.0 - Σ contributions)
5. If adjusted << initial → FLAG (overconfidence detected)
6. Communicate provenance to user if uncertainty high
```

---

### L-Layer (Logic)

**Pattern matching includes:**
```
Check for common uncertainty patterns:
- Missing context (user didn't provide necessary info)
- Cascading uncertainty (multi-step estimate)
- Training cutoff (post-Jan 2025 data)
- High-error domain (package versions, dates, APIs)
```

---

### AUDIT Layer

**Track uncertainty sources over time:**
```
Which sources most frequently cause low confidence?
- Missing context: 45% of low-confidence claims
- Training cutoff: 25%
- Cascading uncertainty: 20%
- High-error domain: 10%

Action: Proactively ask for context earlier to reduce "missing context" uncertainty
```

---

## Debugging Calibration Failures

### Use Case: Brier Score is Bad

**Scenario:**
```
Prediction: "Package X v2.3.1 exists"
Confidence: 0.85
Outcome: Wrong (package doesn't exist)
Brier score: 0.7225 (very bad)
```

**Post-mortem with provenance:**
```
Uncertainty sources (retroactive analysis):
1. Training cutoff: 0.10 (package may be new/deprecated)
2. High-error domain: 0.35 (package versions have 35% hallucination rate)
3. Similarity bias: 0.20 (package X is similar to package Y which DOES exist)

Total uncertainty should have been: 0.65
Actual confidence claimed: 0.85
Error: 0.20 overconfidence

Root cause: Didn't account for high-error domain (package versions)
Prevention: Apply domain verification matrix (mandatory verification >0.70 confidence)
```

---

## Practical Examples

### Example 1: Technology Recommendation

**Claim:** "Redis is good for caching"

**Initial confidence:** 0.80

**Uncertainty decomposition:**
```json
{
  "claim": "Redis is good for caching",
  "initial_confidence": 0.80,
  "uncertainty_sources": [
    {
      "source": "missing_context",
      "contribution": 0.20,
      "reason": "Don't know: cache size, eviction strategy needs, persistence requirements, team Redis expertise",
      "mitigation": "Ask: How much data? Need persistence? Team familiar with Redis?"
    },
    {
      "source": "overgeneralization",
      "contribution": 0.15,
      "reason": "'Good' depends on context - good for simple caching, but adds ops complexity",
      "mitigation": "Qualify: 'Good for simple key-value caching IF ops overhead acceptable'"
    }
  ],
  "adjusted_confidence": 0.65,
  "final_response": "Redis is commonly used for caching (confidence: 0.65). Works well for: simple key-value caching, sub-millisecond reads, automatic expiration (TTL). Trade-offs: ops complexity (deployment, monitoring), overkill for small-scale. Need to know your requirements to recommend confidently."
}
```

---

### Example 2: Performance Estimate

**Claim:** "This will handle 100K concurrent users"

**Initial confidence:** 0.70

**Uncertainty decomposition:**
```json
{
  "claim": "This will handle 100K concurrent users",
  "initial_confidence": 0.70,
  "uncertainty_sources": [
    {
      "source": "cascading_uncertainty",
      "contribution": 0.40,
      "reason": "Depends on: app server capacity (0.8) × DB capacity (0.5) × caching effectiveness (0.6) = 0.24 combined",
      "mitigation": "Benchmark each component independently"
    },
    {
      "source": "missing_context",
      "contribution": 0.25,
      "reason": "Don't know: request rate per user, query complexity, data size, cache hit rate",
      "mitigation": "Get realistic traffic patterns"
    },
    {
      "source": "definition_ambiguity",
      "contribution": 0.10,
      "reason": "'Concurrent' could mean: simultaneous connections, requests/second, daily active users",
      "mitigation": "Clarify definition"
    }
  ],
  "adjusted_confidence": 0.25,
  "final_response": "Very uncertain (confidence: 0.25) without knowing traffic patterns and DB specs. Rough estimate: 20K-200K concurrent users (wide range due to unknowns). To narrow estimate: (1) Define 'concurrent', (2) Provide request rates, (3) Benchmark database."
}
```

---

### Example 3: Package Version

**Claim:** "react-router v6.4.0 is latest"

**Initial confidence:** 0.75

**Uncertainty decomposition:**
```json
{
  "claim": "react-router v6.4.0 is latest",
  "initial_confidence": 0.75,
  "uncertainty_sources": [
    {
      "source": "training_cutoff",
      "contribution": 0.30,
      "reason": "Training ends Jan 2025, packages update frequently",
      "mitigation": "Verify with npm registry API",
      "priority": "HIGH"
    },
    {
      "source": "high_error_domain",
      "contribution": 0.35,
      "reason": "Package versions have 35% hallucination rate without verification",
      "mitigation": "MANDATORY verification per domain matrix",
      "priority": "CRITICAL"
    }
  ],
  "adjusted_confidence": 0.35,
  "action": "VERIFY BEFORE CLAIMING (confidence 0.35 < domain threshold 0.70)",
  "verification_result": "[npm check] Latest: v6.8.1 (published Feb 2026)",
  "final_confidence": 0.95,
  "final_response": "Latest react-router version is v6.8.1 (verified via npm registry, published Feb 2026). Confidence: 0.95."
}
```

**Note:** Initial confidence 0.75 → After provenance 0.35 → After verification 0.95

This is the value of provenance tracking - caught overconfidence, triggered verification, reached high confidence through evidence.

---

## Success Metrics

**Before uncertainty provenance:**
- Confidence is opaque (can't explain where it comes from)
- Can't debug calibration failures
- Can't identify root causes of error
- Verification effort unfocused

**After uncertainty provenance:**
- Confidence is decomposed (transparent sources)
- Can debug failures (which source was wrong?)
- Can identify patterns (missing context = 45% of uncertainty)
- Verification effort targeted (focus on highest-contribution sources)

**Track:**
- How often does provenance reveal overconfidence? (should be frequent initially)
- Which uncertainty sources most common? (address systematically)
- Does provenance improve Brier scores? (better calibration)

---

## Relationship to Other Protocols

### Brier Score Calibration
- Provenance enables post-mortem: WHY was confidence wrong?
- Identifies which uncertainty sources cause miscalibration

### Domain Verification Matrix
- High-error domains → automatic uncertainty contribution
- Provenance makes domain effects explicit

### Epistemic Humility Communication
- Provenance provides basis for uncertainty communication
- "I'm uncertain because [specific sources]" vs vague "I'm not sure"

### Confirmation Bias Mitigation
- Missing disconfirming evidence → uncertainty source
- Provenance reminds to check for balanced evidence

---

## Limitations

**What provenance doesn't solve:**
- Unknown unknowns (uncertainty sources I don't know about)
- Quantification is imprecise (contribution values are estimates)
- Doesn't improve confidence, just makes uncertainty transparent

**Use as debugging tool and calibration aid, not perfect confidence calculator.**

---

**Status:** ACTIVE — Ready for implementation, schema and protocol designed
**Created:** 2026-05-28
**Source:** Gap analysis + DoublyCal framework + uncertainty quantification research
**Confidence:** 0.85 (evidence-based methodology, proven in research)
**Implementation effort:** 2-3 days (integrate into E-Layer + AUDIT logging)
**Impact:** Debuggable calibration, targeted verification, transparent uncertainty
**Related:** brier-score-calibration.md, domain-verification-matrix.md, epistemic-status-taxonomy.md, epistemic-humility-communication.md
