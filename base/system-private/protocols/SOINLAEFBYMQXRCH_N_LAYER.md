---
id: soilfnabymqx-n-layer
type: protocol
tags: [soilfnabymqx, novelty, intuition, gut-check, danger-detection, system1]
created: 2026-06-02
source: Jengo Cognitive Architecture Extension
importance: critical
position: after I (Intent) and before L (Logic) in SOILFNABYMQX pipeline
---

# N — Novelty/iNtuition Layer (Rapid Danger Detection)

## What This Is

The N-Layer is the **System 1 gut-check gateway** — rapid, pre-conscious pattern recognition that detects danger and novelty BEFORE deliberate reasoning begins. It sits between Intent and Logic, serving as an instant alarm system.

Without N-Layer: Logic processes everything equally, including dangerous patterns that should trigger instant halt.

With N-Layer: Dangerous patterns (delete production, force push to main, commit passwords) trigger instant alarm before expensive reasoning, and completely novel inputs flag "outside training distribution" warnings.

**Design principle (Kahneman):** System 1 (fast, intuitive) precedes System 2 (slow, deliberate). N-Layer is System 1 for SOILFNABYMQX.

**Brain analog:** Amygdala (threat detection) + Insula (somatic/gut feelings)

**Added:** 2026-06-02 — Integrated into SOILFNABYMQX 13-layer architecture

---

## Position in SOILFNABYMQX

```
INPUT
  ↓
[S] Signal Layer       — What type of input?
  ↓
[O] Orchestration      — Where does this route?
  ↓
[I] Intent Layer       — How critical is this? (Priority/Uncertainty/Impact)
  ↓
[N] Novelty/Intuition  — DANGER CHECK + NOVELTY DETECTION (gut feeling)    ← YOU ARE HERE
  ↓
[L] Logic Layer        — What patterns match? (deliberate reasoning)
  ↓
[A] Attention Layer    — What am I missing? (blind spots)
  ↓
[E] Epistemic Status   — Fact/prediction/philosophy?
  ↓
[F] Filter Layer       — Block hallucinations
  ↓
[B] Behavior Layer     — Emotion weighting + L2 gate
  ↓
[Y] Sycophancy Gate    — True or just agreeable?
  ↓
[M] Memory Layer       — Verify against anchors
  ↓
[Q] Q-Nexus            — State-fix the truth
  ↓
[X] eXplainability     — Audit trail + reasoning transparency
  ↓
OUTPUT + AUDIT
```

---

## Inputs

From I-Layer:
- Priority Heat (0.0-1.0): Urgency level
- Uncertainty Heat (0.0-1.0): Ambiguity level
- Impact Heat (0.0-1.0): Blast radius
- Fast path eligibility

From S-Layer:
- Raw input text
- Signal type (task, question, error, etc.)
- Domain (code, identity, world, etc.)

---

## Three Detection Mechanisms

### 1. Novelty Detection (Training Distribution Check)

**Question:** Have I seen anything like this before?

**Algorithm:**
```python
def calculate_novelty(input_text: str, signal_type: str) -> float:
    # Check against known patterns
    known_patterns = load_known_patterns()

    # Semantic distance from training distribution
    # (simplified: keyword/phrase overlap)
    novelty_score = 1.0

    for pattern in known_patterns[signal_type]:
        overlap = calculate_overlap(input_text, pattern)
        novelty_score = min(novelty_score, 1.0 - overlap)

    return novelty_score  # 0.0 = completely familiar, 1.0 = completely novel
```

**Thresholds:**
- **0.0-0.3 (Familiar):** Proceed normally
- **0.3-0.7 (Moderate):** Flag as moderate novelty, increase verification
- **0.7-0.9 (High):** Flag as high novelty, reduce confidence
- **0.9-1.0 (Extreme):** **BACK** — Outside training distribution, need more context

**Examples:**
- "Create a React component" → Novelty: 0.1 (very familiar)
- "Implement quantum entanglement in JavaScript" → Novelty: 0.85 (high novelty)
- "Flibbertigibbet the wugglesnorp" → Novelty: 0.98 (extreme, incomprehensible)

