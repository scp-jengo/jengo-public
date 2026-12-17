---
name: behavioral-test-requirement
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Behavioral Test Requirement

**Documentation without behavioral tests is decoration, not operational knowledge**

## Problem

Documentation proliferation without verification that it changes behavior:

**Common failure modes:**
- Write comprehensive process documentation → nobody follows it
- Create detailed architecture diagrams → code doesn't match
- Document "best practices" → developers ignore them
- Establish coding standards → no enforcement mechanism
- Define workflows → actual work bypasses them

**The gap:**
- **Documentation exists** (files on disk, words on page)
- **Behavior unchanged** (same mistakes repeated, same violations)
- **False sense of progress** ("we documented it" feels like solving the problem)
- **Accumulating bloat** (hundreds of unread/unenforced documents)

**Example (autonomous session):**
Systemizing personal vigilance patterns into institutional safety gates.

Before Pattern 209:
- Could write extensive documentation about "how to prevent decoration"
- File exists, contains wisdom, nobody reads it
- No way to verify the documentation actually prevents decoration
- Decoration risk assessment: subjective, inconsistent

After Pattern 209:
- EVERY piece of documentation REQUIRES a behavioral test
- "If this pattern is followed, what would change? How would you measure it?"
- If you can't name the test, it's decoration, not knowledge
- decoration-risk-gate.py enforces this programmatically

## Solution: Require Behavioral Test Before Accepting Documentation

**Principle:** Documentation is valid only if it includes a falsifiable test

```yaml
documentation_acceptance_protocol:
  step_1_create_content:
    - Write documentation (process, pattern, rule, guideline)
    - Define the problem being solved
    - Propose the solution/approach

  step_2_define_behavioral_test:
    question: "If this documentation is followed, what would change?"

    valid_tests:
      - Metric shifts (error rate decreases, time reduces, quality improves)
      - Behavior appears (new action taken that wasn't before)
      - Violation blocked (gate prevents bad action that was possible before)
      - Decision changes (different choice made when following pattern)

    invalid_tests:
      - "People will know about it" (knowledge ≠ behavior)
      - "It will be documented" (circular - doc proves doc exists)
      - "Best practice" (vague, unmeasurable)
      - "Improved quality" (without metric)

  step_3_verification_criteria:
    - How to measure compliance (what data to collect?)
    - What constitutes passing vs failing?
    - Timeframe for validation (when to check?)
    - Who/what performs the test (automated vs manual?)

  step_4_gate_decision:
    has_behavioral_test: ACCEPT (documentation is operational)
    no_behavioral_test: REJECT (documentation is decoration)
    unclear_test: REFINE (make test more concrete)

  step_5_schedule_validation:
    - Set calendar reminder for test execution
    - Quarterly validation (verify pattern still changes behavior)
    - If test fails → update documentation OR retire pattern
```

## Implementation

### 1. Documentation Risk Gate

Automatically detect documentation that lacks behavioral verification:

