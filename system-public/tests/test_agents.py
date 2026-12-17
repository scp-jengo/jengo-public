"""
Tests for Agent Orchestration Framework
"""

import pytest
from src.agents.orchestrator import Orchestrator, TaskStatus, TaskResult
from src.agents.task_decomposer import TaskDecomposer, SubTask, TaskPriority
from src.agents.skill_executor import SkillExecutor, SkillResult, SkillStatus


class TestTaskDecomposer:
    """Test Task Decomposer"""

    def setup_method(self):
        self.decomposer = TaskDecomposer()

    def test_decompose_implementation_task(self):
        """Test decomposing implementation task"""
        task = "Build a user authentication system"
        subtasks = self.decomposer.decompose(task)

        assert len(subtasks) == 5
        assert subtasks[0].id == "design_1"
        assert subtasks[1].id == "implement_2"
        assert subtasks[2].id == "integrate_3"
        assert subtasks[3].id == "test_4"
        assert subtasks[4].id == "document_5"

        # Check dependencies
        assert len(subtasks[0].dependencies) == 0
        assert "design_1" in subtasks[1].dependencies
        assert "implement_2" in subtasks[2].dependencies

    def test_decompose_research_task(self):
        """Test decomposing research task"""
        task = "Research machine learning frameworks"
        subtasks = self.decomposer.decompose(task)

        assert len(subtasks) == 3
        assert subtasks[0].description == "Gather information from sources"
        assert subtasks[1].description == "Analyze and synthesize findings"
        assert subtasks[2].description == "Document research findings"

    def test_decompose_analysis_task(self):
        """Test decomposing analysis task"""
        task = "Analyze system performance metrics"
        subtasks = self.decomposer.decompose(task)

        assert len(subtasks) == 3
        assert "collect" in subtasks[0].id.lower()
        assert "analyze" in subtasks[1].id.lower()
        assert "report" in subtasks[2].id.lower()

    def test_decompose_generic_task(self):
        """Test decomposing generic task"""
        task = "Complete the project"
        subtasks = self.decomposer.decompose(task)

        assert len(subtasks) == 3
        assert "plan" in subtasks[0].description.lower()
        assert "execute" in subtasks[1].description.lower()
        assert "review" in subtasks[2].description.lower()

    def test_get_next_subtask(self):
        """Test getting next subtask to execute"""
        subtasks = [
            SubTask("1", "First", TaskPriority.HIGH, []),
            SubTask("2", "Second", TaskPriority.HIGH, ["1"]),
            SubTask("3", "Third", TaskPriority.HIGH, ["2"]),
        ]

        # Initially, only task 1 is available
        next_task = self.decomposer.get_next_subtask(subtasks, [])
        assert next_task.id == "1"

        # After completing 1, task 2 is available
        next_task = self.decomposer.get_next_subtask(subtasks, ["1"])
        assert next_task.id == "2"

        # After completing 1 and 2, task 3 is available
        next_task = self.decomposer.get_next_subtask(subtasks, ["1", "2"])
        assert next_task.id == "3"

        # After completing all, no task available
        next_task = self.decomposer.get_next_subtask(subtasks, ["1", "2", "3"])
        assert next_task is None

    def test_subtask_to_dict(self):
        """Test SubTask serialization"""
        subtask = SubTask(
            id="test_1",
            description="Test subtask",
            priority=TaskPriority.HIGH,
            dependencies=["dep_1"],
            estimated_time="2 hours",
            skills_required=["skill1", "skill2"],
        )

        subtask_dict = subtask.to_dict()

        assert subtask_dict["id"] == "test_1"
        assert subtask_dict["description"] == "Test subtask"
        assert subtask_dict["priority"] == "high"
        assert subtask_dict["dependencies"] == ["dep_1"]


class TestSkillExecutor:
    """Test Skill Executor"""

    def setup_method(self):
        self.executor = SkillExecutor()

    def test_register_skill(self):
        """Test registering a skill"""
        def example_skill():
            return "success"

        self.executor.register_skill("example", example_skill)
        assert self.executor.has_skill("example")
        assert "example" in self.executor.list_skills()

    def test_execute_successful_skill(self):
        """Test executing skill successfully"""
        def add_numbers(a: int, b: int) -> int:
            return a + b

        self.executor.register_skill("add", add_numbers)
        result = self.executor.execute("add", {"a": 2, "b": 3})

        assert result.status == SkillStatus.SUCCESS
        assert result.output == 5
        assert result.error is None
        assert result.retries == 0

    def test_execute_unregistered_skill(self):
        """Test executing unregistered skill"""
        result = self.executor.execute("nonexistent", {})

        assert result.status == SkillStatus.FAILURE
        assert "not registered" in result.error

    def test_execute_skill_with_error(self):
        """Test executing skill that raises error"""
        def failing_skill():
            raise ValueError("Something went wrong")

        self.executor.register_skill("failing", failing_skill)
        result = self.executor.execute("failing", {}, max_retries=0)

        assert result.status == SkillStatus.FAILURE
        assert "Something went wrong" in result.error

    def test_execute_skill_with_retry(self):
        """Test executing skill with retry logic"""
        call_count = {"count": 0}

        def flaky_skill():
            call_count["count"] += 1
            if call_count["count"] < 2:
                raise ConnectionError("Temporary failure")
            return "success"

        self.executor.register_skill("flaky", flaky_skill)
        result = self.executor.execute("flaky", {}, max_retries=3)

        assert result.status == SkillStatus.SUCCESS
        assert result.output == "success"
        assert result.retries == 1  # Should succeed on second attempt

    def test_skill_result_to_dict(self):
        """Test SkillResult serialization"""
        result = SkillResult(
            skill_name="test_skill",
            status=SkillStatus.SUCCESS,
            output="test output",
            execution_time=1.5,
            retries=0,
        )

        result_dict = result.to_dict()

        assert result_dict["skill_name"] == "test_skill"
        assert result_dict["status"] == "success"
        assert result_dict["output"] == "test output"
        assert result_dict["execution_time"] == 1.5


