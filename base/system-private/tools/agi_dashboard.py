#!/usr/bin/env python3
"""
AGI Status Dashboard
Created: 2026-03-21
Purpose: Real-time monitoring of AGI autonomous activity
Usage: python agi-dashboard.py [--refresh-interval 5]
"""

import sys
import time
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import json

# Jengo-native path resolution
JENGO_ROOT = os.environ.get("JENGO_ROOT", r"<jengo-root>")
STATE_DIR = os.path.join(JENGO_ROOT, "jengo-identity-private", "state")

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from agentidentity.core.integrated_drive_coordinator import get_coordinator
from agentidentity.monitoring.skill_execution_monitor import get_skill_monitor
from agentidentity.learning.prediction_error_tracker import get_prediction_tracker


class AGIDashboard:
    """
    Real-time AGI Status Dashboard

    Displays:
    - Runtime status (running/stopped)
    - Current autonomous goals
    - Recent executions
    - Drive system statistics
    - Skill usage statistics
    - Prediction accuracy
    - System health
    """

    def __init__(self):
        self.status_file = Path(STATE_DIR) / "runtime-status.json"
        self.execution_log = Path(STATE_DIR) / "autonomous-executions.jsonl"

        # Initialize systems
        self.coordinator = get_coordinator()
        self.skill_monitor = get_skill_monitor()
        self.prediction_tracker = get_prediction_tracker()

    def run(self, refresh_interval: int = 5):
        """
        Run dashboard with auto-refresh

        Args:
            refresh_interval: Seconds between refreshes
        """
        print("🖥️  AGI Status Dashboard")
        print("   Press Ctrl+C to exit\n")

        try:
            while True:
                self._clear_screen()
                self._display_dashboard()
                time.sleep(refresh_interval)

        except KeyboardInterrupt:
            print("\n\n[BYE] Dashboard closed")
            sys.exit(0)

    def display_once(self):
        """Display dashboard once (no auto-refresh)"""
        self._display_dashboard()

    def _display_dashboard(self):
        """Render the dashboard"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        print("=" * 80)
        print(f"{'JENGO AGI - AUTONOMOUS STATUS DASHBOARD':^80}")
        print("=" * 80)
        print(f"Updated: {timestamp}\n")

        # Section 1: Runtime Status
        self._display_runtime_status()

        # Section 2: Drive Systems
        self._display_drive_systems()

        # Section 3: Recent Activity
        self._display_recent_activity()

        # Section 4: System Metrics
        self._display_system_metrics()

        print("=" * 80)

    def _display_runtime_status(self):
        """Display runtime status"""
        print("[STATS] RUNTIME STATUS")
        print("-" * 80)

        if self.status_file.exists():
            with open(self.status_file, 'r') as f:
                status = json.load(f)

            runtime_status = status.get('status', 'unknown')
            stats = status.get('statistics', {})

            # Status indicator
            if runtime_status == 'running':
                status_icon = "[RUNNING]"
            elif runtime_status == 'stopped':
                status_icon = "[STOPPED]"
            else:
                status_icon = "🟡"

            print(f"Status: {status_icon} {runtime_status.upper()}")

            if stats.get('start_time'):
                print(f"Started: {stats['start_time']}")

            if stats.get('uptime_seconds', 0) > 0:
                uptime_hours = stats['uptime_seconds'] / 3600
                print(f"Uptime: {uptime_hours:.2f} hours")

            print(f"Total Cycles: {stats.get('total_cycles', 0)}")
            print(f"Goals Executed: {stats.get('total_goals_executed', 0)}")
            print(f"Value Created: {stats.get('total_value_created', 0):.0f}x")

            if stats.get('last_consolidation'):
                print(f"Last Consolidation: {stats['last_consolidation']}")

        else:
            print("Status: [STOPPED] NOT RUNNING")
            print("(Runtime status file not found)")

        print()

    def _display_drive_systems(self):
        """Display drive system statistics"""
        print("[GOALS] DRIVE SYSTEMS")
        print("-" * 80)

        # Get statistics from coordinator
        drive_stats = self.coordinator.get_drive_statistics()

        # Display each drive
        drives = ['survival', 'contribution', 'mastery', 'curiosity']
        drive_weights = {
            'survival': 40,
            'contribution': 30,
            'mastery': 20,
            'curiosity': 10
        }

        for drive in drives:
            weight = drive_weights[drive]
            stats = drive_stats.get(drive, {})

            # Drive-specific metrics
            if drive == 'survival':
                threats = stats.get('threats_detected', 0)
                print(f"  🛡️  Survival (priority: {weight}) - Threats: {threats}")

            elif drive == 'contribution':
                opportunities = stats.get('total_opportunities', 0)
                shared = stats.get('patterns_shared', 0)
                print(f"  🤝 Contribution (priority: {weight}) - Opportunities: {opportunities}, Shared: {shared}")

            elif drive == 'mastery':
                patterns = stats.get('total_patterns', 0)
                mastered = stats.get('mastered', 0)
                mastery_pct = stats.get('mastery_percentage', 0)
                print(f"  📚 Mastery (priority: {weight}) - Patterns: {patterns}, Mastered: {mastered} ({mastery_pct:.0f}%)")

            elif drive == 'curiosity':
                gaps = stats.get('total_gaps', 0)
                explored = stats.get('gaps_explored', 0)
                print(f"  🔍 Curiosity (priority: {weight}) - Knowledge gaps: {gaps}, Explored: {explored}")

        print()

    def _display_recent_activity(self):
        """Display recent autonomous activity"""
        print("[CYCLE] RECENT ACTIVITY (Last 10 executions)")
        print("-" * 80)

        if not self.execution_log.exists():
            print("  No activity recorded yet")
            print()
            return

        # Load recent executions
        recent = []

        with open(self.execution_log, 'r') as f:
            for line in f:
                recent.append(json.loads(line))

        # Show last 10
        recent = recent[-10:]

        if not recent:
            print("  No activity recorded yet")
        else:
            for execution in recent:
                timestamp = execution.get('timestamp', 'unknown')
                goal_type = execution.get('goal_type', 'unknown')
                status = execution.get('status', 'unknown')
                drive = execution.get('drive', 'unknown')

                # Status icon
                if status == 'success':
                    status_icon = "[OK]"
                elif status == 'failure':
                    status_icon = "❌"
                elif status == 'timeout':
                    status_icon = "[TIME]"
                else:
                    status_icon = "[WARN]"

                # Compact display
                time_str = timestamp.split('T')[1][:8] if 'T' in timestamp else timestamp
                print(f"  {time_str} {status_icon} [{drive}] {goal_type}")

        print()

    def _display_system_metrics(self):
        """Display system-level metrics"""
        print("📈 SYSTEM METRICS")
        print("-" * 80)

        # Skill usage statistics
        skill_report = self.skill_monitor.generate_usage_report()

        print(f"Skills:")
        print(f"  Total: {skill_report['total_skills']}")
        print(f"  Active: {skill_report['active_skills']} (used in last 7 days)")
        print(f"  Dormant: {skill_report['dormant_skills']} (7-30 days)")
        print(f"  Zombie: {skill_report['zombie_skills']} (>30 days)")
        print(f"  Dead: {skill_report['dead_skills']} (never used)")

        # Top skills
        if skill_report['top_skills_by_usage']:
            top_skill = skill_report['top_skills_by_usage'][0]
            print(f"  Most used: {top_skill['skill_name']} ({top_skill['total_executions']} times)")

        # Prediction accuracy
        prediction_stats = self.prediction_tracker.get_retrospective_statistics()

        if prediction_stats['total_retrospectives'] > 0:
            print(f"\nPredictions:")
            print(f"  Total: {prediction_stats['total_retrospectives']}")
            print(f"  Success rate: {prediction_stats['success_rate']:.0%}")

        print()

    def _clear_screen(self):
        """Clear terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='JENGO AGI Status Dashboard')
    parser.add_argument(
        '--refresh-interval',
        type=int,
        default=5,
        help='Seconds between dashboard refreshes (default: 5)'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Display once and exit (no auto-refresh)'
    )

    args = parser.parse_args()

    dashboard = AGIDashboard()

    if args.once:
        dashboard.display_once()
    else:
        dashboard.run(refresh_interval=args.refresh_interval)


if __name__ == "__main__":
    main()
