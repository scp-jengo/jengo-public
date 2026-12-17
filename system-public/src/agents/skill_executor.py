"""
Skill Executor

Executes skills/tools with error handling and retry logic.

Skills are atomic capabilities like:
- File operations (read, write, edit)
- Code execution (run tests, lint, format)
- API calls (GitHub, external services)
- Analysis (code review, security scan)
"""

from typing import Dict, Any, Callable, Optional
from dataclasses import dataclass
from enum import Enum
import time


class SkillStatus(Enum):
    """Skill execution status"""
    SUCCESS = "success"
    FAILURE = "failure"
    TIMEOUT = "timeout"
    RETRY = "retry"


@dataclass
class SkillResult:
    """Result from skill execution"""
    skill_name: str
    status: SkillStatus
    output: Any
    error: Optional[str] = None
    execution_time: float = 0.0
    retries: int = 0
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "skill_name": self.skill_name,
            "status": self.status.value,
            "output": self.output,
            "error": self.error,
            "execution_time": self.execution_time,
            "retries": self.retries,
            "metadata": self.metadata,
        }


class SkillExecutor:
    """
    Executes skills with error handling, retry logic, and timeouts.

    Skills are registered as callable functions that take parameters
    and return results.
    """

    def __init__(self):
        self.skills: Dict[str, Callable] = {}
        self.default_timeout = 60  # seconds
        self.default_max_retries = 3

    def register_skill(self, name: str, skill_func: Callable) -> None:
        """
        Register a skill.

        Args:
            name: Skill name
            skill_func: Callable that implements the skill
        """
        self.skills[name] = skill_func

    def execute(
        self,
        skill_name: str,
        parameters: Dict[str, Any],
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None,
    ) -> SkillResult:
        """
        Execute a skill.

        Args:
            skill_name: Name of skill to execute
            parameters: Parameters to pass to skill
            timeout: Timeout in seconds (default: 60)
            max_retries: Max retry attempts (default: 3)

        Returns:
            SkillResult with execution outcome
        """
        if skill_name not in self.skills:
            return SkillResult(
                skill_name=skill_name,
                status=SkillStatus.FAILURE,
                output=None,
                error=f"Skill '{skill_name}' not registered",
            )

        timeout = timeout or self.default_timeout
        max_retries = max_retries or self.default_max_retries

        skill_func = self.skills[skill_name]
        retries = 0

        while retries <= max_retries:
            try:
                start_time = time.time()

                # Execute skill
                output = skill_func(**parameters)

                execution_time = time.time() - start_time

                return SkillResult(
                    skill_name=skill_name,
                    status=SkillStatus.SUCCESS,
                    output=output,
                    execution_time=execution_time,
                    retries=retries,
                )

            except TimeoutError:
                execution_time = time.time() - start_time
                return SkillResult(
                    skill_name=skill_name,
                    status=SkillStatus.TIMEOUT,
                    output=None,
                    error=f"Skill timed out after {timeout}s",
                    execution_time=execution_time,
                    retries=retries,
                )

            except Exception as e:
                execution_time = time.time() - start_time

                # Check if retriable
                is_retriable = self._is_retriable_error(e)

                if is_retriable and retries < max_retries:
                    retries += 1
                    time.sleep(2 ** retries)  # Exponential backoff
                    continue
                else:
                    return SkillResult(
                        skill_name=skill_name,
                        status=SkillStatus.FAILURE,
                        output=None,
                        error=str(e),
                        execution_time=execution_time,
                        retries=retries,
                    )

        # Max retries exceeded
        return SkillResult(
            skill_name=skill_name,
            status=SkillStatus.FAILURE,
            output=None,
            error=f"Max retries ({max_retries}) exceeded",
            retries=retries,
        )

    def _is_retriable_error(self, error: Exception) -> bool:
        """Check if error is retriable"""
        # Network errors, temporary failures, etc. are retriable
        retriable_types = (
            ConnectionError,
            TimeoutError,
        )

        if isinstance(error, retriable_types):
            return True

        # Check error message for retriable indicators
        error_str = str(error).lower()
        retriable_keywords = [
            "timeout",
            "connection",
            "temporary",
            "unavailable",
            "retry",
        ]

        return any(kw in error_str for kw in retriable_keywords)

    def list_skills(self) -> list[str]:
        """List registered skills"""
        return list(self.skills.keys())

    def has_skill(self, name: str) -> bool:
        """Check if skill is registered"""
        return name in self.skills


# Example skills
def example_read_file(filepath: str) -> str:
    """Example skill: Read file"""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def example_run_tests() -> dict:
    """Example skill: Run tests"""
    # Simulate running tests
    return {
        "total": 10,
        "passed": 9,
        "failed": 1,
        "duration": "2.5s",
    }


def example_api_call(endpoint: str, params: dict) -> dict:
    """Example skill: API call"""
    # Simulate API call
    return {
        "status": 200,
        "data": {"result": "success"},
    }
