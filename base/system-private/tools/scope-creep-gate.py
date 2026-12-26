#!/usr/bin/env python3
"""
Scope Creep Gate
Prevents adding features beyond user request

Created: 2026-03-23
Purpose: Systemize "Scope Creep Detection" personal vigilance pattern
Method: Diff user request vs implementation scope, flag unrequested additions
Status: Institutional Safety Gap #2 improvement (70% -> 85%+)

Core Insight (from over-engineering warnings):
- Avoid over-engineering. Only make changes that are directly requested or clearly necessary
- A bug fix doesn't need surrounding code cleaned up
- A simple feature doesn't need extra configurability
- Don't add features, refactor code, or make "improvements" beyond what was asked
"""

import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Optional

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from difflib import SequenceMatcher

class ScopeCreepGate:
    """Detects and prevents adding features beyond user request"""

    # Keywords indicating feature additions
    FEATURE_INDICATORS = {
        'addition': [
            'also add', 'also implement', 'additionally', 'furthermore',
            'plus', 'extra', 'bonus', 'and while', 'might as well',
            'let me also', 'i will also', 'i\'ll also add'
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
            state_file = resolve_path("agentidentity/state/scope-creep-tracking.jsonl")

        self.state_file = state_file
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

    def extract_requested_features(self, user_request: str) -> Set[str]:
        """Extract explicit features from user request"""
        features = set()

        # Look for imperative verbs (commands)
        imperative_pattern = r'\b(add|create|implement|build|fix|update|remove|delete|change|modify|refactor|improve|optimize|test|deploy|setup|configure)\s+([^\.\n]+)'
        matches = re.findall(imperative_pattern, user_request, re.IGNORECASE)

        for verb, feature in matches:
            features.add(f"{verb.lower()} {feature.strip()}")

        # Look for explicit requests
        explicit_pattern = r'(please|can you|could you|need to|want to|would like to|should)\s+([^\.\n]+)'
        matches = re.findall(explicit_pattern, user_request, re.IGNORECASE)

        for _, feature in matches:
            features.add(feature.strip())

        return features

    def extract_implemented_features(self, implementation_plan: str) -> Set[str]:
        """Extract features from implementation plan/commit messages"""
        features = set()

        # Look for "I will" / "I'm going to" statements
        intention_pattern = r'(i will|i\'m going to|i\'ll|going to|will)\s+([^\.\n]+)'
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

    def generate_report(self) -> str:
        """Generate scope creep tracking report"""
        report = []
        report.append("="*80)
        report.append("SCOPE CREEP TRACKING")
        report.append("="*80)

        if not self.state_file.exists():
            report.append("\nNo scope events logged yet")
            return "\n".join(report)

        # Load events
        events = []
        with open(self.state_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

        if not events:
            report.append("\nNo scope events logged yet")
            return "\n".join(report)

        # Statistics
        total = len(events)
        avg_match = sum(e['scope_match'] for e in events) / total
        with_creep = sum(1 for e in events if e['unrequested_count'] > 0)

        report.append(f"\nTOTAL IMPLEMENTATIONS: {total}")
        report.append(f"  Average Scope Match: {avg_match:.1%}")
        report.append(f"  With Scope Creep: {with_creep} ({with_creep/total*100:.0f}%)")
        report.append(f"  Clean Implementations: {total - with_creep} ({(total-with_creep)/total*100:.0f}%)")

        # Risk distribution
        risk_counts = {}
        for event in events:
            level = event['risk_level']
            risk_counts[level] = risk_counts.get(level, 0) + 1

        report.append("\nRISK LEVEL DISTRIBUTION:")
        for level in ['NONE', 'LOW', 'MEDIUM', 'HIGH']:
            count = risk_counts.get(level, 0)
            if count > 0:
                report.append(f"  {level}: {count}")

        # Most common unrequested features
        all_unrequested = []
        for event in events:
            all_unrequested.extend(event['unrequested'])

        if all_unrequested:
            from collections import Counter
            top_unrequested = Counter(all_unrequested).most_common(5)

            report.append("\nMOST COMMON UNREQUESTED FEATURES:")
            for feature, count in top_unrequested:
                report.append(f"  - {feature} ({count} times)")

        return "\n".join(report)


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
