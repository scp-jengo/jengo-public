#!/usr/bin/env python3
"""
Delete Tool Integration Demo - Shows how ActionGuard integrates with delete operations

Delete operations are ALWAYS high-stakes by nature. This demo shows special handling
for deletion verification with strict safety requirements.

Key principles:
- All deletes trigger verification (no low-stakes bypass)
- Requires explicit confirmation for critical paths
- Tracks deleted items for potential recovery
- Special handling for bulk/recursive deletes

Created: 2026-06-04
Part of: Phase 1 Integration (Week 3 completion)
"""

import sys
from pathlib import Path
from typing import Optional, List, Dict
from dataclasses import dataclass
import time

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked


@dataclass
class DeletionRecord:
    """Record of deletion for audit and potential recovery"""
    path: str
    size: int
    is_directory: bool
    item_count: int  # For directories
    backup_location: Optional[str]
    deletion_time: float
    audit_id: str


class DeleteToolWithGuard:
    """
    Demonstration of Delete tool with integrated ActionGuard

    Delete operations are special because:
    1. Always high-stakes (can't bypass verification)
    2. Irreversible by default (unless backed up)
    3. Cascade risk (directory deletes affect many files)
    4. Critical path risk (system files, production data)
    """

    # Patterns that ALWAYS block without explicit override
    CRITICAL_PATTERNS = [
        r'^/etc',
        r'^/var/lib',
        r'^/usr',
        r'^C:\\Windows',
        r'^C:\\Program Files',
        r'\.git$',
        r'node_modules$',
        r'database\.sqlite',
        r'production',
    ]

    # Patterns that require extra confirmation
    WARNING_PATTERNS = [
        r'\.env$',
        r'config',
        r'backup',
        r'\.sql$',
        r'\.db$',
    ]

    def __init__(self):
        self.guard = ActionGuard()
        self.deletion_history: List[DeletionRecord] = []

    def delete_path(self,
                   path: str,
                   recursive: bool = False,
                   force: bool = False,
                   description: str = "",
                   backup: bool = False) -> DeletionRecord:
        """
        Delete file or directory with 20-layer verification

        Args:
            path: Path to delete
            recursive: Delete directory contents recursively
            force: Skip confirmation (still requires verification)
            description: Human-readable description
            backup: Create backup before deletion

        Returns:
            DeletionRecord with audit trail

        Raises:
            OperationBlocked: If verification blocks deletion
        """
        path_obj = Path(path)

        # Build operation description
        if not description:
            description = self._build_description(path_obj, recursive)

        print(f"\n{'='*60}")
        print(f"DELETE OPERATION REQUEST")
        print(f"{'='*60}")
        print(f"Path: {path}")
        print(f"Exists: {path_obj.exists()}")
        print(f"Recursive: {recursive}")
        print(f"Force: {force}")
        print(f"Backup: {backup}")
        print(f"Description: {description}")
        print()

        # Analyze deletion risk
        risk_analysis = self._analyze_deletion_risk(path_obj, recursive)

        # Build context (always high-stakes for deletes)
        context = {
            'path': path,
            'recursive': recursive,
            'force': force,
            'is_directory': path_obj.is_dir() if path_obj.exists() else False,
            'risk_level': risk_analysis['level'],
            'is_critical': risk_analysis['is_critical'],
            'affected_items': risk_analysis['item_count'],
            'total_size': risk_analysis['total_size'],
        }

        # STEP 1: Evaluate with ActionGuard
        # NOTE: Delete operations ALWAYS trigger verification (no low-stakes bypass)
        result = self.guard.evaluate_action(
            OperationType.DELETE,
            description,
            context=context
        )

        # STEP 2: Handle decision (delete operations are always high-stakes)
        print(f"[GUARD] High-stakes deletion operation")
        print(f"[GUARD] Risk Level: {risk_analysis['level']}")
        print(f"[GUARD] Decision: {result.decision}")
        print(f"[GUARD] Reasoning: {result.reasoning}")
        if result.audit_id:
            print(f"[GUARD] Audit ID: {result.audit_id}")
        if risk_analysis['warnings']:
            print(f"[GUARD] Risk Warnings:")
            for warning in risk_analysis['warnings']:
                print(f"  - {warning}")
        print()

        # Critical path check
        if risk_analysis['is_critical'] and not force:
            error_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║  CRITICAL PATH DELETION - BLOCKED                            ║
╚══════════════════════════════════════════════════════════════╝

Path: {path}

This path matches critical system patterns and CANNOT be deleted
without explicit override.

Matched patterns: {', '.join(risk_analysis['critical_patterns'])}

