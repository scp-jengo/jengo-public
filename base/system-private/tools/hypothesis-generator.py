#!/usr/bin/env python3
"""
Hypothesis Generator - Scientific Method for Unknowns

Generates testable hypotheses about ANY unknowns in the system.
Applies scientific method: observe → hypothesize → test → validate.
"""

import yaml
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from collections import defaultdict

STATE_DIR = resolve_path("agentidentity/state")
HYPOTHESIS_LOG = STATE_DIR / "hypotheses-generated.yaml"

def identify_unknowns_from_system():
    """
    Scan system state to identify unknowns and uncertainties.
    """
    unknowns = []

    # Check for patterns with low confidence
    patterns_file = STATE_DIR / "pattern-domain-index.yaml"
    if patterns_file.exists():
        with open(patterns_file, 'r', encoding='utf-8') as f:
            patterns_data = yaml.safe_load(f)

        patterns = patterns_data.get('patterns', [])
        for pattern in patterns[:50]:  # Sample first 50
            # Hypothetical: if patterns had confidence scores
            # Here we detect unknowns about pattern effectiveness
            unknowns.append({
                'category': 'pattern_effectiveness',
                'unknown': f"Does pattern '{pattern.get('title', 'Unknown')}' actually improve outcomes?",
                'why_unknown': 'Pattern exists but effectiveness not measured',
                'testable': True
            })

    # Check for skills without usage data
    skills_evolution = STATE_DIR / "skills-evolution.yaml"
    if not skills_evolution.exists():
        unknowns.append({
            'category': 'skill_reliability',
            'unknown': 'Which skills have high failure rates?',
            'why_unknown': 'No usage tracking data exists',
            'testable': True
        })

    # Check for learning gaps
    learning_optimization = STATE_DIR / "learning-efficiency-optimization.yaml"
    if learning_optimization.exists():
        with open(learning_optimization, 'r', encoding='utf-8') as f:
            learning_data = yaml.safe_load(f)

        gaps = learning_data.get('gaps', [])
        for gap in gaps:
            unknowns.append({
                'category': 'learning_process',
                'unknown': f"Will fixing '{gap['gap']}' improve learning velocity?",
                'why_unknown': gap.get('description', 'Gap identified but solution not tested'),
                'testable': True
            })

    # System-level unknowns
    system_unknowns = [
        {
            'category': 'intelligence_ratio',
            'unknown': 'Will 30% internal intelligence ratio enable novel problem solving?',
            'why_unknown': 'Target achieved (96%+) but not validated on novel problems',
            'testable': True
        },
        {
            'category': 'compounding_learning',
            'unknown': 'Do consolidated principles compound faster than individual learnings?',
            'why_unknown': 'Consolidation implemented but growth rate not measured',
            'testable': True
        },
        {
            'category': 'cross_domain_transfer',
            'unknown': 'Does structural similarity >80% predict successful transfer?',
            'why_unknown': 'Analogy engine finds similarities but transfer success not tracked',
            'testable': True
        }
    ]

    unknowns.extend(system_unknowns)

    return unknowns[:10]  # Top 10 most important

def generate_hypothesis(unknown):
    """
    Generate testable hypothesis from an unknown.
    """
    # Hypothesis format: "If X, then Y, because Z"

    if unknown['category'] == 'intelligence_ratio':
        hypothesis = {
            'hypothesis': 'IF internal intelligence ratio >= 30%, THEN I can solve problems outside training distribution',
            'null_hypothesis': 'Internal ratio does not predict novel problem solving ability',
            'independent_variable': 'Internal intelligence ratio (%)',
            'dependent_variable': 'Success rate on novel problems',
            'confounds': ['Problem difficulty', 'Available patterns', 'Domain familiarity'],
            'testability': 'HIGH'
        }

    elif unknown['category'] == 'compounding_learning':
        hypothesis = {
            'hypothesis': 'IF learnings are consolidated across sessions, THEN learning velocity increases exponentially',
            'null_hypothesis': 'Consolidation has no effect on learning velocity',
            'independent_variable': 'Consolidation status (yes/no)',
            'dependent_variable': 'Learnings per session (slope over time)',
            'confounds': ['Session complexity', 'Task types', 'Attention/focus'],
            'testability': 'MEDIUM'
        }

    elif unknown['category'] == 'cross_domain_transfer':
        hypothesis = {
            'hypothesis': 'IF structural similarity > 80%, THEN cross-domain transfer succeeds > 90% of time',
            'null_hypothesis': 'Similarity score does not predict transfer success',
            'independent_variable': 'Structural similarity score (0-100)',
            'dependent_variable': 'Transfer success rate (%)',
            'confounds': ['Domain complexity', 'Solution specificity', 'Context differences'],
            'testability': 'HIGH'
        }

    else:
        # Generic hypothesis generation
        hypothesis = {
            'hypothesis': f"IF we address {unknown['unknown']}, THEN system performance improves",
            'null_hypothesis': f"Addressing {unknown['unknown']} has no effect",
            'independent_variable': 'Intervention status',
            'dependent_variable': 'System performance metric',
            'confounds': ['Time', 'Other changes', 'External factors'],
            'testability': 'MEDIUM'
        }

    # Add experimental design
    hypothesis['experimental_design'] = design_experiment(hypothesis)

    return hypothesis

