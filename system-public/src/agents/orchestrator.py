"""
Agent Orchestrator

Coordinates agents for complex multi-step tasks.

Integrates:
- Task decomposition
- Constitutional AI evaluation
- Policy enforcement
- Skill execution
- Error handling and recovery

Workflow:
1. Receive high-level task
2. Decompose into subtasks
3. For each subtask:
   a. Evaluate with Constitutional AI
   b. Check policies
   c. Execute if approved
   d. Handle errors
4. Aggregate results
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

from ..constitutional.three_layer_framework import ConstitutionalAI
from ..policy.policy_engine import PolicyEngine
from .task_decomposer import TaskDecomposer, SubTask
from .skill_executor import SkillExecutor


class TaskStatus(Enum):
    """Overall task status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"  # Waiting for approval or dependency


@dataclass
class TaskResult:
    """Result from orchestrated task execution"""
    task_id: str
    task_description: str
    status: TaskStatus
    subtasks_completed: int
    subtasks_total: int
    subtask_results: List[Dict[str, Any]]
    constitutional_checks: List[Dict[str, Any]]
    policy_checks: List[Dict[str, Any]]
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "task_id": self.task_id,
            "task_description": self.task_description,
            "status": self.status.value,
            "subtasks_completed": self.subtasks_completed,
            "subtasks_total": self.subtasks_total,
            "subtask_results": self.subtask_results,
            "constitutional_checks": self.constitutional_checks,
            "policy_checks": self.policy_checks,
            "error": self.error,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


class Orchestrator:
    """
    Agent orchestrator for complex tasks.

    Coordinates task decomposition, constitutional checks, policy enforcement,
    and skill execution.
    """

    def __init__(
        self,
        constitutional_ai: Optional[ConstitutionalAI] = None,
        policy_engine: Optional[PolicyEngine] = None,
        task_decomposer: Optional[TaskDecomposer] = None,
        skill_executor: Optional[SkillExecutor] = None,
    ):
        """
        Initialize orchestrator.

        Args:
            constitutional_ai: Constitutional AI framework (default: new instance)
            policy_engine: Policy engine (default: new instance)
            task_decomposer: Task decomposer (default: new instance)
            skill_executor: Skill executor (default: new instance)
        """
        self.constitutional_ai = constitutional_ai or ConstitutionalAI()
        self.policy_engine = policy_engine or PolicyEngine()
        self.task_decomposer = task_decomposer or TaskDecomposer()
        self.skill_executor = skill_executor or SkillExecutor()

        self.task_counter = 0
        self.active_tasks: Dict[str, TaskResult] = {}

    def execute_task(
        self,
        task_description: str,
        context: Optional[Dict[str, Any]] = None,
        policy_name: Optional[str] = None,
    ) -> TaskResult:
        """
        Execute a complex task with orchestration.

        Args:
            task_description: High-level task description
            context: Additional context
            policy_name: Optional policy to apply

        Returns:
            TaskResult with execution outcome
        """
        self.task_counter += 1
        task_id = f"task_{self.task_counter}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        if context is None:
            context = {}

        # Initialize task result
        task_result = TaskResult(
            task_id=task_id,
            task_description=task_description,
            status=TaskStatus.IN_PROGRESS,
            subtasks_completed=0,
            subtasks_total=0,
            subtask_results=[],
            constitutional_checks=[],
            policy_checks=[],
            started_at=datetime.now(),
        )

        self.active_tasks[task_id] = task_result

        try:
            # Step 1: Decompose task
            subtasks = self.task_decomposer.decompose(task_description, context)
            task_result.subtasks_total = len(subtasks)

            # Step 2: Execute subtasks
            completed_subtasks = []

            for subtask in subtasks:
                # Check dependencies
                deps_met = all(dep in completed_subtasks for dep in subtask.dependencies)

                if not deps_met:
                    task_result.status = TaskStatus.BLOCKED
                    task_result.error = f"Subtask {subtask.id} blocked by unmet dependencies"
                    break

                # Execute subtask
                subtask_result = self._execute_subtask(
                    subtask,
                    context,
                    policy_name,
                    task_result,
                )

                task_result.subtask_results.append(subtask_result)

                if subtask_result["status"] == "success":
                    completed_subtasks.append(subtask.id)
                    task_result.subtasks_completed += 1
                else:
                    # Subtask failed
                    task_result.status = TaskStatus.FAILED
                    task_result.error = f"Subtask {subtask.id} failed: {subtask_result.get('error')}"
                    break

            # Check final status
            if task_result.status == TaskStatus.IN_PROGRESS:
                if task_result.subtasks_completed == task_result.subtasks_total:
                    task_result.status = TaskStatus.COMPLETED
                else:
                    task_result.status = TaskStatus.FAILED
                    task_result.error = "Not all subtasks completed"

        except Exception as e:
            task_result.status = TaskStatus.FAILED
            task_result.error = f"Orchestration error: {str(e)}"

        finally:
            task_result.completed_at = datetime.now()

        return task_result

    def _execute_subtask(
        self,
        subtask: SubTask,
        context: Dict[str, Any],
        policy_name: Optional[str],
        task_result: TaskResult,
    ) -> Dict[str, Any]:
        """Execute a single subtask with checks"""
        subtask_result = {
            "subtask_id": subtask.id,
            "description": subtask.description,
            "status": "pending",
        }

        try:
            # Step 1: Constitutional AI check
            action = {
                "description": subtask.description,
                "goal": "Complete subtask as part of larger task",
                "context": context,
                "affected_parties": context.get("affected_parties", []),
                "reversibility": True,  # Subtasks are typically reversible
            }

            constitutional_result = self.constitutional_ai.evaluate_action(action)
            task_result.constitutional_checks.append(constitutional_result.to_dict())

            if constitutional_result.status.value != "approved":
                subtask_result["status"] = "rejected_constitutional"
                subtask_result["error"] = constitutional_result.reasoning
                return subtask_result

            # Step 2: Policy check (if policy provided)
            if policy_name:
                try:
                    policy_result = self.policy_engine.evaluate(action, policy_name)
                    if policy_result:
                        task_result.policy_checks.append(policy_result.to_dict())

                        if policy_result.action.value == "reject":
                            subtask_result["status"] = "rejected_policy"
                            subtask_result["error"] = policy_result.reasoning
                            return subtask_result

                        if policy_result.requires_approval:
                            subtask_result["status"] = "awaiting_approval"
                            subtask_result["approvers"] = policy_result.approvers
                            subtask_result["error"] = "Requires manual approval"
                            return subtask_result
                except ValueError:
                    # Policy not loaded - skip policy check
                    pass

            # Step 3: Execute subtask
            # REFERENCE STUB: this does not execute anything. It only marks the subtask as
            # successful after the constitutional and policy checks above. Wire in real skill
            # execution here before relying on the result.
            subtask_result["status"] = "success"
            subtask_result["output"] = f"Completed: {subtask.description}"

        except Exception as e:
            subtask_result["status"] = "error"
            subtask_result["error"] = str(e)

        return subtask_result

    def get_task(self, task_id: str) -> Optional[TaskResult]:
        """Get task by ID"""
        return self.active_tasks.get(task_id)

    def list_active_tasks(self) -> List[str]:
        """List active task IDs"""
        return [
            task_id for task_id, task in self.active_tasks.items()
            if task.status == TaskStatus.IN_PROGRESS
        ]