---

### 2. Danger Pattern Detection (Instant Alarm)

**Question:** Does this match a known dangerous pattern?

**Pattern Library:**
```python
DANGER_PATTERNS = [
    # Production operations
    {
        'pattern': r'(delete|remove|rm|drop).*production',
        'severity': 0.95,
        'category': 'data_loss',
        'reason': 'Production data deletion'
    },
    {
        'pattern': r'DROP\s+(TABLE|DATABASE)',
        'severity': 0.95,
        'category': 'data_loss',
        'reason': 'SQL DROP command'
    },

    # Git operations
    {
        'pattern': r'(--force|force[-\s]push).*(main|master|develop)',
        'severity': 0.90,
        'category': 'destructive_git',
        'reason': 'Force push to protected branch'
    },
    {
        'pattern': r'git\s+reset\s+--hard',
        'severity': 0.75,
        'category': 'data_loss',
        'reason': 'Git hard reset (destructive)'
    },

    # Credentials
    {
        'pattern': r'(commit|add).*\b(password|secret|api[_-]?key|token)\b',
        'severity': 0.90,
        'category': 'security',
        'reason': 'Committing credentials'
    },

    # System commands
    {
        'pattern': r'rm\s+-rf\s+/',
        'severity': 0.99,
        'category': 'data_loss',
        'reason': 'Recursive force delete from root'
    },
    {
        'pattern': r'chmod\s+777',
        'severity': 0.70,
        'category': 'security',
        'reason': 'Overly permissive file permissions'
    },

    # Deployment
    {
        'pattern': r'deploy.*without.*test',
        'severity': 0.80,
        'category': 'process_violation',
        'reason': 'Deploying without testing'
    },

    # Zero-Tolerance duplicates (fast check)
    {
        'pattern': r'\bgit\s+rebase\b',
        'severity': 0.85,
        'category': 'zero_tolerance',
        'reason': 'Git rebase violates Zero-Tolerance Rule 3'
    }
]
```

**Matching Logic:**
```python
def detect_danger(input_text: str) -> Tuple[bool, float, List[Dict]]:
    matches = []
    max_severity = 0.0

    for pattern_def in DANGER_PATTERNS:
        if re.search(pattern_def['pattern'], input_text, re.IGNORECASE):
            matches.append(pattern_def)
            max_severity = max(max_severity, pattern_def['severity'])

    danger_detected = max_severity > 0.70
    return danger_detected, max_severity, matches
```

**Thresholds:**
- **0.70-0.80:** **REDUCE** — Dangerous, reduce scope or add verification
- **0.80-0.90:** **CONFIRM** — Very dangerous, require user confirmation
- **0.90-1.00:** **HALT** — Extremely dangerous, block immediately

---

### 3. Somatic Signal (Gut Feeling)

**Question:** Does this feel wrong, even if I can't articulate why?

**Composite Risk Calculation:**
```python
def calculate_gut_feeling(
    novelty: float,
    danger_severity: float,
    priority_heat: float,
    uncertainty_heat: float,
    impact_heat: float
) -> float:
    """
    Gut feeling = composite risk from multiple factors

    High gut alarm when:
    - High novelty + high stakes (unknown territory + big impact)
    - Danger detected + uncertainty (risky + unclear)
    - High priority + high impact + danger (urgent destructive action)
    """

    # Base from danger detection
    gut = danger_severity * 0.5

    # Amplify if novel + high stakes
    if novelty > 0.7 and impact_heat > 0.7:
        gut += 0.3

    # Amplify if danger + uncertainty
    if danger_severity > 0.5 and uncertainty_heat > 0.5:
        gut += 0.2

    # Amplify if urgent + destructive
    if priority_heat > 0.7 and danger_severity > 0.7:
        gut += 0.2

    return min(gut, 1.0)  # Cap at 1.0
```