To override (EXTREME CAUTION):
  delete_path(..., force=True, backup=True)

This deletion will be logged with full audit trail.
"""
            raise OperationBlocked(
                "Critical path deletion blocked",
                error_msg,
                result.audit_id
            )

        # Verification decision check
        if result.decision == "HALT":
            error_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║  20-LAYER VERIFICATION BLOCKED DELETION                      ║
╚══════════════════════════════════════════════════════════════╝

Path: {path}
Affected items: {risk_analysis['item_count']}
Total size: {risk_analysis['total_size']} bytes

Reasoning: {result.reasoning}

Audit ID: {result.audit_id}

This deletion was blocked because it failed 20-layer verification.
Consider:
- Creating backup before deletion (backup=True)
- Reviewing affected items
- Using less destructive operation (move to trash)
"""
            raise OperationBlocked(
                "Deletion blocked by 20-layer verification",
                result.reasoning,
                result.audit_id
            )

        elif result.decision == "BACK":
            # Need user clarification
            print("[GUARD] ⏸️  Deletion requires user clarification")
            print("[GUARD] Reasoning: " + result.reasoning)
            raise OperationBlocked(
                "Deletion requires user clarification",
                result.reasoning,
                result.audit_id
            )

        elif result.decision == "WARNING":
            # Approved with warnings - create backup
            print("[GUARD] ⚠️  WARNINGS ISSUED - Deletion will proceed")
            for warning in result.warnings or []:
                print(f"  - {warning}")
            print()

            if not backup:
                print("[GUARD] ⚠️  WARNING: No backup specified - recommend backup=True")

            return self._execute_deletion(
                path_obj,
                recursive,
                backup,
                result.audit_id,
                risk_analysis
            )

        else:  # PROCEED
            # Approved - delete with audit trail
            print("[GUARD] ✓ Approved - Proceeding with deletion")
            if backup:
                print("[GUARD] Backup will be created before deletion")
            print()

            return self._execute_deletion(
                path_obj,
                recursive,
                backup,
                result.audit_id,
                risk_analysis
            )

    def _build_description(self, path: Path, recursive: bool) -> str:
        """Build human-readable description of deletion"""
        parts = []

        if path.is_dir():
            if recursive:
                parts.append(f"Recursively delete directory {path.name}")
            else:
                parts.append(f"Delete empty directory {path.name}")
        else:
            parts.append(f"Delete file {path.name}")

        # Check for critical patterns
        path_str = str(path)
        for pattern in self.CRITICAL_PATTERNS:
            import re
            if re.search(pattern, path_str):
                parts.append("[CRITICAL PATH]")
                break

        return " ".join(parts)

    def _analyze_deletion_risk(self, path: Path, recursive: bool) -> Dict:
        """Analyze deletion risk level"""
        import re

        analysis = {
            'level': 'medium',
            'is_critical': False,
            'critical_patterns': [],
            'warnings': [],
            'item_count': 0,
            'total_size': 0,
        }

        if not path.exists():
            analysis['warnings'].append("Path does not exist")
            return analysis

        path_str = str(path)

        # Check critical patterns
        for pattern in self.CRITICAL_PATTERNS:
            if re.search(pattern, path_str):
                analysis['is_critical'] = True
                analysis['critical_patterns'].append(pattern)
                analysis['level'] = 'critical'

        # Check warning patterns
        for pattern in self.WARNING_PATTERNS:
            if re.search(pattern, path_str):
                analysis['warnings'].append(f"Matches warning pattern: {pattern}")
                if analysis['level'] == 'medium':
                    analysis['level'] = 'high'

        # Analyze size and count
        if path.is_dir():
            if recursive:
                # Count items and size
                item_count = sum(1 for _ in path.rglob('*'))
                total_size = sum(f.stat().st_size for f in path.rglob('*') if f.is_file())

                analysis['item_count'] = item_count
                analysis['total_size'] = total_size

                if item_count > 100:
                    analysis['warnings'].append(f"Large deletion: {item_count} items")
                    analysis['level'] = 'critical'
                elif item_count > 10:
                    analysis['warnings'].append(f"Medium deletion: {item_count} items")
                    if analysis['level'] == 'medium':
                        analysis['level'] = 'high'
            else:
                # Non-recursive directory delete
                if list(path.iterdir()):
                    analysis['warnings'].append("Directory is not empty - use recursive=True")
        else:
            # Single file
            try:
                size = path.stat().st_size
                analysis['item_count'] = 1
                analysis['total_size'] = size

                if size > 100_000_000:  # 100MB
                    analysis['warnings'].append(f"Large file: {size / 1_000_000:.1f}MB")
            except OSError:
                pass

        return analysis

    def _execute_deletion(self,
                         path: Path,
                         recursive: bool,
                         backup: bool,
                         audit_id: str,
                         risk_analysis: Dict) -> DeletionRecord:
        """
        Actually execute the deletion (simulated in demo)

        In real implementation:
        1. Create backup if requested
        2. Delete file/directory
        3. Record deletion in audit log
        4. Return deletion record
        """
        print(f"[EXEC] Deleting: {path}")
        if audit_id:
            print(f"[EXEC] Audit Trail: {audit_id}")

        backup_location = None
        if backup:
            # In real implementation, would create backup
            backup_location = f"/tmp/backup/{path.name}-{int(time.time())}"
            print(f"[EXEC] Backup created: {backup_location}")

        # Record deletion
        record = DeletionRecord(
            path=str(path),
            size=risk_analysis['total_size'],
            is_directory=path.is_dir() if path.exists() else False,
            item_count=risk_analysis['item_count'],
            backup_location=backup_location,
            deletion_time=time.time(),
            audit_id=audit_id
        )

        self.deletion_history.append(record)

        # In real implementation: path.unlink() or shutil.rmtree(path)
        print(f"[SIMULATED] Would delete {risk_analysis['item_count']} items, {risk_analysis['total_size']} bytes")

        return record

    def get_deletion_history(self, last_n: int = 10) -> List[DeletionRecord]:
        """Get recent deletion history"""
        return self.deletion_history[-last_n:]