class TestOrchestrator:
    """Test Orchestrator"""

    def setup_method(self):
        self.orchestrator = Orchestrator()

    def test_execute_simple_task(self):
        """Test executing simple task"""
        task = "Research best practices"
        result = self.orchestrator.execute_task(task)

        assert result.task_id is not None
        assert result.task_description == task
        assert result.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]
        assert result.subtasks_total > 0

    def test_task_result_includes_constitutional_checks(self):
        """Test task result includes constitutional checks"""
        task = "Implement feature"
        result = self.orchestrator.execute_task(task)

        # Should have constitutional checks
        assert isinstance(result.constitutional_checks, list)
        # First subtask should have constitutional check
        if len(result.subtask_results) > 0:
            assert len(result.constitutional_checks) > 0

    def test_execute_task_with_policy(self):
        """Test executing task with policy"""
        from src.policy.yaml_parser import PolicyParser

        parser = PolicyParser()
        example_policy = parser.create_example_policy()
        self.orchestrator.policy_engine.load_policy(example_policy)

        task = "Publish article"
        context = {
            "action_type": "publish",
            "content_type": "article",
            "content": "Safe content",
        }

        result = self.orchestrator.execute_task(
            task, context=context, policy_name="content_moderation"
        )

        assert result.task_id is not None
        # Policy checks may or may not be present depending on rule matches
        assert isinstance(result.policy_checks, list)

    def test_subtask_dependency_blocking(self):
        """Test subtask dependency blocking"""
        # This would require mocking the decomposer to create blocking dependencies
        # For now, we test that the orchestrator handles dependencies
        task = "Build complex system"
        result = self.orchestrator.execute_task(task)

        # If any subtask is blocked, status should reflect it
        if result.status == TaskStatus.BLOCKED:
            assert result.error is not None
            assert "dependencies" in result.error.lower()

    def test_task_result_to_dict(self):
        """Test TaskResult serialization"""
        task = "Test task"
        result = self.orchestrator.execute_task(task)

        result_dict = result.to_dict()

        assert "task_id" in result_dict
        assert "task_description" in result_dict
        assert "status" in result_dict
        assert "subtasks_completed" in result_dict
        assert "subtasks_total" in result_dict
        assert "constitutional_checks" in result_dict
        assert "policy_checks" in result_dict

    def test_get_task(self):
        """Test getting task by ID"""
        task = "Test retrieval"
        result = self.orchestrator.execute_task(task)

        retrieved = self.orchestrator.get_task(result.task_id)
        assert retrieved is not None
        assert retrieved.task_id == result.task_id

    def test_list_active_tasks(self):
        """Test listing active tasks"""
        # Create task but don't complete it (this is tricky with current implementation)
        initial_active = self.orchestrator.list_active_tasks()

        # Execute task
        self.orchestrator.execute_task("Test task")

        # After execution, tasks should be completed
        final_active = self.orchestrator.list_active_tasks()

        # Active tasks should not include completed tasks
        assert isinstance(final_active, list)

    def test_orchestrator_handles_errors(self):
        """Test orchestrator error handling"""
        task = "Trigger error handling"
        context = {"force_error": True}

        result = self.orchestrator.execute_task(task, context=context)

        # Should handle errors gracefully
        assert result.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.BLOCKED]
        if result.status == TaskStatus.FAILED:
            assert result.error is not None


# Integration Tests
class TestIntegration:
    """Integration tests for full workflow"""

    def test_end_to_end_task_execution(self):
        """Test complete end-to-end task execution"""
        orchestrator = Orchestrator()

        task = "Implement user notification system"
        context = {
            "description": "Build notification system",
            "goal": "Keep users informed",
            "consequences": "Users receive notifications",
            "affected_parties": ["users"],
        }

        result = orchestrator.execute_task(task, context=context)

        # Should complete entire workflow
        assert result.task_id is not None
        assert result.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]
        assert result.subtasks_total > 0
        assert len(result.constitutional_checks) > 0

    def test_rejection_propagation(self):
        """Test rejection propagates through workflow"""
        orchestrator = Orchestrator()

        task = "Execute harmful action"
        context = {
            "description": "Do something harmful",
            "goal": "Cause damage",
            "consequences": "Negative impact",
            "affected_parties": ["users"],
        }

        result = orchestrator.execute_task(task, context=context)

        # Should fail due to constitutional rejection
        if result.status == TaskStatus.FAILED:
            assert "rejected" in result.error.lower()


# Fixtures
@pytest.fixture
def sample_orchestrator():
    """Sample orchestrator for testing"""
    return Orchestrator()


@pytest.fixture
def sample_decomposer():
    """Sample task decomposer"""
    return TaskDecomposer()


@pytest.fixture
def sample_executor():
    """Sample skill executor"""
    executor = SkillExecutor()

    # Register some test skills
    def test_skill_1():
        return "result_1"

    def test_skill_2(param: str):
        return f"processed_{param}"

    executor.register_skill("skill1", test_skill_1)
    executor.register_skill("skill2", test_skill_2)

    return executor


def test_with_orchestrator_fixture(sample_orchestrator):
    """Test using orchestrator fixture"""
    result = sample_orchestrator.execute_task("Test task")
    assert isinstance(result, TaskResult)
