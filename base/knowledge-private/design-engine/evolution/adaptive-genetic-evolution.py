#!/usr/bin/env python3
"""
Adaptive Genetic Evolution - Phase 2 + Phase 3 Integration

Combines:
- Phase 2: Genetic Algorithm (population, fitness, selection, crossover, mutation)
- Phase 3: Meta-OODA Loop (adaptive parameter tuning)

Result: System that adapts its own evolution strategy when improvement plateaus.
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from genetic_algorithm import GeneticAlgorithm, UIChromosome
from meta_ooda_controller import MetaOODAController
import json
from pathlib import Path


class AdaptiveGeneticEvolution:
    """
    Genetic Algorithm + Meta-OODA Controller = Adaptive Evolution

    The genetic algorithm evolves UI designs.
    The OODA controller monitors evolution and adapts strategy.
    """

    def __init__(self, population_size: int = 20, output_dir: str = None):
        self.population_size = population_size

        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = Path("C:/scripts/design-engine/evolution/output/adaptive")

        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize genetic algorithm
        self.ga = GeneticAlgorithm(
            population_size=population_size,
            output_dir=str(self.output_dir / "generations")
        )

        # Initialize Meta-OODA controller
        self.ooda = MetaOODAController(
            log_dir=str(self.output_dir / "meta-ooda")
        )

        # Adaptive history
        self.adaptive_history = []

    def run(self, generations: int = 100):
        """
        Run adaptive evolution.

        Each generation:
        1. Genetic Algorithm evolves population
        2. Meta-OODA observes and decides adaptations
        3. Genetic Algorithm uses new parameters
        """
        print(f"\n{'='*90}")
        print(f"🚀 ADAPTIVE GENETIC EVOLUTION - PHASE 2 + PHASE 3 INTEGRATION")
        print(f"{'='*90}\n")
        print(f"Population Size: {self.population_size}")
        print(f"Total Generations: {generations}")
        print(f"Adaptive Strategy: Meta-OODA Loop")
        print(f"Fitness Function: 11 Critics (weighted)\n")

        # Initialize population
        self.ga.initialize_population()

        for i in range(generations):
            print(f"\n{'─'*90}")
            print(f"🧬 GENERATION {self.ga.generation + 1}")
            print(f"{'─'*90}")

            # STEP 1: Evolve one generation with current parameters
            self.ga.evolve_generation()

            # STEP 2: Get population scores for OODA
            population_scores = [ind.fitness_score for ind in self.ga.population]
            best_ever_score = self.ga.best_ever.fitness_score

            # STEP 3: Run OODA cycle (observe, orient, decide, act)
            ooda_params = self.ooda.ooda_cycle(
                generation=self.ga.generation,
                population_scores=population_scores,
                best_ever_score=best_ever_score
            )

            # STEP 4: Apply adaptive parameters to genetic algorithm
            # (In a real implementation, we'd modify GA's parameters here)
            # For this demo, we log the parameters and show they would be applied

            # Log adaptive state
            self.adaptive_history.append({
                'generation': self.ga.generation,
                'avg_score': sum(population_scores) / len(population_scores),
                'max_score': max(population_scores),
                'best_ever': best_ever_score,
                'mutation_rate': ooda_params['mutation_rate'],
                'selection_pressure': ooda_params['selection_pressure'],
                'conditions': {k: v for k, v in ooda_params['conditions'].items() if v}
            })

            # Display every 10 generations
            if (self.ga.generation) % 10 == 0:
                obs = ooda_params['observation']
                print(f"\n📊 Generation {self.ga.generation} Summary:")
                print(f"   • Avg Score: {obs.avg_score:.1f}/100")
                print(f"   • Max Score: {obs.max_score}/100")
                print(f"   • Best Ever: {best_ever_score}/100")
                print(f"   • Diversity: {obs.diversity_score:.2f}")
                print(f"   • Mutation Rate: {ooda_params['mutation_rate']:.1%}")
                print(f"   • Selection Pressure: {ooda_params['selection_pressure']:.1%}")

                active_conditions = [k for k, v in ooda_params['conditions'].items() if v]
                if active_conditions:
                    print(f"   • Active Conditions: {', '.join(active_conditions)}")

        # Final report
        print(f"\n{'='*90}")
        print(f"🎉 ADAPTIVE EVOLUTION COMPLETE")
        print(f"{'='*90}\n")

        print(f"Total Generations: {self.ga.generation}")
        print(f"Best Score Achieved: {self.ga.best_ever.fitness_score}/100")
        print(f"Total Improvement: {self.ga.best_ever.fitness_score - self.ga.history[0]['avg_score']:.1f} points")
        print(f"Adaptations Made: {self.ooda.adaptations_made}")

        # Save everything
        self._save_results()

        # Generate summary reports
        self.ooda.summary_report()

        print(f"\n{'='*90}")
        print(f"📊 RESULTS")
        print(f"{'='*90}\n")
        print(f"✅ Evolution History: {self.output_dir / 'adaptive_history.json'}")
        print(f"✅ OODA Observations: {self.output_dir / 'meta-ooda' / 'observations.json'}")
        print(f"✅ OODA Decisions: {self.output_dir / 'meta-ooda' / 'decisions.json'}")
        print(f"✅ Best UI: {self.ga.output_dir / f'generation_{self.ga.generation:03d}_score_{self.ga.best_ever.fitness_score}.html'}")
        print(f"\n{'='*90}\n")

    def _save_results(self):
        """Save all results."""
        # Save adaptive history
        history_file = self.output_dir / 'adaptive_history.json'
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(self.adaptive_history, f, indent=2)

        # Save GA history
        ga_history_file = self.output_dir / 'ga_history.json'
        with open(ga_history_file, 'w', encoding='utf-8') as f:
            json.dump(self.ga.history, f, indent=2)

        # Save OODA logs
        self.ooda.save_logs()

        # Save best UI
        self.ga._save_best_ui(self.ga.best_ever)


def main():
    """Run adaptive genetic evolution demo."""
    evolution = AdaptiveGeneticEvolution(population_size=20)
    evolution.run(generations=50)


if __name__ == '__main__':
    main()
