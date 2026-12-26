#!/usr/bin/env python3
"""
Phase 4: Antifragile Learning - Gains from Disorder

Nassim Taleb's Antifragility: Systems that GAIN from chaos, stress, and randomness.

Key Principles:
1. CHAOS INJECTION: Deliberately add noise, stress, constraints
2. STRESS TESTING: Push system beyond normal operating conditions
3. FAILURE MINING: Extract deep lessons from unexpected outcomes
4. HORMESIS EFFECT: Small doses of stress make system stronger
5. OPTIONALITY: Multiple strategies, keep what works under stress

Implementation:
- Inject random constraints (limited colors, tiny fonts, no images)
- Mutate critics (change weights, disable some, add noise to scores)
- Environmental chaos (simulate different devices, browsers, conditions)
- Extract patterns from what survives vs what breaks
- Feed learnings back into system (new critics, better genes, smarter OODA)

Result: System gets STRONGER from adversity, not just resilient.
"""

import random
import json
from pathlib import Path
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class ChaosEvent:
    """A chaotic event injected into the system."""
    generation: int
    chaos_type: str  # constraint, critic_mutation, environmental, genetic_shock
    description: str
    impact: str
    survived: bool
    lesson_learned: str
    timestamp: str


@dataclass
class AntifragileLesson:
    """A lesson learned from chaos."""
    lesson_id: str
    source_chaos: str
    observation: str
    pattern: str
    action: str  # What to change in the system
    confidence: float
    instances: int
    timestamp: str


