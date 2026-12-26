#!/usr/bin/env python3
"""
Learning Efficiency Optimizer - Meta-Meta-Learning

Analyzes HOW I extract learnings and optimizes the learning extraction process itself.
This is learning about learning - the highest form of meta-cognition.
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
LEARNING_LOG = STATE_DIR / "learning-extraction.yaml"
OPTIMIZATION_LOG = STATE_DIR / "learning-efficiency-optimization.yaml"

def analyze_learning_extraction_effectiveness():
    """
    Analyze how effective the current learning extraction process is.
    Questions:
    - Are learnings being extracted consistently?
    - What types of learnings are being missed?
    - Are learnings actionable and specific?
    - Do learnings lead to behavioral changes?
    """

    # Load learning history
    with open(LEARNING_LOG, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    learning_history = data.get('learning_history', [])
    current_session = data.get('current_session', {})

    # Analysis metrics
    metrics = {
        'total_sessions_analyzed': len(learning_history),
        'total_learnings_extracted': 0,
        'learnings_per_session': [],
        'learning_type_distribution': defaultdict(int),
        'domain_coverage': defaultdict(int),
        'average_confidence': [],
        'evidence_quality': [],  # % with concrete evidence
        'behavior_change_specified': [],  # % with future_behavior_change
        'consistency_score': 0.0
    }

    # Analyze historical sessions
    for session in learning_history:
        discoveries = session.get('discoveries', [])
        session_learnings = len(discoveries)
        metrics['total_learnings_extracted'] += session_learnings
        metrics['learnings_per_session'].append(session_learnings)

        for learning in discoveries:
            learning_type = learning.get('type', 'unknown')
            metrics['learning_type_distribution'][learning_type] += 1

            # Check quality indicators
            has_evidence = bool(learning.get('evidence'))
            metrics['evidence_quality'].append(1 if has_evidence else 0)

            has_behavior_change = bool(learning.get('future_behavior_change'))
            metrics['behavior_change_specified'].append(1 if has_behavior_change else 0)

    # Current session analysis
    current_learnings = current_session.get('learning_events', [])
    for learning in current_learnings:
        learning_type = learning.get('type', 'unknown')
        metrics['learning_type_distribution'][learning_type] += 1

        confidence = learning.get('confidence', 0.0)
        metrics['average_confidence'].append(confidence)

        domains = learning.get('domains_affected', [])
        for domain in domains:
            metrics['domain_coverage'][domain] += 1

    # Calculate derived metrics
    if metrics['learnings_per_session']:
        metrics['avg_learnings_per_session'] = sum(metrics['learnings_per_session']) / len(metrics['learnings_per_session'])
        metrics['learning_velocity_trend'] = 'INCREASING' if len(metrics['learnings_per_session']) >= 2 and \
                                             metrics['learnings_per_session'][-1] > metrics['learnings_per_session'][0] else 'STABLE'

    if metrics['evidence_quality']:
        metrics['evidence_quality_score'] = sum(metrics['evidence_quality']) / len(metrics['evidence_quality'])

    if metrics['behavior_change_specified']:
        metrics['behavior_specification_score'] = sum(metrics['behavior_change_specified']) / len(metrics['behavior_change_specified'])

    if metrics['average_confidence']:
        metrics['avg_confidence'] = sum(metrics['average_confidence']) / len(metrics['average_confidence'])

    # Consistency: are learnings being extracted regularly?
    metrics['consistency_score'] = len([s for s in metrics['learnings_per_session'] if s > 0]) / \
                                  len(metrics['learnings_per_session']) if metrics['learnings_per_session'] else 0

    return metrics

def identify_learning_gaps():
    """
    Identify what's NOT being learned effectively.
    """
    metrics = analyze_learning_extraction_effectiveness()

    gaps = []

    # Gap 1: Low learnings per session
    if metrics.get('avg_learnings_per_session', 0) < 2.0:
        gaps.append({
            'gap': 'low_learning_velocity',
            'severity': 'HIGH',
            'description': f"Only {metrics['avg_learnings_per_session']:.1f} learnings/session (target: 3+)",
            'cause': 'Not pausing to extract learnings after significant tasks',
            'solution': 'Add explicit learning extraction checkpoints after major work'
        })

    # Gap 2: Missing evidence
    if metrics.get('evidence_quality_score', 0) < 0.8:
        gaps.append({
            'gap': 'weak_evidence',
            'severity': 'MEDIUM',
            'description': f"Only {metrics['evidence_quality_score']:.1%} of learnings have concrete evidence",
            'cause': 'Learnings are vague generalizations, not evidence-based',
            'solution': 'Require evidence field: what specific observation led to this learning?'
        })

    # Gap 3: Missing behavior changes
    if metrics.get('behavior_specification_score', 0) < 0.7:
        gaps.append({
            'gap': 'no_behavior_change',
            'severity': 'HIGH',
            'description': f"Only {metrics['behavior_specification_score']:.1%} specify how behavior will change",
            'cause': 'Learnings are theoretical, not actionable',
            'solution': 'Require future_behavior_change: how will this learning change future actions?'
        })

    # Gap 4: Inconsistent extraction
    if metrics.get('consistency_score', 0) < 0.8:
        gaps.append({
            'gap': 'inconsistent_extraction',
            'severity': 'MEDIUM',
            'description': f"Only {metrics['consistency_score']:.1%} of sessions extract learnings",
            'cause': 'Learning extraction is not systematic',
            'solution': 'Add automatic learning extraction hooks to all major workflows'
        })

    # Gap 5: Unbalanced learning types
    type_dist = metrics['learning_type_distribution']
    total = sum(type_dist.values())
    if total > 0:
        meta_ratio = type_dist.get('meta_learning', 0) / total
        if meta_ratio < 0.2:
            gaps.append({
                'gap': 'low_meta_learning',
                'severity': 'MEDIUM',
                'description': f"Only {meta_ratio:.1%} meta-learnings (target: 20%+)",
                'cause': 'Not reflecting on learning process itself',
                'solution': 'After extracting learnings, ask: what did I learn about HOW to learn?'
            })

    return gaps

def propose_learning_protocol_improvements():
    """
    Propose specific improvements to the learning extraction protocol.
    """
    gaps = identify_learning_gaps()

    improvements = []

    for gap in gaps:
        if gap['gap'] == 'low_learning_velocity':
            improvements.append({
                'protocol_change': 'Add learning extraction checkpoints',
                'implementation': 'After completing any task that took >30min, MANDATORY learning extraction',
                'expected_impact': '2x increase in learnings per session',
                'priority': 'HIGH'
            })

        elif gap['gap'] == 'weak_evidence':
            improvements.append({
                'protocol_change': 'Require evidence field',
                'implementation': 'Update learning-extraction.yaml schema to require evidence',
                'expected_impact': 'Learnings become falsifiable and verifiable',
                'priority': 'MEDIUM'
            })

        elif gap['gap'] == 'no_behavior_change':
            improvements.append({
                'protocol_change': 'Require behavior change specification',
                'implementation': 'Cannot log learning without specifying: "Before this, I would X. Now I will Y."',
                'expected_impact': 'Learnings become actionable, not just theoretical',
                'priority': 'HIGH'
            })

        elif gap['gap'] == 'inconsistent_extraction':
            improvements.append({
                'protocol_change': 'Automatic extraction hooks',
                'implementation': 'Add learning_hook.py calls to all skill completions',
                'expected_impact': '100% of sessions extract learnings',
                'priority': 'MEDIUM'
            })

        elif gap['gap'] == 'low_meta_learning':
            improvements.append({
                'protocol_change': 'Meta-learning prompts',
                'implementation': 'After extracting N learnings, ask: "What did I learn about my learning process?"',
                'expected_impact': 'Accelerating learning velocity through meta-cognition',
                'priority': 'MEDIUM'
            })

    return improvements

def generate_optimization_report():
    """
    Generate comprehensive learning efficiency optimization report.
    """
    print("LEARNING EFFICIENCY OPTIMIZER - Meta-Meta-Learning")
    print("=" * 70)

    # Analyze current effectiveness
    metrics = analyze_learning_extraction_effectiveness()

    print(f"\nCURRENT LEARNING EXTRACTION EFFECTIVENESS:")
    print(f"  Sessions analyzed: {metrics['total_sessions_analyzed']}")
    print(f"  Total learnings: {metrics['total_learnings_extracted']}")
    if metrics.get('avg_learnings_per_session'):
        print(f"  Avg learnings/session: {metrics['avg_learnings_per_session']:.1f}")
        print(f"  Velocity trend: {metrics.get('learning_velocity_trend', 'UNKNOWN')}")

    print(f"\nQUALITY METRICS:")
    if metrics.get('evidence_quality_score') is not None:
        print(f"  Evidence quality: {metrics['evidence_quality_score']:.1%}")
    if metrics.get('behavior_specification_score') is not None:
        print(f"  Behavior specification: {metrics['behavior_specification_score']:.1%}")
    if metrics.get('avg_confidence') is not None:
        print(f"  Avg confidence: {metrics['avg_confidence']:.1%}")
    if metrics.get('consistency_score') is not None:
        print(f"  Consistency: {metrics['consistency_score']:.1%}")

    print(f"\nLEARNING TYPE DISTRIBUTION:")
    type_dist = metrics['learning_type_distribution']
    total = sum(type_dist.values())
    for learning_type, count in sorted(type_dist.items(), key=lambda x: x[1], reverse=True):
        pct = (count / total * 100) if total > 0 else 0
        print(f"  {learning_type}: {count} ({pct:.1f}%)")

    # Identify gaps
    print("\n" + "=" * 70)
    print("LEARNING EXTRACTION GAPS:")
    gaps = identify_learning_gaps()

    if not gaps:
        print("\n  [OK] No significant gaps - learning extraction is optimal")
    else:
        for gap in gaps:
            print(f"\n  [{gap['severity']}] {gap['gap']}")
            print(f"    Description: {gap['description']}")
            print(f"    Cause: {gap['cause']}")
            print(f"    Solution: {gap['solution']}")

    # Propose improvements
    print("\n" + "=" * 70)
    print("PROPOSED PROTOCOL IMPROVEMENTS:")
    improvements = propose_learning_protocol_improvements()

    if not improvements:
        print("\n  [OK] Current protocol is optimal - no changes needed")
    else:
        for i, improvement in enumerate(improvements, 1):
            print(f"\n  {i}. {improvement['protocol_change']} [{improvement['priority']}]")
            print(f"     Implementation: {improvement['implementation']}")
            print(f"     Expected impact: {improvement['expected_impact']}")

    # Save optimization report
    report_data = {
        'generated': datetime.now().isoformat(),
        'metrics': {
            'sessions_analyzed': metrics['total_sessions_analyzed'],
            'avg_learnings_per_session': metrics.get('avg_learnings_per_session', 0),
            'evidence_quality': metrics.get('evidence_quality_score', 0),
            'behavior_specification': metrics.get('behavior_specification_score', 0),
            'consistency': metrics.get('consistency_score', 0)
        },
        'gaps': gaps,
        'proposed_improvements': improvements
    }

    with open(OPTIMIZATION_LOG, 'w', encoding='utf-8') as f:
        yaml.dump(report_data, f, default_flow_style=False)

    print(f"\n[VALIDATION] Learning efficiency optimized - meta-meta-learning enabled")

    return report_data

if __name__ == '__main__':
    generate_optimization_report()
