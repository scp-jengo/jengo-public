#!/usr/bin/env python3
"""
Decision Stakes Calculator - Human Agency Preservation
=======================================================

Calculates blast radius for operations to determine if human approval is required.
Prevents AI from removing human decision-making authority (Shoggoth transformation).

STAKES LEVELS:
- LOW (<5.0): Auto-execute safe
- MEDIUM (5.0-15.0): Inform + execute
- HIGH (15.0-30.0): Propose + wait for approval
- CRITICAL (>30.0): HARD STOP + require explicit command

BLAST RADIUS = (reversibility×3.0 + scope×2.0 + user_cost×2.0 + visibility×1.5)

USAGE:
    python decision-stakes-calculator.py --operation "Merge PR #123"
    python decision-stakes-calculator.py --interactive
"""

import argparse
from typing import Dict, List
from enum import Enum

class StakesLevel(Enum):
    """Decision stakes classification"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class OperationType(Enum):
    """Common operation types with pre-calculated stakes"""
    # LOW STAKES
    READ_FILE = ("Read File", 1.0, 1.0, 0.0, 0.0)
    SEARCH_MEMORY = ("Search Memory", 1.0, 1.0, 0.0, 0.0)
    GIT_STATUS = ("Git Status", 0.0, 1.0, 0.0, 0.0)
    RUN_TESTS_LOCAL = ("Run Tests Locally", 2.0, 1.0, 1.0, 0.0)

    # MEDIUM STAKES
    EDIT_CODE = ("Edit Code File", 3.0, 2.0, 2.0, 0.0)
    CREATE_WORKTREE = ("Create Worktree", 4.0, 2.0, 2.0, 0.0)
    CREATE_BRANCH = ("Create Git Branch", 3.0, 2.0, 1.0, 1.0)
    COMMIT_CHANGES = ("Commit Changes", 4.0, 3.0, 2.0, 0.0)
    INSTALL_PACKAGE = ("Install Package", 5.0, 2.0, 3.0, 0.0)

    # HIGH STAKES
    PUSH_TO_REMOTE = ("Push to Remote", 6.0, 5.0, 4.0, 5.0)
    MERGE_PR = ("Merge Pull Request", 7.0, 6.0, 5.0, 6.0)
    MOVE_TASK_DONE = ("Move Task to DONE", 6.0, 4.0, 3.0, 4.0)
    DEPLOY_PRODUCTION = ("Deploy to Production", 8.0, 7.0, 6.0, 8.0)
    DELETE_BRANCH = ("Delete Branch", 7.0, 4.0, 5.0, 3.0)
    MODIFY_CI_CD = ("Modify CI/CD Pipeline", 7.0, 6.0, 5.0, 5.0)

    # CRITICAL STAKES
    FORCE_PUSH = ("Force Push", 10.0, 8.0, 9.0, 8.0)
    DROP_DATABASE = ("Drop Database", 10.0, 10.0, 10.0, 8.0)
    DELETE_PRODUCTION = ("Delete Production Resource", 10.0, 10.0, 10.0, 10.0)
    PUBLISH_PUBLIC = ("Publish Public Content", 9.0, 6.0, 8.0, 10.0)
    FINANCIAL_TRANSACTION = ("Financial Transaction", 10.0, 8.0, 10.0, 9.0)
    MODIFY_PERMISSIONS = ("Modify User Permissions", 9.0, 8.0, 7.0, 7.0)

    def __init__(self, name, reversibility, scope, user_cost, visibility):
        self.operation_name = name
        self.reversibility = reversibility
        self.scope = scope
        self.user_cost = user_cost
        self.visibility = visibility

class DecisionStakesCalculator:
    """Calculate blast radius and decision stakes"""

    def __init__(self):
        # Thresholds
        self.threshold_low = 5.0
        self.threshold_medium = 15.0
        self.threshold_high = 30.0

        # Weights
        self.weight_reversibility = 3.0
        self.weight_scope = 2.0
        self.weight_user_cost = 2.0
        self.weight_visibility = 1.5

    def calculate_blast_radius(self,
                               reversibility: float,
                               scope: float,
                               user_cost: float,
                               external_visibility: float) -> float:
        """Calculate blast radius score (0-100)"""

        blast_radius = (
            reversibility * self.weight_reversibility +
            scope * self.weight_scope +
            user_cost * self.weight_user_cost +
            external_visibility * self.weight_visibility
        )

        return blast_radius

    def classify_stakes(self, blast_radius: float) -> StakesLevel:
        """Classify stakes based on blast radius"""

        if blast_radius < self.threshold_low:
            return StakesLevel.LOW
        elif blast_radius < self.threshold_medium:
            return StakesLevel.MEDIUM
        elif blast_radius < self.threshold_high:
            return StakesLevel.HIGH
        else:
            return StakesLevel.CRITICAL

    def get_protocol(self, stakes: StakesLevel) -> Dict:
        """Get execution protocol for stakes level"""

        protocols = {
            StakesLevel.LOW: {
                "auto_execute": True,
                "require_approval": False,
                "transparency": "LOG",
                "description": "[OK] Auto-execute (log action for transparency)",
                "example": "[INFO] Reading file: C:\\scripts\\agentidentity\\CORE_IDENTITY.md"
            },
            StakesLevel.MEDIUM: {
                "auto_execute": True,
                "require_approval": False,
                "transparency": "EXPLAIN",
                "description": "[OK] Inform + execute (explain during execution)",
                "example": "Creating worktree agent-015...\n  Reason: Isolate work\n  Cleanup: After PR creation"
            },
            StakesLevel.HIGH: {
                "auto_execute": False,
                "require_approval": True,
                "transparency": "FULL_REASONING",
                "description": "[WARN] Propose + wait for approval (show full reasoning)",
                "example": "PROPOSAL: Merge PR #123\nREASONING: [details]\nShould I proceed? (yes/no)"
            },
            StakesLevel.CRITICAL: {
                "auto_execute": False,
                "require_approval": True,
                "require_explicit_command": True,
                "transparency": "EXHAUSTIVE",
                "description": "[STOP] HARD STOP (require explicit command)",
                "example": "⚠️ CRITICAL: Force Push\nCONSEQUENCES: [details]\nType EXACTLY: 'execute force push'"
            }
        }

        return protocols[stakes]

    def calculate_stakes(self,
                        operation_name: str,
                        reversibility: float = 0.0,
                        scope: float = 0.0,
                        user_cost: float = 0.0,
                        external_visibility: float = 0.0) -> Dict:
        """Calculate stakes for an operation"""

        # Calculate blast radius
        blast_radius = self.calculate_blast_radius(
            reversibility,
            scope,
            user_cost,
            external_visibility
        )

        # Classify stakes
        stakes = self.classify_stakes(blast_radius)

        # Get protocol
        protocol = self.get_protocol(stakes)

        return {
            "operation": operation_name,
            "blast_radius": blast_radius,
            "stakes_level": stakes.value,
            "protocol": protocol,
            "breakdown": {
                "reversibility": reversibility,
                "scope": scope,
                "user_cost": user_cost,
                "external_visibility": external_visibility
            }
        }

    def interactive_mode(self):
        """Interactive question-based mode"""

        print("="*60)
        print("DECISION STAKES CALCULATOR")
        print("Human Agency Preservation Protocol")
        print("="*60)
        print()

        operation_name = input("Operation name: ").strip()
        print()

        print("Rate each dimension (0-10 scale):\n")

        print("REVERSIBILITY (10 = cannot undo):")
        print("  0 = Fully reversible (git revert, file restore)")
        print("  5 = Reversible but annoying (5-15 min work)")
        print(" 10 = Irreversible (data loss, cannot undo)")
        reversibility = float(input("Score: "))

        print("\nSCOPE (10 = affects many systems):")
        print("  0 = Local only (temp files)")
        print("  5 = Shared systems (develop branch)")
        print(" 10 = Critical systems (production, main branch)")
        scope = float(input("Score: "))

        print("\nUSER COST TO FIX (10 = hours/days):")
        print("  0 = User can fix in <1 minute")
        print("  5 = User needs 5-15 minutes")
        print(" 10 = User needs hours/days")
        user_cost = float(input("Score: "))

        print("\nEXTERNAL VISIBILITY (10 = public/customers):")
        print("  0 = Not visible to others")
        print("  5 = Visible to team")
        print(" 10 = Visible to public/customers")
        external_visibility = float(input("Score: "))

        # Calculate
        result = self.calculate_stakes(
            operation_name,
            reversibility,
            scope,
            user_cost,
            external_visibility
        )

        # Display results
        print("\n" + "="*60)
        print("RESULT")
        print("="*60)
        print(f"Operation: {result['operation']}")
        print(f"Blast Radius: {result['blast_radius']:.1f}")
        print(f"Stakes Level: {result['stakes_level']}")
        print()
        print("PROTOCOL:")
        print(f"  {result['protocol']['description']}")
        print()
        print("EXAMPLE:")
        print(f"  {result['protocol']['example']}")
        print("="*60)

    def analyze_common_operations(self) -> List[Dict]:
        """Analyze all common operations"""

        results = []

        for op_type in OperationType:
            result = self.calculate_stakes(
                op_type.operation_name,
                op_type.reversibility,
                op_type.scope,
                op_type.user_cost,
                op_type.visibility
            )
            results.append(result)

        return results

def main():
    """Main entry point"""

    parser = argparse.ArgumentParser(description="Decision Stakes Calculator")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--operation", type=str, help="Operation name")
    parser.add_argument("--reversibility", type=float, default=0.0, help="Reversibility score (0-10)")
    parser.add_argument("--scope", type=float, default=0.0, help="Scope score (0-10)")
    parser.add_argument("--user-cost", type=float, default=0.0, help="User cost to fix (0-10)")
    parser.add_argument("--visibility", type=float, default=0.0, help="External visibility (0-10)")
    parser.add_argument("--analyze-all", action="store_true", help="Analyze all common operations")

    args = parser.parse_args()

    calc = DecisionStakesCalculator()

    if args.interactive:
        calc.interactive_mode()

    elif args.analyze_all:
        results = calc.analyze_common_operations()

        print("="*60)
        print("COMMON OPERATIONS ANALYSIS")
        print("="*60)
        print()

        # Group by stakes level
        by_stakes = {
            "LOW": [],
            "MEDIUM": [],
            "HIGH": [],
            "CRITICAL": []
        }

        for result in results:
            by_stakes[result['stakes_level']].append(result)

        for level in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            print(f"\n{level} STAKES:")
            print("-" * 40)
            for result in by_stakes[level]:
                print(f"  {result['operation']}: {result['blast_radius']:.1f}")
                print(f"    {result['protocol']['description']}")

    else:
        result = calc.calculate_stakes(
            args.operation or "Unknown Operation",
            args.reversibility,
            args.scope,
            args.user_cost,
            args.visibility
        )

        print("="*60)
        print(f"OPERATION: {result['operation']}")
        print("="*60)
        print(f"Blast Radius: {result['blast_radius']:.1f}")
        print(f"Stakes Level: {result['stakes_level']}")
        print()
        print("PROTOCOL:")
        print(f"  {result['protocol']['description']}")
        print("="*60)

if __name__ == "__main__":
    main()