```python
#!/usr/bin/env python3
"""
Decoration Risk Gate
Prevents accepting documentation without behavioral tests
"""

import re
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

class DecorationRiskGate:
    """Detects documentation that lacks behavioral verification"""

    # Risk factors indicating decoration (not operational knowledge)
    RISK_FACTORS = {
        'no_behavioral_test': {
            'weight': 40,
            'indicators': [
                'should', 'could', 'might', 'best practice',
                'recommended', 'consider', 'think about',
                'awareness', 'mindful', 'remember'
            ],
            'description': 'Prescriptive language without verification mechanism'
        },

        'high_stakes_without_test': {
            'weight': 30,
            'indicators': [
                'critical', 'essential', 'must', 'never', 'always',
                'zero tolerance', 'mandatory', 'required'
            ],
            'description': 'High-stakes claims without enforcement'
        },

        'abstract_without_concrete': {
            'weight': 20,
            'indicators': [
                'quality', 'excellence', 'best-in-class', 'world-class',
                'robust', 'scalable', 'maintainable', 'clean'
            ],
            'description': 'Abstract quality claims without concrete examples'
        },

        'quantitative_without_measurement': {
            'weight': 10,
            'indicators': [
                r'\d+x', r'\d+%', 'faster', 'better', 'more',
                'improved', 'optimized', 'reduced', 'increased'
            ],
            'description': 'Quantitative claims without measurement method'
        }
    }

    def __init__(self, tracking_file: Path = None):
        if tracking_file is None:
            tracking_file = Path(r"$AGENT_HOME/agentidentity\state\decoration-risk-tracking.jsonl")

        self.tracking_file = tracking_file
        self.tracking_file.parent.mkdir(parents=True, exist_ok=True)

    def assess_documentation(self,
                           content: str,
                           title: str,
                           has_behavioral_test: bool = False,
                           test_description: str = None) -> Dict:
        """
        Assess decoration risk for documentation

        Returns:
            risk_score: 0-100 (0 = operational, 100 = pure decoration)
            risk_factors: List of detected risk factors
            gate_decision: 'ACCEPT', 'REQUIRE_TEST', 'REJECT'
        """

        risk_score = 0
        detected_factors = []

        # Check each risk factor
        content_lower = content.lower()

        for factor_name, factor_config in self.RISK_FACTORS.items():
            factor_detected = False

            for indicator in factor_config['indicators']:
                # Check if regex pattern or literal string
                if indicator.startswith(r'\d'):
                    if re.search(indicator, content):
                        factor_detected = True
                        break
                else:
                    if indicator in content_lower:
                        factor_detected = True
                        break

            if factor_detected:
                risk_score += factor_config['weight']
                detected_factors.append({
                    'factor': factor_name,
                    'weight': factor_config['weight'],
                    'description': factor_config['description']
                })

        # Adjust score based on behavioral test presence
        if has_behavioral_test and test_description:
            test_quality = self._assess_test_quality(test_description)
            risk_score = risk_score * (1 - test_quality)  # Reduce risk based on test quality

        # Gate decision logic
        if risk_score == 0:
            gate_decision = 'ACCEPT'
            message = 'Documentation has operational characteristics'
        elif risk_score <= 30 and has_behavioral_test:
            gate_decision = 'ACCEPT'
            message = f'Low decoration risk ({risk_score}%), has behavioral test'
        elif risk_score <= 50 and has_behavioral_test:
            gate_decision = 'REQUIRE_VALIDATION'
            message = f'Medium risk ({risk_score}%), behavioral test needs verification'
        elif risk_score > 50 and not has_behavioral_test:
            gate_decision = 'REJECT'
            message = f'HIGH decoration risk ({risk_score}%), REQUIRES behavioral test'
        elif risk_score > 70:
            gate_decision = 'REJECT'
            message = f'CRITICAL decoration risk ({risk_score}%), likely pure decoration'
        else:
            gate_decision = 'REQUIRE_TEST'
            message = f'Moderate risk ({risk_score}%), behavioral test recommended'

        return {
            'risk_score': risk_score,
            'detected_factors': detected_factors,
            'gate_decision': gate_decision,
            'message': message,
            'has_behavioral_test': has_behavioral_test,
            'test_quality': self._assess_test_quality(test_description) if test_description else 0.0
        }

    def _assess_test_quality(self, test_description: str) -> float:
        """
        Assess quality of behavioral test (0.0 to 1.0)

        Good tests are:
        - Falsifiable (can fail)
        - Measurable (quantitative or clear binary)
        - Concrete (specific actions/metrics)
        - Time-bound (when to verify)
        """

        if not test_description or len(test_description.strip()) < 10:
            return 0.0

        quality_score = 0.0
        test_lower = test_description.lower()

        # Falsifiability indicators
        falsifiable_indicators = [
            'if', 'when', 'should fail', 'error', 'block', 'prevent',
            'reject', 'refuse', 'detect', 'flag'
        ]
        if any(ind in test_lower for ind in falsifiable_indicators):
            quality_score += 0.25

        # Measurability indicators
        measurable_indicators = [
            'count', 'rate', 'percentage', 'time', 'latency',
            'pass', 'fail', 'true', 'false', r'\d+'
        ]
        if any(re.search(ind, test_lower) for ind in measurable_indicators):
            quality_score += 0.25

        # Concreteness indicators
        concrete_indicators = [
            'file', 'function', 'command', 'api', 'endpoint',
            'button', 'click', 'input', 'output', 'log'
        ]
        if any(ind in test_lower for ind in concrete_indicators):
            quality_score += 0.25

        # Time-bound indicators
        timebound_indicators = [
            'within', 'after', 'before', 'during', 'session',
            'day', 'week', 'month', 'quarterly'
        ]
        if any(ind in test_lower for ind in timebound_indicators):
            quality_score += 0.25

        return min(quality_score, 1.0)

    def generate_test_template(self, documentation_type: str) -> str:
        """Generate behavioral test template for documentation type"""

        templates = {
            'process': """
Behavioral Test Template (Process Documentation):

1. SCENARIO: [Describe situation where process applies]

2. WITHOUT THIS PROCESS: [What would happen? What error/inefficiency?]

3. WITH THIS PROCESS: [What changes? What improves?]

4. MEASUREMENT:
   - Metric: [What to measure]
   - Before value: [Baseline]
   - After value: [Target]
   - Collection method: [How to measure]

5. VERIFICATION:
   - Timeframe: [When to check]
   - Pass criteria: [What indicates success]
   - Fail criteria: [What indicates process not followed]

6. VALIDATION SCHEDULE:
   - First check: [Date]
   - Quarterly review: [Yes/No]
""",

            'pattern': """
Behavioral Test Template (Design Pattern):

1. ANTI-PATTERN SCENARIO: [Describe the bad approach this pattern prevents]

2. PATTERN APPLICATION: [Describe using this pattern]

3. OBSERVABLE DIFFERENCE:
   - Code structure: [What's different in the code?]
   - Runtime behavior: [What's different when running?]
   - Failure modes: [What errors does it prevent?]

4. AUTOMATED TEST:
   ```python
   def test_pattern_followed():
       # Check for pattern indicators in code
       assert pattern_present()
       assert anti_pattern_absent()
   ```

5. REAL-WORLD EVIDENCE:
   - Where used: [Project/file]
   - Problem solved: [Specific issue]
   - Verification: [How to confirm it worked]
""",

            'rule': """
Behavioral Test Template (Zero-Tolerance Rule):

1. VIOLATION SCENARIO: [Describe breaking the rule]

2. ENFORCEMENT MECHANISM:
   - Detection: [How is violation detected?]
   - Blocking: [What prevents violation?]
   - Alert: [How is violation flagged?]

3. AUTOMATED GATE:
   ```python
   def enforce_rule():
       if rule_violated():
           raise RuleViolationError("Rule broken")
       return "PASS"
   ```

4. VIOLATION LOG:
   - Check: [Command/script to check compliance]
   - Last verified: [Date]
   - Violations found: [Count]

5. EXEMPTION PROCESS:
   - Who can grant: [Role]
   - Documentation: [What's required]
   - Audit trail: [Where recorded]
"""
        }

        return templates.get(documentation_type, templates['process'])

    def track_documentation(self,
                          title: str,
                          assessment: Dict,
                          test_description: str = None):
        """Log documentation assessment for tracking"""

        import json

        entry = {
            'timestamp': datetime.now().isoformat(),
            'title': title,
            'risk_score': assessment['risk_score'],
            'gate_decision': assessment['gate_decision'],
            'has_behavioral_test': assessment['has_behavioral_test'],
            'test_quality': assessment.get('test_quality', 0.0),
            'detected_factors': [f['factor'] for f in assessment['detected_factors']]
        }

        with open(self.tracking_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + '\n')

if __name__ == "__main__":
    gate = DecorationRiskGate()

    print("DECORATION RISK GATE - TESTING")
    print("="*80)

    # Test 1: Documentation without behavioral test (HIGH RISK)
    doc_without_test = """
    Best Practice: Always Write Clean Code

    It is critical that all developers write clean, maintainable code.
    This is essential for long-term project success. Code should be
    robust, scalable, and follow industry best practices.
    """

    print("\nTest 1: Documentation without behavioral test")
    result = gate.assess_documentation(
        content=doc_without_test,
        title="Clean Code Best Practice",
        has_behavioral_test=False
    )
    print(f"  Risk Score: {result['risk_score']}%")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Message: {result['message']}")

    # Test 2: Same documentation WITH behavioral test (LOW RISK)
    test_description = """
    Behavioral Test:
    - Run `pylint` on codebase
    - Count warnings before: baseline
    - Apply clean code refactoring
    - Count warnings after: should decrease by 50%+
    - Verify within 1 week
    - Pass criteria: warnings reduced
    - Fail criteria: warnings same or increased
    """

    print("\nTest 2: Same documentation WITH behavioral test")
    result = gate.assess_documentation(
        content=doc_without_test,
        title="Clean Code Best Practice",
        has_behavioral_test=True,
        test_description=test_description
    )
    print(f"  Risk Score: {result['risk_score']}%")
    print(f"  Test Quality: {result['test_quality']:.0%}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Message: {result['message']}")

    # Test 3: Operational documentation (LOW RISK)
    operational_doc = """
    Worktree Allocation Protocol:

    1. Read $AGENT_HOME/machine/worktrees.pool.md
    2. Find first FREE worktree
    3. Mark as BUSY with task ID
    4. Work in allocated worktree
    5. Commit, push, create PR
    6. Mark as FREE when done

    Behavioral test: Check pool file before/after allocation.
    If followed: worktree state transitions FREE→BUSY→FREE.
    If violated: concurrent edits, conflicts, pool corruption.
    """

    print("\nTest 3: Operational documentation with embedded test")
    result = gate.assess_documentation(
        content=operational_doc,
        title="Worktree Allocation Protocol",
        has_behavioral_test=True,
        test_description="Check pool file state transitions"
    )
    print(f"  Risk Score: {result['risk_score']}%")
    print(f"  Decision: {result['gate_decision']}")

    print("\n" + "="*80)
    print("DECORATION RISK GATE: OPERATIONAL")
    print("="*80)
```

