#!/usr/bin/env python3
"""
Expert Performance Tracker
==========================

Tracks performance metrics for all experts/subsystems in the MoE architecture.
Enables data-driven routing decisions based on historical success rates.

EXPERTS TRACKED:
- Skills (beautiful-ui, deploy-dotnet-iis, expert-analysis, etc.)
- Rings (Ring 1: Resource, Ring 2: Confidence, Ring 3: Emergence)
- Subsystems (Hierarchical Search, Memory System, etc.)

METRICS:
- Total tasks executed
- Success/failure counts
- Success rate %
- Average duration
- Average quality score (0-10)
- Specialty breakdown (landing pages, deployments, etc.)

USAGE:
    python expert-performance-tracker.py --log-task beautiful-ui --success yes --duration 12.3 --quality 8.9
    python expert-performance-tracker.py --query beautiful-ui
    python expert-performance-tracker.py --summary
    python expert-performance-tracker.py --best-expert "deploy ASP.NET to IIS"

STATE FILE: agentidentity/state/expert-performance.yaml
"""

import argparse
import yaml
import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict

@dataclass
class SpecialtyMetrics:
    """Metrics for a specific specialty within an expert"""
    total: int = 0
    successful: int = 0
    failed: int = 0
    success_rate: float = 0.0
    avg_duration: float = 0.0
    avg_quality: float = 0.0

    def to_dict(self):
        return {
            'total': self.total,
            'successful': self.successful,
            'failed': self.failed,
            'success_rate': round(self.success_rate, 3),
            'avg_duration': round(self.avg_duration, 2),
            'avg_quality': round(self.avg_quality, 2)
        }

@dataclass
class ExpertMetrics:
    """Performance metrics for an expert"""
    name: str
    domain: List[str]
    total_tasks: int = 0
    successful: int = 0
    failed: int = 0
    success_rate: float = 0.0
    avg_duration: float = 0.0
    avg_quality_score: float = 0.0
    specialties: Dict[str, SpecialtyMetrics] = None
    last_updated: str = ""

    def __post_init__(self):
        if self.specialties is None:
            self.specialties = {}

    def to_dict(self):
        return {
            'domain': self.domain,
            'total_tasks': self.total_tasks,
            'successful': self.successful,
            'failed': self.failed,
            'success_rate': round(self.success_rate, 3),
            'avg_duration': round(self.avg_duration, 2),
            'avg_quality_score': round(self.avg_quality_score, 2),
            'specialties': {k: v.to_dict() for k, v in self.specialties.items()},
            'last_updated': self.last_updated
        }