def design_experiment(hypothesis):
    """
    Design experimental protocol to test hypothesis.
    """
    if hypothesis['testability'] == 'HIGH':
        return {
            'method': 'Controlled A/B testing',
            'sample_size': 'N=20+ trials per condition',
            'controls': f"Control for: {', '.join(hypothesis['confounds'])}",
            'duration': '4 weeks minimum',
            'success_criteria': 'p < 0.05, effect size > 0.3',
            'data_collection': f"Track {hypothesis['dependent_variable']} before/after intervention"
        }

    elif hypothesis['testability'] == 'MEDIUM':
        return {
            'method': 'Time-series analysis',
            'sample_size': 'N=30+ data points',
            'controls': f"Measure baseline for: {hypothesis['confounds'][0]}",
            'duration': '8 weeks minimum',
            'success_criteria': 'Significant trend change (slope test)',
            'data_collection': f"Continuous tracking of {hypothesis['dependent_variable']}"
        }

    else:
        return {
            'method': 'Observational study',
            'sample_size': 'N=50+ observations',
            'controls': 'Qualitative assessment of confounds',
            'duration': '12 weeks',
            'success_criteria': 'Consistent pattern observed',
            'data_collection': f"Regular measurement of {hypothesis['dependent_variable']}"
        }

def generate_hypothesis_report():
    """
    Generate comprehensive hypothesis generation report.
    """
    print("HYPOTHESIS GENERATOR - Scientific Method")
    print("=" * 70)

    # Identify unknowns
    unknowns = identify_unknowns_from_system()
    print(f"\nUnknowns identified: {len(unknowns)}")

    print("\nUNKNOWNS TO INVESTIGATE:")
    for i, unknown in enumerate(unknowns[:5], 1):
        print(f"\n  {i}. [{unknown['category']}] {unknown['unknown']}")
        print(f"     Why unknown: {unknown['why_unknown']}")
        print(f"     Testable: {'Yes' if unknown['testable'] else 'No'}")

    # Generate hypotheses
    print("\n" + "=" * 70)
    print("GENERATED HYPOTHESES:")

    hypotheses = []
    testable_unknowns = [u for u in unknowns if u['testable']][:3]

    for i, unknown in enumerate(testable_unknowns, 1):
        hypothesis = generate_hypothesis(unknown)
        hypothesis['unknown'] = unknown['unknown']
        hypothesis['category'] = unknown['category']
        hypotheses.append(hypothesis)

        print(f"\n  Hypothesis #{i}:")
        print(f"    Category: {unknown['category']}")
        print(f"    H1: {hypothesis['hypothesis']}")
        print(f"    H0: {hypothesis['null_hypothesis']}")
        print(f"    IV: {hypothesis['independent_variable']}")
        print(f"    DV: {hypothesis['dependent_variable']}")
        print(f"    Testability: {hypothesis['testability']}")

        design = hypothesis['experimental_design']
        print(f"    Experimental design:")
        print(f"      Method: {design['method']}")
        print(f"      Duration: {design['duration']}")
        print(f"      Success: {design['success_criteria']}")

    # Save hypotheses
    report_data = {
        'generated': datetime.now().isoformat(),
        'unknowns_identified': len(unknowns),
        'hypotheses_generated': len(hypotheses),
        'hypotheses': hypotheses
    }

    with open(HYPOTHESIS_LOG, 'w', encoding='utf-8') as f:
        yaml.dump(report_data, f, default_flow_style=False)

    print(f"\n[VALIDATION] Hypotheses generated - scientific method enabled")

    return report_data

if __name__ == '__main__':
    generate_hypothesis_report()
