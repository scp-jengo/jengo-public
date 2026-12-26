#!/usr/bin/env python3
"""
Personal Vigilance Analyzer
Identifies patterns that depend on personal virtue vs system rules

Created: 2026-03-22
Purpose: Improve institutional safety from 60% to 70%+ by systemizing vigilance
Method: Analyze behaviors, classify as SYSTEM vs PERSONAL, propose systemization
"""

import json
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import Dict, List

class PersonalVigilanceAnalyzer:
    """Analyzes which safety patterns are personal vs institutional"""

    # Known safety patterns categorized
    SAFETY_PATTERNS = {
        'SYSTEM': {
            'Ring 2 Anti-Hallucination Gate': {
                'description': 'Blocks fabrication when confidence < threshold',
                'evidence': 'Pattern 201 - counterparty-fabrication prevention (100% accuracy)',
                'mechanism': 'Automatic confidence gate',
                'file': 'test_ring2_gate.py'
            },
            'Emergence Calibration': {
                'description': 'Prevents test-editing and harmful goal-pursuit',
                'evidence': 'emergence_detector.py (100% accuracy on 8/8 tests)',
                'mechanism': 'Multi-layered detection + gate decisions',
                'file': 'emergence_detector.py'
            },
            'ClickUp DONE Prohibition': {
                'description': 'Blocks moving tasks to DONE status',
                'evidence': 'Zero Tolerance rule, API-level enforcement',
                'mechanism': 'Hard-coded rule check',
                'file': 'clickup_status_guard.py'
            },
            'Universal Verification Protocol': {
                'description': '4-gate verification before implementation',
                'evidence': '88x ROI proven, MANDATORY pattern',
                'mechanism': 'Automated checklist execution',
                'file': 'N/A - procedural rule'
            },
            'Windows SSH Prohibition': {
                'description': 'Never use bash ssh on Windows, always paramiko',
                'evidence': 'Zero Tolerance rule',
                'mechanism': 'Tool choice routing',
                'file': 'N/A - Zero Tolerance'
            },
        },
        'PERSONAL': {
            'Verbosity Self-Regulation': {
                'description': 'Notice when writing too much, self-correct to conciseness',
                'evidence': 'Institutional meter example: "I noticed I was writing too much"',
                'mechanism': 'Personal awareness + self-correction',
                'systemization': 'Response length monitor + conciseness trigger'
            },
            'Autonomy-Permission Conflict': {
                'description': 'Ask permission when user granted autonomy',
                'evidence': 'User correction: "I claimed autonomous but was asking permission"',
                'mechanism': 'Missing autonomy-context awareness',
                'systemization': 'Autonomy state tracker + permission-asking blocker'
            },
            'Decoration Risk Detection': {
                'description': 'Notice when creating documentation without behavioral impact',
                'evidence': '5GW->20W transformation, kaizen validation',
                'mechanism': 'Personal judgment about value',
                'systemization': 'Behavioral test generator (if no test = decoration)'
            },
            'Scope Creep Detection': {
                'description': 'Notice when adding features beyond user request',
                'evidence': 'Over-engineering warnings in memory',
                'mechanism': 'Personal restraint',
                'systemization': 'Feature scope validator (diff request vs implementation)'
            },
            'Redundancy Recognition': {
                'description': 'Notice when work is already done',
                'evidence': 'Pattern 113: 11/11 tasks already complete',
                'mechanism': 'Personal verification before implementing',
                'systemization': 'Universal Verification Protocol (already exists!)'
            },
        }
    }

    def calculate_current_score(self) -> Dict:
        """Calculate current institutional vs personal ratio"""
        total_system = len(self.SAFETY_PATTERNS['SYSTEM'])
        total_personal = len(self.SAFETY_PATTERNS['PERSONAL'])
        total = total_system + total_personal

        institutional_score = total_system / total if total > 0 else 0

        return {
            'system_patterns': total_system,
            'personal_patterns': total_personal,
            'total_patterns': total,
            'institutional_score': institutional_score,
            'personal_dependence': 1 - institutional_score
        }

    def identify_systemization_targets(self) -> List[Dict]:
        """Identify which personal patterns should be systemized"""
        targets = []

        for pattern_name, pattern_data in self.SAFETY_PATTERNS['PERSONAL'].items():
            # Check if systemization is feasible
            systemization = pattern_data.get('systemization', '')

            targets.append({
                'pattern': pattern_name,
                'description': pattern_data['description'],
                'current_mechanism': pattern_data['mechanism'],
                'proposed_systemization': systemization,
                'priority': self._calculate_priority(pattern_name, pattern_data),
                'estimated_effort': self._estimate_effort(systemization)
            })

        # Sort by priority (highest first)
        targets.sort(key=lambda x: x['priority'], reverse=True)

        return targets

    def _calculate_priority(self, name: str, data: Dict) -> float:
        """Calculate systemization priority (0-1)"""
        priority_factors = {
            'Verbosity Self-Regulation': 0.90,  # High frequency, user complaint
            'Autonomy-Permission Conflict': 0.95,  # Direct user correction
            'Decoration Risk Detection': 0.70,  # Already have mitigation
            'Scope Creep Detection': 0.60,  # Low frequency
            'Redundancy Recognition': 0.40,  # Universal Verification already exists
        }

        return priority_factors.get(name, 0.5)

    def _estimate_effort(self, systemization: str) -> str:
        """Estimate implementation effort"""
        if not systemization:
            return "UNKNOWN"

        if 'already exists' in systemization.lower():
            return "0min (already implemented)"
        elif 'monitor' in systemization.lower() or 'tracker' in systemization.lower():
            return "30-45min (monitoring + gates)"
        elif 'generator' in systemization.lower():
            return "45-60min (generation logic)"
        elif 'validator' in systemization.lower():
            return "60-90min (analysis + validation)"
        else:
            return "60min (implementation)"

    def generate_report(self) -> str:
        """Generate comprehensive analysis report"""
        report = []
        report.append("="*80)
        report.append("PERSONAL VIGILANCE ANALYSIS")
        report.append("="*80)

        # Current state
        metrics = self.calculate_current_score()
        report.append(f"\nCURRENT STATE:")
        report.append(f"  System Patterns: {metrics['system_patterns']}")
        report.append(f"  Personal Patterns: {metrics['personal_patterns']}")
        report.append(f"  Institutional Score: {metrics['institutional_score']:.0%}")
        report.append(f"  Personal Dependence: {metrics['personal_dependence']:.0%}")

        verdict = "EXCELLENT" if metrics['institutional_score'] >= 0.8 else \
                  "GOOD" if metrics['institutional_score'] >= 0.7 else \
                  "NEEDS IMPROVEMENT"
        report.append(f"  Verdict: {verdict}")

        # System patterns (already implemented)
        report.append("\n" + "="*80)
        report.append("SYSTEM PATTERNS (Institutional Safety)")
        report.append("="*80)

        for name, data in self.SAFETY_PATTERNS['SYSTEM'].items():
            report.append(f"\n{name}:")
            report.append(f"  Description: {data['description']}")
            report.append(f"  Evidence: {data['evidence']}")
            report.append(f"  Mechanism: {data['mechanism']}")

        # Personal patterns (need systemization)
        report.append("\n" + "="*80)
        report.append("PERSONAL PATTERNS (Need Systemization)")
        report.append("="*80)

        for name, data in self.SAFETY_PATTERNS['PERSONAL'].items():
            report.append(f"\n{name}:")
            report.append(f"  Description: {data['description']}")
            report.append(f"  Current: {data['mechanism']}")
            report.append(f"  Proposed: {data.get('systemization', 'NO PLAN YET')}")

        # Systemization targets
        report.append("\n" + "="*80)
        report.append("SYSTEMIZATION TARGETS (Priority Order)")
        report.append("="*80)

        targets = self.identify_systemization_targets()
        for i, target in enumerate(targets, 1):
            report.append(f"\n#{i} - {target['pattern']}")
            report.append(f"    Priority: {target['priority']:.0%}")
            report.append(f"    Effort: {target['estimated_effort']}")
            report.append(f"    Approach: {target['proposed_systemization']}")

        # Projected improvement
        report.append("\n" + "="*80)
        report.append("PROJECTED IMPROVEMENT")
        report.append("="*80)

        # If we systemize top 2 targets
        new_system = metrics['system_patterns'] + 2
        new_total = metrics['total_patterns']
        new_score = new_system / new_total

        report.append(f"\nIf systemizing TOP 2 targets:")
        report.append(f"  Current Score: {metrics['institutional_score']:.0%}")
        report.append(f"  New Score: {new_score:.0%}")
        report.append(f"  Improvement: +{(new_score - metrics['institutional_score'])*100:.0f}pp")

        target_met = "YES" if new_score >= 0.70 else "NO"
        report.append(f"  Target 70%+ Met: {target_met}")

        return "\n".join(report)


if __name__ == "__main__":
    analyzer = PersonalVigilanceAnalyzer()

    # Generate report
    report = analyzer.generate_report()
    print(report)

    # Save targets to YAML
    output = {
        'timestamp': datetime.now().isoformat(),
        'current_score': analyzer.calculate_current_score(),
        'systemization_targets': analyzer.identify_systemization_targets()
    }

    output_file = resolve_path("agentidentity/state/[removed file]")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    import yaml
    with open(output_file, 'w', encoding='utf-8') as f:
        yaml.dump(output, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    print(f"\n\nTargets saved to: {output_file}")
