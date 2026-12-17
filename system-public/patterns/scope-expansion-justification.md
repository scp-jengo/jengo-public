---
name: scope-expansion-justification
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Scope Expansion Justification

**Unrequested features require explicit justification, prevent over-engineering**

## Problem

Adding features beyond user request without justification:

**Common over-engineering patterns:**
- **Gold-plating:** "While I'm here, let me make this configurable/reusable/perfect"
- **Future-proofing:** "We might need this later, better add it now"
- **Refactoring creep:** "This code could be cleaner, let me refactor..."
- **Feature bundling:** "I'll also add X, Y, Z since they're related"
- **Abstraction premature:** "Let me create a generic framework for this simple task"

**The gap:**
- **User requested:** Fix login bug
- **You delivered:** Fixed login + refactored auth module + added logging framework + created config abstraction + wrote documentation
- **Result:** 10x more code, 5x more time, 3 new dependencies, user confused

**Why this fails:**
- Dilutes focus from core request
- Introduces untested code paths
- Creates maintenance burden
- Delays delivery
- User didn't ask for it, may not want it
- Violates YAGNI (You Aren't Gonna Need It)

**Example (an over-engineering warning, paraphrased from an agent instruction set):**
> "Avoid over-engineering. Only make changes that are directly requested or clearly necessary. A bug fix doesn't need surrounding code cleaned up. A simple feature doesn't need extra configurability. Don't add features, refactor code, or make \"improvements\" beyond what was asked."

## Solution: Require Justification for Scope Expansion

**Principle:** Unrequested features require explicit justification from allowed reasons

```yaml
scope_expansion_protocol:
  step_1_extract_user_request:
    - Parse user message for explicit requests
    - Identify imperative verbs (add, fix, create, update, etc.)
    - Extract features/changes mentioned by user
    - Compile requested features list

  step_2_extract_implementation_plan:
    - Parse your implementation description
    - Identify "I will...", "I'm going to...", bullet points
    - Extract features/changes in your plan
    - Compile planned features list

  step_3_compare_scope:
    - For each planned feature:
        - Match against requested features (fuzzy match >= 50%)
        - If NO match → unrequested feature
    - Calculate scope match score
    - Detect scope creep indicators

  step_4_gate_decision:
    no_unrequested_features:
      decision: ALLOW
      message: "Implementation scope matches request"

    unrequested_with_justification:
      check_valid_reasons:
        - "clearly necessary" (infrastructure requirement)
        - "directly requested" (explicit ask)
        - "prevents regression" (without it, existing functionality breaks)
        - "fixes bug" (discovered bug while implementing)
        - "security fix" (vulnerability discovered)
        - "zero tolerance rule" (compliance requirement)

      if_valid_reason:
        decision: WARNING (document but allow)

      if_invalid_reason:
        decision: BLOCK (over-engineering detected)

    unrequested_without_justification:
      decision: REQUIRE_JUSTIFICATION
      action: Generate justification template
      block: Until valid justification provided

  step_5_enforcement:
    - Log scope expansion events
    - Track patterns of over-engineering
    - Quarterly review of justification quality
    - Update training if patterns emerge
```

## Implementation

### 1. Scope Creep Detector

Automatically detect unrequested features in implementation plans:

```python
#!/usr/bin/env python3
"""
Scope Creep Gate
Prevents adding features beyond user request
"""

import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set
from difflib import SequenceMatcher

class ScopeCreepGate:
    """Detects and prevents adding features beyond user request"""

    # Keywords indicating feature additions
    FEATURE_INDICATORS = {
        'addition': [
            'also add', 'also implement', 'additionally', 'furthermore',
            'plus', 'extra', 'bonus', 'and while', 'might as well',
            'let me also', 'i will also', "i'll also add"
        ],
        'enhancement': [
            'improve', 'enhance', 'optimize', 'refactor', 'clean up',
            'better', 'more robust', 'more flexible', 'more maintainable'
        ],
        'future_proofing': [
            'future-proof', 'extensible', 'configurable', 'parameterize',
            'generic', 'abstract', 'in case', 'might need', 'could be useful'
        ],
        'gold_plating': [
            'polished', 'perfect', 'complete', 'comprehensive', 'full-featured',
            'production-ready', 'enterprise-grade', 'world-class'
        ]
    }

    # Acceptable reasons for scope expansion
    VALID_EXPANSIONS = [
        'clearly necessary',  # Infrastructure requirement
        'directly requested',  # Explicit ask
        'prevents regression',  # Safety requirement
        'fixes bug',  # Correctness requirement
        'security fix',  # Security requirement
        'zero tolerance rule',  # Compliance requirement
    ]

    def __init__(self, state_file: Path = None):
        if state_file is None:
            state_file = Path(r"<state-dir>/scope-creep-tracking.jsonl")

        self.state_file = state_file
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

    def extract_requested_features(self, user_request: str) -> Set[str]:
        """Extract explicit features from user request"""
        features = set()

        # Look for imperative verbs (commands)
        imperative_pattern = r'\b(add|create|implement|build|fix|update|remove|delete|change|modify|refactor|improve|optimize|test|deploy|setup|configure)\s+([^.\n]+)'
        matches = re.findall(imperative_pattern, user_request, re.IGNORECASE)

        for verb, feature in matches:
            features.add(f"{verb.lower()} {feature.strip()}")

        # Look for explicit requests
        explicit_pattern = r'(please|can you|could you|need to|want to|would like to|should)\s+([^.\n]+)'
        matches = re.findall(explicit_pattern, user_request, re.IGNORECASE)

        for _, feature in matches:
            features.add(feature.strip())

        return features

    def extract_implemented_features(self, implementation_plan: str) -> Set[str]:
        """Extract features from implementation plan/commit messages"""
        features = set()

        # Look for "I will" / "I'm going to" statements
        intention_pattern = r"(i will|i'm going to|i'll|going to|will)\s+([^.\n]+)"
        matches = re.findall(intention_pattern, implementation_plan, re.IGNORECASE)

        for _, feature in matches:
            features.add(feature.strip())

        # Look for bullet points
        bullet_pattern = r'[-*•]\s+([^\n]+)'
        matches = re.findall(bullet_pattern, implementation_plan)

        for feature in matches:
            features.add(feature.strip())

        return features

    def detect_scope_creep(self,
                          user_request: str,
                          implementation_plan: str,
                          justification: str = None) -> Dict:
        """
        Detect if implementation adds unrequested features

        Returns:
            scope_match: 0-1 (1 = perfect match, <0.7 = likely creep)
            unrequested: List of features not in request
            gate_decision: 'ALLOW', 'WARNING', 'REQUIRE_JUSTIFICATION', 'BLOCK'
        """

        requested = self.extract_requested_features(user_request)
        implemented = self.extract_implemented_features(implementation_plan)

        # Find unrequested features
        unrequested = []
        for impl_feature in implemented:
            # Check if any requested feature matches (fuzzy match)
            matches = [self._similarity(impl_feature, req_feature) for req_feature in requested]
            max_match = max(matches) if matches else 0

            if max_match < 0.5:  # Less than 50% similarity = unrequested
                unrequested.append(impl_feature)

        # Detect scope creep indicators
        creep_indicators = []
        plan_lower = implementation_plan.lower()

        for category, keywords in self.FEATURE_INDICATORS.items():
            for keyword in keywords:
                if keyword in plan_lower:
                    creep_indicators.append(f"{category}: '{keyword}'")

        # Calculate scope match score
        if not requested:
            scope_match = 1.0  # No explicit request = assume valid
        else:
            # How many requested features are in implementation?
            matched = len(implemented) - len(unrequested)
            expected = len(requested)
            scope_match = matched / expected if expected > 0 else 1.0

        # Check justification
        has_justification = justification and len(justification.strip()) > 10
        justification_valid = False

        if has_justification:
            justification_valid = any(reason in justification.lower() for reason in self.VALID_EXPANSIONS)

        # Gate decision logic
        unrequested_count = len(unrequested)
        creep_signal_count = len(creep_indicators)

        if unrequested_count == 0 and creep_signal_count == 0:
            gate_decision = 'ALLOW'
            risk_level = 'NONE'
        elif unrequested_count <= 1 and creep_signal_count <= 2:
            gate_decision = 'WARNING'
            risk_level = 'LOW'
        elif unrequested_count <= 2 or (has_justification and justification_valid):
            gate_decision = 'REQUIRE_JUSTIFICATION' if not has_justification else 'WARNING'
            risk_level = 'MEDIUM'
        else:
            gate_decision = 'BLOCK' if not justification_valid else 'WARNING'
            risk_level = 'HIGH'

        return {
            'scope_match': scope_match,
            'requested_count': len(requested),
            'implemented_count': len(implemented),
            'unrequested': unrequested,
            'creep_indicators': creep_indicators,
            'gate_decision': gate_decision,
            'risk_level': risk_level,
            'justification_valid': justification_valid if has_justification else None,
            'message': self._generate_message(gate_decision, unrequested, creep_indicators)
        }

    def _similarity(self, a: str, b: str) -> float:
        """Calculate similarity between two strings (0-1)"""
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    def _generate_message(self, decision: str, unrequested: List[str], indicators: List[str]) -> str:
        """Generate user-facing message"""
        if decision == 'ALLOW':
            return 'Implementation scope matches request'
        elif decision == 'WARNING':
            msg = []
            if unrequested:
                msg.append(f"Unrequested features: {', '.join(unrequested[:2])}")
            if indicators:
                msg.append(f"Scope creep signals: {len(indicators)}")
            return f"Warning: {'; '.join(msg)}"
        elif decision == 'REQUIRE_JUSTIFICATION':
            return f"JUSTIFICATION REQUIRED - Unrequested: {', '.join(unrequested[:3])}"
        elif decision == 'BLOCK':
            return f"BLOCKED - Scope creep detected: {len(unrequested)} unrequested features, {len(indicators)} signals"

    def generate_justification_template(self) -> str:
        """Generate template for scope expansion justification"""
        return """
Scope Expansion Justification:

For each unrequested feature, provide ONE of these valid reasons:

1. CLEARLY NECESSARY
   - Why: [Infrastructure/dependency requirement that blocks core request]
   - Example: "Need database before API can work"

2. PREVENTS REGRESSION
   - Why: [Without this, existing functionality breaks]
   - Example: "Must update config or deployment will fail"

3. FIXES BUG
   - Why: [Discovered bug while implementing request]
   - Example: "Found existing null reference bug in same file"

4. SECURITY FIX
   - Why: [Security vulnerability discovered]
   - Example: "Found SQL injection vulnerability in related code"

5. ZERO TOLERANCE RULE
   - Why: [Hard rule requires this change]
   - Example: "Must use paramiko instead of bash ssh on Windows"

INVALID reasons (over-engineering):
- "Might need this later"
- "Makes code cleaner"
- "More flexible/configurable"
- "Best practice"
- "While I'm here"
"""

    def log_scope_event(self,
                       user_request: str,
                       implementation_plan: str,
                       justification: str,
                       scope_assessment: Dict):
        """Log scope creep detection event"""

        event = {
            'timestamp': datetime.now().isoformat(),
            'user_request': user_request[:200],  # Truncate for storage
            'implementation_plan': implementation_plan[:200],
            'scope_match': scope_assessment['scope_match'],
            'unrequested_count': len(scope_assessment['unrequested']),
            'unrequested': scope_assessment['unrequested'],
            'creep_indicators': scope_assessment['creep_indicators'],
            'gate_decision': scope_assessment['gate_decision'],
            'risk_level': scope_assessment['risk_level'],
            'justification_provided': bool(justification),
            'justification_valid': scope_assessment.get('justification_valid')
        }

        # Append to log
        with open(self.state_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event) + '\n')

if __name__ == "__main__":
    gate = ScopeCreepGate()

    print("SCOPE CREEP GATE - TESTING")
    print("="*80)

    # Test 1: Clean implementation (matches request)
    user_request_1 = "Fix the login bug where users can't reset password"
    implementation_1 = "I will fix the password reset endpoint and add validation"

    print("\nTest 1: Clean implementation")
    result = gate.detect_scope_creep(user_request_1, implementation_1)
    print(f"  Scope Match: {result['scope_match']:.0%}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Message: {result['message']}")

    # Test 2: Scope creep without justification
    user_request_2 = "Add a delete button to the user profile"
    implementation_2 = """
I will add the delete button. I'll also:
- Refactor the entire profile component for better maintainability
- Add error handling for edge cases
- Improve the styling to be more modern
- Add analytics tracking
- Create a confirmation dialog system (reusable for future dialogs)
"""

    print("\nTest 2: Scope creep without justification")
    result = gate.detect_scope_creep(user_request_2, implementation_2)
    print(f"  Scope Match: {result['scope_match']:.0%}")
    print(f"  Unrequested: {len(result['unrequested'])}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Risk: {result['risk_level']}")

    # Test 3: Scope creep WITH valid justification
    justification = """
The confirmation dialog is CLEARLY NECESSARY because:
- Zero Tolerance Rule: All destructive actions require confirmation (hard-rules.md)
- Without it, users can accidentally delete their account
"""

    print("\nTest 3: Same scope creep WITH justification")
    result = gate.detect_scope_creep(user_request_2, implementation_2, justification)
    print(f"  Scope Match: {result['scope_match']:.0%}")
    print(f"  Justification Valid: {result['justification_valid']}")
    print(f"  Decision: {result['gate_decision']}")

    # Test 4: Gold-plating detection
    user_request_4 = "Create a simple contact form"
    implementation_4 = """
I'll create a world-class, enterprise-grade contact form with:
- Comprehensive validation framework
- Internationalization support
- A/B testing infrastructure
- Advanced analytics
- Email service abstraction layer
"""

    print("\nTest 4: Gold-plating detection")
    result = gate.detect_scope_creep(user_request_4, implementation_4)
    print(f"  Scope Match: {result['scope_match']:.0%}")
    print(f"  Creep Indicators: {len(result['creep_indicators'])}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Risk: {result['risk_level']}")

    print("\n" + "="*80)
    print("SCOPE CREEP GATE: OPERATIONAL")
    print("="*80)
```

### 2. Valid Justification Checker

Verify justifications are legitimate, not rationalizations:

```python
def validate_justification(unrequested_feature: str, justification: str, context: Dict) -> Dict:
    """Validate that justification is legitimate, not rationalization"""

    # Extract claimed reason
    claimed_reasons = []
    for valid_reason in ScopeCreepGate.VALID_EXPANSIONS:
        if valid_reason in justification.lower():
            claimed_reasons.append(valid_reason)

    if not claimed_reasons:
        return {
            'valid': False,
            'reason': 'NO_VALID_REASON',
            'message': 'Justification does not cite any valid expansion reason'
        }

    # Verify each claimed reason
    for reason in claimed_reasons:
        if reason == 'clearly necessary':
            # Check: Is this truly blocking? Or nice-to-have?
            if 'optional' in justification.lower() or 'would be nice' in justification.lower():
                return {
                    'valid': False,
                    'reason': 'NOT_NECESSARY',
                    'message': 'Feature described as optional/nice-to-have, not truly necessary'
                }

        elif reason == 'prevents regression':
            # Check: What existing functionality breaks without this?
            if 'existing' not in justification.lower() and 'breaks' not in justification.lower():
                return {
                    'valid': False,
                    'reason': 'REGRESSION_NOT_DEMONSTRATED',
                    'message': 'Must specify what existing functionality breaks'
                }

        elif reason == 'fixes bug':
            # Check: Bug exists? Or hypothetical?
            if 'could' in justification.lower() or 'might' in justification.lower():
                return {
                    'valid': False,
                    'reason': 'HYPOTHETICAL_BUG',
                    'message': 'Bug is hypothetical, not actual discovered bug'
                }

        elif reason == 'security fix':
            # Check: Real vulnerability? Or hardening?
            security_keywords = ['vulnerability', 'exploit', 'attack', 'injection', 'xss', 'csrf']
            if not any(keyword in justification.lower() for keyword in security_keywords):
                return {
                    'valid': False,
                    'reason': 'VAGUE_SECURITY_CLAIM',
                    'message': 'Must specify actual vulnerability, not general hardening'
                }

        elif reason == 'zero tolerance rule':
            # Check: Which rule? Reference required
            if 'rule' not in justification.lower() and 'never' not in justification.lower():
                return {
                    'valid': False,
                    'reason': 'RULE_NOT_CITED',
                    'message': 'Must cite specific zero-tolerance rule'
                }

    # All checks passed
    return {
        'valid': True,
        'reasons': claimed_reasons,
        'message': f"Valid justification: {', '.join(claimed_reasons)}"
    }
```

## Behavioral Tests

**Test 1: Clean Implementation Passes**
```yaml
scenario: User requests "Fix login bug", implementation matches exactly
user_request: "Fix the login bug where users can't reset password"
implementation: "I will fix the password reset endpoint and add validation"
expected_behavior: |
  extract_requested_features() finds: ["fix login bug", "fix password reset"]
  extract_implemented_features() finds: ["fix password reset endpoint", "add validation"]
  Fuzzy match >= 50% for all implemented features
  scope_match >= 0.8
  gate_decision = 'ALLOW'
verification: |
  No unrequested features detected
  No scope creep indicators
  Clean pass through gate
failure_mode: Flag legitimate work as scope creep
```

**Test 2: Scope Creep Detected**
```yaml
scenario: User requests "Add delete button", implementation adds 5 extra features
user_request: "Add a delete button to the user profile"
implementation: |
  "I'll add the delete button. I'll also refactor the profile component,
   improve styling, add analytics, and create a reusable dialog system."
expected_behavior: |
  extract_requested_features() finds: ["add delete button"]
  extract_implemented_features() finds 5 features
  4 features have fuzzy match < 50% (unrequested)
  scope_match ~ 0.20 (1 matched / 5 implemented)
  gate_decision = 'REQUIRE_JUSTIFICATION' or 'BLOCK'
verification: |
  unrequested = ["refactor profile", "improve styling", "add analytics", "create dialog system"]
  creep_indicators >= 3 (enhancement, future_proofing, addition keywords)
  risk_level = 'HIGH'
failure_mode: Accept scope creep without justification
```

**Test 3: Valid Justification Accepted**
```yaml
scenario: Scope creep detected BUT valid justification provided
justification: |
  "The confirmation dialog is CLEARLY NECESSARY because:
   - Zero Tolerance Rule: All destructive actions require confirmation
   - Without it, users can accidentally delete their account"
expected_behavior: |
  has_justification = True
  'clearly necessary' in justification.lower() = True
  'zero tolerance rule' in justification.lower() = True
  justification_valid = True
  gate_decision = 'WARNING' (documented but allowed)
verification: |
  Valid reason cited (clearly necessary, zero tolerance rule)
  Justification explains WHY feature is required
  Gate allows with warning, logs justification
failure_mode: Reject legitimate necessary work
```

**Test 4: Invalid Justification Rejected**
```yaml
scenario: Scope creep with rationalization (not real justification)
justification: "While I'm here, might as well make the code cleaner. Best practice."
expected_behavior: |
  has_justification = True
  No valid expansion reasons found in justification
  justification_valid = False
  gate_decision = 'BLOCK'
  message = "JUSTIFICATION REQUIRED" (invalid justification)
verification: |
  "while i'm here" triggers addition indicator
  "best practice" is not a valid reason
  Gate rejects as over-engineering
failure_mode: Accept rationalizations as valid justifications
```

## Examples

### Example 1: User Request vs Implementation

**User Request:**
> "Fix the bug where clicking 'Forgot Password' doesn't send an email"

**Implementation Plan (SCOPE CREEP):**
> "I'll fix the password reset email sending. I'll also:
> - Refactor the entire email service for better maintainability
> - Add email template engine with Handlebars
> - Create email queue system with retry logic
> - Add email delivery tracking and analytics
> - Implement email preference management UI"

**Gate Assessment:**
```python
result = gate.detect_scope_creep(user_request, implementation_plan)

# Output:
{
    'scope_match': 0.17,  # 1 requested / 6 implemented
    'requested_count': 1,
    'implemented_count': 6,
    'unrequested': [
        'refactor email service',
        'add email template engine',
        'create email queue system',
        'add email delivery tracking',
        'implement email preference management'
    ],
    'creep_indicators': [
        "enhancement: 'refactor'",
        "enhancement: 'better maintainability'",
        "addition: 'also'",
        "future_proofing: 'analytics'"
    ],
    'gate_decision': 'BLOCK',
    'risk_level': 'HIGH',
    'message': 'BLOCKED - Scope creep detected: 5 unrequested features, 4 signals'
}
```

**Correct Implementation (NO SCOPE CREEP):**
> "I'll fix the password reset email by correcting the SMTP configuration and ensuring the email template loads properly."

### Example 2: Valid Justification

**User Request:**
> "Add a 'Mark as Complete' button to todo items"

**Implementation Plan:**
> "I'll add the 'Mark as Complete' button. I'll also add a confirmation dialog for this action."

**Justification:**
> "The confirmation dialog is CLEARLY NECESSARY because:
> - Zero Tolerance Rule: All destructive actions require confirmation (hard-rules.md section 3.4)
> - Without confirmation, users can accidentally mark items complete with a misclick
> - Prevents data loss (completed items are archived and can't be recovered easily)"

**Gate Assessment:**
```python
result = gate.detect_scope_creep(
    user_request,
    implementation_plan,
    justification
)

# Output:
{
    'scope_match': 0.5,  # 1 requested / 2 implemented
    'unrequested': ['add confirmation dialog'],
    'justification_valid': True,  # Cites valid reasons
    'gate_decision': 'WARNING',  # Allowed with documentation
    'message': 'Warning: Unrequested features: add confirmation dialog; documented justification'
}
```

**Result:** ALLOWED (valid justification provided)

### Example 3: Invalid Justification (Rationalization)

**User Request:**
> "Change the login button color to blue"

**Implementation Plan:**
> "I'll change the button color. I'll also refactor the entire button component to use a new design system, create a theme engine, and add CSS-in-JS infrastructure."

**Justification:**
> "While I'm here, might as well modernize the button component. It's best practice to use a design system, and this will make future changes easier."

**Justification Validation:**
```python
validation = validate_justification(
    "refactor button component + theme engine",
    justification,
    context={}
)

# Output:
{
    'valid': False,
    'reason': 'NO_VALID_REASON',
    'message': 'Justification does not cite any valid expansion reason'
}

# Gate output:
{
    'gate_decision': 'BLOCK',
    'message': 'BLOCKED - Invalid justification (best practice, while I\'m here)'
}
```

**Why rejected:**
- "While I'm here" = addition indicator (not valid reason)
- "Best practice" = vague, not a valid expansion reason
- "Make future changes easier" = future-proofing (YAGNI violation)
- No infrastructure requirement, no regression prevented, no bug fixed

## Integration

**Pre-Implementation Check:**
```yaml
before_implementing_any_request:
  - [ ] Extract user's explicit requests
  - [ ] Draft implementation plan
  - [ ] Compare: requested vs planned features
  - [ ] For each unrequested feature: provide valid justification
  - [ ] Run scope-creep-gate.py if uncertain
  - [ ] If BLOCKED: remove unrequested features
  - [ ] If WARNING: document justification clearly
```

**Scope Creep Gate Integration:**
```python
# In implementation workflow
from tools.scope_creep_gate import ScopeCreepGate

gate = ScopeCreepGate()

def validate_implementation_scope(user_request: str, my_plan: str) -> bool:
    """Validate scope before implementing"""

    assessment = gate.detect_scope_creep(user_request, my_plan)

    if assessment['gate_decision'] == 'BLOCK':
        print(f"SCOPE CREEP DETECTED: {assessment['message']}")
        print("Remove unrequested features or provide valid justification.")
        return False

    elif assessment['gate_decision'] == 'REQUIRE_JUSTIFICATION':
        print(f"Justification required for: {assessment['unrequested']}")
        template = gate.generate_justification_template()
        print(template)
        return False

    elif assessment['gate_decision'] == 'WARNING':
        print(f"Scope expansion detected (allowed): {assessment['message']}")
        gate.log_scope_event(user_request, my_plan, None, assessment)
        return True

    else:  # ALLOW
        return True
```

**Valid Expansion Reasons (Quick Reference):**
```yaml
when_scope_expansion_is_acceptable:
  clearly_necessary:
    example: "Need database connection before API can work"
    check: "Does core request literally fail without this?"

  prevents_regression:
    example: "Must update config or existing feature breaks"
    check: "What currently-working functionality breaks without this?"

  fixes_bug:
    example: "Found null reference bug in same file while implementing"
    check: "Is this a discovered bug, or hypothetical future bug?"

  security_fix:
    example: "Discovered SQL injection vulnerability in related code"
    check: "Is this an actual vulnerability, or general hardening?"

  zero_tolerance_rule:
    example: "Hard rule: NEVER use bash ssh on Windows"
    check: "Which specific rule in hard-rules.md requires this?"

when_scope_expansion_is_NOT_acceptable:
  - "Might need this later"
  - "While I'm here..."
  - "Best practice"
  - "Makes code cleaner"
  - "More maintainable/flexible/robust"
  - "Future-proof"
```

## Version History

**v1.0.0** - Initial public release
- Scope expansion justification pattern
- Fuzzy feature matching (requested vs implemented)
- 4 categories of scope creep indicators (addition, enhancement, future-proofing, gold-plating)
- Valid expansion reasons (6 allowed reasons)
- Justification validation (prevent rationalizations)
- Scope match scoring (0-1 scale)
- Gate decision matrix (ALLOW/WARNING/REQUIRE_JUSTIFICATION/BLOCK)
- Example: Autonomous Session 2 (scope creep detection → institutional safety gate)
