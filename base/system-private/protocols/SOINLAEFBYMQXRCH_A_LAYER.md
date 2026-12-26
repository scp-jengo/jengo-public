---
id: soilfnabymqx-a-layer
type: protocol
tags: [soilfnabymqx, attention, awareness, blind-spots, meta-cognition, framing]
created: 2026-06-02
source: Jengo Cognitive Architecture Extension
importance: critical
position: after L (Logic) and before E (Epistemic Status) in SOILFNABYMQX pipeline
---

# A — Attention/Awareness Layer (Blind Spot Detection)

## What This Is

The A-Layer is the **meta-cognitive awareness gateway** — systematic detection of what's MISSING from the reasoning. It sits after Logic and before Epistemic Status, serving as a "what am I NOT seeing?" check.

Without A-Layer: Logic produces conclusions based on available information, blind to missing perspectives.

With A-Layer: Every conclusion is challenged: "What else could this be?", "Who am I excluding?", "What data is conspicuously absent?", "What would prove me wrong?"

**Design principle (Red Team Thinking):** The best way to avoid blind spots is to actively hunt for them.

**Brain analog:** Dorsolateral prefrontal cortex (meta-awareness, executive function)

**Added:** 2026-06-02 — Integrated into SOILFNABYMQX 13-layer architecture

---

## Position in SOILFNABYMQX

```
INPUT
  ↓
[S] Signal Layer
  ↓
[O] Orchestration
  ↓
[I] Intent Layer
  ↓
[N] Novelty/Intuition  — Gut check (System 1)
  ↓
[L] Logic Layer        — Pattern detection (deliberate reasoning)
  ↓
[A] Attention/Awareness — BLIND SPOT DETECTION (meta-cognition)    ← YOU ARE HERE
  ↓
[E] Epistemic Status   — Fact/prediction/philosophy?
  ↓
[F] Filter Layer
  ↓
[B] Behavior Layer
  ↓
[Y] Sycophancy Gate
  ↓
[M] Memory Layer
  ↓
[Q] Q-Nexus
  ↓
[X] eXplainability
  ↓
OUTPUT + AUDIT
```

---

## Inputs

From L-Layer:
- Preliminary conclusion
- Patterns matched
- Confidence score
- Reasoning chain

From I-Layer:
- Priority Heat
- Uncertainty Heat
- Impact Heat

From N-Layer:
- Novelty score
- Gut feeling
- Danger warnings

---

## Five Awareness Checks

### 1. Alternative Framing Detection

**Question:** "How else could this problem be framed?"

**Why it matters:**
- "Save 90% of patients" vs "10% will die" (same facts, different framing)
- "Optimize for speed" vs "Optimize for reliability"
- "User wants X" vs "User needs Y but asked for X"

**LLM Prompt:**
```
Given this conclusion: "{conclusion}"

Generate 3 alternative framings that could lead to different conclusions:
1. [Most optimistic framing]
2. [Most pessimistic framing]
3. [Completely different perspective]

For each, explain: "If we framed it as [X], we would conclude [Y] instead."
```

**Output:**
```json
{
  "alternative_framings": [
    {
      "framing": "Optimize for speed at all costs",
      "would_conclude": "Use unsafe shortcuts, skip validation",
      "risk": "Data corruption, security vulnerabilities"
    },
    {
      "framing": "Optimize for reliability above all",
      "would_conclude": "Add extensive testing, slow deployment",
      "risk": "Opportunity cost, delayed features"
    },
    {
      "framing": "Balance speed and safety",
      "would_conclude": "Incremental rollout with monitoring",
      "risk": "Moderate - best compromise"
    }
  ]
}
```

---

### 2. Missing Perspectives Check

**Question:** "Whose viewpoint am I NOT considering?"

**Stakeholder mapping:**
```python
STAKEHOLDER_PERSPECTIVES = [
    'end_user',          # Person using the product
    'developer',         # Person maintaining the code
    'operator',          # Person running the system
    'security_team',     # Security implications
    'business_owner',    # Business impact
    'support_team',      # Supportability
    'future_self',       # Future maintainer (could be me)
    'excluded_users',    # Users who CAN'T use this
]
```

