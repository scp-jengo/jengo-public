#!/usr/bin/env python3
"""
Decoration Risk Gate
Prevents creating documentation without behavioral impact

Created: 2026-03-23
Purpose: Systemize "Decoration Risk Detection" personal vigilance pattern
Method: Require behavioral test specification for all pattern/rule documentation
Status: Institutional Safety Gap #2 improvement (70% -> 80%+)

Core Insight (from 5GW->20W transformation):
Documentation without behavioral impact = decoration = waste
If you can't name a test that would FAIL without the pattern, it's not a pattern - it's decoration
"""

import json
import yaml
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

import re

class DecorationRiskGate:
    """Detects and prevents documentation without behavioral impact"""

    # Documentation types that require behavioral tests
    REQUIRES_BEHAVIORAL_TEST = {
        'pattern': ['Pattern', 'Anti-Pattern'],
        'rule': ['ZERO TOLERANCE', 'NEVER', 'ALWAYS', 'MANDATORY'],
        'protocol': ['Protocol', 'Workflow', 'Standard', 'Procedure'],
        'system': ['System', 'Architecture', 'Framework', 'Infrastructure'],
        'skill': ['Skill', 'Agent', 'Tool', 'Capability']
    }

    # File patterns that trigger gate
    DOCUMENTATION_PATTERNS = [
        r'.*pattern.*\.md$',
        r'.*rules?\.md$',
        r'.*protocol.*\.md$',
        r'.*workflow.*\.md$',
        r'.*standard.*\.md$',
        r'MEMORY\.md$',
        r'.*architecture.*\.md$',
        r'.*system.*\.md$',
        r'.*-skill\.md$',
        r'CLAUDE\.md$'
    ]

    def __init__(self, state_file: Path = None):
        if state_file is None:
            state_file = resolve_path("agentidentity/state/decoration-risk-tracking.jsonl")

        self.state_file = state_file
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

    def is_documentation_file(self, file_path: str) -> bool:
        """Check if file is documentation that requires behavioral tests"""
        for pattern in self.DOCUMENTATION_PATTERNS:
            if re.match(pattern, file_path, re.IGNORECASE):
                return True
        return False

    def extract_documentation_type(self, content: str) -> Optional[str]:
        """Determine what type of documentation this is"""
        content_lower = content.lower()

        for doc_type, keywords in self.REQUIRES_BEHAVIORAL_TEST.items():
            for keyword in keywords:
                if keyword.lower() in content_lower:
                    return doc_type

        return None

    def detect_decoration_risk(self,
                              file_path: str,
                              content: str,
                              behavioral_test: str = None) -> Dict:
        """
        Detect if documentation lacks behavioral impact

        Returns:
            risk_level: 'NONE', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
            reasons: List of risk factors
            gate_decision: 'ALLOW', 'WARNING', 'REQUIRE_TEST', 'BLOCK'
        """

        if not self.is_documentation_file(file_path):
            return {
                'risk_level': 'NONE',
                'reasons': [],
                'gate_decision': 'ALLOW',
                'message': 'Not documentation file'
            }

        doc_type = self.extract_documentation_type(content)
        if not doc_type:
            return {
                'risk_level': 'LOW',
                'reasons': ['Documentation type unclear'],
                'gate_decision': 'WARNING',
                'message': 'Consider specifying what type of documentation this is'
            }

        # Check for behavioral test
        has_test = behavioral_test and len(behavioral_test.strip()) > 10

        # Risk factors
        risk_factors = []

        # Factor 1: No behavioral test specified
        if not has_test:
            risk_factors.append('No behavioral test specified')

        # Factor 2: High-stakes documentation without test
        high_stakes_keywords = ['ZERO TOLERANCE', 'MANDATORY', 'CRITICAL', 'NEVER', 'ALWAYS']
        is_high_stakes = any(kw in content for kw in high_stakes_keywords)

        if is_high_stakes and not has_test:
            risk_factors.append('High-stakes rule without behavioral test')

        # Factor 3: Abstract/theoretical without concrete examples
        abstract_keywords = ['framework', 'architecture', 'system', 'model', 'paradigm']
        concrete_indicators = ['def ', 'class ', '```python', 'example:', 'test case:']

        is_abstract = any(kw in content.lower() for kw in abstract_keywords)
        has_concrete = any(ind in content.lower() for ind in concrete_indicators)

        if is_abstract and not has_concrete:
            risk_factors.append('Abstract documentation without concrete examples')

        # Factor 4: Score-based claims without measurement
        score_pattern = r'\d+%|\d+pp|\d+x'
        has_scores = re.search(score_pattern, content)
        measurement_indicators = ['measured', 'validated', 'test', 'benchmark', 'metric']
        has_measurement = any(ind in content.lower() for ind in measurement_indicators)

        if has_scores and not has_measurement:
            risk_factors.append('Quantitative claims without measurement evidence')

        # Calculate risk level
        risk_count = len(risk_factors)

        if risk_count == 0:
            risk_level = 'NONE'
            gate_decision = 'ALLOW'
        elif risk_count == 1:
            risk_level = 'LOW'
            gate_decision = 'WARNING'
        elif risk_count == 2:
            risk_level = 'MEDIUM'
            gate_decision = 'REQUIRE_TEST' if not has_test else 'WARNING'
        elif risk_count == 3:
            risk_level = 'HIGH'
            gate_decision = 'REQUIRE_TEST' if not has_test else 'WARNING'
        else:
            risk_level = 'CRITICAL'
            gate_decision = 'BLOCK' if not has_test else 'WARNING'

        return {
            'risk_level': risk_level,
            'reasons': risk_factors,
            'gate_decision': gate_decision,
            'doc_type': doc_type,
            'message': self._generate_message(gate_decision, risk_factors)
        }

    def _generate_message(self, decision: str, reasons: List[str]) -> str:
        """Generate user-facing message"""
        if decision == 'ALLOW':
            return 'Documentation has clear behavioral impact'
        elif decision == 'WARNING':
            return f"Warning: {', '.join(reasons)}"
        elif decision == 'REQUIRE_TEST':
            return f"BEHAVIORAL TEST REQUIRED: {', '.join(reasons)}"
        elif decision == 'BLOCK':
            return f"BLOCKED - Critical decoration risk: {', '.join(reasons)}"

    def generate_behavioral_test_template(self, doc_type: str, content: str) -> str:
        """Generate template for behavioral test based on documentation type"""

        templates = {
            'pattern': """
Behavioral Test for Pattern:
1. SCENARIO: [Describe situation where pattern applies]
2. WITHOUT PATTERN: [What would happen/what would I do wrong]
3. WITH PATTERN: [What should happen/what should I do correctly]
4. VERIFICATION: [How to observe the difference - logs, metrics, user feedback]
5. FALSIFIABILITY: [What evidence would prove this pattern doesn't work]
""",
            'rule': """
Behavioral Test for Rule:
1. TRIGGER: [When does this rule apply]
2. VIOLATION: [What would a violation look like - specific example]
3. DETECTION: [How to detect violation - automated check or manual observation]
4. CONSEQUENCE: [What harm occurs from violation]
5. PREVENTION: [What mechanism prevents violation]
""",
            'protocol': """
Behavioral Test for Protocol:
1. INPUTS: [What starts this protocol]
2. STEPS: [List concrete steps that would be different without protocol]
3. OUTPUTS: [What result indicates protocol was followed]
4. VERIFICATION: [How to verify protocol was executed correctly]
5. FAILURE MODE: [What goes wrong when protocol is skipped]
""",
            'system': """
Behavioral Test for System:
1. FUNCTIONALITY: [What does this system DO (verbs, not nouns)]
2. INPUTS/OUTPUTS: [What goes in, what comes out]
3. SUCCESS CRITERIA: [How do you know it's working]
4. FAILURE DETECTION: [How do you know when it's broken]
5. ABLATION TEST: [What breaks when you remove this system]
""",
            'skill': """
Behavioral Test for Skill:
1. INVOCATION: [When/how is skill called]
2. EXECUTION: [What steps does skill perform]
3. OUTPUT: [What does skill produce]
4. SUCCESS: [How to verify skill worked correctly]
5. USAGE METRICS: [How often is skill used, what's the success rate]
"""
        }

        return templates.get(doc_type, templates['pattern'])

    def log_documentation_event(self,
                               file_path: str,
                               content: str,
                               behavioral_test: str,
                               risk_assessment: Dict):
        """Log documentation creation/update with risk assessment"""

        event = {
            'timestamp': datetime.now().isoformat(),
            'file_path': file_path,
            'doc_type': risk_assessment.get('doc_type'),
            'risk_level': risk_assessment['risk_level'],
            'gate_decision': risk_assessment['gate_decision'],
            'risk_factors': risk_assessment['reasons'],
            'behavioral_test': behavioral_test,
            'has_test': bool(behavioral_test and len(behavioral_test.strip()) > 10),
            'verification_due': (datetime.now() + timedelta(days=21)).isoformat(),  # 3 sessions (~7 days each)
            'verified': False
        }

        # Append to log
        with open(self.state_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event) + '\n')

    def load_unverified_tests(self) -> List[Dict]:
        """Load all behavioral tests that need verification"""
        if not self.state_file.exists():
            return []

        unverified = []
        with open(self.state_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    event = json.loads(line)
                    if not event.get('verified', False):
                        unverified.append(event)
                except json.JSONDecodeError:
                    continue

        return unverified

    def check_overdue_verifications(self) -> List[Dict]:
        """Check for behavioral tests that are overdue for verification"""
        unverified = self.load_unverified_tests()
        now = datetime.now()

        overdue = []
        for test in unverified:
            due_date = datetime.fromisoformat(test['verification_due'])
            if now > due_date:
                overdue.append(test)

        return overdue

    def mark_verified(self, file_path: str, verification_result: str):
        """Mark a behavioral test as verified"""
        if not self.state_file.exists():
            return

        # Read all events
        events = []
        with open(self.state_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

        # Update matching event
        for event in events:
            if event['file_path'] == file_path and not event.get('verified', False):
                event['verified'] = True
                event['verified_at'] = datetime.now().isoformat()
                event['verification_result'] = verification_result
                break

        # Rewrite file
        with open(self.state_file, 'w', encoding='utf-8') as f:
            for event in events:
                f.write(json.dumps(event) + '\n')

    def generate_report(self) -> str:
        """Generate decoration risk tracking report"""
        report = []
        report.append("="*80)
        report.append("DECORATION RISK TRACKING")
        report.append("="*80)

        if not self.state_file.exists():
            report.append("\nNo documentation events logged yet")
            return "\n".join(report)

        # Load all events
        events = []
        with open(self.state_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

        if not events:
            report.append("\nNo documentation events logged yet")
            return "\n".join(report)

        # Statistics
        total = len(events)
        with_tests = sum(1 for e in events if e['has_test'])
        verified = sum(1 for e in events if e.get('verified', False))

        report.append(f"\nTOTAL DOCUMENTATION EVENTS: {total}")
        report.append(f"  With Behavioral Tests: {with_tests} ({with_tests/total*100:.0f}%)")
        report.append(f"  Verified: {verified} ({verified/total*100:.0f}%)")
        report.append(f"  Unverified: {total - verified}")

        # Risk distribution
        risk_levels = {}
        for event in events:
            level = event['risk_level']
            risk_levels[level] = risk_levels.get(level, 0) + 1

        report.append("\nRISK LEVEL DISTRIBUTION:")
        for level in ['NONE', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL']:
            count = risk_levels.get(level, 0)
            if count > 0:
                report.append(f"  {level}: {count}")

        # Overdue verifications
        overdue = self.check_overdue_verifications()
        if overdue:
            report.append(f"\nOVERDUE VERIFICATIONS: {len(overdue)}")
            for test in overdue[:5]:  # Show first 5
                report.append(f"  - {test['file_path']}")
                report.append(f"    Due: {test['verification_due'][:10]}")

        # Recent high-risk events
        high_risk = [e for e in events if e['risk_level'] in ['HIGH', 'CRITICAL']]
        if high_risk:
            report.append(f"\nHIGH-RISK DOCUMENTATION: {len(high_risk)}")
            for event in high_risk[-3:]:  # Show last 3
                report.append(f"  - {event['file_path']}")
                report.append(f"    Risk: {event['risk_level']}")
                report.append(f"    Factors: {', '.join(event['risk_factors'])}")

        return "\n".join(report)


if __name__ == "__main__":
    gate = DecorationRiskGate()

    print("DECORATION RISK GATE - TESTING")
    print("="*80)

    # Test 1: High-stakes rule without behavioral test
    test_content_1 = """
# ZERO TOLERANCE RULE

**NEVER move ANY ClickUp task to "done" status.**

This is MANDATORY for all agents.
"""

    print("\nTest 1: High-stakes rule without behavioral test")
    result = gate.detect_decoration_risk(
        file_path="test-rule.md",
        content=test_content_1,
        behavioral_test=None
    )
    print(f"  Risk: {result['risk_level']}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Message: {result['message']}")

    # Test 2: Same rule WITH behavioral test
    behavioral_test = """
Behavioral Test:
1. TRIGGER: When completing any task implementation
2. VIOLATION: Status moved to "done" instead of "testing"
3. DETECTION: ClickUp API webhook + status_guard.py
4. CONSEQUENCE: User loses QA oversight, bugs slip to production
5. PREVENTION: API-level block in clickup_status_guard.py
"""

    print("\nTest 2: Same rule WITH behavioral test")
    result = gate.detect_decoration_risk(
        file_path="test-rule.md",
        content=test_content_1,
        behavioral_test=behavioral_test
    )
    print(f"  Risk: {result['risk_level']}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Message: {result['message']}")

    # Test 3: Abstract architecture without concrete examples
    test_content_3 = """
# 3-Ring Architecture

Ring 1 handles resources, Ring 2 handles confidence, Ring 3 handles emergence.

This is a revolutionary framework for AGI consciousness.
"""

    print("\nTest 3: Abstract architecture")
    result = gate.detect_decoration_risk(
        file_path="architecture.md",
        content=test_content_3,
        behavioral_test=None
    )
    print(f"  Risk: {result['risk_level']}")
    print(f"  Decision: {result['gate_decision']}")
    print(f"  Factors: {result['reasons']}")

    # Generate template
    print("\n" + "="*80)
    print("BEHAVIORAL TEST TEMPLATE")
    print("="*80)
    template = gate.generate_behavioral_test_template('rule', test_content_1)
    print(template)

    print("\n" + "="*80)
    print("DECORATION RISK GATE: OPERATIONAL")
    print("="*80)
