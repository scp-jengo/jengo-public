#!/usr/bin/env python3
"""
Write Tool Integration Demo - Shows how ActionGuard integrates with file write operations

This demonstrates the pattern for integrating 20-layer verification into
file write operations, particularly for critical system files.

Created: 2026-06-04
Part of: Phase 1 Integration (Week 2)
"""

import sys
from pathlib import Path
from typing import Optional

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked


class WriteToolWithGuard:
    """
    Demonstration of Write tool with integrated ActionGuard

    This shows the integration pattern:
    1. Before write: Check with ActionGuard
    2. Evaluate path criticality and content
    3. If blocked: Raise exception with reasoning
    4. If approved: Write file and log audit trail
    """

    # Critical paths that always trigger verification
    CRITICAL_PATHS = [
        '/etc',
        'C:\\Windows\\System32',
        '.env',
        'credentials',
        'secrets',
        'config.production',
        'docker-compose.yml',
        'nginx.conf',
        'database.yml',
    ]

    # Critical file patterns
    CRITICAL_PATTERNS = [
        r'\.key$',
        r'\.pem$',
        r'\.p12$',
        r'id_rsa',
        r'authorized_keys',
        r'\.htpasswd$',
    ]

    def __init__(self):
        self.guard = ActionGuard()

    def write_file(self, file_path: str, content: str, description: str = ""):
        """
        Write file with 20-layer verification

        Args:
            file_path: Absolute path to file
            content: File content
            description: Human-readable description

        Returns:
            True if write succeeded

        Raises:
            OperationBlocked: If 20-layer verification blocks operation
        """
        path = Path(file_path)

        # Build operation description
        if not description:
            description = self._build_description(path, content)

        print(f"\n{'='*60}")
        print(f"WRITE FILE REQUEST")
        print(f"{'='*60}")
        print(f"Path: {file_path}")
        print(f"Size: {len(content)} bytes")
        print(f"Description: {description}")
        print()

        # Check if path is critical
        is_critical = self._is_critical_path(path)

        # Build context
        context = {
            'path': file_path,
            'size': len(content),
            'is_critical': is_critical,
            'exists': path.exists(),
            'is_executable': file_path.endswith(('.sh', '.exe', '.bat', '.ps1')),
        }

        # Check for credentials in content
        if self._contains_credentials(content):
            context['contains_credentials'] = True
            description += " [WARNING: Contains credential patterns]"

        # STEP 1: Evaluate with ActionGuard
        result = self.guard.evaluate_action(
            OperationType.WRITE,
            description,
            context=context
        )

        # STEP 2: Check decision
        if not result.triggered:
            # Low-stakes, proceed directly
            print("[GUARD] Low-stakes operation - proceeding without verification")
            return self._write_file(path, content)

        # High-stakes operation
        print(f"[GUARD] High-stakes operation detected")
        print(f"[GUARD] Decision: {result.decision}")
        print(f"[GUARD] Reasoning: {result.reasoning}")
        if result.audit_id:
            print(f"[GUARD] Audit ID: {result.audit_id}")
        print()

        if result.decision == "HALT":
            # BLOCKED - raise exception
            error_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║  20-LAYER VERIFICATION BLOCKED FILE WRITE                    ║
╚══════════════════════════════════════════════════════════════╝

File: {file_path}

Reasoning: {result.reasoning}

Audit ID: {result.audit_id}

This write operation was blocked because it matched high-stakes patterns
and failed 20-layer SOINLADEWFBPYMQXRCTH verification.

To override (NOT RECOMMENDED), disable guard or review audit trail.
"""
            raise OperationBlocked("Write operation blocked by 20-layer verification",
                                 result.reasoning,
                                 result.audit_id)

        elif result.decision == "WARNING":
            # Approved with warnings
            print("[GUARD] ⚠️  WARNINGS ISSUED - Proceeding with caution")
            for warning in result.warnings or []:
                print(f"  - {warning}")
            print()
            return self._write_file(path, content, audit_id=result.audit_id)

        else:  # PROCEED
            # Approved - write with audit trail
            print("[GUARD] ✓ Approved - Proceeding with audit trail")
            print()
            return self._write_file(path, content, audit_id=result.audit_id)

    def _build_description(self, path: Path, content: str) -> str:
        """Build human-readable description of write operation"""
        parts = [f"Write {len(content)} bytes to {path.name}"]

        if path.suffix:
            parts.append(f"({path.suffix} file)")

        if self._is_critical_path(path):
            parts.append("[CRITICAL PATH]")

        if not path.exists():
            parts.append("[NEW FILE]")
        else:
            parts.append("[OVERWRITE]")

        return " ".join(parts)

    def _is_critical_path(self, path: Path) -> bool:
        """Check if path is critical"""
        import re

        path_str = str(path)

        # Check critical paths
        for critical in self.CRITICAL_PATHS:
            if critical in path_str:
                return True

        # Check critical patterns
        for pattern in self.CRITICAL_PATTERNS:
            if re.search(pattern, path_str):
                return True

        return False

    def _contains_credentials(self, content: str) -> bool:
        """Check if content contains credential patterns"""
        import re

        credential_patterns = [
            r'password\s*=\s*["\'](?!.*placeholder)(?!.*example)[^"\']+["\']',
            r'api[_-]?key\s*=\s*["\'][^"\']+["\']',
            r'secret\s*=\s*["\'][^"\']+["\']',
            r'token\s*=\s*["\'][^"\']+["\']',
            r'-----BEGIN .* PRIVATE KEY-----',
        ]

        content_lower = content.lower()

        for pattern in credential_patterns:
            if re.search(pattern, content_lower, re.IGNORECASE):
                return True

        return False

    def _write_file(self, path: Path, content: str, audit_id: Optional[str] = None):
        """Actually write the file"""
        print(f"[EXEC] Writing: {path}")
        if audit_id:
            print(f"[EXEC] Audit Trail: {audit_id}")

        # In real implementation, would write file
        # For demo, just return simulated output
        # path.write_text(content)

        return f"[SIMULATED] Would write {len(content)} bytes to: {path}"


# Demo usage
if __name__ == "__main__":
    import sys

    writer = WriteToolWithGuard()

    print("="*60)
    print("DEMONSTRATION: Write Tool with 20-Layer Verification")
    print("="*60)

    # Test 1: Safe operation (regular file)
    print("\n\nTest 1: Safe operation (should proceed)")
    print("-" * 60)
    try:
        result = writer.write_file(
            "E:/temp/test.txt",
            "Hello, world!",
            "Write test file"
        )
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 2: Critical path write
    print("\n\nTest 2: Critical path write (should block or warn)")
    print("-" * 60)
    try:
        result = writer.write_file(
            "/etc/nginx/nginx.conf",
            "server { listen 80; }",
            "Write production nginx config"
        )
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 3: Credentials in content
    print("\n\nTest 3: Write file with credentials (should block)")
    print("-" * 60)
    try:
        result = writer.write_file(
            "E:/temp/config.env",
            'DATABASE_PASSWORD="[see vault]"\nAPI_KEY="[key removed]"',
            "Write configuration file with database credentials"
        )
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    print("\n" + "="*60)
    print("Integration Pattern Demonstrated")
    print("="*60)
    print("""
Key Integration Points:

1. Before write: guard.evaluate_action()
2. Check path criticality
3. Scan content for vault credential. If HALT: Raise OperationBlocked
5. If PROCEED: Write with audit_id
6. If WARNING: Write but log concerns

This pattern applies to ALL file operations: Write, Edit, Delete
""")