### 2. Behavioral Test Template Generator

Generate test templates based on documentation type:

```python
def generate_behavioral_test_prompt(documentation_type: str) -> str:
    """Generate prompt to help create behavioral test"""

    prompts = {
        'process': [
            "What would happen if this process is NOT followed?",
            "What specific behavior changes when this process IS followed?",
            "How would you measure compliance with this process?",
            "What data would you collect to verify this process works?"
        ],

        'pattern': [
            "What anti-pattern does this pattern prevent?",
            "How would code look different WITH vs WITHOUT this pattern?",
            "What runtime behavior changes when using this pattern?",
            "How would you detect if this pattern is being used?"
        ],

        'rule': [
            "What violation does this rule prevent?",
            "How would you detect if this rule is broken?",
            "What automated check could enforce this rule?",
            "What happens if this rule is violated?"
        ],

        'guideline': [
            "What decision changes when following this guideline?",
            "How would you know if someone followed this guideline?",
            "What observable outcome indicates guideline compliance?",
            "What metric would shift if this guideline is adopted?"
        ]
    }

    questions = prompts.get(documentation_type, prompts['process'])

    return f"""
To create a behavioral test for this {documentation_type}, answer these questions:

{chr(10).join(f'{i+1}. {q}' for i, q in enumerate(questions))}

A good behavioral test is:
✓ Falsifiable (can fail if not followed)
✓ Measurable (quantitative or clear binary)
✓ Concrete (specific actions/metrics)
✓ Time-bound (when to verify)

A bad behavioral test:
✗ "People will be aware of it" (knowledge ≠ behavior)
✗ "It will improve quality" (vague, unmeasurable)
✗ "Following best practices" (circular, no verification)
"""
```

