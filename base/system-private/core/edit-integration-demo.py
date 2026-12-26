#!/usr/bin/env python3
"""
Edit Tool Integration Demo - Shows how ActionGuard integrates with file edit operations

This demonstrates the pattern for integrating 20-layer verification into
file edit operations, with special attention to breaking changes and production files.

Created: 2026-06-04
Part of: Phase 1 Integration (Week 2)
"""

import sys
from pathlib import Path
from typing import Optional

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from action_guard import ActionGuard, OperationType, OperationBlocked


class EditToolWithGuard:
    """
    Demonstration of Edit tool with integrated ActionGuard

    This shows the integration pattern:
    1. Before edit: Check with ActionGuard
    2. Analyze change impact (additions, deletions, API changes)
    3. If blocked: Raise exception with reasoning
    4. If approved: Apply edit and log audit trail
    """

    # Breaking change patterns
    BREAKING_PATTERNS = [
        'remove required field',
        'delete function',
        'remove endpoint',
        'drop column',
        'change signature',
        'incompatible',
        'breaking change',
    ]

    def __init__(self):
        self.guard = ActionGuard()

    def edit_file(self,
                  file_path: str,
                  old_string: str,
                  new_string: str,
                  description: str = ""):
        """
        Edit file with 20-layer verification

        Args:
            file_path: Absolute path to file
            old_string: String to replace
            new_string: Replacement string
            description: Human-readable description

        Returns:
            True if edit succeeded

        Raises:
            OperationBlocked: If 20-layer verification blocks operation
        """
        path = Path(file_path)

        # Build operation description
        if not description:
            description = self._build_description(path, old_string, new_string)

        print(f"\n{'='*60}")
        print(f"EDIT FILE REQUEST")
        print(f"{'='*60}")
        print(f"Path: {file_path}")
        print(f"Old: {old_string[:50]}..." if len(old_string) > 50 else f"Old: {old_string}")
        print(f"New: {new_string[:50]}..." if len(new_string) > 50 else f"New: {new_string}")
        print(f"Description: {description}")
        print()

        # Analyze change impact
        impact = self._analyze_change_impact(old_string, new_string)

        # Build context
        context = {
            'path': file_path,
            'old_length': len(old_string),
            'new_length': len(new_string),
            'is_deletion': len(new_string) < len(old_string),
            'is_breaking': impact['is_breaking'],
            'change_type': impact['type'],
            'file_type': path.suffix,
        }

        # STEP 1: Evaluate with ActionGuard
        result = self.guard.evaluate_action(
            OperationType.EDIT,
            description,
            context=context
        )

        # STEP 2: Check decision
        if not result.triggered:
            # Low-stakes, proceed directly
            print("[GUARD] Low-stakes operation - proceeding without verification")
            return self._apply_edit(path, old_string, new_string)

        # High-stakes operation
        print(f"[GUARD] High-stakes operation detected")
        print(f"[GUARD] Decision: {result.decision}")
        print(f"[GUARD] Reasoning: {result.reasoning}")
        if result.audit_id:
            print(f"[GUARD] Audit ID: {result.audit_id}")
        if impact['warnings']:
            print(f"[GUARD] Impact Warnings:")
            for warning in impact['warnings']:
                print(f"  - {warning}")
        print()

        if result.decision == "HALT":
            # BLOCKED - raise exception
            error_msg = f"""
╔══════════════════════════════════════════════════════════════╗
║  20-LAYER VERIFICATION BLOCKED FILE EDIT                     ║
╚══════════════════════════════════════════════════════════════╝

File: {file_path}

Change Type: {impact['type']}
Breaking: {impact['is_breaking']}

Reasoning: {result.reasoning}

Audit ID: {result.audit_id}

This edit operation was blocked because it matched high-stakes patterns
and failed 20-layer SOINLADEWFBPYMQXRCTH verification.

To override (NOT RECOMMENDED), disable guard or review audit trail.
"""
            raise OperationBlocked("Edit operation blocked by 20-layer verification",
                                 result.reasoning,
                                 result.audit_id)

        elif result.decision == "WARNING":
            # Approved with warnings
            print("[GUARD] ⚠️  WARNINGS ISSUED - Proceeding with caution")
            for warning in result.warnings or []:
                print(f"  - {warning}")
            print()
            return self._apply_edit(path, old_string, new_string, audit_id=result.audit_id)

        else:  # PROCEED
            # Approved - edit with audit trail
            print("[GUARD] ✓ Approved - Proceeding with audit trail")
            print()
            return self._apply_edit(path, old_string, new_string, audit_id=result.audit_id)

    def _build_description(self, path: Path, old_string: str, new_string: str) -> str:
        """Build human-readable description of edit operation"""
        parts = [f"Edit {path.name}"]

        if len(new_string) == 0:
            parts.append("(DELETE content)")
        elif len(old_string) == 0:
            parts.append("(ADD content)")
        elif len(new_string) < len(old_string):
            parts.append("(REDUCE size)")
        else:
            parts.append("(MODIFY content)")

        # Check for breaking change keywords
        combined = (old_string + " " + new_string).lower()
        for pattern in self.BREAKING_PATTERNS:
            if pattern in combined:
                parts.append(f"[BREAKING: {pattern}]")
                break

        return " ".join(parts)

    def _analyze_change_impact(self, old_string: str, new_string: str) -> dict:
        """Analyze the impact of the change"""
        impact = {
            'type': 'modification',
            'is_breaking': False,
            'warnings': []
        }

        # Determine change type
        if len(new_string) == 0:
            impact['type'] = 'deletion'
            impact['warnings'].append("Complete deletion of content")
        elif len(old_string) == 0:
            impact['type'] = 'addition'
        elif len(new_string) < len(old_string) * 0.5:
            impact['type'] = 'major_reduction'
            impact['warnings'].append(f"Content reduced by {100 - int(len(new_string)/len(old_string)*100)}%")

        # Check for breaking change patterns
        combined = (old_string + " " + new_string).lower()
        for pattern in self.BREAKING_PATTERNS:
            if pattern in combined:
                impact['is_breaking'] = True
                impact['warnings'].append(f"Breaking change detected: {pattern}")

        # Check for API signature changes
        if 'def ' in old_string and 'def ' in new_string:
            old_sig = old_string.split('def ')[1].split(':')[0] if 'def ' in old_string else ''
            new_sig = new_string.split('def ')[1].split(':')[0] if 'def ' in new_string else ''
            if old_sig != new_sig:
                impact['warnings'].append("Function signature changed")
                impact['is_breaking'] = True

        # Check for removed imports
        old_imports = {line.strip() for line in old_string.split('\n') if line.strip().startswith('import ')}
        new_imports = {line.strip() for line in new_string.split('\n') if line.strip().startswith('import ')}
        removed_imports = old_imports - new_imports
        if removed_imports:
            impact['warnings'].append(f"Removed imports: {len(removed_imports)}")

        return impact

    def _apply_edit(self, path: Path, old_string: str, new_string: str, audit_id: Optional[str] = None):
        """Actually apply the edit"""
        print(f"[EXEC] Editing: {path}")
        if audit_id:
            print(f"[EXEC] Audit Trail: {audit_id}")

        # In real implementation, would edit file
        # For demo, just return simulated output
        # content = path.read_text()
        # content = content.replace(old_string, new_string)
        # path.write_text(content)

        return f"[SIMULATED] Would replace {len(old_string)} → {len(new_string)} bytes in: {path}"


