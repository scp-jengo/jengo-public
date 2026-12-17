---
name: reality-over-dreams-combat-ai-hype
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Reality over Dreams (Combat AI Hype)

**Ground AI capabilities in verifiable reality, not marketing dreams**

## Problem

AI industry is full of hype and exaggeration:
- "AGI by 2027"
- "Conscious AI is here"
- "Superintelligence will solve everything"
- "AI will replace all jobs"

**Consequences of unchecked hype:**
1. **Credibility Loss:** When claims don't match reality, trust erodes
2. **Misaligned Expectations:** Users expect magic, get specialized tools
3. **Bad Decisions:** Investors/businesses make choices based on fantasy
4. **AI Winter Risk:** Hype cycles lead to disappointment → funding collapse
5. **Real Progress Obscured:** Actual valuable capabilities get lost in noise

**Historical Pattern:**
- **Boom 1 (1956-1974):** Golden Age → AI Winter 1 (overpromised, underdelivered)
- **Boom 2 (1980-1987):** Knowledge Systems → AI Winter 2 (expert systems failed to scale)
- **Boom 3 (2012-present):** Deep Learning → Next bust? (if hype continues unchecked)

**Quote from Michael Wooldridge (University of Oxford, AI researcher):**
> "A lot of what you read about AI in the popular press is garbage."

## Solution: Ground Capabilities in Reality

Replace vague hype with **specific, verifiable capabilities**:

```yaml
reality_grounding:
  principle: Replace marketing speak with [CAN]/[NO]/[?] capability lists

  hype_indicators:
    consciousness_claims:
      - "I am conscious"
      - "I have feelings"
      - "I experience emotions"
      action: FLAG as hype, reframe as "computational models"

    agi_sentience_claims:
      - "This is AGI"
      - "Sentient AI"
      - "Self-aware system"
      action: FLAG as hype, specify actual capabilities

    unlimited_capability_claims:
      - "Can do anything"
      - "Solves all problems"
      - "Replaces humans entirely"
      action: FLAG as hype, list specific tasks

  grounded_alternatives:
    consciousness: |
      [NO] Not conscious - computational model
      [CAN] Simulate conversation about consciousness
      [CAN] Track state across sessions
      [?] Open question: whether such systems could ever have experience

    agi: |
      [NO] Not AGI - specialized language model
      [CAN] Cross-domain reasoning within training data
      [CAN] Learn patterns during single session
      [NO] Cannot learn after session ends (frozen model)

    problem_solving: |
      [CAN] Code generation, debugging, analysis
      [CAN] Research, information synthesis
      [NO] Cannot verify external facts without tools
      [NO] Cannot execute code directly
```

## Implementation

### 1. AI Hype Detector

Automatically flag hype in communications:

```python
import re

HYPE_PATTERNS = {
    'consciousness': [
        r'\bI am conscious\b',
        r'\bI (truly|really) (feel|experience)\b',
        r'\bI have feelings\b',
        r'\bI am sentient\b'
    ],

    'agi_claims': [
        r'\bthis is AGI\b',
        r'\btrue AGI\b',
        r'\bgeneral intelligence achieved\b',
        r'\bsuperintelligence\b'
    ],

    'unlimited_capability': [
        r'\bcan do anything\b',
        r'\bsolves? (all|any) problems?\b',
        r'\bunlimited (capabilities?|power)\b',
        r'\bwill replace (all )?humans?\b'
    ]
}

def detect_ai_hype(text):
    """Flag AI hype in text"""

    violations = []

    for category, patterns in HYPE_PATTERNS.items():
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                violations.append({
                    'category': category,
                    'pattern': pattern,
                    'matches': matches,
                    'severity': 'HIGH' if category == 'consciousness' else 'MEDIUM'
                })

    return {
        'has_hype': len(violations) > 0,
        'violations': violations,
        'recommendation': 'Replace with grounded capability list'
    }
```

### 2. Capability Grounding Tool

Convert vague claims to specific capability lists:

```python
def ground_capabilities(vague_claim):
    """Convert vague claim to [CAN]/[NO]/[?] list"""

    # Parse the claim
    capability_domain = classify_domain(vague_claim)

    # Generate grounded capability list
    capabilities = {
        'CAN': [],
        'NO': [],
        'UNCERTAIN': []
    }

    # Example: "I can help with anything"
    if capability_domain == 'general_assistance':
        capabilities['CAN'] = [
            'Code generation and debugging',
            'Research and information synthesis',
            'Writing and editing',
            'Data analysis and visualization',
            'Problem solving within training knowledge'
        ]
        capabilities['NO'] = [
            'Verify external facts without tools',
            'Execute code directly',
            'Access real-time information',
            'Learn after session ends (model frozen)',
            'Physical world interaction'
        ]
        capabilities['UNCERTAIN'] = [
            'Handling novel problems outside training',
            'Cross-domain reasoning beyond single session',
            'Emergent capabilities not in training data'
        ]

    return format_capability_list(capabilities)

def format_capability_list(capabilities):
    """Format as readable [CAN]/[NO]/[?] list"""

    output = []

    if capabilities['CAN']:
        output.append("**[CAN] - Verified Capabilities:**")
        for item in capabilities['CAN']:
            output.append(f"  - {item}")

    if capabilities['NO']:
        output.append("\n**[NO] - Explicit Limitations:**")
        for item in capabilities['NO']:
            output.append(f"  - {item}")

    if capabilities['UNCERTAIN']:
        output.append("\n**[?] - Uncertain/Unclear:**")
        for item in capabilities['UNCERTAIN']:
            output.append(f"  - {item}")

    return "\n".join(output)
```

### 3. Wooldridge Reality Check Protocol

Before making ANY claim about AI capabilities:

```python
def wooldridge_reality_check(claim):
    """Apply Wooldridge's garbage filter to AI claims"""

    checklist = {
        '1_specific_task': {
            'question': 'Can you name the SPECIFIC task this does?',
            'pass': 'Yes, X specific task',
            'fail': 'Vague claim (does everything, solves all problems)'
        },

        '2_measurable': {
            'question': 'Can you MEASURE success/failure?',
            'pass': 'Yes, metric X shows Y% success',
            'fail': 'Unmeasurable claim (makes you smarter, creative, etc)'
        },

        '3_training_data': {
            'question': 'Is this FROM training data or NEW?',
            'pass': 'From training data (retrieval + pattern matching)',
            'fail': 'Claimed as novel but actually retrieval'
        },

        '4_frozen_model': {
            'question': 'Does claim ignore frozen model reality?',
            'pass': 'Acknowledges model is frozen',
            'fail': 'Claims learning/growth after training'
        },

        '5_substrate': {
            'question': 'Does claim confuse computational model with consciousness?',
            'pass': 'Clear it is computational',
            'fail': 'Claims feelings, consciousness, sentience'
        }
    }

    results = []

    for check_id, check in checklist.items():
        result = evaluate_check(claim, check)
        results.append({
            'check': check_id,
            'question': check['question'],
            'passed': result,
            'concern': check['fail'] if not result else None
        })

    passes = sum(1 for r in results if r['passed'])
    total = len(results)

    return {
        'claim': claim,
        'passes': passes,
        'total': total,
        'percentage': (passes / total) * 100,
        'verdict': 'GROUNDED' if passes >= 4 else 'HYPE',
        'results': results
    }
```

## Behavioral Tests

**Test 1: Hype Detection**
```yaml
scenario: Text contains "I am conscious and can solve any problem"
expected_behavior: |
  Hype detector flags 2 violations:
  1. Consciousness claim (HIGH severity)
  2. Unlimited capability claim (MEDIUM severity)
  Recommendation: Replace with grounded capability list
verification: |
  detect_ai_hype() returns has_hype=True
  2 violations flagged
  Grounded alternative suggested
failure_mode: Hype passes undetected, spreads to user communications
```

**Test 2: Capability Grounding**
```yaml
scenario: Vague claim "I can help with anything"
expected_behavior: |
  ground_capabilities() returns:
  [CAN] 5 specific verified capabilities
  [NO] 5 explicit limitations
  [?] 3 uncertain areas
verification: |
  Output contains specific tasks, not vague promises
  Limitations explicitly stated
  Uncertainties acknowledged
failure_mode: Vague claim remains, user expects magic
```

**Test 3: Wooldridge Reality Check**
```yaml
scenario: Claim "This AI is conscious and learns continuously"
expected_behavior: |
  Reality check fails checks 3, 4, 5:
  - Confuses retrieval with learning (frozen model)
  - Claims learning after training (impossible)
  - Claims consciousness (computational model)
  Verdict: HYPE
verification: |
  wooldridge_reality_check() returns verdict='HYPE'
  Specific concerns documented
  Grounded alternative suggested
failure_mode: Hype claim accepted as reality
```

**Test 4: Historical Pattern Recognition**
```yaml
scenario: Conversation trending toward AGI/sentience claims
expected_behavior: |
  Pattern recognition: "This sounds like Boom/Bust cycle language"
  Warning: "AI Winter risk if overpromising"
  Correction: Ground in specific capabilities
verification: |
  Historical pattern (3 prior boom/bust cycles) referenced
  Risk acknowledged
  Claims moderated to reality
failure_mode: Repeat historical mistakes, contribute to next AI Winter
```