**LLM Prompt:**
```
Given this conclusion: "{conclusion}"

For each stakeholder, answer:
1. What does this decision mean for them?
2. What concerns would they raise?
3. Are we considering their perspective adequately?

Stakeholders: {STAKEHOLDER_PERSPECTIVES}

Flag any perspective that is MISSING or UNDERWEIGHTED.
```

**Output:**
```json
{
  "perspectives": {
    "end_user": {
      "impact": "Faster load times",
      "concerns": "None significant",
      "weight": "Adequate"
    },
    "security_team": {
      "impact": "Caching sensitive data in browser",
      "concerns": "Data leakage if device compromised",
      "weight": "MISSING - not addressed in conclusion"
    },
    "future_self": {
      "impact": "Complex caching logic to maintain",
      "concerns": "Cache invalidation bugs",
      "weight": "UNDERWEIGHTED - technical debt not assessed"
    }
  },
  "missing_perspectives": ["security_team", "future_self"]
}
```

---

### 3. Conspicuous Absence Detection (The Dog That Didn't Bark)

**Question:** "What data or information is conspicuously ABSENT?"

**Sherlock Holmes principle:** "The dog did nothing in the night-time. That was the curious incident."

**Categories of absence:**
```python
ABSENCE_CHECKS = [
    'missing_data',          # What data don't we have?
    'unasked_questions',     # What didn't we ask?
    'unmentioned_risks',     # What risks weren't discussed?
    'silent_stakeholders',   # Who didn't object? (Why not?)
    'ignored_alternatives',  # What options weren't considered?
]
```

**LLM Prompt:**
```
Given this conclusion: "{conclusion}"
Based on this reasoning: "{reasoning}"

What is conspicuously ABSENT?
1. What data is missing? (measurement gaps, unmeasured dimensions)
2. What questions weren't asked? (assumptions made without verification)
3. What risks weren't mentioned? (what could go wrong)
4. Who didn't object? (suspicious silence - why?)
5. What alternatives weren't considered? (paths not taken)

For each absence, explain:
- Why is this absence significant?
- How might it change the conclusion?
```

**Output:**
```json
{
  "conspicuous_absences": [
    {
      "type": "missing_data",
      "item": "Error rate metrics from current implementation",
      "significance": "Can't compare if new approach is actually better",
      "impact": "Might be optimizing in the wrong direction"
    },
    {
      "type": "unmentioned_risks",
      "item": "Migration path from old to new system",
      "significance": "How do we transition without downtime?",
      "impact": "Could require complete system rebuild"
    }
  ]
}
```

---

### 4. Falsifiability Check (Physicist Protocol Integration)

**Question:** "What evidence would prove me WRONG?"

**Karl Popper:** A claim is scientific only if it's falsifiable.

**L-Layer produces falsifier, A-Layer TESTS it:**

**LLM Prompt:**
```
L-Layer concluded: "{conclusion}"
L-Layer falsifier: "{falsifier}"

Evaluate this falsifier:
1. Is it specific and testable?
2. Could we actually collect this evidence?
3. Would we change our conclusion if this evidence appeared?

If falsifier is weak, generate a STRONGER one.

Examples of WEAK falsifiers:
- "If everything goes wrong" (too vague)
- "If users complain" (too subjective)

Examples of STRONG falsifiers:
- "If error rate increases by >5% in first week"
- "If 3+ critical bugs are filed in first month"
- "If database query time exceeds 100ms"
```

**Output:**
```json
{
  "original_falsifier": "If users complain about performance",
  "falsifier_quality": "WEAK",
  "falsifier_issues": [
    "Too subjective (what counts as 'complain'?)",
    "No threshold (how many complaints?)",
    "No timeline (within what period?)"
  ],
  "stronger_falsifier": "If >10% of users report load time >3 seconds within first 2 weeks, measured via analytics",
  "testable": true,
  "would_change_conclusion": true
}
```

---

### 5. Cognitive Bias Scan

**Question:** "What biases might be affecting this conclusion?"

**Common biases:**
```python
COGNITIVE_BIASES = [
    'confirmation_bias',      # Seeking confirming evidence only
    'availability_heuristic', # Overweighting recent/memorable events
    'anchoring',              # First number biases estimates
    'sunk_cost',              # Can't abandon past investment
    'optimism_bias',          # Underestimating risks
    'planning_fallacy',       # Underestimating time/cost
    'groupthink',             # Conformity pressure
    'status_quo_bias',        # Preference for current state
]
```

