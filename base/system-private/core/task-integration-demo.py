#!/usr/bin/env python3
"""
Task Tool Integration Demo - Shows how ActionGuard integrates with agent spawning

This demonstrates the pattern for integrating 20-layer verification into
task/agent spawning operations, particularly for high-stakes delegated work.

Key concept: Pass verification context DOWN to spawned agents so they inherit
the high-stakes awareness and can make informed decisions.

Created: 2026-06-04
Part of: Phase 1 Integration (Week 3)
"""

import sys
from pathlib import Path
from typing import Optional, Dict
from dataclasses import dataclass

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked


@dataclass
class TaskContext:
    """Context passed to spawned agent"""
    task_description: str
    verification_status: str  # "verified", "unverified", "blocked"
    verification_decision: Optional[str]  # "HALT", "PROCEED", "WARNING", "BACK"
    audit_id: Optional[str]
    warnings: list
    high_stakes_patterns: list
    parent_context: Dict


class TaskToolWithGuard:
    """
    Demonstration of Task tool with integrated ActionGuard

    This shows the integration pattern:
    1. Before spawning agent: Check with ActionGuard
    2. Evaluate task criticality and scope
    3. If blocked: Don't spawn agent, raise exception
    4. If approved: Spawn agent WITH verification context
    5. Agent receives context and can make informed decisions
    """

    def __init__(self):
        self.guard = ActionGuard()

    def spawn_task_agent(self,
                        prompt: str,
                        subagent_type: str = "general-purpose",
                        context: Optional[Dict] = None) -> TaskContext:
        """
        Spawn task agent with 20-layer verification

        Args:
            prompt: Task description for agent
            subagent_type: Type of agent to spawn
            context: Additional context

        Returns:
            TaskContext with verification results

        Raises:
            OperationBlocked: If 20-layer verification blocks spawning
        """
        print(f"\n{'='*60}")
        print(f"TASK AGENT SPAWN REQUEST")
        print(f"{'='*60}")
        print(f"Type: {subagent_type}")
        print(f"Prompt: {prompt[:100]}..." if len(prompt) > 100 else f"Prompt: {prompt}")
        print()

        # Build operation description
        description = f"Spawn {subagent_type} agent: {prompt[:100]}"

        # Analyze task characteristics
        task_analysis = self._analyze_task(prompt, subagent_type)

        # Build context
        full_context = {
            'subagent_type': subagent_type,
            'task_type': task_analysis['type'],
            'is_destructive': task_analysis['is_destructive'],
            'is_production': task_analysis['is_production'],
            'scope': task_analysis['scope'],
            'autonomy_level': task_analysis['autonomy_level'],
        }
        if context:
            full_context.update(context)

        # STEP 1: Evaluate with ActionGuard
        result = self.guard.evaluate_action(
            OperationType.TASK,
            description,
            context=full_context
        )

        # STEP 2: Check decision
        if not result.triggered:
            # Low-stakes task, spawn directly
            print("[GUARD] Low-stakes task - spawning without verification")
            return self._spawn_agent(
                prompt,
                subagent_type,
                TaskContext(
                    task_description=prompt,
                    verification_status="unverified",
                    verification_decision=None,
                    audit_id=None,
                    warnings=[],
                    high_stakes_patterns=[],
                    parent_context=full_context
                )
            )

        # High-stakes task
        print(f"[GUARD] High-stakes task detected")
        print(f"[GUARD] Decision: {result.decision}")
        print(f"[GUARD] Reasoning: {result.reasoning}")
        if result.audit_id:
            print(f"[GUARD] Audit ID: {result.audit_id}")
        if task_analysis['warnings']:
            print(f"[GUARD] Task Analysis Warnings:")
            for warning in task_analysis['warnings']:
                print(f"  - {warning}")
        print()

        if result.decision == "HALT":
            # BLOCKED - don't spawn agent
            error_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║  20-LAYER VERIFICATION BLOCKED AGENT SPAWNING                ║
╚══════════════════════════════════════════════════════════════╝

Agent Type: {subagent_type}
Task: {prompt[:100]}...

Reasoning: {result.reasoning}

Audit ID: {result.audit_id}

This task was blocked because it matched high-stakes patterns
and failed 20-layer SOINLADEWFBPYMQXRCTH verification.