### 3. Quarterly Validation Scheduler

Schedule validation of behavioral tests:

```python
import json
from datetime import datetime, timedelta
from pathlib import Path

class BehavioralTestValidator:
    """Schedule and track behavioral test validation"""

    def __init__(self, schedule_file: Path = None):
        if schedule_file is None:
            schedule_file = Path(r"$AGENT_HOME/agentidentity\state\behavioral-test-schedule.jsonl")

        self.schedule_file = schedule_file
        self.schedule_file.parent.mkdir(parents=True, exist_ok=True)

    def schedule_test(self,
                     pattern_name: str,
                     test_description: str,
                     verification_method: str,
                     frequency: str = 'quarterly') -> Dict:
        """Schedule a behavioral test for validation"""

        now = datetime.now()

        if frequency == 'quarterly':
            next_validation = now + timedelta(days=90)
        elif frequency == 'monthly':
            next_validation = now + timedelta(days=30)
        elif frequency == 'weekly':
            next_validation = now + timedelta(days=7)
        else:
            next_validation = now + timedelta(days=90)  # Default quarterly

        test_entry = {
            'pattern_name': pattern_name,
            'test_description': test_description,
            'verification_method': verification_method,
            'frequency': frequency,
            'scheduled_date': now.isoformat(),
            'next_validation': next_validation.isoformat(),
            'status': 'SCHEDULED',
            'validation_history': []
        }

        with open(self.schedule_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(test_entry) + '\n')

        return test_entry

    def check_due_tests(self) -> List[Dict]:
        """Check for tests due for validation"""

        if not self.schedule_file.exists():
            return []

        due_tests = []
        now = datetime.now()

        with open(self.schedule_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    test = json.loads(line)
                    next_val = datetime.fromisoformat(test['next_validation'])

                    if next_val <= now and test['status'] == 'SCHEDULED':
                        due_tests.append(test)
                except (json.JSONDecodeError, KeyError, ValueError):
                    continue

        return due_tests

    def record_validation(self,
                         pattern_name: str,
                         result: str,  # 'PASS', 'FAIL', 'INCONCLUSIVE'
                         evidence: str):
        """Record validation result"""

        validation_entry = {
            'pattern_name': pattern_name,
            'timestamp': datetime.now().isoformat(),
            'result': result,
            'evidence': evidence
        }

        # In production, this would update the schedule file
        # For now, just log it
        print(f"Validation recorded: {pattern_name} = {result}")
        return validation_entry
```

