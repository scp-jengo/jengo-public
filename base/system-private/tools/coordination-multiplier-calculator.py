#!/usr/bin/env python3
"""
Coordination Multiplier Calculator
===================================

Calculates whether to centralize or decentralize an operation based on
economic coordination theory (Hayek 1945 + Brensen & Hitzig 2025).

USAGE:
    python coordination-multiplier-calculator.py --operation "Session Restoration"
    python coordination-multiplier-calculator.py --interactive

DECISION LOGIC:
    Coordination Multiplier = Synergies / Costs

    Synergies = cross_subsystem_optimization × global_pattern_detection × processing_efficiency
    Costs = tacit_knowledge_loss × latency_penalty × edge_case_handling

    IF multiplier > 5.0 → CENTRALIZE
    IF multiplier < 0.2 → DECENTRALIZE
    ELSE → HYBRID
"""

import argparse
from typing import Dict, Tuple

class CoordinationMultiplierCalculator:
    """Calculate centralize vs. decentralize decision"""

    def __init__(self):
        self.threshold_centralize = 5.0
        self.threshold_decentralize = 0.2

    def calculate_synergies(self,
                           shared_data_count: int,
                           pattern_scope: float,
                           local_scope: float,
                           batch_size_benefit: float) -> float:
        """Calculate coordination synergies"""

        cross_subsystem_optimization = shared_data_count * 2.0
        global_pattern_detection = pattern_scope / max(local_scope, 0.1)
        processing_efficiency = batch_size_benefit

        synergies = cross_subsystem_optimization * global_pattern_detection * processing_efficiency

        return synergies

    def calculate_costs(self,
                       intuition_required: float,
                       response_time_requirement: float,
                       central_processing_time: float,
                       uniqueness_score: float) -> float:
        """Calculate centralization costs"""

        tacit_knowledge_loss = intuition_required * 3.0
        latency_penalty = response_time_requirement / max(central_processing_time, 0.001)
        edge_case_handling = uniqueness_score * 2.0

        costs = tacit_knowledge_loss * latency_penalty * edge_case_handling

        return max(costs, 0.01)  # Avoid division by zero

    def calculate_multiplier(self,
                            shared_data_count: int = 0,
                            pattern_scope: float = 1.0,
                            local_scope: float = 1.0,
                            batch_size_benefit: float = 1.0,
                            intuition_required: float = 0.0,
                            response_time_requirement: float = 1.0,
                            central_processing_time: float = 0.1,
                            uniqueness_score: float = 0.0) -> Dict:
        """Calculate coordination multiplier and recommendation"""

        synergies = self.calculate_synergies(
            shared_data_count,
            pattern_scope,
            local_scope,
            batch_size_benefit
        )

        costs = self.calculate_costs(
            intuition_required,
            response_time_requirement,
            central_processing_time,
            uniqueness_score
        )

        multiplier = synergies / costs

        # Determine recommendation
        if multiplier > self.threshold_centralize:
            recommendation = "CENTRALIZE"
            reason = f"High coordination multiplier ({multiplier:.1f}x > {self.threshold_centralize}x)"
        elif multiplier < self.threshold_decentralize:
            recommendation = "DECENTRALIZE"
            reason = f"Low coordination multiplier ({multiplier:.2f}x < {self.threshold_decentralize}x)"
        else:
            recommendation = "HYBRID"
            reason = f"Moderate multiplier ({multiplier:.2f}x) → central coordination + local execution"

        return {
            "multiplier": multiplier,
            "synergies": synergies,
            "costs": costs,
            "recommendation": recommendation,
            "reason": reason,
            "breakdown": {
                "shared_data_count": shared_data_count,
                "pattern_scope": pattern_scope,
                "local_scope": local_scope,
                "batch_benefit": batch_size_benefit,
                "intuition": intuition_required,
                "response_time": response_time_requirement,
                "processing_time": central_processing_time,
                "uniqueness": uniqueness_score
            }
        }

    def interactive_mode(self):
        """Interactive question-based mode"""

        print("="*60)
        print("COORDINATION MULTIPLIER CALCULATOR")
        print("="*60)
        print()

        print("Answer these questions to determine centralize vs. decentralize:\n")

        # Q1: Human decision authority
        human_authority = input("Q1: Does this require human decision authority? (yes/no): ").strip().lower()
        if human_authority == "yes":
            print("\n[RECOMMENDATION] DECENTRALIZE (human agency preservation)")
            print("Reason: ZERO TOLERANCE - user owns this decision")
            return

        # Q2: Tacit knowledge
        print("\nQ2: Tacit knowledge advantage (0.0-10.0)?")
        print("  0 = Fully explicit (if-then rules)")
        print("  5 = Moderate (some intuition)")
        print(" 10 = Pure intuition (gut feeling)")
        intuition = float(input("Score: "))

        if intuition > 3.0:
            print("\n[RECOMMENDATION] DECENTRALIZE (local tacit knowledge)")
            print(f"Reason: High tacit knowledge ({intuition}/10.0 > 3.0)")
            return

        # Q3: Latency
        print("\nQ3: Response time requirement (seconds)?")
        response_time = float(input("Required response time: "))
        processing_time = float(input("Central processing time: "))

        if response_time / processing_time > 5.0:
            print("\n[RECOMMENDATION] DECENTRALIZE (latency critical)")
            print(f"Reason: High latency penalty ({response_time}/{processing_time} = {response_time/processing_time:.1f}x)")
            return

        # Q4: Coordination synergies
        print("\nQ4: Coordination synergies:")
        shared_data = int(input("  How many subsystems share this data? "))
        pattern_scope = float(input("  Global pattern scope (1.0-100.0): "))
        local_scope = float(input("  Local pattern scope (1.0-100.0): "))
        batch_benefit = float(input("  Batch processing benefit (1.0-10.0x): "))

        # Q5: Edge cases
        print("\nQ5: Edge case handling:")
        uniqueness = float(input("  Uniqueness score (0.0-10.0, 10=very rare): "))

        # Calculate
        result = self.calculate_multiplier(
            shared_data_count=shared_data,
            pattern_scope=pattern_scope,
            local_scope=local_scope,
            batch_size_benefit=batch_benefit,
            intuition_required=intuition,
            response_time_requirement=response_time,
            central_processing_time=processing_time,
            uniqueness_score=uniqueness
        )

        # Display results
        print("\n" + "="*60)
        print("RESULT")
        print("="*60)
        print(f"Coordination Multiplier: {result['multiplier']:.2f}x")
        print(f"Synergies: {result['synergies']:.2f}")
        print(f"Costs: {result['costs']:.2f}")
        print()
        print(f"[RECOMMENDATION] {result['recommendation']}")
        print(f"Reason: {result['reason']}")
        print("="*60)

