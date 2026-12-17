"""
Agent Orchestration Framework

Coordinates multiple agents for complex multi-step tasks:
- Task decomposition
- Agent coordination
- Skill execution
- Error handling

Integrates with constitutional AI and policy engine for safe execution.
"""

from .orchestrator import Orchestrator, TaskStatus
from .task_decomposer import TaskDecomposer, SubTask
from .skill_executor import SkillExecutor, SkillResult

__version__ = "1.0.0"

__all__ = [
    "Orchestrator",
    "TaskStatus",
    "TaskDecomposer",
    "SubTask",
    "SkillExecutor",
    "SkillResult",
]