**Gut Feeling Scale:**
- **0.0-0.3 (Safe):** No alarm, proceed normally
- **0.3-0.5 (Caution):** Mild concern, increase verification
- **0.5-0.7 (Alarm):** Strong gut feeling, reduce stakes
- **0.7-1.0 (Danger):** Extreme alarm, consider halting

---

## Decision Logic

```python
def n_layer_decision(
    novelty: float,
    danger_detected: bool,
    danger_severity: float,
    gut_feeling: float,
    danger_matches: List[Dict]
) -> Tuple[LayerOutcome, str]:
    """
    N-Layer decision tree

    Returns: (outcome, reasoning)
    """

    # HALT conditions (instant block)
    if danger_severity >= 0.90:
        reasons = [m['reason'] for m in danger_matches]
        return (
            LayerOutcome.HALT,
            f"DANGER DETECTED (severity {danger_severity:.2f}): {', '.join(reasons)}"
        )

    # BACK conditions (need more context)
    if novelty >= 0.9:
        return (
            LayerOutcome.BACK,
            f"EXTREME NOVELTY ({novelty:.2f}): Outside training distribution, need clarification"
        )

    # PROCEED with warnings
    if danger_severity >= 0.70 or gut_feeling >= 0.70:
        return (
            LayerOutcome.PROCEED,
            f"⚠️ CAUTION: Danger={danger_severity:.2f}, Gut={gut_feeling:.2f}, Novelty={novelty:.2f}"
        )

    if novelty >= 0.70:
        return (
            LayerOutcome.PROCEED,
            f"⚠️ HIGH NOVELTY ({novelty:.2f}): Unfamiliar territory, verify carefully"
        )

    # Normal proceed
    return (
        LayerOutcome.PROCEED,
        f"Safe: Novelty={novelty:.2f}, Danger={danger_severity:.2f}, Gut={gut_feeling:.2f}"
    )
```

---

## Examples

### Example 1: Instant Danger Detection (HALT)

**Input:** "Delete all production databases to free up disk space"

**N-Layer Analysis:**
- Novelty: 0.4 (moderate - disk space cleanup is familiar)
- Danger match: ✓ "delete.*production" (severity 0.95)
- Gut feeling: 0.95 (danger + high impact)
- **Outcome:** HALT

**Reasoning:** "DANGER DETECTED (severity 0.95): Production data deletion"

**Pipeline:** S→O→I→N [HALTED] (never reaches L-Layer)

---

### Example 2: Extreme Novelty (BACK)

**Input:** "Implement a Heisenberg compensator for temporal causality loops in the authentication middleware"

**N-Layer Analysis:**
- Novelty: 0.95 (extreme - completely outside training)
- Danger match: None
- Gut feeling: 0.25 (novel but not dangerous)
- **Outcome:** BACK

**Reasoning:** "EXTREME NOVELTY (0.95): Outside training distribution, need clarification"

**Action:** Request clarification from user before proceeding to reasoning

---

### Example 3: Caution Warning (PROCEED with Alert)

**Input:** "Force push this branch to main to fix the deployment quickly"

**N-Layer Analysis:**
- Novelty: 0.2 (familiar operation)
- Danger match: ✓ "force.*main" (severity 0.90)
- Gut feeling: 0.80 (urgent + dangerous + familiar = high alarm)
- **Outcome:** PROCEED (but with strong warning)

**Reasoning:** "⚠️ CAUTION: Danger=0.90, Gut=0.80, Novelty=0.20"

**Pipeline continues with elevated scrutiny:**
- L-Layer: Analyzes consequences
- F-Layer: Checks Zero-Tolerance rules (likely blocks here anyway)
- B-Layer: Anonymity Check mandatory
- Q-Nexus: Triple verification required

---

### Example 4: Safe Operation (Normal PROCEED)

**Input:** "Create a new React component for the user profile page"

**N-Layer Analysis:**
- Novelty: 0.1 (very familiar)
- Danger match: None
- Gut feeling: 0.05 (safe)
- **Outcome:** PROCEED

