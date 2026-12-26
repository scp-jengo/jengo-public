#!/usr/bin/env python3
"""
AGI Runtime Manager
Created: 2026-03-21
Purpose: Main entry point to run the AGI autonomously
Usage: python agi-runtime.py [--mode continuous|once|demo]
"""

import sys
import time
import signal
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
import json

# Jengo-native path resolution
import os
JENGO_ROOT = os.environ.get("JENGO_ROOT", r"<jengo-root>")
STATE_DIR = os.path.join(JENGO_ROOT, "jengo-identity-private", "state")

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Import AGI systems
from agentidentity.core.autonomous_goal_executor import get_goal_executor
from agentidentity.core.integrated_drive_coordinator import get_coordinator
from agentidentity.dream.dream_consolidation_scheduler import get_scheduler
from agentidentity.monitoring.skill_execution_monitor import get_skill_monitor
from agentidentity.infrastructure.orchestrator import get_orchestrator


class AGIRuntime:
    """
    AGI Runtime Manager

    Runs the complete AGI autonomous loop:
    1. Drive systems generate goals
    2. Goal executor runs safe goals
    3. Sensorimotor loops learn from outcomes
    4. Dream consolidation every 6 hours
    5. Meta-learning optimizes strategies
    """

    def __init__(self):
        self.running = False
        self.status_file = Path(STATE_DIR) / "runtime-status.json"

        # Initialize core systems
        print("[AGI] Initializing AGI Runtime...")
        self.executor = get_goal_executor()
        self.coordinator = get_coordinator()
        self.scheduler = get_scheduler()
        self.monitor = get_skill_monitor()
        self.orchestrator = get_orchestrator()

        # Runtime statistics
        self.stats = {
            'start_time': None,
            'total_cycles': 0,
            'total_goals_executed': 0,
            'total_value_created': 0,
            'last_consolidation': None,
            'uptime_seconds': 0
        }

        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)

        print("[OK] AGI Runtime initialized")

    def start(self, mode: str = 'continuous'):
        """
        Start the AGI runtime

        Args:
            mode: 'continuous' (run forever), 'once' (single cycle), 'demo' (10 cycles)
        """
        self.running = True
        self.stats['start_time'] = datetime.now().isoformat() + 'Z'

        print(f"\n[START] Starting AGI Runtime (mode: {mode})\n")
        print("=" * 60)
        print("JENGO AGI - Autonomous General Intelligence")
        print("=" * 60)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Mode: {mode.upper()}")
        print("=" * 60)
        print()

        # Save initial status
        self._save_status('running')

        try:
            if mode == 'once':
                self._run_single_cycle()
            elif mode == 'demo':
                self._run_demo(cycles=10)
            else:  # continuous
                self._run_continuous()

        except KeyboardInterrupt:
            print("\n[WARN] Received shutdown signal...")
            self._shutdown()
        except Exception as e:
            print(f"\n❌ Runtime error: {e}")
            self._save_status('error', str(e))
            raise

    def _run_single_cycle(self):
        """Run a single autonomous cycle"""
        print("[STATS] Running single autonomous cycle...\n")

        result = self._execute_cycle()
        self._display_cycle_results(result)

        self._save_status('completed')
        print("\n[OK] Single cycle complete")

    def _run_demo(self, cycles: int = 10):
        """Run demo with limited cycles"""
        print(f"[STATS] Running {cycles} autonomous cycles (demo mode)...\n")

        for i in range(cycles):
            if not self.running:
                break

            print(f"\n--- Cycle {i+1}/{cycles} ---")
            result = self._execute_cycle()
            self._display_cycle_results(result, compact=True)

            # Short pause between cycles (demo mode)
            time.sleep(2)

        self._save_status('completed')
        print(f"\n[OK] Demo complete ({cycles} cycles)")

    def _run_continuous(self):
        """Run continuously until stopped"""
        print("♾️  Running continuous autonomous loop...")
        print("   (Press Ctrl+C to stop gracefully)\n")

        cycle_interval = 300  # 5 minutes between cycles (configurable)
        consolidation_interval = 21600  # 6 hours

        last_consolidation = time.time()

        while self.running:
            cycle_start = time.time()

            # Execute autonomous cycle
            result = self._execute_cycle()
            self._display_cycle_results(result, compact=True)

            # Check if time for dream consolidation
            time_since_consolidation = time.time() - last_consolidation

            if time_since_consolidation >= consolidation_interval:
                print("\n💤 Triggering dream consolidation...")
                self._run_consolidation()
                last_consolidation = time.time()
                self.stats['last_consolidation'] = datetime.now().isoformat() + 'Z'

            # Update uptime
            self.stats['uptime_seconds'] = time.time() - datetime.fromisoformat(
                self.stats['start_time'].replace('Z', '')
            ).timestamp()

            # Save status
            self._save_status('running')

            # Wait until next cycle
            elapsed = time.time() - cycle_start
            sleep_time = max(0, cycle_interval - elapsed)

            if sleep_time > 0 and self.running:
                print(f"\n⏸️  Sleeping {sleep_time:.0f}s until next cycle...")
                time.sleep(sleep_time)

    def _execute_cycle(self) -> Dict:
        """Execute one autonomous goal cycle"""
        self.stats['total_cycles'] += 1

        # Run autonomous goal execution
        result = self.executor.run_autonomous_cycle(
            max_goals=5,
            max_time=60  # 1 minute max per cycle
        )

        # Update statistics
        self.stats['total_goals_executed'] += result['goals_attempted']
        self.stats['total_value_created'] += result['value_created']

        return result

    def _run_consolidation(self):
        """Run dream consolidation"""
        try:
            consolidation_result = self.scheduler.run_scheduled_consolidation()

            if consolidation_result['status'] == 'success':
                print(f"   [OK] Consolidated {consolidation_result.get('patterns_consolidated', 0)} patterns")
            else:
                print(f"   ⏭️  Consolidation skipped (too soon)")

        except Exception as e:
            print(f"   ❌ Consolidation error: {e}")

    def _display_cycle_results(self, result: Dict, compact: bool = False):
        """Display cycle execution results"""
        if compact:
            # Compact display for continuous mode
            status_icon = "[OK]" if result['goals_succeeded'] > 0 else "[WARN]"
            print(f"{status_icon} Goals: {result['goals_attempted']} attempted, "
                  f"{result['goals_succeeded']} succeeded, "
                  f"{result['goals_failed']} failed | "
                  f"Value: {result['value_created']:.0f}x | "
                  f"Time: {result['total_time']:.1f}s")
        else:
            # Detailed display for single/demo mode
            print("Results:")
            print(f"  Goals attempted: {result['goals_attempted']}")
            print(f"  [OK] Succeeded: {result['goals_succeeded']}")
            print(f"  ❌ Failed: {result['goals_failed']}")
            print(f"  💎 Value created: {result['value_created']:.0f}x")
            print(f"  [TIME]  Time: {result['total_time']:.1f}s")

            if result['goals_attempted'] > 0:
                success_rate = (result['goals_succeeded'] / result['goals_attempted']) * 100
                print(f"  [STATS] Success rate: {success_rate:.0f}%")

    def _save_status(self, status: str, error: str = None):
        """Save runtime status to disk"""
        status_data = {
            'status': status,
            'timestamp': datetime.now().isoformat() + 'Z',
            'statistics': self.stats,
            'error': error
        }

        with open(self.status_file, 'w') as f:
            json.dump(status_data, f, indent=2)

    def _handle_shutdown(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print("\n[WARN] Shutdown signal received...")
        self._shutdown()

    def _shutdown(self):
        """Graceful shutdown"""
        self.running = False

        print("\n" + "=" * 60)
        print("AGI RUNTIME SHUTDOWN")
        print("=" * 60)

        # Display final statistics
        uptime_hours = self.stats['uptime_seconds'] / 3600

        print(f"\nRuntime Statistics:")
        print(f"  Total uptime: {uptime_hours:.2f} hours")
        print(f"  Total cycles: {self.stats['total_cycles']}")
        print(f"  Total goals executed: {self.stats['total_goals_executed']}")
        print(f"  Total value created: {self.stats['total_value_created']:.0f}x")

        if self.stats['total_cycles'] > 0:
            avg_goals = self.stats['total_goals_executed'] / self.stats['total_cycles']
            avg_value = self.stats['total_value_created'] / self.stats['total_cycles']
            print(f"\n  Average per cycle:")
            print(f"    Goals: {avg_goals:.1f}")
            print(f"    Value: {avg_value:.0f}x")

        print("\n" + "=" * 60)

        # Save final status
        self._save_status('stopped')

        print("\n[OK] AGI Runtime stopped gracefully\n")
        sys.exit(0)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='JENGO AGI Runtime Manager')
    parser.add_argument(
        '--mode',
        choices=['continuous', 'once', 'demo'],
        default='demo',
        help='Runtime mode: continuous (forever), once (single cycle), demo (10 cycles)'
    )

    args = parser.parse_args()

    # Create and start runtime
    runtime = AGIRuntime()
    runtime.start(mode=args.mode)


if __name__ == "__main__":
    main()