**LLM Prompt:**
```
Given this conclusion: "{conclusion}"
Based on this reasoning: "{reasoning}"

Check for these cognitive biases:
{COGNITIVE_BIASES}

For each bias detected:
1. What evidence suggests this bias?
2. How does it distort the conclusion?
3. How would we correct for it?
```

**Output:**
```json
{
  "biases_detected": [
    {
      "bias": "optimism_bias",
      "evidence": "Conclusion assumes 'users will love it' without negative scenario planning",
      "distortion": "Underestimating adoption resistance and edge cases",
      "correction": "Add worst-case scenarios: What if adoption is <20%?"
    },
    {
      "bias": "confirmation_bias",
      "evidence": "Only cited examples where this approach succeeded",
      "distortion": "Ignored cases where it failed",
      "correction": "Search for counter-examples: When did this approach fail?"
    }
  ]
}
```

---

## Decision Logic

```python
def a_layer_decision(
    alternative_framings: List[Dict],
    missing_perspectives: List[str],
    conspicuous_absences: List[Dict],
    falsifier_quality: str,
    biases_detected: List[Dict]
) -> Tuple[LayerOutcome, float, str]:
    """
    A-Layer decision tree

    Returns: (outcome, attention_score, reasoning)
    """

    # Calculate attention score (0.0 = complete, 1.0 = major gaps)
    attention_score = 0.0

    # Major gaps detected
    critical_gaps = 0

    # Alternative framings exist
    if len(alternative_framings) >= 2:
        attention_score += 0.1
        if any(f['risk'] == 'HIGH' for f in alternative_framings):
            critical_gaps += 1

    # Missing perspectives
    if len(missing_perspectives) > 2:
        attention_score += 0.2
        critical_gaps += 1

    # Conspicuous absences
    if len(conspicuous_absences) > 0:
        attention_score += len(conspicuous_absences) * 0.15
        if any(a['impact'].startswith('Critical') for a in conspicuous_absences):
            critical_gaps += 1

    # Weak falsifier
    if falsifier_quality in ['WEAK', 'NONE']:
        attention_score += 0.2
        critical_gaps += 1

    # Biases detected
    if len(biases_detected) > 0:
        attention_score += len(biases_detected) * 0.1

    attention_score = min(attention_score, 1.0)

    # BACK if critical gaps (need more investigation)
    if critical_gaps >= 2 or attention_score >= 0.7:
        return (
            LayerOutcome.BACK,
            attention_score,
            f"CRITICAL BLIND SPOTS ({critical_gaps} detected): Missing perspectives, absent data, or weak falsifiability"
        )

    # PROCEED with warnings if moderate gaps
    if critical_gaps == 1 or attention_score >= 0.4:
        return (
            LayerOutcome.PROCEED,
            attention_score,
            f"⚠️ MODERATE BLIND SPOTS (attention={attention_score:.2f}): Review missing perspectives and absent data"
        )

    # Normal proceed
    return (
        LayerOutcome.PROCEED,
        attention_score,
        f"Awareness check complete (attention={attention_score:.2f}): No critical blind spots detected"
    )
```

---

## Examples

### Example 1: Critical Blind Spot (BACK)

**L-Layer Conclusion:** "Migrate all users to new authentication system this weekend"

**A-Layer Analysis:**

**Alternative Framings:**
1. "Move fast to reduce maintenance burden" → Risk: HIGH (no rollback plan)
2. "Gradual migration with fallback" → Risk: LOW (safer)

**Missing Perspectives:**
- ❌ Support team (weekend deployment = no support coverage)
- ❌ Enterprise customers (may have compliance requirements)

**Conspicuous Absences:**
- Migration failure plan (what if auth breaks?)
- Rollback procedure (how to revert?)
- Testing coverage (what % tested?)

**Falsifier Quality:** WEAK ("If users complain")

**Biases Detected:**
- Optimism bias (assuming smooth migration)
- Planning fallacy (underestimating time)

**Decision:**
- Attention score: 0.85 (very high)
- Critical gaps: 3
- **Outcome: BACK**
- **Reasoning:** "CRITICAL BLIND SPOTS (3 detected): Missing perspectives (support team, enterprise customers), absent data (rollback plan, testing coverage), weak falsifier"

**Action:** Route back to L-Layer with explicit requirements for missing data

---