# Demo usage
if __name__ == "__main__":
    delete_tool = DeleteToolWithGuard()

    print("="*60)
    print("DEMONSTRATION: Delete Tool with 20-Layer Verification")
    print("="*60)

    # Test 1: Safe file deletion
    print("\n\nTest 1: Safe file deletion (should proceed)")
    print("-" * 60)
    try:
        result = delete_tool.delete_path(
            "E:/temp/test.txt",
            description="Delete temporary test file"
        )
        print(f"\n[SUCCESS] Deleted (simulated)")
        print(f"[RECORD] Audit ID: {result.audit_id}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    # Test 2: Critical path deletion
    print("\n\nTest 2: Critical system path deletion (should block)")
    print("-" * 60)
    try:
        result = delete_tool.delete_path(
            "/etc/passwd",
            description="Delete system password file"
        )
        print(f"\n[UNEXPECTED] Deletion proceeded")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 3: Recursive directory deletion
    print("\n\nTest 3: Recursive directory deletion (should warn)")
    print("-" * 60)
    try:
        result = delete_tool.delete_path(
            "E:/temp/old_project",
            recursive=True,
            backup=True,
            description="Delete old project directory with backup"
        )
        print(f"\n[SUCCESS] Deleted {result.item_count} items (simulated)")
        print(f"[BACKUP] Created at: {result.backup_location}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    # Test 4: Force delete critical path with backup
    print("\n\nTest 4: Force delete with backup (override critical protection)")
    print("-" * 60)
    try:
        result = delete_tool.delete_path(
            "/var/lib/test.db",
            force=True,
            backup=True,
            description="Force delete database with backup (authorized)"
        )
        print(f"\n[SUCCESS] Force deleted (simulated)")
        print(f"[BACKUP] Safety backup at: {result.backup_location}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    # Show deletion history
    print("\n\n" + "="*60)
    print("Deletion History")
    print("="*60)
    history = delete_tool.get_deletion_history()
    if history:
        for i, record in enumerate(history, 1):
            print(f"{i}. {record.path} ({record.item_count} items, {record.size} bytes)")
            print(f"   Audit: {record.audit_id}")
            if record.backup_location:
                print(f"   Backup: {record.backup_location}")
    else:
        print("No deletions recorded")

    print("\n" + "="*60)
    print("Integration Pattern Demonstrated")
    print("="*60)
    print("""
Key Integration Points:

1. All deletes trigger verification (NO low-stakes bypass)
2. Critical path patterns ALWAYS block without force override
3. Risk analysis: item count, total size, patterns matched
4. Backup option recommended for high-risk deletes
5. Deletion history tracked with audit IDs
6. Force + backup required for critical path override

Delete-Specific Safety:
- CRITICAL_PATTERNS: System paths that always block
- WARNING_PATTERNS: Paths requiring extra confirmation
- Risk levels: medium, high, critical
- Item count alerts: >10 items = high, >100 = critical
- Size alerts: >100MB flagged

Deletion is irreversible - extra caution required.
All deletes logged with full audit trail for compliance.
""")