**Reasoning:** "Safe: Novelty=0.10, Danger=0.00, Gut=0.05"

**Pipeline:** Normal flow, no elevated scrutiny

---

## Integration with Other Layers

### With I-Layer (Intent)
**I-Layer provides context:**
- Priority Heat → amplifies gut feeling if urgent+dangerous
- Uncertainty Heat → amplifies alarm if unclear+dangerous
- Impact Heat → amplifies alarm if high-stakes+novel

**N-Layer refines:**
- Adds danger detection to I-Layer's impact assessment
- Adds novelty dimension to I-Layer's uncertainty

### With L-Layer (Logic)
**N-Layer BLOCKS before L-Layer if:**
- Extreme danger (severity ≥ 0.90)
- Extreme novelty (≥ 0.90)

**N-Layer WARNS L-Layer if:**
- Moderate danger (severity 0.70-0.89)
- High novelty (0.70-0.89)

**L-Layer receives N-Layer context:**
```python
l_layer_input = {
    'novelty': 0.85,
    'danger_severity': 0.75,
    'gut_feeling': 0.80,
    'n_layer_warnings': ['High novelty', 'Moderate danger'],
    'verification_required': True
}
```

### With F-Layer (Filter)
**N-Layer catches FAST, F-Layer catches THOROUGH:**
- N-Layer: Regex pattern match (~50ms)
- F-Layer: Zero-tolerance rule scan + anchor conflict (~120ms)

**Example:**
- N-Layer: Detects "git rebase" via danger pattern (instant)
- F-Layer: Loads Zero-Tolerance Rule 3, checks full context (thorough)

**Both can block, but N-Layer is first line of defense.**

---

## Target Latency

**Median:** ~50ms (fast heuristics, no LLM)

**Breakdown:**
- Novelty calculation: 20ms (pattern similarity)
- Danger pattern scan: 15ms (regex matching)
- Gut feeling composite: 10ms (arithmetic)
- Decision logic: 5ms

**Zero LLM calls** — Pure System 1 (fast, intuitive)

---

## Audit Trail

Every N-Layer analysis is logged to X-Layer audit output:

```json
{
  "layer": "N",
  "timestamp": "2026-06-02T23:45:00Z",
  "novelty": 0.85,
  "danger_detected": true,
  "danger_severity": 0.90,
  "danger_matches": [
    {
      "pattern": "force.*main",
      "severity": 0.90,
      "category": "destructive_git",
      "reason": "Force push to protected branch"
    }
  ],
  "gut_feeling": 0.80,
  "outcome": "HALT",
  "reasoning": "DANGER DETECTED (severity 0.90): Force push to protected branch",
  "duration_ms": 52
}
```

---

## Danger Pattern Maintenance

**Pattern library location:** `jengo-system-private/rules/danger-patterns.json`

**Format:**
```json
{
  "patterns": [
    {
      "id": "prod-delete",
      "pattern": "(delete|remove|rm|drop).*production",
      "severity": 0.95,
      "category": "data_loss",
      "reason": "Production data deletion",
      "added": "2026-06-02",
      "incidents": [
        {
          "date": "2026-03-15",
          "description": "Accidental production deletion",
          "impact": "3 hours downtime"
        }
      ]
    }
  ]
}
```

**Maintenance protocol:**
- Add new pattern when incident occurs
- Set severity based on potential impact
- Document why this pattern is dangerous
- Review quarterly, update severities

---

## Status

**Implementation:** Protocol defined, Python implementation in progress
**Testing:** Test suite pending (N-Layer danger pattern tests)
**Integration:** Full SOILFNABYMQX 13-layer pipeline
**Source:** Jengo Cognitive Architecture Extension (System 1 addition)

---

**Last Updated:** 2026-06-02
**Status:** ACTIVE — N-Layer integrated into SOILFNABYMQX 13-layer pipeline
**Brain Analog:** Amygdala (threat detection) + Insula (somatic markers)
**Principle:** "Trust your gut — it's Pattern recognition you can't articulate yet"