def main():
    """Main entry point"""

    parser = argparse.ArgumentParser(description="Coordination Multiplier Calculator")
    parser.add_argument("--interactive", action="store_true", help="Interactive question mode")
    parser.add_argument("--operation", type=str, help="Operation name to evaluate")
    parser.add_argument("--shared-data", type=int, default=0, help="Shared data count")
    parser.add_argument("--pattern-scope", type=float, default=1.0, help="Global pattern scope")
    parser.add_argument("--local-scope", type=float, default=1.0, help="Local pattern scope")
    parser.add_argument("--batch-benefit", type=float, default=1.0, help="Batch processing benefit")
    parser.add_argument("--intuition", type=float, default=0.0, help="Intuition required (0-10)")
    parser.add_argument("--response-time", type=float, default=1.0, help="Response time requirement (s)")
    parser.add_argument("--processing-time", type=float, default=0.1, help="Central processing time (s)")
    parser.add_argument("--uniqueness", type=float, default=0.0, help="Edge case uniqueness (0-10)")

    args = parser.parse_args()

    calc = CoordinationMultiplierCalculator()

    if args.interactive:
        calc.interactive_mode()
    else:
        result = calc.calculate_multiplier(
            shared_data_count=args.shared_data,
            pattern_scope=args.pattern_scope,
            local_scope=args.local_scope,
            batch_size_benefit=args.batch_benefit,
            intuition_required=args.intuition,
            response_time_requirement=args.response_time,
            central_processing_time=args.processing_time,
            uniqueness_score=args.uniqueness
        )

        print("="*60)
        if args.operation:
            print(f"OPERATION: {args.operation}")
        print("="*60)
        print(f"Coordination Multiplier: {result['multiplier']:.2f}x")
        print(f"Synergies: {result['synergies']:.2f}")
        print(f"Costs: {result['costs']:.2f}")
        print()
        print(f"[RECOMMENDATION] {result['recommendation']}")
        print(f"Reason: {result['reason']}")
        print("="*60)

if __name__ == "__main__":
    main()