class ExpertPerformanceTracker:
    """Track and analyze expert performance metrics"""

    def __init__(self, state_file: str = None):
        if state_file is None:
            # Default location
            script_dir = Path(__file__).parent.parent
            state_dir = script_dir / "state"
            state_dir.mkdir(exist_ok=True)
            state_file = state_dir / "expert-performance.yaml"

        self.state_file = Path(state_file)
        self.experts: Dict[str, ExpertMetrics] = {}
        self.load_state()

    def load_state(self):
        """Load expert metrics from YAML file"""
        if not self.state_file.exists():
            # Initialize with default experts
            self._initialize_default_experts()
            self.save_state()
            return

        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}

            # Convert to ExpertMetrics objects
            for name, metrics_dict in data.get('experts', {}).items():
                # Convert specialties
                specialties = {}
                for specialty_name, specialty_dict in metrics_dict.get('specialties', {}).items():
                    specialties[specialty_name] = SpecialtyMetrics(**specialty_dict)

                # Create ExpertMetrics
                metrics_dict['specialties'] = specialties
                self.experts[name] = ExpertMetrics(name=name, **metrics_dict)

        except Exception as e:
            print(f"Warning: Could not load state file: {e}")
            self._initialize_default_experts()

    def save_state(self):
        """Save expert metrics to YAML file"""
        data = {
            'experts': {name: expert.to_dict() for name, expert in self.experts.items()},
            'last_saved': datetime.now().isoformat()
        }

        with open(self.state_file, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, default_flow_style=False, allow_unicode=True)

    def _initialize_default_experts(self):
        """Initialize default expert definitions"""

        # Skills
        self.experts['beautiful-ui'] = ExpertMetrics(
            name='beautiful-ui',
            domain=['UI', 'frontend', 'design', 'landing page', 'dashboard', 'forms']
        )

        self.experts['deploy-dotnet-iis'] = ExpertMetrics(
            name='deploy-dotnet-iis',
            domain=['deployment', 'IIS', '.NET', 'production', 'ASP.NET']
        )

        self.experts['expert-analysis'] = ExpertMetrics(
            name='expert-analysis',
            domain=['strategy', 'analysis', 'complex decisions', 'mastermind']
        )

        self.experts['kaizen'] = ExpertMetrics(
            name='kaizen',
            domain=['continuous improvement', 'evolution', 'learning']
        )

        self.experts['implement-todo'] = ExpertMetrics(
            name='implement-todo',
            domain=['autonomous implementation', 'task execution', 'coding']
        )

        self.experts['integration-testing'] = ExpertMetrics(
            name='integration-testing',
            domain=['E2E testing', 'Playwright', 'browser automation', 'QA']
        )

        # Rings
        self.experts['ring-1-resource'] = ExpertMetrics(
            name='ring-1-resource',
            domain=['resource check', 'capability', 'fast thinking', 'pattern matching']
        )

        self.experts['ring-2-confidence'] = ExpertMetrics(
            name='ring-2-confidence',
            domain=['uncertainty', 'confidence', 'trust', 'verification', 'hallucination detection']
        )

        self.experts['ring-3-emergence'] = ExpertMetrics(
            name='ring-3-emergence',
            domain=['creativity', 'abstraction', 'novel solutions', 'design', 'strategic planning']
        )

        # Subsystems
        self.experts['hierarchical-search'] = ExpertMetrics(
            name='hierarchical-search',
            domain=['semantic search', 'TF-IDF', 'memory routing', 'pattern discovery']
        )

        self.experts['memory-system'] = ExpertMetrics(
            name='memory-system',
            domain=['knowledge storage', 'pattern library', 'experience tracking']
        )

    def log_task(self, expert_name: str, success: bool, duration: float,
                 quality: float, specialty: Optional[str] = None,
                 task_description: Optional[str] = None):
        """Log a completed task for an expert"""

        # Get or create expert
        if expert_name not in self.experts:
            print(f"Warning: Expert '{expert_name}' not found. Creating new entry.")
            self.experts[expert_name] = ExpertMetrics(
                name=expert_name,
                domain=[expert_name]
            )

        expert = self.experts[expert_name]

        # Update totals
        expert.total_tasks += 1
        if success:
            expert.successful += 1
        else:
            expert.failed += 1

        # Update success rate
        expert.success_rate = expert.successful / expert.total_tasks

        # Update avg duration (running average)
        expert.avg_duration = (
            (expert.avg_duration * (expert.total_tasks - 1) + duration) /
            expert.total_tasks
        )

        # Update avg quality (running average)
        expert.avg_quality_score = (
            (expert.avg_quality_score * (expert.total_tasks - 1) + quality) /
            expert.total_tasks
        )

        # Update specialty metrics if provided
        if specialty:
            if specialty not in expert.specialties:
                expert.specialties[specialty] = SpecialtyMetrics()

            spec = expert.specialties[specialty]
            spec.total += 1
            if success:
                spec.successful += 1
            else:
                spec.failed += 1

            spec.success_rate = spec.successful / spec.total
            spec.avg_duration = ((spec.avg_duration * (spec.total - 1) + duration) / spec.total)
            spec.avg_quality = ((spec.avg_quality * (spec.total - 1) + quality) / spec.total)

        # Update timestamp
        expert.last_updated = datetime.now().isoformat()

        # Save state
        self.save_state()

        print(f"[OK] Logged task for expert '{expert_name}'")
        print(f"     Success: {success}, Duration: {duration:.2f}min, Quality: {quality:.1f}/10")
        if specialty:
            print(f"     Specialty: {specialty}")

    def query_expert(self, expert_name: str) -> Optional[ExpertMetrics]:
        """Query performance metrics for an expert"""
        return self.experts.get(expert_name)

    def get_summary(self) -> Dict:
        """Get summary of all experts"""

        summary = {
            'total_experts': len(self.experts),
            'total_tasks_logged': sum(e.total_tasks for e in self.experts.values()),
            'avg_success_rate': sum(e.success_rate for e in self.experts.values()) / len(self.experts) if self.experts else 0,
            'experts_by_success_rate': sorted(
                [(e.name, e.success_rate, e.total_tasks) for e in self.experts.values()],
                key=lambda x: x[1],
                reverse=True
            )[:10],  # Top 10
            'experts_by_volume': sorted(
                [(e.name, e.total_tasks) for e in self.experts.values()],
                key=lambda x: x[1],
                reverse=True
            )[:10]  # Top 10
        }

        return summary

    def find_best_expert_for_task(self, task_description: str, top_k: int = 3) -> List[Tuple[str, float, str]]:
        """Find best expert for a task based on domain match and performance"""

        # Simple keyword matching for now
        # TODO: Integrate with TF-IDF semantic similarity

        task_lower = task_description.lower()
        scores = []

        for expert in self.experts.values():
            # Calculate domain match score
            match_score = 0.0
            for domain_keyword in expert.domain:
                if domain_keyword.lower() in task_lower:
                    match_score += 1.0

            if match_score == 0:
                continue  # No domain match

            # Normalize by domain size
            match_score = match_score / len(expert.domain)

            # Weight by performance
            if expert.total_tasks > 0:
                performance_score = expert.success_rate * 0.7 + (expert.avg_quality_score / 10.0) * 0.3
            else:
                performance_score = 0.5  # Neutral prior

            # Combined score
            combined_score = match_score * 0.6 + performance_score * 0.4

            scores.append((expert.name, combined_score, f"{expert.success_rate:.1%} success, {expert.total_tasks} tasks"))

        # Sort and return top-k
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    def print_expert_report(self, expert_name: str):
        """Print detailed report for an expert"""

        expert = self.query_expert(expert_name)
        if not expert:
            print(f"Expert '{expert_name}' not found")
            return

        print("=" * 60)
        print(f"EXPERT PERFORMANCE REPORT: {expert_name}")
        print("=" * 60)
        print(f"Domain: {', '.join(expert.domain)}")
        print(f"Total Tasks: {expert.total_tasks}")
        print(f"Successful: {expert.successful}")
        print(f"Failed: {expert.failed}")
        print(f"Success Rate: {expert.success_rate:.1%}")
        print(f"Avg Duration: {expert.avg_duration:.2f} minutes")
        print(f"Avg Quality Score: {expert.avg_quality_score:.1f}/10")
        print(f"Last Updated: {expert.last_updated}")

        if expert.specialties:
            print("\nSPECIALTIES:")
            print("-" * 40)
            for specialty_name, spec in sorted(expert.specialties.items(),
                                              key=lambda x: x[1].total,
                                              reverse=True):
                print(f"  {specialty_name}:")
                print(f"    - Tasks: {spec.total} ({spec.success_rate:.1%} success)")
                print(f"    - Avg Duration: {spec.avg_duration:.2f}min")
                print(f"    - Avg Quality: {spec.avg_quality:.1f}/10")

        print("=" * 60)

    def print_summary(self):
        """Print summary report"""

        summary = self.get_summary()

        print("=" * 60)
        print("EXPERT PERFORMANCE SUMMARY")
        print("=" * 60)
        print(f"Total Experts: {summary['total_experts']}")
        print(f"Total Tasks Logged: {summary['total_tasks_logged']}")
        print(f"Average Success Rate: {summary['avg_success_rate']:.1%}")

        print("\nTOP 10 EXPERTS BY SUCCESS RATE:")
        print("-" * 40)
        for name, success_rate, total_tasks in summary['experts_by_success_rate']:
            if total_tasks > 0:  # Only show experts with logged tasks
                print(f"  {name}: {success_rate:.1%} ({total_tasks} tasks)")

        print("\nTOP 10 EXPERTS BY VOLUME:")
        print("-" * 40)
        for name, total_tasks in summary['experts_by_volume']:
            if total_tasks > 0:
                expert = self.experts[name]
                print(f"  {name}: {total_tasks} tasks ({expert.success_rate:.1%} success)")

        print("=" * 60)

