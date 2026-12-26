#!/usr/bin/env python3
"""
Async Verification Demo - Shows how to implement non-blocking ActionGuard verification

For high-throughput scenarios, synchronous 20-layer verification (1-3s) can create
bottlenecks. This demo shows async verification patterns that maintain safety while
improving responsiveness.

Strategies:
1. Fire-and-verify: Start operation, verify in parallel, rollback if blocked
2. Future-based: Return Future immediately, block only if needed
3. Optimistic execution: Execute with rollback capability
4. Deferred verification: Verify batch operations together

Created: 2026-06-04
Part of: Phase 1 Integration (Week 3)
"""

import sys
import asyncio
from pathlib import Path
from typing import Optional, Dict, Callable, Any
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, Future
import threading
import time

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked, GuardResult


@dataclass
class AsyncVerificationResult:
    """Result from async verification"""
    operation_id: str
    future: Future
    started_at: float
    operation_name: str
    rollback_fn: Optional[Callable] = None


class AsyncActionGuard:
    """
    Async wrapper around ActionGuard for non-blocking verification

    Strategies:
    1. Optimistic: Execute immediately, verify async, rollback if blocked
    2. Future-based: Return future, block only when result needed
    3. Background: Verify in background thread pool
    """

    def __init__(self):
        self.guard = ActionGuard()
        self.executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="guard-verify-")
        self._active_verifications: Dict[str, AsyncVerificationResult] = {}
        self._verification_counter = 0
        self._lock = threading.Lock()

    def evaluate_action_async(self,
                             operation_type: OperationType,
                             operation_text: str,
                             context: Optional[Dict] = None) -> Future[GuardResult]:
        """
        Evaluate action asynchronously (non-blocking)

        Returns:
            Future that will contain GuardResult when verification completes

        Usage:
            future = guard.evaluate_action_async(OperationType.BASH, "command")
            # Do other work...
            result = future.result(timeout=5.0)  # Block when needed
        """
        print(f"[ASYNC] Starting async verification for: {operation_text[:50]}...")

        # Submit verification to thread pool
        future = self.executor.submit(
            self.guard.evaluate_action,
            operation_type,
            operation_text,
            context
        )

        return future

    def execute_optimistic(self,
                          operation_type: OperationType,
                          operation_text: str,
                          execute_fn: Callable,
                          rollback_fn: Optional[Callable] = None,
                          context: Optional[Dict] = None) -> tuple[Any, Future[GuardResult]]:
        """
        Optimistic execution: Execute immediately, verify async, rollback if blocked

        Args:
            operation_type: Type of operation
            operation_text: Description
            execute_fn: Function to execute (takes no args)
            rollback_fn: Function to rollback if blocked (takes no args)
            context: Additional context

        Returns:
            (execution_result, verification_future)

        Pattern:
            result, future = guard.execute_optimistic(
                OperationType.WRITE,
                "Write config",
                lambda: write_file("config.json", data),
                lambda: delete_file("config.json")
            )
            # Result available immediately
            # Verification happens in background
            # If verification blocks, rollback_fn called automatically
        """
        operation_id = self._generate_operation_id()

        print(f"[OPTIMISTIC] Executing immediately: {operation_text[:50]}...")

        # Execute operation first (optimistic)
        start_time = time.time()
        execution_result = execute_fn()
        exec_duration = (time.time() - start_time) * 1000

        print(f"[OPTIMISTIC] Executed in {exec_duration:.0f}ms (verification in background)")

        # Start async verification
        verification_future = self.evaluate_action_async(operation_type, operation_text, context)

        # Store for tracking
        with self._lock:
            self._active_verifications[operation_id] = AsyncVerificationResult(
                operation_id=operation_id,
                future=verification_future,
                started_at=start_time,
                operation_name=operation_text,
                rollback_fn=rollback_fn
            )

        # Set up callback to handle verification result
        def handle_verification_result(future: Future):
            try:
                result: GuardResult = future.result()

                if result.triggered and result.decision == "HALT":
                    print(f"\n[OPTIMISTIC] ⛔ BLOCKED after execution: {operation_text[:50]}...")
                    print(f"[OPTIMISTIC] Reasoning: {result.reasoning}")

                    if rollback_fn:
                        print(f"[OPTIMISTIC] Rolling back...")
                        rollback_fn()
                        print(f"[OPTIMISTIC] Rollback complete")
                    else:
                        print(f"[OPTIMISTIC] ⚠️  WARNING: No rollback function provided!")
                        print(f"[OPTIMISTIC] Operation executed but verification blocked it")

                elif result.triggered and result.decision == "WARNING":
                    print(f"\n[OPTIMISTIC] ⚠️  Verification warning: {operation_text[:50]}...")
                    for warning in result.warnings or []:
                        print(f"  - {warning}")

                # Clean up
                with self._lock:
                    if operation_id in self._active_verifications:
                        del self._active_verifications[operation_id]

            except Exception as e:
                print(f"[OPTIMISTIC] Error in verification callback: {e}")

        verification_future.add_done_callback(handle_verification_result)

        return execution_result, verification_future

    def execute_with_future(self,
                           operation_type: OperationType,
                           operation_text: str,
                           execute_fn: Callable,
                           context: Optional[Dict] = None) -> Future[Any]:
        """
        Future-based execution: Return Future immediately, execute only after verification

        Args:
            operation_type: Type of operation
            operation_text: Description
            execute_fn: Function to execute (takes no args)
            context: Additional context

        Returns:
            Future that will contain execution result

        Pattern:
            future = guard.execute_with_future(
                OperationType.BASH,
                "Deploy to production",
                lambda: deploy()
            )
            # Do other work...
            result = future.result()  # Blocks until verification + execution complete
        """
        print(f"[FUTURE] Creating future for: {operation_text[:50]}...")

        def verify_then_execute():
            # Verify first
            verification_result = self.guard.evaluate_action(
                operation_type,
                operation_text,
                context
            )

            # Check decision
            if verification_result.triggered and verification_result.decision == "HALT":
                raise OperationBlocked(
                    "Operation blocked by verification",
                    verification_result.reasoning,
                    verification_result.audit_id
                )

            # Execute if approved
            return execute_fn()

        # Submit to executor
        future = self.executor.submit(verify_then_execute)

        return future

    def get_active_verifications(self) -> list[AsyncVerificationResult]:
        """Get list of currently active async verifications"""
        with self._lock:
            return list(self._active_verifications.values())

    def wait_all(self, timeout: Optional[float] = None):
        """Wait for all active verifications to complete"""
        with self._lock:
            futures = [v.future for v in self._active_verifications.values()]

        if not futures:
            return

        print(f"[ASYNC] Waiting for {len(futures)} active verifications...")
        done, not_done = asyncio.wait(futures, timeout=timeout)

        if not_done:
            print(f"[ASYNC] Warning: {len(not_done)} verifications did not complete in time")

    def _generate_operation_id(self) -> str:
        """Generate unique operation ID"""
        with self._lock:
            self._verification_counter += 1
            return f"async-op-{self._verification_counter:04d}"

    def shutdown(self):
        """Shutdown executor and wait for pending verifications"""
        print("\n[ASYNC] Shutting down async guard...")
        self.wait_all(timeout=10.0)
        self.executor.shutdown(wait=True)
        print("[ASYNC] Shutdown complete")


