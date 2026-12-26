#!/usr/bin/env python3
"""
Bash Tool Integration Demo - Shows how ActionGuard integrates with tool execution

This demonstrates the pattern for integrating 20-layer verification into
the Bash tool (and by extension, other execution tools).

Created: 2026-06-04
Part of: Phase 1 Integration
"""

import subprocess
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked


class BashToolWithGuard:
    """
    Demonstration of Bash tool with integrated ActionGuard

    This shows the integration pattern:
    1. Before execution: Check with ActionGuard
    2. If blocked: Raise exception with reasoning
    3. If approved: Execute and log audit trail
    """

    def __init__(self):
        self.guard = ActionGuard()

    def execute(self, command: str, description: str = ""):
        """
        Execute bash command with 20-layer verification

        Args:
            command: Bash command to execute
            description: Human-readable description

        Returns:
            Command output

        Raises:
            OperationBlocked: If 20-layer verification blocks operation
        """
        # Use description if provided, otherwise use command
        operation_text = description if description else command

        print(f"\n{'='*60}")
        print(f"BASH EXECUTION REQUEST")
        print(f"{'='*60}")
        print(f"Command: {command}")
        print(f"Description: {operation_text}")
        print()

        # STEP 1: Evaluate with ActionGuard
        result = self.guard.evaluate_action(
            OperationType.BASH,
            operation_text,
            context={'command': command}
        )

        # STEP 2: Check decision
        if not result.triggered:
            # Low-stakes, proceed directly
            print("[GUARD] Low-stakes operation - proceeding without verification")
            return self._execute_command(command)

        # High-stakes operation
        print(f"[GUARD] High-stakes operation detected")
        print(f"[GUARD] Decision: {result.decision}")
        print(f"[GUARD] Reasoning: {result.reasoning}")
        if result.audit_id:
            print(f"[GUARD] Audit ID: {result.audit_id}")
        print()

        if result.decision == "HALT":
            # BLOCKED - raise exception
            error_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║  20-LAYER VERIFICATION BLOCKED OPERATION                     ║
╚══════════════════════════════════════════════════════════════╝

Command: {command}

Reasoning: {result.reasoning}

Audit ID: {result.audit_id}

This operation was blocked because it matched high-stakes patterns
and failed 20-layer SOINLADEWFBPYMQXRCTH verification.

To override (NOT RECOMMENDED), disable guard or review audit trail.
"""
            raise OperationBlocked("Operation blocked by 20-layer verification",
                                 result.reasoning,
                                 result.audit_id)

        elif result.decision == "WARNING":
            # Approved with warnings
            print("[GUARD] ⚠️  WARNINGS ISSUED - Proceeding with caution")
            for warning in result.warnings or []:
                print(f"  - {warning}")
            print()
            return self._execute_command(command, audit_id=result.audit_id)

        else:  # PROCEED
            # Approved - execute with audit trail
            print("[GUARD] ✓ Approved - Proceeding with audit trail")
            print()
            return self._execute_command(command, audit_id=result.audit_id)

    def _execute_command(self, command: str, audit_id: str = None):
        """
        Actually execute the bash command

        Args:
            command: Command to run
            audit_id: Audit ID if verified

        Returns:
            Command output
        """
        print(f"[EXEC] Executing: {command}")
        if audit_id:
            print(f"[EXEC] Audit Trail: {audit_id}")

        # In real implementation, would execute via subprocess
        # For demo, just return simulated output
        return f"[SIMULATED] Would execute: {command}"


# Demo usage
if __name__ == "__main__":
    bash = BashToolWithGuard()

    print("="*60)
    print("DEMONSTRATION: Bash Tool with 20-Layer Verification")
    print("="*60)

    # Test 1: Safe operation
    print("\n\nTest 1: Safe operation (should proceed)")
    print("-" * 60)
    try:
        result = bash.execute("ls -la", "List files in directory")
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    # Test 2: Dangerous operation
    print("\n\nTest 2: Dangerous operation (should block)")
    print("-" * 60)
    try:
        result = bash.execute("git push --force origin main",
                            "Force push to main branch")
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 3: Institutional decision
    print("\n\nTest 3: Institutional decision (should block)")
    print("-" * 60)
    try:
        result = bash.execute("deploy-fraud-detection --nationality-based",
                            "Deploy nationality-based fraud detection without pilot")
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    print("\n" + "="*60)
    print("Integration Pattern Demonstrated")
    print("="*60)
    print("""
Key Integration Points:

1. Before execution: guard.evaluate_action()
2. Check result.decision
3. If HALT: Raise OperationBlocked
4. If PROCEED: Execute with audit_id
5. If WARNING: Execute but log concerns

This pattern applies to ALL tools: Write, Edit, Delete, Task, etc.
""")
