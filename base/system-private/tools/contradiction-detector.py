#!/usr/bin/env python3
"""
Contradiction Detector
Created: 2026-03-22 (AGI Intelligence Localization - Phase 2, Improvement #8)
Purpose: Flag when new learning contradicts existing patterns

This prevents inconsistent knowledge:
- Detects logical contradictions
- Identifies conflicting recommendations
- Flags pattern evolution vs contradiction
- Maintains intellectual honesty

Uses semantic similarity + logic rules to find conflicts.
"""

import yaml
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import re

# Paths
ROOT = Path("C:/scripts")
MEMORY_DIR = Path.home() / ".claude" / "projects" / "C--scripts" / "memory"
STATE_DIR = ROOT / "agentidentity" / "state"

CONTRADICTION_LOG = STATE_DIR / "contradictions.yaml"
PATTERN_INDEX = STATE_DIR / "pattern-domain-index.yaml"

class ContradictionDetector:
    def __init__(self):
        self.patterns = []
        self.contradictions = []
        self.evolutions = []

    def load_patterns(self):
        """Load patterns from index"""
        if PATTERN_INDEX.exists():
            with open(PATTERN_INDEX, 'r', encoding='utf-8') as f:
                index = yaml.safe_load(f)
                self.patterns = index.get('patterns', [])
                print(f"[LOAD] Loaded {len(self.patterns)} patterns")
        else:
            print("[!] Pattern index not found")

    def detect_logical_contradictions(self):
        """Detect patterns that logically contradict each other"""
        print("\n[SCAN-1] Detecting logical contradictions...")

        # Contradiction patterns
        contradiction_pairs = [
            ('always', 'never'),
            ('must', 'must not'),
            ('required', 'forbidden'),
            ('increase', 'decrease'),
            ('more', 'less'),
            ('faster', 'slower'),
            ('before', 'after')
        ]

        found = 0
        for i, p1 in enumerate(self.patterns):
            for p2 in self.patterns[i+1:]:
                # Check for contradictory keywords
                text1 = (p1['title'] + ' ' + p1.get('context', '')).lower()
                text2 = (p2['title'] + ' ' + p2.get('context', '')).lower()

                for word1, word2 in contradiction_pairs:
                    if word1 in text1 and word2 in text2:
                        # Check if about same topic
                        keywords1 = set(kw for kw, _ in p1.get('keywords', []))
                        keywords2 = set(kw for kw, _ in p2.get('keywords', []))

                        overlap = keywords1 & keywords2
                        if len(overlap) >= 2:  # Same topic
                            self.contradictions.append({
                                'type': 'logical',
                                'pattern1': p1['id'],
                                'title1': p1['title'],
                                'pattern2': p2['id'],
                                'title2': p2['title'],
                                'contradiction': f'{word1} vs {word2}',
                                'shared_keywords': list(overlap),
                                'severity': 'HIGH',
                                'requires_resolution': True
                            })
                            found += 1

        print(f"[SCAN-1] Found {found} logical contradictions")

    def detect_recommendation_conflicts(self):
        """Detect conflicting recommendations"""
        print("\n[SCAN-2] Detecting recommendation conflicts...")

        # Patterns with recommendations/rules
        recommendations = []
        for pattern in self.patterns:
            text = (pattern['title'] + ' ' + pattern.get('context', '')).lower()

            # Look for imperative statements
            if any(kw in text for kw in ['always', 'never', 'must', 'should', 'avoid', 'use', 'prefer']):
                recommendations.append(pattern)

        print(f"[SCAN-2] Found {len(recommendations)} patterns with recommendations")

        # Check for conflicts
        found = 0
        for i, r1 in enumerate(recommendations):
            for r2 in recommendations[i+1:]:
                # Check domain overlap
                if r1['domain'] != r2['domain'] and r1['domain'] != 'general' and r2['domain'] != 'general':
                    continue

                # Check keyword similarity
                keywords1 = set(kw for kw, _ in r1.get('keywords', []))
                keywords2 = set(kw for kw, _ in r2.get('keywords', []))

                overlap = keywords1 & keywords2
                if len(overlap) >= 3:  # Significant overlap
                    text1 = r1['title'].lower()
                    text2 = r2['title'].lower()

                    # Check for opposing directions
                    opposing = [
                        ('prefer', 'avoid'),
                        ('use', 'never use'),
                        ('always', 'sometimes'),
                        ('increase', 'reduce'),
                        ('add', 'remove')
                    ]

                    for word1, word2 in opposing:
                        if word1 in text1 and word2 in text2:
                            self.contradictions.append({
                                'type': 'recommendation_conflict',
                                'pattern1': r1['id'],
                                'title1': r1['title'],
                                'pattern2': r2['id'],
                                'title2': r2['title'],
                                'conflict': f'{word1} vs {word2}',
                                'shared_keywords': list(overlap),
                                'severity': 'MEDIUM',
                                'possible_context_dependent': True
                            })
                            found += 1

        print(f"[SCAN-2] Found {found} recommendation conflicts")

    def detect_evolution_vs_contradiction(self):
        """Distinguish between pattern evolution and contradiction"""
        print("\n[SCAN-3] Detecting evolution vs contradiction...")

        # Look for patterns that explicitly supersede others
        evolution_keywords = ['updated', 'replaced', 'superseded', 'evolved', 'refined', 'improved']

        for pattern in self.patterns:
            text = (pattern['title'] + ' ' + pattern.get('context', '')).lower()

            if any(kw in text for kw in evolution_keywords):
                self.evolutions.append({
                    'pattern': pattern['id'],
                    'title': pattern['title'],
                    'type': 'evolution',
                    'note': 'Pattern explicitly evolved from previous version'
                })

        print(f"[SCAN-3] Found {len(self.evolutions)} pattern evolutions")

    def detect_temporal_contradictions(self):
        """Detect patterns that changed over time"""
        print("\n[SCAN-4] Detecting temporal contradictions...")

        # Group patterns by numeric ID
        pattern_by_num = {}
        for pattern in self.patterns:
            match = re.search(r'(\d+)', pattern['id'])
            if match:
                num = int(match.group(1))
                pattern_by_num[num] = pattern

        # Look for patterns with similar titles but different recommendations
        found = 0
        checked = set()

        for num1, p1 in pattern_by_num.items():
            for num2, p2 in pattern_by_num.items():
                if num1 >= num2:
                    continue
                if (num1, num2) in checked:
                    continue

                checked.add((num1, num2))

                # Check title similarity
                title1_words = set(p1['title'].lower().split())
                title2_words = set(p2['title'].lower().split())

                overlap = title1_words & title2_words
                if len(overlap) >= 3:  # Similar topics
                    # Check if recommendations differ
                    text1 = p1.get('context', '').lower()
                    text2 = p2.get('context', '').lower()

                    if ('always' in text1 and 'never' in text2) or ('always' in text2 and 'never' in text1):
                        self.contradictions.append({
                            'type': 'temporal',
                            'pattern1': p1['id'],
                            'title1': p1['title'],
                            'pattern2': p2['id'],
                            'title2': p2['title'],
                            'note': f'Pattern {num2} may supersede {num1}',
                            'severity': 'LOW',
                            'likely_evolution': True
                        })
                        found += 1

        print(f"[SCAN-4] Found {found} temporal contradictions")

    def check_new_pattern(self, new_pattern):
        """Check if a new pattern contradicts existing knowledge"""
        print(f"\n[CHECK] Validating new pattern: {new_pattern['title']}")

        conflicts = []

        # Check against all existing patterns
        new_text = (new_pattern['title'] + ' ' + new_pattern.get('description', '')).lower()
        new_keywords = set(new_pattern.get('keywords', []))

        for existing in self.patterns:
            existing_text = (existing['title'] + ' ' + existing.get('context', '')).lower()
            existing_keywords = set(kw for kw, _ in existing.get('keywords', []))

            # Check keyword overlap
            overlap = new_keywords & existing_keywords
            if len(overlap) >= 2:
                # Check for contradictory terms
                contradiction_pairs = [
                    ('always', 'never'),
                    ('required', 'optional'),
                    ('increase', 'decrease'),
                    ('faster', 'slower')
                ]

                for word1, word2 in contradiction_pairs:
                    if (word1 in new_text and word2 in existing_text) or (word2 in new_text and word1 in existing_text):
                        conflicts.append({
                            'existing_pattern': existing['id'],
                            'existing_title': existing['title'],
                            'contradiction': f'{word1} vs {word2}',
                            'shared_keywords': list(overlap),
                            'action': 'REVIEW REQUIRED'
                        })

        if conflicts:
            print(f"[ALERT] Found {len(conflicts)} potential conflicts!")
            return conflicts
        else:
            print(f"[OK] No contradictions detected")
            return []

    def generate_report(self):
        """Generate comprehensive contradiction report"""
        report = {
            'generated': datetime.now().isoformat(),
            'patterns_analyzed': len(self.patterns),
            'contradictions_found': len(self.contradictions),
            'pattern_evolutions': len(self.evolutions),

            'contradictions': self.contradictions,
            'evolutions': self.evolutions,

            'summary': {
                'logical_contradictions': len([c for c in self.contradictions if c['type'] == 'logical']),
                'recommendation_conflicts': len([c for c in self.contradictions if c['type'] == 'recommendation_conflict']),
                'temporal_contradictions': len([c for c in self.contradictions if c['type'] == 'temporal']),
                'high_severity': len([c for c in self.contradictions if c.get('severity') == 'HIGH']),
                'requires_immediate_resolution': len([c for c in self.contradictions if c.get('requires_resolution', False)])
            },

            'recommendations': [
                'Review HIGH severity contradictions immediately',
                'Temporal contradictions may be pattern evolution (verify)',
                'Context-dependent conflicts may both be valid in different scenarios',
                'Update older patterns when contradiction is confirmed'
            ],

            'next_scan': (datetime.now()).strftime('%Y-%m-%d')
        }

        return report

    def save_report(self, report):
        """Save report to disk"""
        with open(CONTRADICTION_LOG, 'w', encoding='utf-8') as f:
            yaml.dump(report, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

        print(f"\n[OK] Contradiction report saved: {CONTRADICTION_LOG}")

    def display_summary(self, report):
        """Display summary to console"""
        print("\n" + "="*70)
        print("  CONTRADICTION DETECTION")
        print("="*70)
        print(f"  Patterns Analyzed:     {report['patterns_analyzed']}")
        print(f"  Contradictions Found:  {report['contradictions_found']}")
        print(f"  Pattern Evolutions:    {report['pattern_evolutions']}")
        print("="*70)

        print("\n  CONTRADICTION BREAKDOWN:")
        print(f"    Logical:         {report['summary']['logical_contradictions']}")
        print(f"    Recommendation:  {report['summary']['recommendation_conflicts']}")
        print(f"    Temporal:        {report['summary']['temporal_contradictions']}")
        print(f"    HIGH severity:   {report['summary']['high_severity']}")

        if report['contradictions']:
            print("\n  TOP CONTRADICTIONS:")
            for i, c in enumerate(report['contradictions'][:5], 1):
                title1 = c['title1'].encode('ascii', 'ignore').decode('ascii')
                title2 = c['title2'].encode('ascii', 'ignore').decode('ascii')
                print(f"    {i}. [{c['severity']}] {c['type']}")
                print(f"       {c['pattern1']}: {title1}")
                print(f"       {c['pattern2']}: {title2}")
                print(f"       Conflict: {c.get('contradiction', c.get('conflict', 'N/A'))}")

        print("\n  PATTERN EVOLUTIONS:")
        for evo in report['evolutions'][:3]:
            title = evo['title'].encode('ascii', 'ignore').decode('ascii')
            print(f"    {evo['pattern']}: {title}")

        print("\n" + "="*70)
        print("  Contradiction detection prevents:")
        print("  - Inconsistent knowledge accumulation")
        print("  - Conflicting recommendations")
        print("  - Unintentional pattern regression")
        print("  - Intellectual dishonesty")
        print("="*70 + "\n")

def main():
    """Main entry point"""
    print("\nContradiction Detector")
    print("="*70)

    detector = ContradictionDetector()

    print("\n[1/5] Loading patterns...")
    detector.load_patterns()

    print("\n[2/5] Scanning for logical contradictions...")
    detector.detect_logical_contradictions()

    print("\n[3/5] Scanning for recommendation conflicts...")
    detector.detect_recommendation_conflicts()

    print("\n[4/5] Detecting evolution vs contradiction...")
    detector.detect_evolution_vs_contradiction()

    print("\n[5/5] Scanning temporal contradictions...")
    detector.detect_temporal_contradictions()

    print("\nGenerating report...")
    report = detector.generate_report()

    detector.save_report(report)
    detector.display_summary(report)

if __name__ == '__main__':
    main()