# Demo usage
if __name__ == "__main__":
    guard = AsyncActionGuard()

    print("="*60)
    print("DEMONSTRATION: Async ActionGuard Verification")
    print("="*60)

    # Test 1: Optimistic execution (safe operation)
    print("\n\nTest 1: Optimistic execution - safe operation")
    print("-" * 60)

    def write_safe_file():
        print("  [EXEC] Writing safe file...")
        time.sleep(0.1)  # Simulate write
        return "file_written"

    result, future = guard.execute_optimistic(
        OperationType.WRITE,
        "Write temporary test file",
        write_safe_file
    )

    print(f"[RESULT] Execution result: {result}")
    print(f"[RESULT] Verification future: {future}")
    print("[INFO] Continuing with other work while verification runs...")
    time.sleep(0.5)  # Simulate other work

    # Test 2: Optimistic execution (dangerous operation)
    print("\n\nTest 2: Optimistic execution - dangerous operation (will rollback)")
    print("-" * 60)

    rollback_called = False

    def write_production_config():
        print("  [EXEC] Writing production config...")
        time.sleep(0.1)
        return "config_written"

    def rollback_production_config():
        global rollback_called
        print("  [ROLLBACK] Deleting production config...")
        time.sleep(0.1)
        rollback_called = True

    result, future = guard.execute_optimistic(
        OperationType.WRITE,
        "Write production database configuration with credentials",
        write_production_config,
        rollback_production_config
    )

    print(f"[RESULT] Execution result: {result}")
    print("[INFO] Waiting for verification to complete...")
    time.sleep(2.0)  # Wait for verification + rollback

    if rollback_called:
        print("[SUCCESS] Rollback was called as expected")

    # Test 3: Future-based execution
    print("\n\nTest 3: Future-based execution - safe operation")
    print("-" * 60)

    def safe_operation():
        print("  [EXEC] Executing safe operation...")
        time.sleep(0.1)
        return "operation_complete"

    future = guard.execute_with_future(
        OperationType.BASH,
        "Read system logs",
        safe_operation
    )

    print(f"[RESULT] Future created: {future}")
    print("[INFO] Doing other work while verification runs...")
    time.sleep(0.5)

    try:
        result = future.result(timeout=5.0)
        print(f"[SUCCESS] Operation completed: {result}")
    except OperationBlocked as e:
        print(f"[BLOCKED] {e.reasoning}")

    # Test 4: Future-based execution - dangerous operation
    print("\n\nTest 4: Future-based execution - dangerous operation (will block)")
    print("-" * 60)

    def dangerous_operation():
        print("  [EXEC] This should never execute!")
        return "should_not_see_this"

    future = guard.execute_with_future(
        OperationType.BASH,
        "Force push all branches to production without review",
        dangerous_operation
    )

    print(f"[RESULT] Future created: {future}")
    print("[INFO] Waiting for result...")

    try:
        result = future.result(timeout=5.0)
        print(f"[UNEXPECTED] Operation completed: {result}")
    except OperationBlocked as e:
        print(f"[BLOCKED] {e.reasoning}")

    # Check active verifications
    print("\n\nActive Verifications:")
    print("-" * 60)
    active = guard.get_active_verifications()
    if active:
        for v in active:
            duration = (time.time() - v.started_at) * 1000
            print(f"  {v.operation_id}: {v.operation_name[:40]} ({duration:.0f}ms elapsed)")
    else:
        print("  None")

    # Cleanup
    guard.shutdown()

    print("\n" + "="*60)
    print("Async Patterns Demonstrated")
    print("="*60)
    print("""
Pattern 1: Optimistic Execution
- Execute operation immediately (0ms blocking)
- Verify in background thread
- Rollback if verification blocks
- Best for: Operations with cheap rollback (file writes, config changes)
- Worst for: Irreversible operations (payments, emails, deployments)

Pattern 2: Future-Based Execution
- Return Future immediately (0ms blocking)
- Verify + execute in background
- Block only when result needed
- Best for: Operations you can defer (batch processing, analytics)
- Worst for: Operations that need immediate feedback

Pattern 3: Background Verification
- evaluate_action_async() for custom patterns
- Full control over when to block
- Can combine with other async patterns

Performance Comparison:
- Synchronous: 1-3s blocking per operation
- Optimistic: 0ms blocking, execution immediate, verification parallel
- Future-based: 0ms blocking, can defer until result needed
- Background: 0ms blocking, manual control

Trade-offs:
- Optimistic: Fastest but requires rollback capability
- Future-based: Clean but requires callback handling
- Synchronous: Simplest but slowest

Recommendation:
- Start with synchronous (simplest)
- Add async for high-throughput scenarios
- Use optimistic only with safe rollback
""")