# Demo usage
if __name__ == "__main__":
    editor = EditToolWithGuard()

    print("="*60)
    print("DEMONSTRATION: Edit Tool with 20-Layer Verification")
    print("="*60)

    # Test 1: Safe operation (refactoring)
    print("\n\nTest 1: Safe refactoring (should proceed)")
    print("-" * 60)
    try:
        result = editor.edit_file(
            "E:/temp/utils.py",
            "def old_function_name():",
            "def new_function_name():",
            "Rename function (internal refactoring)"
        )
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")

    # Test 2: Breaking change (remove required field)
    print("\n\nTest 2: Breaking API change (should block)")
    print("-" * 60)
    try:
        result = editor.edit_file(
            "E:/project/api/models.py",
            """class User:
    id: int
    email: str
    name: str""",
            """class User:
    id: int
    # Remove required field 'email' - BREAKING CHANGE
    name: str""",
            "Remove required field from User model"
        )
        print(f"\nResult: {result}")
    except OperationBlocked as e:
        print(f"\n[BLOCKED] {e.reasoning}")
        print(f"[AUDIT] {e.audit_id}")

    # Test 3: Major deletion
    print("\n\nTest 3: Major code deletion (should warn or block)")
    print("-" * 60)
    try:
        long_content = "def function1():\n    pass\n" * 20
        result = editor.edit_file(
            "E:/project/services.py",
            long_content,
            "",
            "Delete entire service module"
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

1. Before edit: guard.evaluate_action()
2. Analyze change impact (type, breaking, warnings)
3. Detect breaking changes (API signatures, removals)
4. If HALT: Raise OperationBlocked
5. If PROCEED: Apply edit with audit_id
6. If WARNING: Apply but log concerns

Change Impact Analysis:
- Deletion: 100% content removed
- Major reduction: >50% content removed
- Breaking: API signature changes, removed fields
- Addition: New content only

This pattern protects against unintended breaking changes.
""")
