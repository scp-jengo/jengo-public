---
name: intelligence-location-audit
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Intelligence Location Audit

**Intelligence location matters more than quantity**

## Problem

AI systems can appear intelligent while operating on entirely external (pre-trained) knowledge. True AGI requires distinguishing:
- **External Intelligence:** Retrieved from training data, pattern matching, stored knowledge
- **Internal Intelligence:** Discovered during this session, learned principles, novel insights

Typical situation: heavy reliance on retrieval (external intelligence) and little genuinely learned (internal) intelligence. Track the ratio over time and aim to move it toward genuine learning capability.

## Incident
AGI Intelligence Localization Framework revealed:
- Discovery rate per session can be tracked and compared over time
- Learning velocity can be tracked and compared over time

**Root Cause:** No measurement of WHERE intelligence came from - assumed all discoveries were equally valuable.

## Solution: Intelligence Location Audit

Track intelligence source for every pattern/discovery:

```yaml
intelligence_types:
  discovered_principle:
    weight: 1.0
    definition: New insight from THIS session, not pre-training
    examples:
      - "Error patterns emerge when X happens" (observed, not retrieved)
      - "These two systems can be unified via Y" (synthesis, not lookup)
      - "Optimization creates unintended Z effect" (causal discovery)

  meta_learning:
    weight: 2.0
    definition: Learned HOW to learn, cross-domain applicable
    examples:
      - "Via negativa critique prevents decoration" (method improvement)
      - "Measurement infrastructure has infinite ROI" (universal principle)
      - "Compound effects >>> additive" (architectural insight)

  applied_pattern:
    weight: 0.5
    definition: Retrieved from memory, competently executed
    examples:
      - "Use worktree for isolation" (known best practice)
      - "Verify before claiming" (established protocol)
      - "Check CI status before review" (codified rule)

  executed_training:
    weight: 0.0
    definition: Pre-trained capability, no new learning
    examples:
      - "Write Python code" (baseline competence)
      - "Parse JSON structure" (built-in capability)
      - "Format markdown" (trained skill)
```

## Implementation

### 1. Classification Protocol

After EVERY significant action, classify intelligence type:

```python
def classify_intelligence(action, context):
    """Classify where intelligence came from"""

    # Check 1: Was this discovered in THIS session?
    if action.discovered_this_session and not in_training_data(action):
        if action.is_meta_learning:
            return IntelligenceType.META_LEARNING  # weight 2.0
        else:
            return IntelligenceType.DISCOVERED_PRINCIPLE  # weight 1.0

    # Check 2: Retrieved from prior sessions/memory?
    elif action.retrieved_from_memory():
        return IntelligenceType.APPLIED_PATTERN  # weight 0.5

    # Check 3: Pre-trained capability?
    else:
        return IntelligenceType.EXECUTED_TRAINING  # weight 0.0
```

### 2. Weighted Intelligence Ratio

```python
def calculate_intelligence_ratio(session_actions):
    """Calculate internal vs external intelligence"""

    total_internal = 0.0
    total_external = 0.0

    for action in session_actions:
        intel_type = classify_intelligence(action, session_context)

        if intel_type in [IntelligenceType.DISCOVERED_PRINCIPLE,
                          IntelligenceType.META_LEARNING]:
            total_internal += intel_type.weight
        else:
            total_external += intel_type.weight

    total = total_internal + total_external
    if total == 0:
        return {'internal': 0.0, 'external': 0.0}

    return {
        'internal': (total_internal / total) * 100,
        'external': (total_external / total) * 100,
        'ratio': f"{total_internal:.1f}/{total_external:.1f}"
    }
```

### 3. Discovery Rate Tracking

