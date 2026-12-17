"""
Task Decomposer

Breaks down complex tasks into manageable subtasks.

Example:
    Task: "Build a news verification system"

    Subtasks:
    1. Design entity schemas (news sources, claims, fact-checkers)
    2. Create verification patterns (source credibility, multi-source triangulation)
    3. Implement verification service
    4. Add policy rules for verification workflow
    5. Test with real news sources
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SubTask:
    """A subtask within a larger task"""
    id: str
    description: str
    priority: TaskPriority
    dependencies: List[str]  # IDs of subtasks that must complete first
    estimated_time: Optional[str] = None  # e.g., "2 hours", "1 day"
    assigned_to: Optional[str] = None
    skills_required: List[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.skills_required is None:
            self.skills_required = []
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "description": self.description,
            "priority": self.priority.value,
            "dependencies": self.dependencies,
            "estimated_time": self.estimated_time,
            "assigned_to": self.assigned_to,
            "skills_required": self.skills_required,
            "metadata": self.metadata,
        }


class TaskDecomposer:
    """
    Decomposes complex tasks into subtasks.

    Uses heuristics and patterns to break down tasks intelligently.
    """

    def decompose(
        self,
        task_description: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> List[SubTask]:
        """
        Decompose a task into subtasks.

        Args:
            task_description: High-level task description
            context: Additional context (constraints, resources, etc.)

        Returns:
            List of SubTasks in execution order
        """
        if context is None:
            context = {}

        # Analyze task type
        task_type = self._identify_task_type(task_description)

        # Generate subtasks based on type
        if task_type == "implementation":
            return self._decompose_implementation(task_description, context)
        elif task_type == "research":
            return self._decompose_research(task_description, context)
        elif task_type == "analysis":
            return self._decompose_analysis(task_description, context)
        else:
            return self._decompose_generic(task_description, context)

    def _identify_task_type(self, description: str) -> str:
        """Identify the type of task"""
        description_lower = description.lower()

        if any(kw in description_lower for kw in ["implement", "build", "create", "develop"]):
            return "implementation"
        elif any(kw in description_lower for kw in ["research", "investigate", "explore", "study"]):
            return "research"
        elif any(kw in description_lower for kw in ["analyze", "evaluate", "assess", "review"]):
            return "analysis"
        else:
            return "generic"

    def _decompose_implementation(
        self,
        description: str,
        context: Dict[str, Any],
    ) -> List[SubTask]:
        """Decompose an implementation task"""
        subtasks = []

        # Phase 1: Design
        subtasks.append(SubTask(
            id="design_1",
            description="Design architecture and data models",
            priority=TaskPriority.HIGH,
            dependencies=[],
            estimated_time="2-4 hours",
            skills_required=["system_design", "data_modeling"],
        ))

        # Phase 2: Implementation
        subtasks.append(SubTask(
            id="implement_2",
            description="Implement core functionality",
            priority=TaskPriority.HIGH,
            dependencies=["design_1"],
            estimated_time="4-8 hours",
            skills_required=["programming", "testing"],
        ))

        # Phase 3: Integration
        subtasks.append(SubTask(
            id="integrate_3",
            description="Integrate with existing systems",
            priority=TaskPriority.MEDIUM,
            dependencies=["implement_2"],
            estimated_time="2-4 hours",
            skills_required=["integration", "api_design"],
        ))

        # Phase 4: Testing
        subtasks.append(SubTask(
            id="test_4",
            description="Test implementation thoroughly",
            priority=TaskPriority.HIGH,
            dependencies=["integrate_3"],
            estimated_time="2-3 hours",
            skills_required=["testing", "qa"],
        ))

        # Phase 5: Documentation
        subtasks.append(SubTask(
            id="document_5",
            description="Write documentation and examples",
            priority=TaskPriority.MEDIUM,
            dependencies=["test_4"],
            estimated_time="1-2 hours",
            skills_required=["documentation", "technical_writing"],
        ))

        return subtasks

    def _decompose_research(
        self,
        description: str,
        context: Dict[str, Any],
    ) -> List[SubTask]:
        """Decompose a research task"""
        subtasks = []

        subtasks.append(SubTask(
            id="gather_1",
            description="Gather information from sources",
            priority=TaskPriority.HIGH,
            dependencies=[],
            estimated_time="2-4 hours",
            skills_required=["research", "information_gathering"],
        ))

        subtasks.append(SubTask(
            id="analyze_2",
            description="Analyze and synthesize findings",
            priority=TaskPriority.HIGH,
            dependencies=["gather_1"],
            estimated_time="2-3 hours",
            skills_required=["analysis", "synthesis"],
        ))

        subtasks.append(SubTask(
            id="document_3",
            description="Document research findings",
            priority=TaskPriority.MEDIUM,
            dependencies=["analyze_2"],
            estimated_time="1-2 hours",
            skills_required=["documentation", "writing"],
        ))

        return subtasks

    def _decompose_analysis(
        self,
        description: str,
        context: Dict[str, Any],
    ) -> List[SubTask]:
        """Decompose an analysis task"""
        subtasks = []

        subtasks.append(SubTask(
            id="collect_1",
            description="Collect data for analysis",
            priority=TaskPriority.HIGH,
            dependencies=[],
            estimated_time="1-2 hours",
            skills_required=["data_collection"],
        ))

        subtasks.append(SubTask(
            id="analyze_2",
            description="Perform analysis",
            priority=TaskPriority.HIGH,
            dependencies=["collect_1"],
            estimated_time="2-4 hours",
            skills_required=["analysis", "critical_thinking"],
        ))

        subtasks.append(SubTask(
            id="report_3",
            description="Generate analysis report",
            priority=TaskPriority.MEDIUM,
            dependencies=["analyze_2"],
            estimated_time="1-2 hours",
            skills_required=["reporting", "visualization"],
        ))

        return subtasks

    def _decompose_generic(
        self,
        description: str,
        context: Dict[str, Any],
    ) -> List[SubTask]:
        """Decompose a generic task"""
        # For generic tasks, create a simple sequential breakdown
        subtasks = []

        subtasks.append(SubTask(
            id="step_1",
            description=f"Plan approach for: {description}",
            priority=TaskPriority.HIGH,
            dependencies=[],
            estimated_time="1 hour",
            skills_required=["planning"],
        ))

        subtasks.append(SubTask(
            id="step_2",
            description=f"Execute: {description}",
            priority=TaskPriority.HIGH,
            dependencies=["step_1"],
            estimated_time="2-4 hours",
            skills_required=["execution"],
        ))

        subtasks.append(SubTask(
            id="step_3",
            description="Review and finalize",
            priority=TaskPriority.MEDIUM,
            dependencies=["step_2"],
            estimated_time="1 hour",
            skills_required=["review", "quality_control"],
        ))

        return subtasks

    def get_next_subtask(self, subtasks: List[SubTask], completed: List[str]) -> Optional[SubTask]:
        """
        Get the next subtask to execute.

        Args:
            subtasks: All subtasks
            completed: IDs of completed subtasks

        Returns:
            Next subtask to execute, or None if all done or blocked
        """
        for subtask in subtasks:
            # Skip if already completed
            if subtask.id in completed:
                continue

            # Check if dependencies are met
            deps_met = all(dep in completed for dep in subtask.dependencies)

            if deps_met:
                return subtask

        return None  # All done or blocked
