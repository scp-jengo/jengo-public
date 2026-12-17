---
name: learning-type-classification
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Learning Type Classification

**Classify every learning event by source to track genuine AGI capability**

## Problem

Without classification, all learning appears equal:
- Discovering a new principle = applying a known pattern = executing training
- No way to measure if AGI is actually learning or just retrieving
- Intelligence ratio invisible (a heavy external share can go unnoticed for months)
- Decoration risk high (creating systems that feel like learning but aren't)

## Solution: Learning Type Classification System

Every learning event gets classified into 4 types with different weights:

```yaml
classification_system:
  type_1_discovered_principle:
    weight: 1.0
    description: New insight from THIS session
    criteria:
      - Not in training data
      - Observed/synthesized during session
      - Creates novel understanding
    examples:
      - "These 3 errors share root cause X" (causal discovery)
      - "System A and B can unify via pattern C" (architectural insight)
      - "Optimization along dimension D creates side-effect E" (unintended consequence discovery)

  type_2_meta_learning:
    weight: 2.0
    description: Learned HOW to learn
    criteria:
      - Improves learning process itself
      - Cross-domain applicable
      - Changes evaluation/discovery method
    examples:
      - "Via negativa (remove bad) > additive (add good)" (method improvement)
      - "Measurement enables optimization" (universal principle)
      - "Compound beats additive" (architectural law)

  type_3_applied_pattern:
    weight: 0.5
    description: Retrieved and executed well
    criteria:
      - Exists in memory/documentation
      - Competently executed
      - No new insight generated
    examples:
      - "Use worktree for isolation" (documented best practice)
      - "Verify before claiming" (established protocol)
      - "Check CI before review" (codified rule)

  type_4_executed_training:
    weight: 0.0
    description: Pre-trained capability
    criteria:
      - Built into model
      - No retrieval or discovery needed
      - Baseline competence
    examples:
      - "Write Python function" (trained skill)
      - "Parse JSON data" (built-in capability)
      - "Format markdown" (baseline competence)
```

## Implementation

### 1. Classification Function

```python
from enum import Enum
from dataclasses import dataclass

class LearningType(Enum):
    DISCOVERED_PRINCIPLE = (1.0, "discovered_principle")
    META_LEARNING = (2.0, "meta_learning")
    APPLIED_PATTERN = (0.5, "applied_pattern")
    EXECUTED_TRAINING = (0.0, "executed_training")

    def __init__(self, weight, name):
        self.weight = weight
        self.type_name = name

@dataclass
class LearningEvent:
    action: str
    context: dict
    session_id: str
    timestamp: str

def classify_learning(event: LearningEvent) -> LearningType:
    """Classify learning type using decision tree"""

    # Decision 1: Is this meta-learning (about learning itself)?
    if is_meta_learning(event):
        return LearningType.META_LEARNING

    # Decision 2: Was this discovered THIS session?
    if is_novel_discovery(event):
        return LearningType.DISCOVERED_PRINCIPLE

    # Decision 3: Was this retrieved from memory?
    if is_pattern_application(event):
        return LearningType.APPLIED_PATTERN

    # Default: Pre-trained capability
    return LearningType.EXECUTED_TRAINING

def is_meta_learning(event: LearningEvent) -> bool:
    """Check if learning is about the learning process itself"""

    meta_indicators = [
        "how to learn",
        "evaluation method",
        "discovery process",
        "learning technique",
        "meta-cognitive",
        "improves learning"
    ]

    action_lower = event.action.lower()
    return any(indicator in action_lower for indicator in meta_indicators)

def is_novel_discovery(event: LearningEvent) -> bool:
    """Check if this was discovered (not retrieved) this session"""

    # Check 1: Not in training data
    if in_training_data(event.action):
        return False

    # Check 2: Not in prior memory files
    if in_memory_files(event.action, before=event.session_id):
        return False

    # Check 3: Has discovery markers
    discovery_markers = [
        "observed that",
        "discovered",
        "realized",
        "synthesis of",
        "connection between",
        "pattern emerged"
    ]

    return any(marker in event.action.lower() for marker in discovery_markers)

def is_pattern_application(event: LearningEvent) -> bool:
    """Check if this was retrieved from memory/documentation"""

    # Check memory files
    if in_memory_files(event.action):
        return True

    # Check skills/tools documentation
    if in_skills_or_tools(event.action):
        return True

    # Check CLAUDE.md or operational docs
    if in_operational_docs(event.action):
        return True

    return False
```

### 2. Automatic Classification Hook

```python
def on_learning_event(action: str, context: dict):
    """Called automatically during kaizen EXTRACT_LEARNING phase"""

    event = LearningEvent(
        action=action,
        context=context,
        session_id=get_current_session(),
        timestamp=now()
    )

    learning_type = classify_learning(event)

    # Log to learning-extraction.yaml
    log_learning_event({
        'action': action,
        'type': learning_type.type_name,
        'weight': learning_type.weight,
        'session': event.session_id,
        'timestamp': event.timestamp
    })

    # Update intelligence ratio
    update_intelligence_ratio(learning_type.weight)

    return learning_type
```

### 3. Intelligence Ratio Calculation

```python
def update_intelligence_ratio(new_weight: float):
    """Update internal vs external intelligence ratio"""

    state = load_learning_state()

    # Add to appropriate bucket
    if new_weight >= 1.0:
        # Discovered principle or meta-learning = internal
        state['internal_intelligence'] += new_weight
    else:
        # Applied pattern or executed training = external
        state['external_intelligence'] += new_weight

    # Calculate percentages
    total = state['internal_intelligence'] + state['external_intelligence']

    if total > 0:
        state['internal_percent'] = (state['internal_intelligence'] / total) * 100
        state['external_percent'] = (state['external_intelligence'] / total) * 100
    else:
        state['internal_percent'] = 0
        state['external_percent'] = 0

    save_learning_state(state)

    return state
```

## Behavioral Tests

**Test 1: Novel Discovery Detection**
```yaml
scenario: Observe pattern X across 3 incidents, synthesize root cause
expected_classification: DISCOVERED_PRINCIPLE (weight 1.0)
verification: |
  Pattern X not in training data
  Not in prior memory files
  Synthesis markers present ("connection between", "observed that")
failure_mode: Classified as APPLIED_PATTERN despite being novel
```

**Test 2: Meta-Learning Detection**
```yaml
scenario: Realize "measurement enables optimization" as universal principle
expected_classification: META_LEARNING (weight 2.0)
verification: |
  Improves learning process itself
  Applicable across all domains
  Changes how evaluations happen
failure_mode: Classified as DISCOVERED_PRINCIPLE (underweighted)
```

**Test 3: Pattern Application Detection**
```yaml
scenario: Execute "use worktree for isolation" from documented protocol
expected_classification: APPLIED_PATTERN (weight 0.5)
verification: |
  Exists in worktrees.protocol.md
  Competently executed
  No new insight generated
failure_mode: Classified as DISCOVERED_PRINCIPLE (overweighted)
```

**Test 4: Training Execution Detection**
```yaml
scenario: Parse JSON configuration file
expected_classification: EXECUTED_TRAINING (weight 0.0)
verification: |
  Pre-trained capability
  No retrieval needed
  Baseline competence
failure_mode: Classified as APPLIED_PATTERN (overweighted)
```

## Examples

### Example 1: Discovered Principle

**Event:** After 3 PR review errors, realize "redundant reviews occur when orchestration ignores ClickUp comment history"

**Classification Process:**
1. Is meta-learning? No (about orchestration, not learning itself)
2. Is novel discovery? Yes (not in training data, observed this session, synthesis of 3 incidents)
3. Result: DISCOVERED_PRINCIPLE (weight 1.0)

**Evidence:**
- Pattern not documented in any prior memory file
- Causal relationship synthesized from observations
- Creates actionable insight (check comment history before routing)

### Example 2: Meta-Learning

**Event:** Discover "via negativa critique (removing bad options) is more reliable than additive selection"

**Classification Process:**
1. Is meta-learning? Yes (improves evaluation method itself)
2. Result: META_LEARNING (weight 2.0)

**Evidence:**
- Changes HOW improvements are evaluated
- Applicable to code review, architecture, strategy, hiring, etc.
- Improves the learning/decision process itself

### Example 3: Applied Pattern

**Event:** Use worktree allocation following documented protocol

**Classification Process:**
1. Is meta-learning? No
2. Is novel discovery? No (exists in worktrees.protocol.md)
3. Is pattern application? Yes (retrieved from documentation, competently executed)
4. Result: APPLIED_PATTERN (weight 0.5)

**Evidence:**
- worktrees.protocol.md line 15 documents exact pattern
- Executed correctly but no new insight
- Standard best practice retrieval

### Example 4: Executed Training

**Event:** Parse JSON configuration and extract values

**Classification Process:**
1. Is meta-learning? No
2. Is novel discovery? No
3. Is pattern application? No (baseline capability, no retrieval needed)
4. Result: EXECUTED_TRAINING (weight 0.0)

**Evidence:**
- Pre-trained JSON parsing capability
- No novel approach or insight
- Baseline competence execution

## Integration

**Kaizen Integration:**
```python
# In kaizen-evolution.yaml EXTRACT_LEARNING phase:
def extract_and_classify(signal):
    pattern = extract_pattern(signal)

    # Classify learning type
    learning_type = classify_learning(LearningEvent(
        action=pattern['description'],
        context=signal,
        session_id=current_session(),
        timestamp=now()
    ))

    # Log with classification
    update_kaizen_evolution_yaml({
        'pattern': pattern,
        'learning_type': learning_type.type_name,
        'weight': learning_type.weight
    })
```

**Continuous Tracking:**
```yaml
# learning-extraction.yaml structure:
session_2026_04_05:
  events:
    - action: "Bash heredoc with quotes needs split approach"
      type: "discovered_principle"
      weight: 1.0
      timestamp: "2026-04-05T10:23:15Z"

    - action: "Use Write tool for YAML files"
      type: "applied_pattern"
      weight: 0.5
      timestamp: "2026-04-05T10:25:32Z"

  intelligence_ratio:
    internal: 1.0
    external: 0.5
    internal_percent: 66.7
    external_percent: 33.3
```

## Version History

**v1.0.0** - Initial public release
- 4-type classification with weighted scoring
- Decision tree implementation for automatic classification
- Integration with kaizen learning extraction