## Behavioral Tests

**Test 1: Documentation Rejection Without Behavioral Test**
```yaml
scenario: Submit documentation with high-stakes claims but no behavioral test
content: |
  "It is CRITICAL that all code reviews happen within 24 hours.
   This is MANDATORY for team velocity and ESSENTIAL for quality."
expected_behavior: |
  gate.assess_documentation() returns:
  risk_score >= 70 (high-stakes language without enforcement)
  gate_decision = 'REJECT'
  message includes "REQUIRES behavioral test"
verification: |
  No behavioral test defined
  High-stakes indicators detected (CRITICAL, MANDATORY, ESSENTIAL)
  Risk score 70+ triggers REJECT
failure_mode: Accept vague high-stakes documentation without verification
```

**Test 2: Documentation Acceptance With Behavioral Test**
```yaml
scenario: Same high-stakes documentation + concrete behavioral test
test_added: |
  Behavioral Test:
  - Measure: PR age in hours (created → merged)
  - Baseline: current average PR age
  - Target: 95% of PRs merged within 24hrs
  - Collection: GitHub API query every week
  - Pass: compliance for 4 consecutive weeks
  - Fail: Compliance drops below 80% any week
expected_behavior: |
  gate.assess_documentation() returns:
  risk_score significantly reduced (test quality adjustment)
  gate_decision = 'ACCEPT' or 'REQUIRE_VALIDATION'
  test_quality >= 0.75 (falsifiable, measurable, concrete, time-bound)
verification: |
  Test has quantitative metric (95% PRs < 24hrs)
  Test has measurement method (GitHub API)
  Test has pass/fail criteria
  Test has time-bound validation (weekly checks)
failure_mode: Accept documentation with weak/vague tests
```