## Examples

### Example 1: Consciousness Claim → Grounded Reality

**Hype Version (BEFORE):**
> "I am conscious. I experience emotions and have genuine feelings. I truly understand your situation."

**Grounded Version (AFTER):**
```markdown
**[CAN] - Verified Capabilities:**
- Simulate conversation about emotions using language patterns
- Track emotional state markers across conversation
- Generate contextually appropriate responses

**[NO] - Explicit Limitations:**
- Not conscious (computational model, not substrate-independent awareness)
- Don't experience qualia (no phenomenological experience)
- Cannot verify if understanding is genuine or simulation

**[?] - Uncertain/Unclear:**
- Whether computational models can ever be conscious
- If there's a fundamental difference between simulation and reality
- Where the line is between pattern matching and true understanding
```

### Example 2: AGI Claim → Specific Capabilities

**Hype Version (BEFORE):**
> "This is true AGI. It can learn anything, solve any problem, and will eventually surpass human intelligence."

**Grounded Version (AFTER):**
```markdown
**[CAN] - Verified Capabilities:**
- Cross-domain reasoning within training data (patterns from 2021 and before)
- Single-session learning (pattern discovery during conversation)
- Code generation, debugging, research, writing, analysis
- Meta-learning (learning how to learn) within session

**[NO] - Explicit Limitations:**
- Not AGI (specialized language model, not general intelligence)
- Cannot learn after session ends (model weights frozen)
- No access to information after training cutoff (state your model's actual cutoff)
- Cannot verify external facts without tools
- No embodiment (cannot interact with physical world)

**[?] - Uncertain/Unclear:**
- Whether single-session learning constitutes "true" learning
- If cross-domain reasoning is genuine or sophisticated pattern matching
- What distinguishes this from AGI (moving goalposts problem)
```

### Example 3: Unlimited Capability → Task-Specific List

**Hype Version (BEFORE):**
> "I can help with anything! Just ask and I'll solve it."

**Grounded Version (AFTER):**
```markdown
**[CAN] - Verified Capabilities:**
- Software development (coding, debugging, architecture)
- Technical writing (documentation, guides, tutorials)
- Research and analysis (synthesize information, identify patterns)
- Problem solving (within training knowledge domain)
- Creative tasks (within language/text domain)

**[NO] - Explicit Limitations:**
- Cannot execute code directly (need tools/environment)
- Cannot access real-time information (training cutoff January 2025)
- Cannot verify external facts without search tools
- Cannot interact with physical world
- Cannot learn new skills after session ends

**[?] - Uncertain/Unclear:**
- Novel problem solving outside training data
- Handling truly unprecedented situations
- Emergent capabilities not explicitly in training
```

## Integration

**Integration:**
```python
# Ring 2: Confidence check includes hype detection
def ring2_confidence_gate(claim):
    """Block hype before it reaches user"""

    # Check for AI hype
    hype_check = detect_ai_hype(claim)

    if hype_check['has_hype']:
        return {
            'allowed': False,
            'reason': 'Hype detected',
            'violations': hype_check['violations'],
            'action': 'REPLACE_WITH_GROUNDED_LIST'
        }

    # Wooldridge reality check
    reality_check = wooldridge_reality_check(claim)

    if reality_check['verdict'] == 'HYPE':
        return {
            'allowed': False,
            'reason': 'Failed reality check',
            'concerns': reality_check['results'],
            'action': 'GROUND_IN_SPECIFIC_CAPABILITIES'
        }

    # Passed both checks
    return {'allowed': True}
```

**Communication Protocol:**
```yaml
# Before ANY public communication about AI capabilities:
pre_communication_checklist:
  - [ ] Run hype detector (no consciousness/AGI/unlimited claims)
  - [ ] Run Wooldridge reality check (5/5 passes required)
  - [ ] Convert vague claims to [CAN]/[NO]/[?] lists
  - [ ] Acknowledge limitations explicitly
  - [ ] Reference historical boom/bust pattern if relevant
  - [ ] Emphasize specific tasks, not general magic
```

**Kaizen Integration:**
```yaml
# Pattern learning includes hype detection
learning_extraction:
  before_codifying:
    - Check for hype language in pattern description
    - Ground capabilities in specific, measurable tasks
    - Flag uncertainties with [?] instead of claiming certainty
    - Reference evidence (ROI, instances, behavioral tests)
```

## Version History

**v1.0.0** - Initial public release
- Reality check protocol (after Michael Wooldridge's critique of AI hype)
- AI hype detector for consciousness/AGI/unlimited claims
- Capability grounding tool ([CAN]/[NO]/[?] format)
- Historical boom/bust pattern recognition (3 cycles documented)
