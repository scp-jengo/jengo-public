#!/usr/bin/env python3
"""
ActionGuard Production Wrappers

Production-ready wrapper functions that integrate ActionGuard verification
into actual tool execution. These are the functions that would be used in
the real Claude Code runtime.

Created: 2026-06-04
Part of: Phase 1 Integration (Week 4 - Production Deployment)
"""

import sys
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any, Callable
from functools import wraps

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked, GuardResult
from action_guard_config import get_config_manager


# Singleton guard instance
_guard = None

def get_guard() -> ActionGuard:
    """Get singleton ActionGuard instance"""
    global _guard
    if _guard is None:
        _guard = ActionGuard()
    return _guard


def guard_decorator(operation_type: OperationType):
    """
    Decorator for adding ActionGuard verification to functions

    Usage:
        @guard_decorator(OperationType.BASH)
        def bash_execute(command, description):
            return subprocess.run(command, ...)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get config
            config_manager = get_config_manager()
            config = config_manager.get_config()

            # Check if verification enabled
            tool_name = operation_type.value
            if not config_manager.is_enabled(tool_name):
                # Guard disabled, execute directly
                return func(*args, **kwargs)

            # Extract description for verification
            description = kwargs.get('description', '')
            if not description and args:
                description = str(args[0])  # Use first arg as description

            # Get context
            context = kwargs.get('context', {})

            # Check if should verify
            if not config_manager.should_verify(tool_name, context):
                # Verification skipped
                return func(*args, **kwargs)

            # Run verification
            guard = get_guard()
            result = guard.evaluate_action(operation_type, description, context)

            # Handle decision
            if result.triggered:
                if result.decision == "HALT":
                    raise OperationBlocked(
                        f"{operation_type.value} operation blocked by verification",
                        result.reasoning,
                        result.audit_id
                    )
                elif result.decision == "BACK":
                    raise OperationBlocked(
                        f"{operation_type.value} operation requires user clarification",
                        result.reasoning,
                        result.audit_id
                    )
                elif result.decision == "WARNING":
                    # Log warnings but proceed
                    if config.verbose_logging:
                        print(f"[ActionGuard] WARNING: {result.reasoning}")
                        for warning in result.warnings or []:
                            print(f"  - {warning}")

            # Add audit_id to kwargs for traceability
            if result.audit_id:
                kwargs['audit_id'] = result.audit_id

            # Execute original function
            return func(*args, **kwargs)

        return wrapper
    return decorator


# Production wrapper functions
@guard_decorator(OperationType.BASH)
def guarded_bash_execute(command: str,
                         description: str = "",
                         context: Optional[Dict] = None,
                         audit_id: Optional[str] = None,
                         **kwargs) -> subprocess.CompletedProcess:
    """
    Execute bash command with ActionGuard verification

    Args:
        command: Bash command to execute
        description: Human-readable description
        context: Additional context for verification
        audit_id: Audit ID from verification (added by decorator)
        **kwargs: Additional arguments for subprocess.run

    Returns:
        CompletedProcess from subprocess.run
    """
    # Log execution with audit trail
    config = get_config_manager().get_config()
    if config.verbose_logging:
        print(f"[EXEC] Command: {command}")
        if audit_id:
            print(f"[EXEC] Audit: {audit_id}")

    # Execute command
    return subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        **kwargs
    )


@guard_decorator(OperationType.WRITE)
def guarded_file_write(file_path: str,
                      content: str,
                      description: str = "",
                      context: Optional[Dict] = None,
                      audit_id: Optional[str] = None) -> int:
    """
    Write file with ActionGuard verification

    Args:
        file_path: Path to file
        content: File content
        description: Human-readable description
        context: Additional context for verification
        audit_id: Audit ID from verification (added by decorator)

    Returns:
        Number of bytes written
    """
    path = Path(file_path)

    # Log execution with audit trail
    config = get_config_manager().get_config()
    if config.verbose_logging:
        print(f"[EXEC] Write: {file_path} ({len(content)} bytes)")
        if audit_id:
            print(f"[EXEC] Audit: {audit_id}")

    # Write file
    path.write_text(content)
    return len(content)


@guard_decorator(OperationType.EDIT)
def guarded_file_edit(file_path: str,
                     old_string: str,
                     new_string: str,
                     description: str = "",
                     context: Optional[Dict] = None,
                     audit_id: Optional[str] = None) -> bool:
    """
    Edit file with ActionGuard verification

    Args:
        file_path: Path to file
        old_string: String to replace
        new_string: Replacement string
        description: Human-readable description
        context: Additional context for verification
        audit_id: Audit ID from verification (added by decorator)

    Returns:
        True if edit succeeded
    """
    path = Path(file_path)

    # Log execution with audit trail
    config = get_config_manager().get_config()
    if config.verbose_logging:
        print(f"[EXEC] Edit: {file_path}")
        if audit_id:
            print(f"[EXEC] Audit: {audit_id}")

    # Read file
    content = path.read_text()

    # Replace
    new_content = content.replace(old_string, new_string)

    # Write back
    path.write_text(new_content)

    return True


@guard_decorator(OperationType.DELETE)
def guarded_file_delete(file_path: str,
                       recursive: bool = False,
                       description: str = "",
                       context: Optional[Dict] = None,
                       audit_id: Optional[str] = None) -> bool:
    """
    Delete file/directory with ActionGuard verification

    Args:
        file_path: Path to delete
        recursive: Delete directory recursively
        description: Human-readable description
        context: Additional context for verification
        audit_id: Audit ID from verification (added by decorator)

    Returns:
        True if deletion succeeded
    """
    import shutil

    path = Path(file_path)

    # Log execution with audit trail
    config = get_config_manager().get_config()
    if config.verbose_logging:
        print(f"[EXEC] Delete: {file_path} (recursive={recursive})")
        if audit_id:
            print(f"[EXEC] Audit: {audit_id}")

    # Delete
    if path.is_dir():
        if recursive:
            shutil.rmtree(path)
        else:
            path.rmdir()
    else:
        path.unlink()

    return True


def verify_operation(operation_type: str,
                    description: str,
                    context: Optional[Dict] = None) -> GuardResult:
    """
    Standalone verification function (doesn't execute anything)

    Use this for custom integration patterns where you want verification
    separate from execution.

    Args:
        operation_type: Type of operation (bash, write, edit, delete, task)
        description: Operation description
        context: Additional context

    Returns:
        GuardResult with verification decision
    """
    guard = get_guard()
    op_type = OperationType(operation_type)
    return guard.evaluate_action(op_type, description, context)


# Convenience functions for quick integration
def bash(command: str, **kwargs):
    """Quick bash execution with guard"""
    return guarded_bash_execute(command, description=command, **kwargs)


def write(file_path: str, content: str, **kwargs):
    """Quick file write with guard"""
    return guarded_file_write(file_path, content, **kwargs)


def edit(file_path: str, old_string: str, new_string: str, **kwargs):
    """Quick file edit with guard"""
    return guarded_file_edit(file_path, old_string, new_string, **kwargs)


def delete(file_path: str, **kwargs):
    """Quick file delete with guard"""
    return guarded_file_delete(file_path, **kwargs)


# Testing and demo
if __name__ == "__main__":
    print("="*60)
    print("ActionGuard Production Wrappers Demo")
    print("="*60)

    # Configure for demo
    config_manager = get_config_manager()
    config_manager.update_config(
        enabled=True,
        mode='opt_out',
        bash_enabled=True,
        write_enabled=True,
        verbose_logging=True
    )

    print("\nConfiguration loaded:")
    print(f"  Enabled: {config_manager.get_config().enabled}")
    print(f"  Mode: {config_manager.get_config().mode}")

    # Test 1: Safe bash command
    print("\n\nTest 1: Safe bash command")
    print("-" * 60)
    try:
        result = guarded_bash_execute(
            "echo 'Hello, ActionGuard!'",
            description="Echo test message"
        )
        print(f"[SUCCESS] Output: {result.stdout.strip()}")
    except OperationBlocked as e:
        print(f"[BLOCKED] {e.reasoning}")

    # Test 2: Dangerous bash command (simulated - won't actually execute)
    print("\n\nTest 2: Dangerous bash command (dry run)")
    print("-" * 60)
    # Just verify, don't execute
    result = verify_operation(
        'bash',
        'rm -rf / --no-preserve-root',
        context={'dry_run': True}
    )
    print(f"Verification result: {result.decision}")
    if result.triggered:
        print(f"Reasoning: {result.reasoning}")

    # Test 3: File write with guard
    print("\n\nTest 3: File write")
    print("-" * 60)
    try:
        import tempfile
        temp_file = Path(tempfile.mktemp(suffix='.txt'))

        bytes_written = guarded_file_write(
            str(temp_file),
            "Test content from ActionGuard",
            description="Write test file"
        )
        print(f"[SUCCESS] Wrote {bytes_written} bytes to {temp_file}")

        # Cleanup
        temp_file.unlink()
    except OperationBlocked as e:
        print(f"[BLOCKED] {e.reasoning}")

    print("\n" + "="*60)
    print("Integration Complete")
    print("="*60)
    print("""
These wrapper functions can be used as drop-in replacements:

# Before (no guard)
subprocess.run("git push", shell=True)

# After (with guard)
from action_guard_wrappers import guarded_bash_execute
guarded_bash_execute("git push", description="Push to remote")

# Or use convenience function
from action_guard_wrappers import bash
bash("git push")

The guard is automatically applied based on configuration.
No code changes needed if guard is disabled via config/env.
""")