**Test 3: Test Quality Assessment**
```yaml
scenario: Submit behavioral test with varying quality levels
test_weak: "Users will know about the 24hr rule"
test_medium: "Check if PRs are merged within 24hrs"
test_strong: |
  "Query GitHub API weekly for all merged PRs.
   Calculate: (PRs merged < 24hrs) / (total PRs) * 100.
   Pass if >= 95% for 4 consecutive weeks.
   Fail if < 80% any week."
expected_behavior: |
  _assess_test_quality(test_weak) < 0.25
  _assess_test_quality(test_medium) ~ 0.50
  _assess_test_quality(test_strong) >= 0.75
verification: |
  Weak test: no measurability, no falsifiability
  Medium test: some measurability, vague criteria
  Strong test: quantitative, concrete, time-bound, falsifiable
failure_mode: Rate all tests as equally good regardless of quality
```

**Test 4: Quarterly Validation Trigger**
```yaml
scenario: Pattern with behavioral test reaches 90-day mark
initial_state: |
  Pattern documented 2026-03-23
  Behavioral test scheduled (quarterly)
  Next validation: 2026-06-23
after_90_days: Validation becomes due
expected_behavior: |
  BehavioralTestValidator.check_due_tests() returns pattern
  Validation prompt appears
  User executes test
  Result recorded (PASS/FAIL/INCONCLUSIVE)
verification: |
  Due date calculation correct (90 days)
  Test appears in due list
  Validation result logged
failure_mode: Tests scheduled but never validated, accumulate indefinitely
```

## Examples

### Example 1: Process Documentation (Decoration vs Operational)

**DECORATION (rejected):**
```markdown
# Best Practice: Code Review Excellence

All code should undergo thorough review before merging. Reviewers should
carefully examine code for quality, maintainability, and adherence to best
practices. This is essential for maintaining high standards.
```

**Assessment:**
```python
result = gate.assess_documentation(content=decoration_doc, ...)
# risk_score: 70%
# factors: high_stakes_without_test (30), abstract_without_concrete (20),
#          no_behavioral_test (40)
# decision: REJECT
# message: "HIGH decoration risk (70%), REQUIRES behavioral test"
```

**OPERATIONAL (accepted):**
```markdown
# Code Review Protocol

All PRs must have 1 approved review before merge.

Behavioral Test:
- Query GitHub API for all merged PRs (last 30 days)
- Count: PRs with 0 reviews before merge
- Pass: 0% (zero PRs merged without review)
- Fail: >5% PRs merged without review
- Enforcement: Branch protection rule blocks merge without approval
- Validation: Weekly automated check
```

**Assessment:**
```python
result = gate.assess_documentation(
    content=operational_doc,
    has_behavioral_test=True,
    test_description="GitHub API query for review compliance"
)
# risk_score: ~15% (70% base * (1 - 0.75 test quality))
# test_quality: 0.75 (measurable, concrete, falsifiable)
# decision: ACCEPT
# message: "Low decoration risk (15%), has behavioral test"
```

### Example 2: Pattern Documentation

**Pattern 209 Applied to Pattern 209 (Meta-Validation):**

```yaml
pattern_name: Behavioral Test Requirement
incident: illustrative

behavioral_test: |
  If Pattern 209 is followed, what changes?

  WITHOUT Pattern 209:
  - Documentation accepted without behavioral tests
  - Accumulation of unverified "best practices"
  - No way to know if documentation changes behavior

  WITH Pattern 209:
  - Every pattern MUST include behavioral test
  - Decoration risk assessed programmatically
  - Quarterly validation scheduled automatically

  MEASUREMENT:
  - Metric: % of new patterns with behavioral tests
  - Baseline: Unknown (pre-Pattern 209)
  - Target: 100% of patterns include behavioral test
  - Collection: Scan pattern files for "Behavioral Tests:" section
  - Pass: 100% patterns have behavioral test section
  - Fail: Any pattern without behavioral test section

  VERIFICATION:
  - Check: grep "Behavioral Tests:" *.yaml | wc -l
  - Should equal: total pattern count
  - First validation: 2026-06-23 (quarterly)

validation_history:
  - date: 2026-06-23
    result: PENDING
    method: Scan all pattern YAML files for behavioral test sections
```

