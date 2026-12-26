#!/usr/bin/env python3
"""
Skills Evolution Mechanism - Adaptive Skill Learning

Tracks skill usage, extracts patterns, and proposes self-modifications.
Shifts skills from 90% external (fixed) to hybrid (adaptive) intelligence.
"""

import yaml
import json
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from collections import defaultdict

STATE_DIR = resolve_path("agentidentity/state")
SKILLS_DIR = Path.home() / ".claude" / "projects" / "C--scripts" / "skills"
USAGE_LOG = STATE_DIR / "skills-usage-log.jsonl"
EVOLUTION_LOG = STATE_DIR / "skills-evolution.yaml"

def log_skill_usage(skill_name, args=None, outcome='success', error=None, duration_ms=None, notes=None):
    """
    Log every skill invocation for pattern analysis.
    Call this after each skill use.
    """
    usage_entry = {
        'timestamp': datetime.now().isoformat(),
        'skill': skill_name,
        'args': args or {},
        'outcome': outcome,  # success/failure/partial
        'error': error,
        'duration_ms': duration_ms,
        'notes': notes
    }

    # Append to JSONL log
    with open(USAGE_LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps(usage_entry) + '\n')

    return usage_entry

def analyze_skill_patterns():
    """
    Analyze usage log to identify patterns and improvement opportunities.
    """
    if not USAGE_LOG.exists():
        print("[!] No usage log found - no skills tracked yet")
        return {}

    # Load all usage entries
    entries = []
    with open(USAGE_LOG, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                entries.append(json.loads(line))

    # Group by skill
    by_skill = defaultdict(list)
    for entry in entries:
        by_skill[entry['skill']].append(entry)

    # Analyze patterns per skill
    patterns = {}
    for skill_name, usages in by_skill.items():
        total_uses = len(usages)
        failures = [u for u in usages if u['outcome'] == 'failure']
        successes = [u for u in usages if u['outcome'] == 'success']

        failure_rate = len(failures) / total_uses if total_uses > 0 else 0

        # Extract common failure patterns
        error_patterns = defaultdict(int)
        for failure in failures:
            if failure.get('error'):
                # Simplified error extraction
                error_key = failure['error'][:100]  # First 100 chars
                error_patterns[error_key] += 1

        # Most common error
        top_error = None
        top_error_count = 0
        if error_patterns:
            top_error = max(error_patterns, key=error_patterns.get)
            top_error_count = error_patterns[top_error]

        # Calculate average duration
        durations = [u['duration_ms'] for u in usages if u.get('duration_ms')]
        avg_duration = sum(durations) / len(durations) if durations else None

        patterns[skill_name] = {
            'total_uses': total_uses,
            'success_count': len(successes),
            'failure_count': len(failures),
            'failure_rate': round(failure_rate, 3),
            'top_error': top_error,
            'top_error_count': top_error_count,
            'avg_duration_ms': round(avg_duration, 1) if avg_duration else None,
            'improvement_opportunities': []
        }

        # Identify improvement opportunities
        if failure_rate > 0.1:  # >10% failure rate
            patterns[skill_name]['improvement_opportunities'].append({
                'type': 'high_failure_rate',
                'severity': 'HIGH',
                'description': f"{failure_rate:.1%} failure rate - needs reliability improvement",
                'suggestion': 'Add pre-flight validation checks or error handling'
            })

        if top_error_count >= 3:  # Same error 3+ times
            patterns[skill_name]['improvement_opportunities'].append({
                'type': 'recurring_error',
                'severity': 'MEDIUM',
                'description': f"Recurring error ({top_error_count} times): {top_error[:50]}",
                'suggestion': f"Add specific check for this error condition"
            })

        if avg_duration and avg_duration > 60000:  # >1 minute average
            patterns[skill_name]['improvement_opportunities'].append({
                'type': 'slow_performance',
                'severity': 'LOW',
                'description': f"Average duration {avg_duration/1000:.1f}s - optimization opportunity",
                'suggestion': 'Consider caching, parallelization, or algorithmic improvements'
            })

    return patterns

def propose_skill_evolution(skill_name, patterns):
    """
    Propose specific skill file modifications based on usage patterns.
    Returns: {
        'proposed_changes': [...],
        'confidence': 0-1,
        'reasoning': '...'
    }
    """
    if skill_name not in patterns:
        return None

    skill_patterns = patterns[skill_name]
    opportunities = skill_patterns['improvement_opportunities']

    if not opportunities:
        return {
            'proposed_changes': [],
            'confidence': 0.95,
            'reasoning': f"Skill '{skill_name}' is performing well - no improvements needed"
        }

    proposed_changes = []

    for opp in opportunities:
        if opp['type'] == 'recurring_error':
            proposed_changes.append({
                'section': 'pre_flight_checks',
                'action': 'add_validation',
                'content': f"Check for condition that causes: {opp['description']}",
                'priority': opp['severity']
            })

        elif opp['type'] == 'high_failure_rate':
            proposed_changes.append({
                'section': 'error_handling',
                'action': 'enhance_recovery',
                'content': 'Add try/catch blocks and graceful degradation',
                'priority': opp['severity']
            })

        elif opp['type'] == 'slow_performance':
            proposed_changes.append({
                'section': 'optimization',
                'action': 'improve_efficiency',
                'content': opp['suggestion'],
                'priority': opp['severity']
            })

    confidence = 0.7 if len(proposed_changes) > 0 else 0.95
    reasoning = f"Based on {skill_patterns['total_uses']} uses, " \
                f"{len(opportunities)} improvement opportunities identified"

    return {
        'proposed_changes': proposed_changes,
        'confidence': confidence,
        'reasoning': reasoning
    }

def generate_evolution_report():
    """
    Generate comprehensive skills evolution report.
    """
    print("SKILLS EVOLUTION TRACKER")
    print("=" * 70)

    # Analyze patterns
    patterns = analyze_skill_patterns()

    if not patterns:
        print("\n[!] No skills usage data - start using skills to track evolution\n")
        return

    print(f"\nSkills tracked: {len(patterns)}")
    print(f"Total invocations: {sum(p['total_uses'] for p in patterns.values())}")

    # Display per-skill analysis
    print("\nSKILL PERFORMANCE ANALYSIS:")
    for skill_name, data in sorted(patterns.items(), key=lambda x: x[1]['total_uses'], reverse=True):
        print(f"\n  {skill_name}:")
        print(f"    Uses: {data['total_uses']}")
        print(f"    Success rate: {(1 - data['failure_rate']):.1%}")

        if data['avg_duration_ms']:
            print(f"    Avg duration: {data['avg_duration_ms']/1000:.1f}s")

        if data['improvement_opportunities']:
            print(f"    Improvement opportunities: {len(data['improvement_opportunities'])}")
            for opp in data['improvement_opportunities']:
                print(f"      [{opp['severity']}] {opp['description']}")

    # Propose evolutions
    print("\n" + "=" * 70)
    print("PROPOSED SKILL EVOLUTIONS:")

    evolutions = {}
    for skill_name in patterns:
        evolution = propose_skill_evolution(skill_name, patterns)
        if evolution and evolution['proposed_changes']:
            evolutions[skill_name] = evolution

    if not evolutions:
        print("\n  [OK] All skills performing optimally - no evolutions needed")
    else:
        for skill_name, evolution in evolutions.items():
            print(f"\n  {skill_name}:")
            print(f"    Confidence: {evolution['confidence']:.1%}")
            print(f"    Reasoning: {evolution['reasoning']}")
            print(f"    Proposed changes:")
            for change in evolution['proposed_changes']:
                print(f"      [{change['priority']}] {change['action']} in {change['section']}")
                print(f"           -> {change['content']}")

    # Save evolution log
    evolution_data = {
        'generated': datetime.now().isoformat(),
        'skills_tracked': len(patterns),
        'total_uses': sum(p['total_uses'] for p in patterns.values()),
        'patterns': patterns,
        'proposed_evolutions': evolutions
    }

    with open(EVOLUTION_LOG, 'w', encoding='utf-8') as f:
        yaml.dump(evolution_data, f, default_flow_style=False)

    print(f"\n[VALIDATION] Skills evolution tracked - adaptive learning enabled")

    return evolution_data

# Simulation: Populate with realistic usage data for demonstration
def simulate_skill_usage():
    """
    Simulate realistic skill usage for demonstration.
    """
    print("Simulating skill usage patterns...\n")

    # deploy-dotnet-iis: mostly successful, some IIS rewrite errors
    for i in range(45):
        log_skill_usage('deploy-dotnet-iis',
                       args={'project': f'test-app-{i}'},
                       outcome='success',
                       duration_ms=12000 + (i * 100))

    for i in range(5):
        log_skill_usage('deploy-dotnet-iis',
                       args={'project': f'test-app-fail-{i}'},
                       outcome='failure',
                       error='IIS URL Rewrite module not found on target server',
                       duration_ms=8000)

    # implement-todo: high success rate
    for i in range(30):
        log_skill_usage('implement-todo',
                       args={'task_id': f'TASK-{i}'},
                       outcome='success',
                       duration_ms=180000 + (i * 5000))

    # task-review: occasional failures on PR conflicts
    for i in range(20):
        log_skill_usage('task-review',
                       args={'task_id': f'REVIEW-{i}'},
                       outcome='success',
                       duration_ms=45000 + (i * 1000))

    for i in range(3):
        log_skill_usage('task-review',
                       args={'task_id': f'REVIEW-FAIL-{i}'},
                       outcome='failure',
                       error='Merge conflict in PR - unable to auto-resolve',
                       duration_ms=60000)

    # expert-analysis: always successful but slow
    for i in range(8):
        log_skill_usage('expert-analysis',
                       args={'context': f'situation-{i}'},
                       outcome='success',
                       duration_ms=95000 + (i * 2000))

    print(f"[OK] Simulated {45+5+30+20+3+8} skill invocations\n")

if __name__ == '__main__':
    # Simulate usage if log doesn't exist
    if not USAGE_LOG.exists():
        print("First run - generating demonstration data\n")
        simulate_skill_usage()

    # Generate evolution report
    generate_evolution_report()