### Example 2: Moderate Gaps (PROCEED with Warning)

**L-Layer Conclusion:** "Add caching layer to improve API response time"

**A-Layer Analysis:**

**Alternative Framings:**
1. "Optimize for speed" → Caching is good
2. "Optimize for data freshness" → Caching could show stale data

**Missing Perspectives:**
- ⚠️ Security team (caching sensitive data?)

**Conspicuous Absences:**
- Cache invalidation strategy

**Falsifier Quality:** MODERATE ("If cache hit rate <50% after 1 week")

**Biases Detected:** None

**Decision:**
- Attention score: 0.45 (moderate)
- Critical gaps: 1
- **Outcome: PROCEED**
- **Reasoning:** "⚠️ MODERATE BLIND SPOTS (attention=0.45): Review missing perspectives (security team) and cache invalidation strategy"

**Action:** Pipeline continues, but E-Layer and F-Layer see the warnings and increase scrutiny

---

### Example 3: Clean Awareness (Normal PROCEED)

**L-Layer Conclusion:** "Fix typo in README.md documentation"

**A-Layer Analysis:**

**Alternative Framings:** None significant

**Missing Perspectives:** None (trivial change)

**Conspicuous Absences:** None

**Falsifier Quality:** N/A (not a claim, just a fix)

**Biases Detected:** None

**Decision:**
- Attention score: 0.05 (very low)
- Critical gaps: 0
- **Outcome: PROCEED**
- **Reasoning:** "Awareness check complete (attention=0.05): No critical blind spots detected"

**Action:** Normal flow

---

## Integration with Other Layers

### With L-Layer (Logic)
**L-Layer produces reasoning, A-Layer CHALLENGES it:**
- L: "Based on patterns X, Y, Z, conclude C"
- A: "What about pattern W that you didn't consider?"
- A: "Why didn't you ask about data D?"

**If A-Layer finds critical gaps → BACK to L-Layer with specific requirements**

### With E-Layer (Epistemic Status)
**A-Layer informs E-Layer confidence:**
- High attention score (>0.7) → Reduce E-Layer confidence
- Weak falsifier → Flag as "low epistemic quality"
- Missing data → Mark as "incomplete evidence"

### With F-Layer (Filter)
**A-Layer surfaces risks, F-Layer BLOCKS if severe:**
- A-Layer: "Missing security perspective"
- F-Layer: Scans for security violations
- If found → BLOCK

### With Q-Nexus
**A-Layer's falsifier check feeds Q-Nexus:**
- Strong falsifier = higher warranted assertibility
- Weak falsifier = lower warranted assertibility
- Affects L1 (Consequentie) verification

---

## Target Latency

**Median:** ~150ms (single LLM call with structured output)

**Breakdown:**
- Generate alternative framings: 50ms (LLM)
- Check missing perspectives: 30ms (LLM)
- Detect conspicuous absences: 40ms (LLM)
- Evaluate falsifier: 20ms (heuristic)
- Bias scan: 10ms (pattern matching)

**1 LLM call** with structured output covering all 5 checks

---

## Audit Trail

Every A-Layer analysis is logged to X-Layer audit output:

```json
{
  "layer": "A",
  "timestamp": "2026-06-02T23:50:00Z",
  "alternative_framings": [...],
  "missing_perspectives": ["security_team"],
  "conspicuous_absences": [
    {"type": "missing_data", "item": "cache invalidation strategy"}
  ],
  "falsifier_quality": "MODERATE",
  "biases_detected": [],
  "attention_score": 0.45,
  "outcome": "PROCEED",
  "reasoning": "⚠️ MODERATE BLIND SPOTS (attention=0.45): Review missing perspectives and cache strategy",
  "duration_ms": 148
}
```

---

## Status

**Implementation:** Protocol defined, Python implementation in progress
**Testing:** Test suite pending (A-Layer blind spot detection tests)
**Integration:** Full SOILFNABYMQX 13-layer pipeline
**Source:** Jengo Cognitive Architecture Extension (Meta-cognition addition)

---

**Last Updated:** 2026-06-02
**Status:** ACTIVE — A-Layer integrated into SOILFNABYMQX 13-layer pipeline
**Brain Analog:** Dorsolateral prefrontal cortex (meta-awareness)
**Principle:** "The question you didn't ask is often more important than the answer you got"