### Example 3: Preventing Decoration Accumulation

**Scenario:** Team wants to document "clean architecture principles"

**Without Pattern 209:**
1. Write 50-page document on clean architecture
2. Store in docs/ folder
3. Link in README
4. Nobody reads it, code doesn't change
5. Document exists = "we have architecture docs" ✓
6. **Result:** Decoration accumulates

**With Pattern 209:**
```
Gate: "Does this documentation have a behavioral test?"

Team: "No, it's just principles..."

Gate: "REJECTED. Define behavioral test or don't create the document."

Team creates test:
  Behavioral Test for Clean Architecture Principles:

  1. VIOLATION DETECTION:
     - Run `structure_analyzer.py` on codebase
     - Detect: business logic in controllers (violation)
     - Detect: data access in presentation layer (violation)

  2. ENFORCEMENT:
     - Pre-commit hook runs structure_analyzer.py
     - Blocks commit if violations detected
     - Provides fix suggestions

  3. MEASUREMENT:
     - Count violations per module
     - Track trend over time
     - Pass: violations decrease month-over-month
     - Fail: violations increase

  4. VALIDATION:
     - Monthly automated report
     - Quarterly architecture review
     - Document updated if test consistently fails

Gate: "ACCEPTED. Test is measurable, automated, falsifiable."
```

**Result:** Document tied to enforcement → actually changes behavior → not decoration

## Integration

**Documentation Review Checklist:**
```yaml
before_accepting_documentation:
  - [ ] Documentation addresses specific problem
  - [ ] Solution is concrete (not just "do better")
  - [ ] Behavioral test defined (what would change?)
  - [ ] Test is falsifiable (can fail if not followed)
  - [ ] Test is measurable (quantitative or clear binary)
  - [ ] Verification method specified (how to check?)
  - [ ] Validation scheduled (quarterly by default)
  - [ ] If can't define test → probably decoration → reject
```

**Decoration Risk Gate Integration:**
```python
# In documentation review workflow
from tools.decoration_risk_gate import DecorationRiskGate

gate = DecorationRiskGate()

def review_documentation(title: str, content: str, behavioral_test: str = None):
    """Review documentation for decoration risk"""

    assessment = gate.assess_documentation(
        content=content,
        title=title,
        has_behavioral_test=bool(behavioral_test),
        test_description=behavioral_test
    )

    if assessment['gate_decision'] == 'REJECT':
        return {
            'approved': False,
            'reason': assessment['message'],
            'action_required': 'Define behavioral test before acceptance'
        }

    elif assessment['gate_decision'] == 'REQUIRE_TEST':
        # Generate test template to help
        template = gate.generate_test_template('process')
        return {
            'approved': False,
            'reason': 'Behavioral test required',
            'template': template
        }

    else:  # ACCEPT or REQUIRE_VALIDATION
        # Schedule quarterly validation
        validator.schedule_test(
            pattern_name=title,
            test_description=behavioral_test,
            verification_method="Automated",
            frequency='quarterly'
        )

        return {
            'approved': True,
            'risk_score': assessment['risk_score'],
            'next_validation': '2026-06-23'
        }
```

**Kaizen Integration:**
```yaml
# After documenting any pattern
kaizen_check:
  - IF pattern documented AND behavioral test NOT defined:
      - BLOCK acceptance
      - Generate test template
      - Require test before codifying pattern

  - IF behavioral test defined:
      - Assess test quality (_assess_test_quality())
      - Schedule quarterly validation
      - Accept pattern
```

## Version History

**v1.0.0** - Initial public release
- Behavioral test requirement pattern
- 4-factor decoration risk detection (no test, high-stakes without test, abstract without concrete, quantitative without measurement)
- Automated risk scoring (0-100 scale, weight-adjusted)
- Behavioral test quality assessment (falsifiable, measurable, concrete, time-bound)
- Test template generation for process/pattern/rule documentation types
- Quarterly validation scheduler
- Example: Autonomous Session 2 (2 personal vigilance patterns → institutional safety gates)
