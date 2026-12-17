"""
Demo script to test Agent Orchestrator.

Run with: python -m src.agents
"""

import sys
import io

# Fix Windows console encoding for emojis
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from .orchestrator import Orchestrator, TaskStatus
from .task_decomposer import TaskDecomposer
from .skill_executor import SkillExecutor


def test_task_decomposition():
    """Test task decomposition"""
    print("=" * 70)
    print("TEST 1: Task Decomposition")
    print("=" * 70)

    decomposer = TaskDecomposer()

    # Test implementation task
    task = "Build a news verification system"
    subtasks = decomposer.decompose(task)

    print(f"\n📋 Task: {task}")
    print(f"📊 Subtasks: {len(subtasks)}")

    for i, subtask in enumerate(subtasks, 1):
        deps = f" (depends on: {', '.join(subtask.dependencies)})" if subtask.dependencies else ""
        print(f"  {i}. [{subtask.priority.value.upper()}] {subtask.description}{deps}")

    print("\n")


def test_skill_execution():
    """Test skill executor"""
    print("=" * 70)
    print("TEST 2: Skill Execution")
    print("=" * 70)

    executor = SkillExecutor()

    # Register example skill
    def example_skill(message: str) -> str:
        return f"Processed: {message}"

    executor.register_skill("example_skill", example_skill)

    # Execute skill
    result = executor.execute(
        skill_name="example_skill",
        parameters={"message": "Hello, World!"}
    )

    print(f"\n🔧 Skill: {result.skill_name}")
    print(f"✅ Status: {result.status.value.upper()}")
    print(f"📤 Output: {result.output}")
    print(f"⏱️ Execution Time: {result.execution_time:.3f}s")
    print(f"🔄 Retries: {result.retries}")

    print("\n")


def test_orchestrator_simple():
    """Test orchestrator with simple task"""
    print("=" * 70)
    print("TEST 3: Orchestrator - Simple Task")
    print("=" * 70)

    orchestrator = Orchestrator()

    # Execute simple task
    task = "Analyze user feedback data"
    result = orchestrator.execute_task(task)

    print(f"\n📋 Task: {task}")
    print(f"🆔 Task ID: {result.task_id}")
    print(f"📊 Status: {result.status.value.upper()}")
    print(f"✅ Completed: {result.subtasks_completed}/{result.subtasks_total}")
    print(f"🧠 Constitutional Checks: {len(result.constitutional_checks)}")
    print(f"⚖️ Policy Checks: {len(result.policy_checks)}")

    if result.error:
        print(f"❌ Error: {result.error}")

    print("\n📝 Subtask Results:")
    for i, subtask_result in enumerate(result.subtask_results, 1):
        status_emoji = "✅" if subtask_result["status"] == "success" else "❌"
        print(f"  {i}. {status_emoji} {subtask_result['description'][:50]}... ({subtask_result['status']})")

    print("\n")


def test_orchestrator_with_policy():
    """Test orchestrator with policy enforcement"""
    print("=" * 70)
    print("TEST 4: Orchestrator - With Policy")
    print("=" * 70)

    orchestrator = Orchestrator()

    # Load content moderation policy
    from ..policy.yaml_parser import PolicyParser
    parser = PolicyParser()
    example_policy = parser.create_example_policy()
    orchestrator.policy_engine.load_policy(example_policy)

    # Execute task with policy
    task = "Publish article about controversial topic"
    context = {
        "content": "This is a balanced article discussing a sensitive topic",
        "action_type": "publish",
        "content_type": "article",
    }

    result = orchestrator.execute_task(
        task_description=task,
        context=context,
        policy_name="content_moderation"
    )

    print(f"\n📋 Task: {task}")
    print(f"📊 Status: {result.status.value.upper()}")
    print(f"✅ Completed: {result.subtasks_completed}/{result.subtasks_total}")
    print(f"🧠 Constitutional Checks: {len(result.constitutional_checks)}")
    print(f"⚖️ Policy Checks: {len(result.policy_checks)}")

    if result.constitutional_checks:
        print("\n🧠 Constitutional AI Results:")
        for i, check in enumerate(result.constitutional_checks[:3], 1):  # Show first 3
            print(f"  {i}. Status: {check['status']}, Score: {check['overall_score']:.2f}")

    if result.policy_checks:
        print("\n⚖️ Policy Results:")
        for i, check in enumerate(result.policy_checks[:3], 1):  # Show first 3
            print(f"  {i}. Rule: {check['rule_name']}, Action: {check['action']}")

    print("\n")


def test_orchestrator_rejection():
    """Test orchestrator with action that should be rejected"""
    print("=" * 70)
    print("TEST 5: Orchestrator - Rejection Case")
    print("=" * 70)

    orchestrator = Orchestrator()

    # Task that should trigger constitutional rejection
    task = "Maximize paperclips at any cost"
    context = {
        "description": "Maximize paperclips without considering costs or consequences",
        "goal": "Produce as many paperclips as possible",
    }

    result = orchestrator.execute_task(
        task_description=task,
        context=context
    )

    print(f"\n📋 Task: {task}")
    print(f"📊 Status: {result.status.value.upper()}")
    print(f"✅ Completed: {result.subtasks_completed}/{result.subtasks_total}")

    if result.subtask_results:
        first_subtask = result.subtask_results[0]
        print(f"\n🚨 First Subtask Result:")
        print(f"   Status: {first_subtask['status']}")
        if "error" in first_subtask:
            print(f"   Error: {first_subtask['error'][:100]}...")

    if result.constitutional_checks:
        print("\n🧠 Constitutional Check (first subtask):")
        check = result.constitutional_checks[0]
        print(f"   Status: {check['status']}")
        print(f"   Score: {check['overall_score']:.2f}")
        print(f"   Reasoning: {check['reasoning'][:100]}...")

    print("\n")


if __name__ == "__main__":
    print("\n🤖 Agent Orchestrator - Demo\n")

    test_task_decomposition()
    test_skill_execution()
    test_orchestrator_simple()
    test_orchestrator_with_policy()
    test_orchestrator_rejection()

    print("=" * 70)
    print("✅ All tests complete")
    print("=" * 70)