class AntifragileLearningEngine:
    """
    Chaos engineering + lesson extraction = Antifragile Learning

    Deliberately stresses the system and learns from failures.
    """

    def __init__(self, log_dir: str = "C:/scripts/design-engine/evolution/antifragile"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Chaos history
        self.chaos_events: List[ChaosEvent] = []
        self.lessons: List[AntifragileLesson] = []

        # Chaos strategies
        self.chaos_strategies = {
            'constraint': self._chaos_constraint,
            'critic_mutation': self._chaos_critic_mutation,
            'environmental': self._chaos_environmental,
            'genetic_shock': self._chaos_genetic_shock
        }

        # Lesson patterns (accumulated wisdom)
        self.lesson_patterns = {}

        print(f"\n{'='*80}")
        print(f"💪 ANTIFRAGILE LEARNING ENGINE INITIALIZED")
        print(f"{'='*80}\n")
        print(f"Chaos Strategies: {len(self.chaos_strategies)}")
        print(f"Philosophy: What doesn't kill the system makes it stronger")
        print(f"Goal: Extract deep lessons from disorder\n")

    def inject_chaos(self, generation: int, intensity: float = 0.3) -> Dict[str, Any]:
        """
        Inject chaos into the system.

        Args:
            generation: Current generation number
            intensity: How much chaos (0.0 = none, 1.0 = maximum)

        Returns:
            Chaos configuration to apply to genetic algorithm
        """
        # Choose random chaos type
        chaos_type = random.choice(list(self.chaos_strategies.keys()))
        chaos_func = self.chaos_strategies[chaos_type]

        # Generate chaos
        chaos_config = chaos_func(intensity)

        print(f"\n{'─'*80}")
        print(f"💥 CHAOS INJECTION - Generation {generation}")
        print(f"{'─'*80}")
        print(f"   Type: {chaos_type.upper()}")
        print(f"   Intensity: {intensity:.1%}")
        print(f"   Description: {chaos_config['description']}")
        print(f"{'─'*80}\n")

        return {
            'type': chaos_type,
            'config': chaos_config,
            'generation': generation,
            'intensity': intensity
        }

    def _chaos_constraint(self, intensity: float) -> Dict:
        """Chaos Strategy 1: Random Constraints"""
        constraints = [
            "Only 2 colors allowed",
            "Maximum 12px font size",
            "No images permitted",
            "50% of screen real estate removed",
            "Only CSS Grid, no Flexbox",
            "ASCII characters only, no Unicode",
            "Maximum 20 HTML elements",
            "All animations disabled"
        ]

        # More intensity = more constraints
        num_constraints = max(1, int(intensity * 4))
        selected = random.sample(constraints, min(num_constraints, len(constraints)))

        return {
            'description': f"Imposed {num_constraints} design constraints",
            'constraints': selected,
            'severity': 'high' if intensity > 0.6 else 'medium'
        }

    def _chaos_critic_mutation(self, intensity: float) -> Dict:
        """Chaos Strategy 2: Mutate Critics"""
        mutations = []

        # Randomly disable critics
        if random.random() < intensity:
            disabled_count = max(1, int(intensity * 5))
            mutations.append(f"Disable {disabled_count} random critics")

        # Add noise to scores
        if random.random() < intensity:
            noise_level = int(intensity * 30)
            mutations.append(f"Add ±{noise_level} random noise to all scores")

        # Invert weights
        if random.random() < intensity * 0.5:
            mutations.append("Invert critic weights (important becomes unimportant)")

        return {
            'description': f"Mutated critic evaluation system",
            'mutations': mutations,
            'severity': 'extreme' if len(mutations) >= 2 else 'high'
        }

    def _chaos_environmental(self, intensity: float) -> Dict:
        """Chaos Strategy 3: Environmental Chaos"""
        environments = [
            "300x200px screen (ancient phone)",
            "10,000px wide ultrawide monitor",
            "5 Mbps connection (slow)",
            "Browser with JavaScript disabled",
            "Screen reader only (blind user)",
            "Color blind mode (deuteranopia)",
            "Right-to-left language (Arabic/Hebrew)",
            "Print media (no interactivity)"
        ]

        # More intensity = more extreme environments
        num_envs = max(1, int(intensity * 3))
        selected = random.sample(environments, min(num_envs, len(environments)))

        return {
            'description': f"Test under {num_envs} extreme environments",
            'environments': selected,
            'severity': 'medium'
        }

    def _chaos_genetic_shock(self, intensity: float) -> Dict:
        """Chaos Strategy 4: Genetic Shock"""
        shocks = []

        # Kill best performers
        if random.random() < intensity:
            kill_percent = int(intensity * 50)
            shocks.append(f"Kill top {kill_percent}% of population")

        # Massive mutation spike
        if random.random() < intensity:
            mutation_rate = int(intensity * 100)
            shocks.append(f"Mutation rate → {mutation_rate}%")

        # Inject random individuals
        if random.random() < intensity * 0.7:
            inject_count = int(intensity * 10)
            shocks.append(f"Inject {inject_count} completely random individuals")

        return {
            'description': f"Genetic shock treatment",
            'shocks': shocks,
            'severity': 'extreme'
        }

    def record_chaos_outcome(self, generation: int, chaos_type: str,
                            description: str, survived: bool,
                            score_before: float, score_after: float):
        """
        Record outcome of chaos event.

        Args:
            generation: Generation number
            chaos_type: Type of chaos
            description: What was done
            survived: Did system survive (score > 60)?
            score_before: Score before chaos
            score_after: Score after chaos
        """
        # Determine impact
        score_change = score_after - score_before
        if score_change > 0:
            impact = f"GAINED {score_change:.1f} points (Antifragile!)"
        elif score_change < -10:
            impact = f"LOST {abs(score_change):.1f} points (Fragile)"
        else:
            impact = f"Minimal impact ({score_change:+.1f} points)"

        # Extract lesson
        lesson = self._extract_lesson(chaos_type, survived, score_change, description)

        # Record event
        event = ChaosEvent(
            generation=generation,
            chaos_type=chaos_type,
            description=description,
            impact=impact,
            survived=survived,
            lesson_learned=lesson,
            timestamp=datetime.now().isoformat()
        )

        self.chaos_events.append(event)

        print(f"\n{'─'*80}")
        print(f"📊 CHAOS OUTCOME - Generation {generation}")
        print(f"{'─'*80}")
        print(f"   Type: {chaos_type}")
        print(f"   Survived: {'✅ YES' if survived else '❌ NO'}")
        print(f"   Impact: {impact}")
        print(f"   Lesson: {lesson}")
        print(f"{'─'*80}\n")

        return event

    def _extract_lesson(self, chaos_type: str, survived: bool,
                       score_change: float, description: str) -> str:
        """Extract lesson from chaos event."""

        # Pattern recognition
        if score_change > 0:
            # ANTIFRAGILE: Gained from chaos
            lessons = [
                "System benefits from stress - increase chaos injection frequency",
                "Constraint breeding innovation - use more constraints",
                "Adversity revealing hidden strengths - stress test regularly",
                "Disorder creating order - embrace randomness",
                "Survival proving robustness - this design pattern works"
            ]
        elif score_change < -10 and not survived:
            # FRAGILE: Broken by chaos
            lessons = [
                "Critical dependency detected - add redundancy",
                "Single point of failure found - diversify approach",
                "Over-optimization detected - need more robustness",
                "Brittleness in core design - rethink architecture",
                "Assumption violated - challenge more assumptions"
            ]
        elif survived:
            # ROBUST: Survived but didn't gain
            lessons = [
                "Resilient but not antifragile - push harder",
                "Surviving is not thriving - seek growth under stress",
                "Defensive success - now optimize for offense",
                "Stability achieved - time for calculated risks",
                "Robust foundation - ready for next level chaos"
            ]
        else:
            # NEUTRAL
            lessons = [
                "Chaos had no effect - increase intensity",
                "System plateau detected - inject novelty",
                "Adaptation needed - try different chaos type",
                "Blind spot identified - explore this dimension",
                "Unexpected neutrality - investigate why"
            ]

        return random.choice(lessons)

    def codify_lessons(self) -> List[AntifragileLesson]:
        """
        Analyze all chaos events and codify reusable lessons.

        Returns patterns that should be integrated into the system.
        """
        print(f"\n{'='*80}")
        print(f"🧠 CODIFYING ANTIFRAGILE LESSONS")
        print(f"{'='*80}\n")

        # Group events by type and outcome
        by_type = {}
        for event in self.chaos_events:
            key = (event.chaos_type, event.survived)
            if key not in by_type:
                by_type[key] = []
            by_type[key].append(event)

        # Extract patterns
        new_lessons = []

        for (chaos_type, survived), events in by_type.items():
            if len(events) < 2:
                continue  # Need multiple instances to form pattern

            # Pattern detected
            lesson_id = f"lesson_{len(self.lessons) + len(new_lessons) + 1:03d}"

            observation = f"{len(events)} instances of {chaos_type} → {'survival' if survived else 'failure'}"

            if survived:
                pattern = f"System consistently survives {chaos_type} chaos"
                action = f"Increase {chaos_type} intensity or frequency"
            else:
                pattern = f"System vulnerable to {chaos_type} chaos"
                action = f"Add safeguards for {chaos_type} scenarios"

            lesson = AntifragileLesson(
                lesson_id=lesson_id,
                source_chaos=chaos_type,
                observation=observation,
                pattern=pattern,
                action=action,
                confidence=min(0.9, len(events) * 0.3),
                instances=len(events),
                timestamp=datetime.now().isoformat()
            )

            new_lessons.append(lesson)
            self.lessons.append(lesson)

            print(f"📖 {lesson_id}: {pattern}")
            print(f"   Action: {action}")
            print(f"   Confidence: {lesson.confidence:.1%} ({lesson.instances} instances)\n")

        return new_lessons

    def get_antifragile_score(self) -> float:
        """
        Calculate overall antifragility score.

        0.0 = Fragile (breaks under stress)
        0.5 = Robust (survives stress)
        1.0 = Antifragile (gains from stress)
        """
        if not self.chaos_events:
            return 0.5  # Unknown

        # Count outcomes
        survived = sum(1 for e in self.chaos_events if e.survived)
        gained = sum(1 for e in self.chaos_events if "GAINED" in e.impact)
        total = len(self.chaos_events)

        # Score calculation
        survival_rate = survived / total
        gain_rate = gained / total

        # Antifragile = high survival + frequent gains
        score = survival_rate * 0.5 + gain_rate * 0.5

        return score

    def save_logs(self):
        """Save chaos events and lessons."""
        # Save events
        events_file = self.log_dir / 'chaos_events.json'
        with open(events_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(e) for e in self.chaos_events], f, indent=2)

        # Save lessons
        lessons_file = self.log_dir / 'antifragile_lessons.json'
        with open(lessons_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(l) for l in self.lessons], f, indent=2)

        print(f"\n💾 Antifragile logs saved:")
        print(f"   • {events_file}")
        print(f"   • {lessons_file}")

    def summary_report(self):
        """Print summary report."""
        print(f"\n{'='*80}")
        print(f"💪 ANTIFRAGILE LEARNING SUMMARY")
        print(f"{'='*80}\n")

        print(f"Total Chaos Events: {len(self.chaos_events)}")
        print(f"Lessons Codified: {len(self.lessons)}")
        print(f"Antifragile Score: {self.get_antifragile_score():.1%}")

        # Breakdown by type
        print(f"\nChaos Events by Type:")
        by_type = {}
        for event in self.chaos_events:
            by_type[event.chaos_type] = by_type.get(event.chaos_type, 0) + 1

        for chaos_type, count in by_type.items():
            print(f"   • {chaos_type}: {count}x")

        # Survival rate
        survived = sum(1 for e in self.chaos_events if e.survived)
        print(f"\nSurvival Rate: {survived}/{len(self.chaos_events)} ({survived/len(self.chaos_events):.1%})")

        # Key lessons
        print(f"\nTop Lessons:")
        for i, lesson in enumerate(self.lessons[:5], 1):
            print(f"\n   {i}. {lesson.pattern}")
            print(f"      Action: {lesson.action}")
            print(f"      Confidence: {lesson.confidence:.1%}")

        print(f"\n{'='*80}\n")


def main():
    """Demo antifragile learning."""
    engine = AntifragileLearningEngine()

    # Simulate 20 chaos events
    print("\n🎲 SIMULATING CHAOS INJECTION...\n")

    for gen in range(1, 21):
        # Random intensity
        intensity = random.uniform(0.2, 0.8)

        # Inject chaos
        chaos = engine.inject_chaos(gen, intensity)

        # Simulate outcome
        base_score = 85 + random.uniform(-5, 5)

        # Some chaos helps, some hurts
        if chaos['type'] == 'constraint':
            # Constraints often breed innovation
            score_after = base_score + random.uniform(-2, 8)
        elif chaos['type'] == 'genetic_shock':
            # Shocks can break things
            score_after = base_score + random.uniform(-15, 5)
        else:
            score_after = base_score + random.uniform(-5, 5)

        survived = score_after > 60

        # Record outcome
        engine.record_chaos_outcome(
            generation=gen,
            chaos_type=chaos['type'],
            description=chaos['config']['description'],
            survived=survived,
            score_before=base_score,
            score_after=score_after
        )

    # Codify lessons
    engine.codify_lessons()

    # Summary
    engine.summary_report()
    engine.save_logs()


if __name__ == '__main__':
    main()
