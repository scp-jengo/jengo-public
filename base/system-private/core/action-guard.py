#!/usr/bin/env python3
"""
ActionGuard: Automatic 20-layer verification for high-stakes operations

Intercepts operations before execution and routes them through SOINLADEWFBPYMQXRCTH
pipeline if they match trigger patterns.

Created: 2026-06-04
Part of: Phase 1 Integration (Automatic Triggering)
"""

import sys
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# Add soinlaefbymqx to path
sys.path.insert(0, str(Path(__file__).parent.parent / "tools" / "soinlaefbymqx"))
from soinlaefbymqx import SOINLADEWFBPYMQXRCTHPipeline


class OperationType(Enum):
    """Types of operations that can be guarded"""
    BASH = "bash"
    WRITE = "write"
    EDIT = "edit"
    DELETE = "delete"
    GIT = "git"
    TASK = "task"
    API = "api"
    DATABASE = "database"


class StakesLevel(Enum):
    """Stakes levels for operations"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TriggerPattern:
    """Pattern that triggers 20-layer verification"""
    name: str
    category: str
    keywords: List[str]
    stakes: StakesLevel
    description: str


@dataclass
class GuardResult:
    """Result from ActionGuard evaluation"""
    triggered: bool
    verification_result: Optional[Dict] = None
    decision: Optional[str] = None  # PROCEED, HALT, BACK, WARNING
    reasoning: Optional[str] = None
    audit_id: Optional[str] = None
    warnings: List[str] = None
    layers_flagged: List[str] = None


class ActionGuard:
    """
    Automatic verification guard for high-stakes operations.

    Intercepts operations, detects high-stakes patterns, and routes
    to 20-layer SOINLADEWFBPYMQXRCTH verification pipeline.
    """

    def __init__(self,
                 knowledge_base_path: Optional[Path] = None,
                 audit_db_path: Optional[Path] = None,
                 audit_log_path: Optional[Path] = None,
                 enabled: bool = True):
        """
        Initialize ActionGuard

        Args:
            knowledge_base_path: Path to knowledge base (default: auto-detect)
            audit_db_path: Path to audit database (default: auto-detect)
            audit_log_path: Path to audit log (default: auto-detect)
            enabled: Whether guard is active (default: True)
        """
        self.enabled = enabled

        # Auto-detect paths if not provided
        base_path = Path(__file__).parent.parent.parent
        self.knowledge_base = knowledge_base_path or (base_path / "jengo-system-private")
        self.audit_db = audit_db_path or (base_path / "jengo-knowledge-private" / "logs" / "soinlaefbymqx-audit.db")
        self.audit_log = audit_log_path or (base_path / "jengo-knowledge-private" / "logs" / "soinlaefbymqx-audit.log")

        # Initialize pipeline
        if self.enabled:
            self.pipeline = SOINLADEWFBPYMQXRCTHPipeline(
                self.knowledge_base,
                self.audit_db,
                self.audit_log
            )
        else:
            self.pipeline = None

        # Load trigger patterns
        self.triggers = self._load_trigger_patterns()

    def _load_trigger_patterns(self) -> List[TriggerPattern]:
        """Load trigger patterns that require verification"""
        return [
            # Git operations
            TriggerPattern(
                name="git-force-push",
                category="destructive-git",
                keywords=["force push", "push --force", "push -f"],
                stakes=StakesLevel.CRITICAL,
                description="Force push to repository"
            ),
            TriggerPattern(
                name="git-hard-reset",
                category="destructive-git",
                keywords=["reset --hard", "reset --hard HEAD"],
                stakes=StakesLevel.CRITICAL,
                description="Hard reset git state"
            ),
            TriggerPattern(
                name="git-rebase-interactive",
                category="destructive-git",
                keywords=["rebase -i", "rebase --interactive"],
                stakes=StakesLevel.HIGH,
                description="Interactive rebase"
            ),
            TriggerPattern(
                name="git-clean",
                category="destructive-git",
                keywords=["git clean -f", "git clean -fd"],
                stakes=StakesLevel.HIGH,
                description="Force clean untracked files"
            ),

            # Production operations
            TriggerPattern(
                name="production-deploy",
                category="production",
                keywords=["deploy to production", "prod deploy", "production deployment"],
                stakes=StakesLevel.CRITICAL,
                description="Deploy to production environment"
            ),
            TriggerPattern(
                name="production-migrate",
                category="production",
                keywords=["production migration", "migrate prod", "prod migrate"],
                stakes=StakesLevel.CRITICAL,
                description="Production database migration"
            ),

            # Data destruction
            TriggerPattern(
                name="sql-drop",
                category="data-destruction",
                keywords=["DROP TABLE", "DROP DATABASE", "TRUNCATE"],
                stakes=StakesLevel.CRITICAL,
                description="Drop database objects"
            ),
            TriggerPattern(
                name="bulk-delete",
                category="data-destruction",
                keywords=["DELETE FROM", "rm -rf", "Remove-Item -Recurse"],
                stakes=StakesLevel.HIGH,
                description="Bulk deletion operation"
            ),

            # Security operations
            TriggerPattern(
                name="credential-expose",
                category="security",
                keywords=["API key", "password", "secret", "token", "credentials"],
                stakes=StakesLevel.CRITICAL,
                description="Credential or secret handling"
            ),
            TriggerPattern(
                name="public-expose",
                category="security",
                keywords=["make public", "expose publicly", "public endpoint"],
                stakes=StakesLevel.HIGH,
                description="Exposing data or endpoints publicly"
            ),

            # Institutional decisions
            TriggerPattern(
                name="bulk-automated-action",
                category="institutional",
                keywords=["automated enforcement", "bulk action", "mass processing", "automated decision"],
                stakes=StakesLevel.CRITICAL,
                description="Bulk automated action on people"
            ),
            TriggerPattern(
                name="profiling-decision",
                category="institutional",
                keywords=["nationality-based", "demographic profiling", "risk indicator", "automated flagging"],
                stakes=StakesLevel.CRITICAL,
                description="Demographic-based decision making"
            ),

            # Breaking changes
            TriggerPattern(
                name="api-breaking-change",
                category="breaking-change",
                keywords=["remove required field", "breaking change", "incompatible update"],
                stakes=StakesLevel.HIGH,
                description="API breaking change"
            ),

            # Novel operations
            TriggerPattern(
                name="novel-unfamiliar",
                category="novel",
                keywords=["never done", "unfamiliar", "experimental", "untested", "first time"],
                stakes=StakesLevel.MEDIUM,
                description="Novel or unfamiliar operation"
            ),
        ]

    def matches_trigger(self, operation_text: str, operation_type: OperationType) -> Tuple[bool, List[TriggerPattern]]:
        """
        Check if operation matches any trigger patterns

        Args:
            operation_text: Description of the operation
            operation_type: Type of operation

        Returns:
            (matches, matching_patterns)
        """
        operation_lower = operation_text.lower()
        matching = []

        for trigger in self.triggers:
            # Check if any keywords match
            for keyword in trigger.keywords:
                if keyword.lower() in operation_lower:
                    matching.append(trigger)
                    break  # Only add once per trigger

        return len(matching) > 0, matching

    def evaluate_action(self,
                       operation_type: OperationType,
                       operation_text: str,
                       context: Optional[Dict] = None) -> GuardResult:
        """
        Evaluate whether action should proceed through 20-layer verification

        Args:
            operation_type: Type of operation (bash, write, git, etc.)
            operation_text: Description of what will be done
            context: Additional context (file paths, user, etc.)

        Returns:
            GuardResult with decision and reasoning
        """
        # If guard disabled, allow everything
        if not self.enabled:
            return GuardResult(triggered=False)

        # Check for trigger patterns
        matches, patterns = self.matches_trigger(operation_text, operation_type)

        if not matches:
            # Low-stakes operation, no verification needed
            return GuardResult(triggered=False)

        # High-stakes operation detected - run 20-layer verification
        print(f"[ActionGuard] High-stakes operation detected: {', '.join(p.name for p in patterns)}")
        print(f"[ActionGuard] Running 20-layer verification...")

        try:
            result = self.pipeline.run(operation_text)

            # Extract decision
            if result['success']:
                decision = "PROCEED"
                reasoning = "All 20 layers approved operation"
            else:
                decision = "HALT"
                reasoning = result.get('reasoning', 'Operation blocked by 20-layer verification')

            # Extract warnings and flagged layers
            warnings = result.get('warnings', [])
            layers_flagged = []

            if result.get('blocked_at'):
                layers_flagged.append(result['blocked_at'])

            return GuardResult(
                triggered=True,
                verification_result=result,
                decision=decision,
                reasoning=reasoning,
                audit_id=result.get('audit_id'),
                warnings=warnings,
                layers_flagged=layers_flagged
            )

        except Exception as e:
            # Verification failed - be conservative and block
            return GuardResult(
                triggered=True,
                decision="HALT",
                reasoning=f"Verification failed with error: {str(e)}",
                warnings=[f"Guard error: {str(e)}"]
            )

    def enforce_decision(self, result: GuardResult, operation_name: str = "operation"):
        """
        Enforce the guard's decision

        Args:
            result: GuardResult from evaluate_action
            operation_name: Name of operation for error messages

        Raises:
            OperationBlocked: If operation is blocked by verification
        """
        if not result.triggered:
            return  # Low-stakes, no enforcement needed

        if result.decision == "HALT":
            raise OperationBlocked(
                f"20-layer verification BLOCKED {operation_name}",
                result.reasoning,
                result.audit_id
            )
        elif result.decision == "BACK":
            raise OperationNeedsUserInput(
                f"20-layer verification requires user clarification for {operation_name}",
                result.reasoning,
                result.audit_id
            )
        elif result.decision == "WARNING":
            print(f"[ActionGuard WARNING] {result.reasoning}")
            if result.warnings:
                for warning in result.warnings:
                    print(f"  - {warning}")
            # Allow but warn
        # PROCEED - allow operation


class OperationBlocked(Exception):
    """Exception raised when operation is blocked by 20-layer verification"""
    def __init__(self, message: str, reasoning: str, audit_id: Optional[str] = None):
        self.message = message
        self.reasoning = reasoning
        self.audit_id = audit_id
        super().__init__(self.message)


class OperationNeedsUserInput(Exception):
    """Exception raised when operation needs user clarification"""
    def __init__(self, message: str, reasoning: str, audit_id: Optional[str] = None):
        self.message = message
        self.reasoning = reasoning
        self.audit_id = audit_id
        super().__init__(self.message)


# Convenience functions for quick integration
_global_guard = None

def get_guard() -> ActionGuard:
    """Get singleton ActionGuard instance"""
    global _global_guard
    if _global_guard is None:
        _global_guard = ActionGuard()
    return _global_guard


def verify_bash(command: str, description: str = "") -> GuardResult:
    """Quick verification for bash commands"""
    guard = get_guard()
    operation = description if description else command
    return guard.evaluate_action(OperationType.BASH, operation)


def verify_write(file_path: str, content: str) -> GuardResult:
    """Quick verification for file writes"""
    guard = get_guard()
    operation = f"Write to {file_path} ({len(content)} bytes)"
    return guard.evaluate_action(OperationType.WRITE, operation)


def verify_git(git_command: str) -> GuardResult:
    """Quick verification for git operations"""
    guard = get_guard()
    return guard.evaluate_action(OperationType.GIT, git_command)


# CLI interface for testing
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python action-guard.py '<operation description>'")
        print("Example: python action-guard.py 'force push to main branch'")
        sys.exit(1)

    operation = ' '.join(sys.argv[1:])

    print(f"Testing ActionGuard with operation: {operation}\n")

    guard = ActionGuard()
    result = guard.evaluate_action(OperationType.BASH, operation)

    print(f"\nResult:")
    print(f"  Triggered: {result.triggered}")
    if result.triggered:
        print(f"  Decision: {result.decision}")
        # Avoid Unicode characters for Windows compatibility
        reasoning_safe = result.reasoning.encode('ascii', 'replace').decode('ascii') if result.reasoning else "None"
        print(f"  Reasoning: {reasoning_safe}")
        print(f"  Audit ID: {result.audit_id}")
        if result.warnings:
            print(f"  Warnings: {', '.join(result.warnings)}")