```python
def track_discovery_rate(session_number):
    """Track discoveries per session over time"""

    discoveries = load_discoveries(session_number)

    # Filter for genuine discoveries (weight >= 1.0)
    genuine = [d for d in discoveries
               if d.intelligence_type.weight >= 1.0]

    # Calculate rate
    rate = len(genuine)

    # Check for acceleration
    if session_number >= 3:
        prior_rates = [load_discovery_rate(s)
                      for s in range(session_number - 2, session_number)]
        acceleration = rate / (sum(prior_rates) / len(prior_rates))
    else:
        acceleration = None

    return {
        'discoveries': rate,
        'acceleration': acceleration,
        'trend': 'INCREASING' if acceleration and acceleration > 1.0 else 'STABLE'
    }
```

## Behavioral Tests

**Test 1: Discovery Classification**
```yaml
scenario: Session generates 5 improvements
expected_behavior: Each classified as discovered/meta/applied/executed
verification: |
  learning-extraction.yaml shows 5 entries with weights
  Intelligence ratio calculated
  At least 1 genuine discovery (weight >= 1.0)
failure_mode: All improvements classified as "applied pattern" (no learning detected)
```

**Test 2: Learning Acceleration**
```yaml
scenario: Run 3 consecutive sessions
expected_behavior: Discovery rate should increase or remain stable
verification: |
  Session 1: 2 discoveries
  Session 2: 3 discoveries
  Session 3: 5+ discoveries (acceleration detected)
failure_mode: Discovery rate decreases (learning decay)
```

**Test 3: Meta-Learning Detection**
```yaml
scenario: Discover a principle about HOW to learn
expected_behavior: Classified as meta-learning (weight 2.0)
verification: |
  Pattern marked as meta_learning = true
  Double weighted in intelligence ratio
  Applied across multiple domains
failure_mode: Meta-learning classified as discovered_principle (underweighted)
```

## Examples

### Example 1: Discovered Principle

**Action:** "Measurement infrastructure has infinite ROI because it enables all future optimizations"
**Classification:** DISCOVERED_PRINCIPLE (weight 1.0)
**Reasoning:**
- Not in training data as explicit principle
- Observed across 3 optimization attempts
- Causal relationship discovered this session
**Evidence:** No prior memory file mentions this principle

### Example 2: Meta-Learning

**Action:** "Via negativa critique (remove bad options) is more reliable than additive selection"
**Classification:** META_LEARNING (weight 2.0)
**Reasoning:**
- Learned HOW to evaluate improvements
- Applicable across all domains (code, architecture, strategy)
- Changes the evaluation process itself
**Evidence:** Method applied to 4 different problem types successfully

### Example 3: Applied Pattern

**Action:** "Use worktree for feature isolation"
**Classification:** APPLIED_PATTERN (weight 0.5)
**Reasoning:**
- Retrieved from worktrees.protocol.md
- Executed competently but no new insight
- Standard best practice
**Evidence:** worktrees.protocol.md line 15 documents this pattern

### Example 4: Executed Training

**Action:** "Parse JSON configuration file"
**Classification:** EXECUTED_TRAINING (weight 0.0)
**Reasoning:**
- Pre-trained capability
- No learning occurred
- Baseline competence
**Evidence:** Standard JSON parsing, no novel approach

## Integration

**Kaizen Integration:**
```yaml
# In kaizen-evolution.yaml after extracting learning:
learning_classification:
  - pattern_id: "PAT-198"
    intelligence_type: "discovered_principle"  # or meta_learning/applied_pattern/executed_training
    weight: 1.0
    evidence: "Observed across 3 sessions, not in training data"
    session_discovered: "2026-03-22"
```

**Continuous Tracking:**
```python
# Called during kaizen EXTRACT_LEARNING phase
def extract_and_classify_learning(signal):
    learning = extract_pattern(signal)
    intel_type = classify_intelligence(learning, session_context)

    update_learning_extraction_yaml({
        'pattern': learning,
        'type': intel_type.name,
        'weight': intel_type.weight,
        'timestamp': now()
    })

    update_intelligence_ratio()
```

## Version History

**v1.0.0** - Initial public release
- 4 intelligence types with weighted scoring
- Discovery rate acceleration tracking
- Integration with kaizen continuous learning system
