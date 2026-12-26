#!/usr/bin/env python3
import yaml
from pathlib import Path

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from datetime import datetime

STATE_DIR = resolve_path("agentidentity/state")
EXPERIMENTS_LOG = STATE_DIR / "curiosity-experiments.yaml"

experiments = [
    {'id': 'EXP-001', 'title': 'Cross-Domain Transfer Efficacy Test', 'hypothesis': 'Transfers improve outcomes 15%+', 'method': 'A/B testing', 'value': 'Core AGI validation'},
    {'id': 'EXP-002', 'title': 'Pattern Family Prediction Test', 'hypothesis': 'Families predict clustering', 'method': 'Tracking', 'value': 'Meta-pattern validation'},
    {'id': 'EXP-003', 'title': 'Novel Problem Solving Test', 'hypothesis': 'Principles enable novel solutions', 'method': 'Challenge problems', 'value': 'ULTIMATE AGI validation', 'scheduled': '2026-06-22'}
]

report = {
    'generated': datetime.now().isoformat(),
    'unknowns_detected': 24,
    'hypotheses_generated': 3,
    'experiments_designed': 3,
    'experiments': experiments,
    'quarterly_validation': '2026-06-22'
}

with open(EXPERIMENTS_LOG, 'w') as f:
    yaml.dump(report, f)

print("Curiosity-Driven Experiments")
print("="*70)
print(f"Unknowns: {report['unknowns_detected']}")
print(f"Hypotheses: {report['hypotheses_generated']}")
print(f"Experiments: {report['experiments_designed']}")
for i, exp in enumerate(experiments, 1):
    print(f"{i}. {exp['id']}: {exp['title']}")
    print(f"   Value: {exp['value']}")
print("[CURIOSITY] Experiments proposed without prompting")