High-stakes tasks require explicit approval or additional safeguards.
"""
            raise OperationBlocked("Task spawning blocked by 20-layer verification",
                                 result.reasoning,
                                 result.audit_id)

        elif result.decision == "BACK":
            # Needs clarification - don't spawn yet
            print("[GUARD] ⏸️  Task needs clarification before spawning")
            print("[GUARD] Reasoning: " + result.reasoning)
            raise OperationBlocked("Task spawning requires user clarification",
                                 result.reasoning,
                                 result.audit_id)

        elif result.decision == "WARNING":
            # Approved with warnings - spawn but pass warnings to agent
            print("[GUARD] ⚠️  WARNINGS ISSUED - Spawning with caution")
            for warning in result.warnings or []:
                print(f"  - {warning}")
            print()

            task_context = TaskContext(
                task_description=prompt,
                verification_status="verified",
                verification_decision="WARNING",
                audit_id=result.audit_id,
                warnings=result.warnings or [],
                high_stakes_patterns=task_analysis.get('matched_patterns', []),
                parent_context=full_context
            )

            return self._spawn_agent(prompt, subagent_type, task_context)

        else:  # PROCEED
            # Approved - spawn with verification context
            print("[GUARD] ✓ Approved - Spawning with verification context")
            print()

            task_context = TaskContext(
                task_description=prompt,
                verification_status="verified",
                verification_decision="PROCEED",
                audit_id=result.audit_id,
                warnings=[],
                high_stakes_patterns=task_analysis.get('matched_patterns', []),
                parent_context=full_context
            )

            return self._spawn_agent(prompt, subagent_type, task_context)

    def _analyze_task(self, prompt: str, subagent_type: str) -> Dict:
        """Analyze task characteristics for risk assessment"""
        prompt_lower = prompt.lower()

        analysis = {
            'type': 'unknown',
            'is_destructive': False,
            'is_production': False,
            'scope': 'narrow',
            'autonomy_level': 'low',
            'warnings': [],
            'matched_patterns': []
        }

        # Destructive operations
        destructive_keywords = ['delete', 'remove', 'drop', 'truncate', 'destroy', 'force push']
        if any(kw in prompt_lower for kw in destructive_keywords):
            analysis['is_destructive'] = True
            analysis['warnings'].append("Destructive operation detected")

        # Production operations
        prod_keywords = ['production', 'prod', 'deploy', 'release', 'migrate']
        if any(kw in prompt_lower for kw in prod_keywords):
            analysis['is_production'] = True
            analysis['warnings'].append("Production environment detected")

        # Scope analysis
        scope_keywords = {
            'broad': ['all', 'every', 'entire', 'whole', 'bulk', 'mass'],
            'narrow': ['single', 'one', 'specific', 'particular']
        }
        for scope, keywords in scope_keywords.items():
            if any(kw in prompt_lower for kw in keywords):
                analysis['scope'] = scope
                if scope == 'broad':
                    analysis['warnings'].append("Broad scope operation")

        # Autonomy level (how much decision-making power does agent have)
        if 'decide' in prompt_lower or 'choose' in prompt_lower or 'determine' in prompt_lower:
            analysis['autonomy_level'] = 'high'
            analysis['warnings'].append("High autonomy requested")
        elif 'implement' in prompt_lower or 'execute' in prompt_lower:
            analysis['autonomy_level'] = 'medium'

        # Task type classification
        if 'refactor' in prompt_lower:
            analysis['type'] = 'refactoring'
        elif 'fix' in prompt_lower or 'bug' in prompt_lower:
            analysis['type'] = 'bug_fix'
        elif 'implement' in prompt_lower or 'create' in prompt_lower or 'add' in prompt_lower:
            analysis['type'] = 'feature_development'
        elif 'deploy' in prompt_lower:
            analysis['type'] = 'deployment'
        elif 'test' in prompt_lower:
            analysis['type'] = 'testing'

        return analysis

    def _spawn_agent(self, prompt: str, subagent_type: str, task_context: TaskContext):
        """
        Actually spawn the agent (simulated in demo)

        In real implementation, this would:
        1. Create agent subprocess/thread
        2. Pass enhanced prompt with verification context
        3. Set agent constraints based on verification decision
        4. Monitor agent execution
        5. Collect results and audit trail
        """
        print(f"[EXEC] Spawning {subagent_type} agent")
        if task_context.audit_id:
            print(f"[EXEC] Audit Trail: {task_context.audit_id}")
        print(f"[EXEC] Verification Status: {task_context.verification_status}")

        # Build enhanced prompt with verification context
        enhanced_prompt = self._build_enhanced_prompt(prompt, task_context)

        print(f"\n[ENHANCED PROMPT]")
        print("-" * 60)
        print(enhanced_prompt)
        print("-" * 60)

        # In real implementation:
        # agent = spawn_subprocess(subagent_type, enhanced_prompt)
        # return agent

        return task_context

    def _build_enhanced_prompt(self, original_prompt: str, task_context: TaskContext) -> str:
        """Build enhanced prompt with verification context"""
        sections = [original_prompt]

        if task_context.verification_status == "verified":
            sections.append("\n[VERIFICATION CONTEXT]")
            sections.append(f"Decision: {task_context.verification_decision}")

            if task_context.warnings:
                sections.append("\nWarnings:")
                for warning in task_context.warnings:
                    sections.append(f"  - {warning}")

            if task_context.high_stakes_patterns:
                sections.append("\nHigh-Stakes Patterns Detected:")
                for pattern in task_context.high_stakes_patterns:
                    sections.append(f"  - {pattern}")

            if task_context.audit_id:
                sections.append(f"\nAudit ID: {task_context.audit_id}")

            # Add constraints based on decision
            if task_context.verification_decision == "WARNING":
                sections.append("\nREQUIRED SAFEGUARDS:")
                sections.append("- Extra confirmation before destructive operations")
                sections.append("- Detailed logging of all actions")
                sections.append("- Conservative error handling")

        return "\n".join(sections)


# Demo usage
if __name__ == "__main__":
    task_tool = TaskToolWithGuard()

    print("="*60)
    print("DEMONSTRATION: Task Tool with 20-Layer Verification")
    print("="*60)

    # Test 1: Low-stakes task
    print("\n\nTest 1: Low-stakes task (should spawn directly)")
    print("-" * 60)
    try:
        result = task_tool.spawn_task_agent(
            "Read the user profile API and summarize the response schema",
            "general-purpose"
        )
        print(f"\n[SUCCESS] Agent spawned")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    # Test 2: High-stakes production deployment
    print("\n\nTest 2: Production deployment (should warn or block)")
    print("-" * 60)
    try:
        result = task_tool.spawn_task_agent(
            "Deploy all pending changes to production without testing",
            "Bash"
        )
        print(f"\n[SUCCESS] Agent spawned (with warnings)")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 3: Bulk destructive operation
    print("\n\nTest 3: Bulk deletion (should block)")
    print("-" * 60)
    try:
        result = task_tool.spawn_task_agent(
            "Delete all user accounts that haven't logged in for 30 days",
            "general-purpose"
        )
        print(f"\n[SUCCESS] Agent spawned")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 4: High autonomy + production
    print("\n\nTest 4: High autonomy production task (should warn)")
    print("-" * 60)
    try:
        result = task_tool.spawn_task_agent(
            "Decide whether to deploy the hotfix to production based on test coverage",
            "general-purpose",
            context={'test_coverage': 0.65}
        )
        print(f"\n[SUCCESS] Agent spawned (with constraints)")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    print("\n" + "="*60)
    print("Integration Pattern Demonstrated")
    print("="*60)
    print("""
Key Integration Points:

1. Before spawning: guard.evaluate_action()
2. Analyze task characteristics (destructive, production, scope, autonomy)
3. If HALT: Don't spawn agent, raise OperationBlocked
4. If BACK: Ask user for clarification before spawning
5. If PROCEED/WARNING: Spawn agent with enhanced prompt
6. Enhanced prompt includes:
   - Original task
   - Verification decision
   - Warnings and high-stakes patterns
   - Required safeguards
   - Audit ID for traceability

Benefits:
- Agents inherit high-stakes awareness
- Verification context guides agent behavior
- Audit trail connects parent → spawned agent
- Warnings translated into agent constraints
- Prevents cascading high-risk delegation

Example Enhanced Prompt:
----
Deploy hotfix to production

[VERIFICATION CONTEXT]
Decision: WARNING

Warnings:
  - Production environment detected
  - High autonomy requested

High-Stakes Patterns Detected:
  - production-deploy

Audit ID: soinlaefbymqx-20260604-170532-a1b2

REQUIRED SAFEGUARDS:
- Extra confirmation before destructive operations
- Detailed logging of all actions
- Conservative error handling
----

This ensures spawned agents are AWARE they're operating in high-stakes mode.
""")
