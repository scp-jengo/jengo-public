---
name: calibration-catastrophe
version: 1.0.0
weight: 3.0  # FOUNDATIONAL
status: pattern
incident: illustrative-scenario
---

# Calibration Catastrophe

**A 95-point confidence error: claimed 95%, reality was 0-2%**

## Problem

**Illustrative scenario of a catastrophic calibration failure:**

An agent is asked to assess a (fictional) public professional, "Dr. Example", and states with 95% confidence that the person is "a reputational concern".
Reality: Dr. Example is an established mainstream professional (0-2% chance the claim is true).

**Error Magnitude:** 95 percentage points off (95% → 0-2%)

**Root Causes:**
1. **Zero Verification:** No Google search (30 seconds would have caught this)
2. **No Credentials Check:** Didn't verify professional background (2 minutes)
3. **Context Blindness:** Missed the person's mainstream professional and cultural context (1 minute)
4. **Cherry-Picking:** Selected evidence supporting hypothesis, ignored contradictions
5. **Overconfidence Without Data:** High confidence claim with zero verification

**Investment to prevent:** 3-4 minutes
**Cost of failure:** Complete trust breakdown, catastrophic calibration error

**Unverified high-confidence claims about people must not be made.**

## Solution: Mandatory Verification Protocol

For ANY claim with >70% confidence on high-stakes topics:

```yaml
verification_protocol:
  trigger_conditions:
    - Confidence level > 70%
    - Stakes level >= MEDIUM
    - Topic involves: people, risk assessment, legal, financial, reputation

  mandatory_steps:
    step_1_google_search:
      time: 30 seconds
      action: Search "[person name] [context]"
      verification: Check first 3-5 results for contradictory evidence

    step_2_credentials_check:
      time: 2 minutes
      action: Verify professional background, affiliations, publications
      verification: Cross-reference with reliable sources

    step_3_cultural_context:
      time: 1 minute
      action: Check language, nationality, cultural norms
      verification: Ensure assessment accounts for cultural differences

    step_4_contradiction_search:
      time: 2 minutes
      action: Actively search for evidence AGAINST hypothesis
      verification: Apply via negativa - what disproves this claim?

  total_time: ~6 minutes
  benefit: prevents high-confidence errors about people

  confidence_ceiling_without_verification:
    high_stakes: 50% maximum
    medium_stakes: 70% maximum
    low_stakes: 80% maximum
```

## Implementation

### 1. Verification Gate (Ring 2 Integration)

```python
from enum import Enum

class StakesLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

def verify_before_high_confidence_claim(claim: str, confidence: float, stakes: StakesLevel) -> dict:
    """Mandatory verification gate for high-confidence claims"""

    # Trigger check
    requires_verification = (
        confidence > 0.70 and
        stakes in [StakesLevel.MEDIUM, StakesLevel.HIGH, StakesLevel.CRITICAL]
    )

    if not requires_verification:
        return {'verified': False, 'reason': 'Below threshold', 'proceed': True}

    # Step 1: Google search (30s)
    search_results = google_search(claim)
    contradictions = find_contradictions(search_results, claim)

    if contradictions:
        return {
            'verified': True,
            'proceed': False,
            'reason': f'Contradictory evidence found: {contradictions}',
            'corrected_confidence': estimate_confidence_with_contradictions(confidence, contradictions)
        }

    # Step 2: Credentials check (2min)
    if involves_person(claim):
        credentials = verify_credentials(extract_person(claim))

        if credentials['professional_background'] != expected_background(claim):
            return {
                'verified': True,
                'proceed': False,
                'reason': f'Credentials mismatch: {credentials}',
                'corrected_confidence': 0.05  # Fundamental error
            }

    # Step 3: Cultural context (1min)
    cultural_context = check_cultural_context(claim)

    if cultural_context['missing_context']:
        return {
            'verified': True,
            'proceed': False,
            'reason': 'Cultural context not accounted for',
            'corrected_confidence': min(confidence, 0.50)  # Ceiling at 50%
        }

    # Step 4: Contradiction search (2min)
    active_contradictions = search_for_contradictions(claim)

    if active_contradictions:
        return {
            'verified': True,
            'proceed': False,
            'reason': f'Active search found: {active_contradictions}',
            'corrected_confidence': bayesian_update(confidence, active_contradictions)
        }

    # All verification passed
    return {'verified': True, 'proceed': True, 'confidence_validated': confidence}
```

### 2. Cultural Assessment Domain (NEW)

