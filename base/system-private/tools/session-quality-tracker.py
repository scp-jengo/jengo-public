#!/usr/bin/env python3
"""
Session Quality Tracker - Autonomous Session Performance Monitoring

Tracks session quality metrics to validate continuous improvement:
- Tasks completed vs. rework needed
- Quality ratings over time
- User corrections (target: zero)
- Token efficiency
- Learning pattern detection

Detects quality degradation and alerts before performance drops.

Created: 2026-03-22
Author: Jengo (Autonomous System Builder)
Part of: Continuous Optimization & Kaizen Integration
"""

import yaml
import statistics
from pathlib import Path
from datetime import datetime

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import Dict, List

METRICS_FILE = resolve_path("agentidentity/state/scp-behavioral-metrics.yaml")
QUALITY_HISTORY = resolve_path("_machine/session-quality-history.yaml")

class SessionQualityTracker:
    def __init__(self):
        self.metrics = self.load_metrics()
        self.history = self.load_history()

    def load_metrics(self) -> dict:
        """Load current session metrics"""
        if not METRICS_FILE.exists():
            return {}
        with open(METRICS_FILE, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    def load_history(self) -> dict:
        """Load historical quality data"""
        if not QUALITY_HISTORY.exists():
            return {'sessions': [], 'trends': {}, 'alerts': []}
        with open(QUALITY_HISTORY, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {'sessions': [], 'trends': {}, 'alerts': []}

    def extract_current_quality(self) -> dict:
        """Extract quality metrics from current session"""
        current = self.metrics.get('current_session', {})
        outcomes = current.get('outcomes', {})
        ring2 = current.get('ring2_metrics', {})
        tokens = current.get('tokens', {})

        return {
            'session_id': current.get('session_id', 'unknown'),
            'timestamp': current.get('started', str(datetime.now())),
            'tasks_completed': outcomes.get('tasks_completed', 0),
            'tasks_rework_needed': outcomes.get('tasks_rework_needed', 0),
            'tasks_abandoned': outcomes.get('tasks_abandoned', 0),
            'files_created': outcomes.get('files_created', 0),
            'files_updated': outcomes.get('files_updated', 0),
            'files_deleted': outcomes.get('files_deleted', 0),
            'user_corrections': ring2.get('user_corrections_needed', 0),
            'quality_rating': tokens.get('quality_rating', 0),
            'uncertainty_flags': ring2.get('uncertainty_flags', 0),
            'hallucinations_prevented': ring2.get('hallucinations_prevented', 0)
        }

    def compute_quality_score(self, session: dict) -> float:
        """Compute overall quality score (0-100)"""
        # Components (weighted)
        completion_rate = (session['tasks_completed'] / max(session['tasks_completed'] + session['tasks_rework_needed'] + session['tasks_abandoned'], 1)) * 30
        no_rework_bonus = 20 if session['tasks_rework_needed'] == 0 else 0
        no_corrections_bonus = 20 if session['user_corrections'] == 0 else 0
        quality_rating_score = (session['quality_rating'] / 10) * 20  # Normalize to 20 points
        anti_hallucination_score = 10 if session['hallucinations_prevented'] > 0 else 5

        total = completion_rate + no_rework_bonus + no_corrections_bonus + quality_rating_score + anti_hallucination_score
        return round(min(total, 100), 1)

    def detect_trends(self) -> dict:
        """Detect quality trends"""
        if len(self.history['sessions']) < 3:
            return {'status': 'INSUFFICIENT_DATA'}

        recent_5 = self.history['sessions'][-5:]
        scores = [self.compute_quality_score(s) for s in recent_5]

        # Compute trend
        if len(scores) >= 3:
            slope = self._compute_slope(scores)
            trend = 'IMPROVING' if slope > 0.5 else 'DECLINING' if slope < -0.5 else 'STABLE'
        else:
            slope = 0
            trend = 'UNKNOWN'

        # Statistics
        avg_score = round(statistics.mean(scores), 1)
        std_dev = round(statistics.stdev(scores), 1) if len(scores) > 1 else 0

        # User corrections trend (target: zero)
        corrections = [s['user_corrections'] for s in recent_5]
        zero_corrections_rate = sum(1 for c in corrections if c == 0) / len(corrections)

        # Rework trend
        rework = [s['tasks_rework_needed'] for s in recent_5]
        avg_rework = round(statistics.mean(rework), 2)

        return {
            'status': trend,
            'slope': round(slope, 2),
            'avg_quality_score': avg_score,
            'std_dev': std_dev,
            'zero_corrections_rate': round(zero_corrections_rate * 100, 1),
            'avg_rework_per_session': avg_rework,
            'sessions_analyzed': len(recent_5)
        }

    def _compute_slope(self, values: List[float]) -> float:
        """Compute linear regression slope"""
        n = len(values)
        x = list(range(n))
        x_mean = statistics.mean(x)
        y_mean = statistics.mean(values)

        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))

        return numerator / denominator if denominator != 0 else 0

    def check_alerts(self, current: dict, trends: dict) -> List[str]:
        """Check for quality alerts"""
        alerts = []

        # Quality score too low
        current_score = self.compute_quality_score(current)
        if current_score < 70:
            alerts.append(f"LOW_QUALITY: Score {current_score} < 70")

        # Quality declining
        if trends.get('status') == 'DECLINING' and trends.get('slope', 0) < -2:
            alerts.append(f"DECLINING_QUALITY: Slope {trends['slope']}")

        # User corrections (should be zero)
        if current['user_corrections'] > 0:
            alerts.append(f"USER_CORRECTIONS: {current['user_corrections']} corrections (target: 0)")

        # High rework rate
        if current['tasks_rework_needed'] > current['tasks_completed'] * 0.3:
            alerts.append(f"HIGH_REWORK: {current['tasks_rework_needed']}/{current['tasks_completed']} tasks")

        # No hallucination prevention (Ring 2 should be active)
        if current['uncertainty_flags'] == 0 and current['tasks_completed'] > 3:
            alerts.append("NO_UNCERTAINTY_FLAGS: Ring 2 may not be active")

        return alerts

    def save_current_session(self):
        """Save current session to history"""
        current = self.extract_current_quality()

        # Add to history
        if 'sessions' not in self.history:
            self.history['sessions'] = []

        self.history['sessions'].append(current)

        # Update trends
        trends = self.detect_trends()
        self.history['trends'] = trends
        self.history['trends']['last_updated'] = str(datetime.now())

        # Check alerts
        alerts = self.check_alerts(current, trends)
        if alerts:
            self.history['alerts'] = self.history.get('alerts', [])
            self.history['alerts'].extend([{
                'timestamp': str(datetime.now()),
                'session_id': current['session_id'],
                'alerts': alerts
            }])

        # Save
        with open(QUALITY_HISTORY, 'w', encoding='utf-8') as f:
            yaml.dump(self.history, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    def print_report(self):
        """Print quality analysis report"""
        current = self.extract_current_quality()
        trends = self.detect_trends()
        current_score = self.compute_quality_score(current)
        alerts = self.check_alerts(current, trends)

        print("=" * 70)
        print("  SESSION QUALITY ANALYSIS - Continuous Improvement Validation")
        print("=" * 70)
        print()

        # Current Session
        print("CURRENT SESSION:")
        print(f"  ID: {current['session_id']}")
        print(f"  Quality Score: {current_score}/100")
        print(f"  Tasks: {current['tasks_completed']} completed, {current['tasks_rework_needed']} rework, {current['tasks_abandoned']} abandoned")
        print(f"  Files: {current['files_created']} created, {current['files_updated']} updated, {current['files_deleted']} deleted")
        print(f"  User Corrections: {current['user_corrections']} (target: 0)")
        print(f"  Quality Rating: {current['quality_rating']}/10")
        print(f"  Uncertainty Flags: {current['uncertainty_flags']}")
        print(f"  Hallucinations Prevented: {current['hallucinations_prevented']}")
        print()

        # Trends
        if trends.get('status') != 'INSUFFICIENT_DATA':
            print("QUALITY TRENDS (Last 5 Sessions):")
            print(f"  Status: {trends['status']}")
            print(f"  Slope: {trends['slope']}")
            print(f"  Avg Quality Score: {trends['avg_quality_score']}/100")
            print(f"  Std Dev: {trends['std_dev']}")
            print(f"  Zero Corrections Rate: {trends['zero_corrections_rate']}%")
            print(f"  Avg Rework/Session: {trends['avg_rework_per_session']}")
            print()

        # Alerts
        if alerts:
            print("QUALITY ALERTS:")
            for alert in alerts:
                print(f"  [!] {alert}")
            print()
        else:
            print("QUALITY ALERTS:")
            print("  [OK] No alerts - quality is excellent")
            print()

        # Historical Stats
        if len(self.history['sessions']) > 0:
            all_scores = [self.compute_quality_score(s) for s in self.history['sessions']]
            print("HISTORICAL STATISTICS:")
            print(f"  Total Sessions: {len(self.history['sessions'])}")
            print(f"  Best Score: {max(all_scores)}/100")
            print(f"  Worst Score: {min(all_scores)}/100")
            print(f"  Overall Average: {round(statistics.mean(all_scores), 1)}/100")
            print()

        print("=" * 70)
        print(f"History saved to: {QUALITY_HISTORY}")
        print("=" * 70)

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Session Quality Tracker')
    parser.add_argument('--save', action='store_true', help='Save current session to history')
    parser.add_argument('--report', action='store_true', help='Print analysis report')
    args = parser.parse_args()

    tracker = SessionQualityTracker()

    if args.save:
        tracker.save_current_session()
        print("[OK] Current session saved to history")
        print()

    if args.report or not args.save:
        tracker.print_report()

if __name__ == '__main__':
    main()