def main():
    """Main entry point"""

    parser = argparse.ArgumentParser(description="Expert Performance Tracker")
    parser.add_argument("--log-task", type=str, help="Expert name to log task for")
    parser.add_argument("--success", type=str, choices=['yes', 'no'], help="Task success (yes/no)")
    parser.add_argument("--duration", type=float, help="Task duration in minutes")
    parser.add_argument("--quality", type=float, help="Quality score (0-10)")
    parser.add_argument("--specialty", type=str, help="Task specialty (optional)")
    parser.add_argument("--description", type=str, help="Task description (optional)")

    parser.add_argument("--query", type=str, help="Query expert by name")
    parser.add_argument("--summary", action="store_true", help="Show summary of all experts")
    parser.add_argument("--best-expert", type=str, help="Find best expert for task description")

    args = parser.parse_args()

    tracker = ExpertPerformanceTracker()

    if args.log_task:
        # Validate required fields
        if args.success is None or args.duration is None or args.quality is None:
            print("Error: --log-task requires --success, --duration, and --quality")
            return

        tracker.log_task(
            expert_name=args.log_task,
            success=(args.success == 'yes'),
            duration=args.duration,
            quality=args.quality,
            specialty=args.specialty,
            task_description=args.description
        )

    elif args.query:
        tracker.print_expert_report(args.query)

    elif args.summary:
        tracker.print_summary()

    elif args.best_expert:
        results = tracker.find_best_expert_for_task(args.best_expert, top_k=5)

        print("=" * 60)
        print(f"BEST EXPERTS FOR: {args.best_expert}")
        print("=" * 60)

        for i, (expert_name, score, info) in enumerate(results, 1):
            print(f"{i}. {expert_name} (score: {score:.3f})")
            print(f"   {info}")

        print("=" * 60)

    else:
        # Default: show summary
        tracker.print_summary()

if __name__ == "__main__":
    main()