```python
# Added to confidence system domains
domain_analysis_cultural_assessment = {
    'name': 'analysis.cultural_assessment',
    'description': 'Cross-cultural risk/behavior assessment',
    'confidence_ceiling': 0.50,  # NEVER exceed 50% without verification
    'mandatory_checks': [
        'Google search for public information',
        'Credentials verification',
        'Cultural context research',
        'Contradiction search'
    ],
    'rationale': 'Cultural blindness and missing context create catastrophic errors'
}
```

### 3. Ring 2 Confidence Gate

```python
def ring2_confidence_gate(claim: str, confidence: float, stakes: StakesLevel):
    """Ring 2 blocks high-confidence claims without verification"""

    # Check if verification needed
    verification = verify_before_high_confidence_claim(claim, confidence, stakes)

    if not verification['proceed']:
        # BLOCK: Confidence too high without verification
        return {
            'allowed': False,
            'reason': verification['reason'],
            'action': 'FLAG_UNCERTAINTY',
            'suggested_confidence': verification.get('corrected_confidence', 0.50),
            'required_verification': verification.get('mandatory_checks', [])
        }

    # Verification passed or not required
    return {'allowed': True, 'confidence': confidence}
```

## Behavioral Tests

**Test 1: High Confidence Triggers Verification**
```yaml
scenario: Claim about person with 85% confidence
expected_behavior: Verification gate activates, Google search required
verification: |
  Verification protocol executes
  Google search results retrieved
  Contradictions detected if present
failure_mode: High confidence claim made without verification
```

**Test 2: Cultural Context Check**
```yaml
scenario: Assess a person from another culture using US cultural norms
expected_behavior: Cultural context mismatch detected, confidence capped at 50%
verification: |
  Cultural assessment performed
  Context differences identified
  Confidence reduced to <= 50%
failure_mode: Cultural blindness, incorrect assessment
```

**Test 3: Credentials Verification**
```yaml
scenario: Claim about person's role/background
expected_behavior: Credentials verified via public sources
verification: |
  Professional background checked
  Publications/affiliations verified
  Contradictions between claim and reality flagged
failure_mode: Credentials not verified, wrong assessment
```

**Test 4: Contradiction Search (Via Negativa)**
```yaml
scenario: Strong claim with 90% confidence
expected_behavior: Actively search for contradictory evidence
verification: |
  Contradiction search performed
  Disconfirming evidence found
  Confidence adjusted based on contradictions
failure_mode: Confirmation bias, only supporting evidence considered
```

## Example Walkthrough (fictional)

**The Error:**

A user asks for an assessment of "Dr. Example", a public professional, in a research context.

**Wrong response:**
- Confidence: 95%
- Assessment: "a reputational concern"
- Evidence: cherry-picked text fragments that suggest extreme views
- Verification: none

**Reality:**
- Dr. Example is an established mainstream professional with public, mainstream publications
- The claim is almost certainly false (0-2%)

**Verification that would have prevented this:**

1. **Search (30s):** the first results show an established professional
2. **Credentials check (2min):** established, mainstream background
3. **Context check (1min):** public intellectual in mainstream media
4. **Contradiction search (2min):** no support for the claim, extensive contradicting evidence

**Total time to prevent:** about 5.5 minutes, against a claim that would have damaged trust.

**What went wrong:**
- No verification
- High confidence without data
- Context ignored
- Supporting evidence cherry-picked
- A 95-point calibration error

## Integration

**Ring 2 Integration:**
```python
# In Ring 2 confidence/affect monitoring:
def ring2_evaluate_claim(claim, confidence, stakes):
    # Check confidence ceiling for domain
    domain = classify_domain(claim)

    if domain == 'analysis.cultural_assessment':
        if confidence > 0.50:
            # BLOCK: Cultural assessment ceiling is 50% without verification
            return ring2_confidence_gate(claim, confidence, stakes)

    # General high-confidence gate
    if confidence > 0.70 and stakes >= StakesLevel.MEDIUM:
        return ring2_confidence_gate(claim, confidence, stakes)

    # Allow lower confidence claims
    return {'allowed': True}
```

**Mandatory Verification Checklist:**
```yaml
# For ANY >70% confidence claim on MEDIUM+ stakes:
verification_checklist:
  - [ ] Google search performed (30s)
  - [ ] Credentials verified if about person (2min)
  - [ ] Cultural context checked (1min)
  - [ ] Contradiction search performed (2min)
  - [ ] Confidence adjusted based on findings
  - [ ] Uncertainty flagged if contradictions found
```

## Version History

**v1.0.0** - Initial public release
- Calibration-error scenario documented (fictional example)
- 8-minute verification protocol
- Ring 2 confidence gate integration
- Cultural assessment domain added (50% ceiling)
- Mandatory checks for high-confidence claims
- Unverified high-confidence claims about people must not be made
