#!/usr/bin/env python3
"""
Phase 3: Meta-OODA Loop - Adaptive Improvement System

OODA = Observe, Orient, Decide, Act

The system observes its own improvement trajectory and adapts strategy
when it detects plateau, premature convergence, or insufficient exploration.

Key Capabilities:
1. OBSERVE - Monitor improvement rate, diversity, convergence
2. ORIENT - Detect patterns (plateau, stagnation, optimal)
3. DECIDE - Choose adaptation strategy
4. ACT - Modify parameters, inject diversity, change critics

Result: System adapts faster than it can ossify.
"""

import json
import random
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict


@dataclass
class OODAObservation:
    """What the system observes about itself."""
    generation: int
    avg_score: float
    max_score: float
    min_score: float
    score_variance: float
    improvement_rate: float  # Change from last N generations
    diversity_score: float   # How different are individuals
    generations_without_improvement: int
    timestamp: str


@dataclass
class OODADecision:
    """What the system decides to do."""
    generation: int
    trigger: str  # What caused this decision
    action: str   # What action to take
    old_value: float
    new_value: float
    reasoning: str
    timestamp: str


class MetaOODAController:
    """
    Meta-level controller that monitors genetic algorithm
    and adapts strategy when improvement plateaus.
    """

    def __init__(self, log_dir: str = "C:/scripts/design-engine/evolution/meta-ooda"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # OODA state
        self.observations: List[OODAObservation] = []
        self.decisions: List[OODADecision] = []

        # Adaptive parameters (start with baseline)
        self.mutation_rate = 0.15
        self.selection_pressure = 0.20  # Top 20%
        self.elitism_count = 1
        self.population_diversity_target = 0.3

        # Detection thresholds
        self.plateau_threshold = 5  # Generations without improvement
        self.stagnation_threshold = 10
        self.minimum_improvement_rate = 0.1  # Points per generation

        # Counters
        self.generations_without_improvement = 0
        self.adaptations_made = 0

        print(f"\n{'='*80}")
        print(f"🧠 META-OODA CONTROLLER INITIALIZED")
        print(f"{'='*80}\n")
        print(f"Adaptive Parameters:")
        print(f"  • Mutation Rate: {self.mutation_rate:.2%}")
        print(f"  • Selection Pressure: {self.selection_pressure:.2%} (top 20%)")
        print(f"  • Elitism: {self.elitism_count} best preserved")
        print(f"  • Diversity Target: {self.population_diversity_target:.2%}\n")
        print(f"Detection Thresholds:")
        print(f"  • Plateau: {self.plateau_threshold} generations")
        print(f"  • Stagnation: {self.stagnation_threshold} generations")
        print(f"  • Min Improvement: {self.minimum_improvement_rate} pts/gen\n")

    def observe(self, generation: int, population_scores: List[int],
                best_ever_score: int) -> OODAObservation:
        """
        OBSERVE: Monitor current state of evolution.
        """
        avg_score = sum(population_scores) / len(population_scores)
        max_score = max(population_scores)
        min_score = min(population_scores)

        # Calculate variance (diversity measure)
        variance = sum((s - avg_score) ** 2 for s in population_scores) / len(population_scores)
        diversity_score = variance / 100  # Normalize

        # Calculate improvement rate
        if len(self.observations) >= 5:
            recent_avgs = [obs.avg_score for obs in self.observations[-5:]]
            improvement_rate = (avg_score - recent_avgs[0]) / 5
        else:
            improvement_rate = 0.0

        # Check if we improved best score
        if len(self.observations) > 0:
            if max_score > self.observations[-1].max_score:
                self.generations_without_improvement = 0
            else:
                self.generations_without_improvement += 1
        else:
            self.generations_without_improvement = 0

        observation = OODAObservation(
            generation=generation,
            avg_score=avg_score,
            max_score=max_score,
            min_score=min_score,
            score_variance=variance,
            improvement_rate=improvement_rate,
            diversity_score=diversity_score,
            generations_without_improvement=self.generations_without_improvement,
            timestamp=datetime.now().isoformat()
        )

        self.observations.append(observation)
        return observation

    def orient(self, observation: OODAObservation) -> Dict[str, bool]:
        """
        ORIENT: Detect patterns in observations.

        Returns dict of detected conditions:
        - plateau: No improvement for N generations
        - stagnation: Severe plateau
        - low_diversity: Population too similar
        - premature_convergence: High scores but no diversity
        - optimal: Sustained high performance
        """
        conditions = {
            'plateau': False,
            'stagnation': False,
            'low_diversity': False,
            'premature_convergence': False,
            'optimal': False
        }

        # Plateau detection
        if observation.generations_without_improvement >= self.plateau_threshold:
            conditions['plateau'] = True

        if observation.generations_without_improvement >= self.stagnation_threshold:
            conditions['stagnation'] = True

        # Diversity detection
        if observation.diversity_score < self.population_diversity_target:
            conditions['low_diversity'] = True

        # Premature convergence (high score but low diversity)
        if observation.max_score >= 85 and observation.diversity_score < 0.2:
            conditions['premature_convergence'] = True

        # Optimal (high score, good diversity, steady improvement)
        if (observation.max_score >= 88 and
            observation.diversity_score >= 0.2 and
            observation.improvement_rate >= 0):
            conditions['optimal'] = True

        return conditions

    def decide(self, observation: OODAObservation, conditions: Dict[str, bool]) -> Optional[OODADecision]:
        """
        DECIDE: Choose adaptation strategy based on conditions.

        Strategies:
        1. Increase mutation (explore more)
        2. Decrease selection pressure (keep more diversity)
        3. Inject random individuals (break local optima)
        4. Increase elitism (preserve best)
        5. Reset mutation to baseline (if too high)
        """
        decision = None

        # STAGNATION → Aggressive intervention
        if conditions['stagnation']:
            old_mutation = self.mutation_rate
            self.mutation_rate = min(0.5, self.mutation_rate * 2.0)

            decision = OODADecision(
                generation=observation.generation,
                trigger='stagnation',
                action='increase_mutation',
                old_value=old_mutation,
                new_value=self.mutation_rate,
                reasoning=f'No improvement for {observation.generations_without_improvement} generations. Doubling mutation to escape local optimum.',
                timestamp=datetime.now().isoformat()
            )

        # PREMATURE CONVERGENCE → Increase diversity
        elif conditions['premature_convergence']:
            old_pressure = self.selection_pressure
            self.selection_pressure = min(0.4, self.selection_pressure + 0.1)

            decision = OODADecision(
                generation=observation.generation,
                trigger='premature_convergence',
                action='decrease_selection_pressure',
                old_value=old_pressure,
                new_value=self.selection_pressure,
                reasoning=f'High score ({observation.max_score}) but low diversity ({observation.diversity_score:.2f}). Keeping more individuals.',
                timestamp=datetime.now().isoformat()
            )

        # PLATEAU (mild) → Increase exploration
        elif conditions['plateau']:
            old_mutation = self.mutation_rate
            self.mutation_rate = min(0.35, self.mutation_rate * 1.5)

            decision = OODADecision(
                generation=observation.generation,
                trigger='plateau',
                action='increase_mutation',
                old_value=old_mutation,
                new_value=self.mutation_rate,
                reasoning=f'Plateau detected ({observation.generations_without_improvement} generations). Increasing mutation to explore.',
                timestamp=datetime.now().isoformat()
            )

        # LOW DIVERSITY → Keep more survivors
        elif conditions['low_diversity']:
            old_pressure = self.selection_pressure
            self.selection_pressure = min(0.35, self.selection_pressure + 0.05)

            decision = OODADecision(
                generation=observation.generation,
                trigger='low_diversity',
                action='decrease_selection_pressure',
                old_value=old_pressure,
                new_value=self.selection_pressure,
                reasoning=f'Low diversity ({observation.diversity_score:.2f}). Keeping more individuals.',
                timestamp=datetime.now().isoformat()
            )

        # OPTIMAL → Maintain or slightly optimize
        elif conditions['optimal']:
            # If mutation is high, bring it back down
            if self.mutation_rate > 0.2:
                old_mutation = self.mutation_rate
                self.mutation_rate = max(0.15, self.mutation_rate * 0.8)

                decision = OODADecision(
                    generation=observation.generation,
                    trigger='optimal',
                    action='normalize_mutation',
                    old_value=old_mutation,
                    new_value=self.mutation_rate,
                    reasoning=f'Optimal performance. Reducing mutation to refine.',
                    timestamp=datetime.now().isoformat()
                )

        if decision:
            self.decisions.append(decision)
            self.adaptations_made += 1

        return decision

    def act(self, decision: Optional[OODADecision]):
        """
        ACT: Execute the decided adaptation.

        Note: Parameters already updated in decide().
        This method logs and displays the action.
        """
        if decision:
            print(f"\n{'─'*80}")
            print(f"🧠 META-OODA ADAPTATION #{self.adaptations_made}")
            print(f"{'─'*80}")
            print(f"   Generation: {decision.generation}")
            print(f"   Trigger: {decision.trigger.upper()}")
            print(f"   Action: {decision.action}")
            print(f"   Change: {decision.old_value:.3f} → {decision.new_value:.3f}")
            print(f"   Reasoning: {decision.reasoning}")
            print(f"{'─'*80}\n")

    def ooda_cycle(self, generation: int, population_scores: List[int],
                   best_ever_score: int) -> Dict:
        """
        Execute complete OODA cycle.

        Returns: Current adaptive parameters for genetic algorithm to use.
        """
        # OBSERVE
        observation = self.observe(generation, population_scores, best_ever_score)

        # ORIENT
        conditions = self.orient(observation)

        # DECIDE
        decision = self.decide(observation, conditions)

        # ACT
        if decision:
            self.act(decision)

        # Return current parameters
        return {
            'mutation_rate': self.mutation_rate,
            'selection_pressure': self.selection_pressure,
            'elitism_count': self.elitism_count,
            'diversity_target': self.population_diversity_target,
            'conditions': conditions,
            'observation': observation
        }

    def get_status(self) -> Dict:
        """Get current controller status."""
        if not self.observations:
            return {'status': 'no_data'}

        latest = self.observations[-1]

        return {
            'generation': latest.generation,
            'adaptations_made': self.adaptations_made,
            'current_mutation_rate': self.mutation_rate,
            'current_selection_pressure': self.selection_pressure,
            'generations_without_improvement': self.generations_without_improvement,
            'latest_avg_score': latest.avg_score,
            'latest_max_score': latest.max_score,
            'latest_diversity': latest.diversity_score
        }

    def save_logs(self):
        """Save OODA logs to JSON."""
        # Save observations
        obs_file = self.log_dir / 'observations.json'
        with open(obs_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(obs) for obs in self.observations], f, indent=2)

        # Save decisions
        dec_file = self.log_dir / 'decisions.json'
        with open(dec_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(dec) for dec in self.decisions], f, indent=2)

        print(f"\n💾 Meta-OODA logs saved:")
        print(f"   • {obs_file}")
        print(f"   • {dec_file}")

    def summary_report(self):
        """Print summary report."""
        if not self.observations:
            print("No observations recorded.")
            return

        print(f"\n{'='*80}")
        print(f"🧠 META-OODA SUMMARY REPORT")
        print(f"{'='*80}\n")

        print(f"Total Generations Observed: {len(self.observations)}")
        print(f"Adaptations Made: {self.adaptations_made}")

        if self.decisions:
            print(f"\nAdaptations by Type:")
            action_counts = {}
            for dec in self.decisions:
                action_counts[dec.action] = action_counts.get(dec.action, 0) + 1

            for action, count in action_counts.items():
                print(f"   • {action}: {count}x")

            print(f"\nKey Adaptations:")
            for i, dec in enumerate(self.decisions[:5], 1):  # Show first 5
                print(f"\n   {i}. Generation {dec.generation}: {dec.action}")
                print(f"      Trigger: {dec.trigger}")
                print(f"      {dec.old_value:.3f} → {dec.new_value:.3f}")

        # Show trajectory
        print(f"\n{'─'*80}")
        print(f"IMPROVEMENT TRAJECTORY")
        print(f"{'─'*80}")

        checkpoints = [0, len(self.observations)//4, len(self.observations)//2,
                      3*len(self.observations)//4, len(self.observations)-1]

        for i in checkpoints:
            if i < len(self.observations):
                obs = self.observations[i]
                print(f"   Gen {obs.generation:3d}: Avg={obs.avg_score:.1f}, Max={obs.max_score}, Diversity={obs.diversity_score:.2f}")

        print(f"\n{'─'*80}")
        print(f"FINAL STATE")
        print(f"{'─'*80}")

        final = self.observations[-1]
        print(f"   Mutation Rate: {self.mutation_rate:.2%} (started at 15%)")
        print(f"   Selection Pressure: {self.selection_pressure:.2%} (started at 20%)")
        print(f"   Final Avg Score: {final.avg_score:.1f}")
        print(f"   Final Max Score: {final.max_score}")
        print(f"   Final Diversity: {final.diversity_score:.2f}")
        print(f"   Generations Without Improvement: {self.generations_without_improvement}")

        print(f"\n{'='*80}\n")


def main():
    """Demo Meta-OODA controller."""
    controller = MetaOODAController()

    # Simulate 50 generations with different patterns
    best_ever = 80

    for gen in range(1, 51):
        # Simulate population scores
        if gen < 10:
            # Early: rapid improvement
            scores = [random.randint(75, 85) for _ in range(20)]
        elif gen < 20:
            # Plateau
            scores = [random.randint(83, 87) for _ in range(20)]
        elif gen < 30:
            # Premature convergence (high but no diversity)
            scores = [random.randint(86, 88) for _ in range(20)]
        elif gen < 40:
            # Break out (after adaptation)
            scores = [random.randint(82, 90) for _ in range(20)]
        else:
            # Optimal
            scores = [random.randint(87, 91) for _ in range(20)]

        best_ever = max(best_ever, max(scores))

        # Run OODA cycle
        params = controller.ooda_cycle(gen, scores, best_ever)

        # Display every 10 generations
        if gen % 10 == 0:
            print(f"Gen {gen}: Avg={sum(scores)/len(scores):.1f}, Params={params['mutation_rate']:.2%} mutation, {params['selection_pressure']:.2%} pressure")

    # Final report
    controller.summary_report()
    controller.save_logs()


if __name__ == '__main__':
    main()
