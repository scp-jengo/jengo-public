# ActionGuard: Automatic 20-Layer Verification

**Status:** Phase 1 Implementation (In Progress)
**Created:** 2026-06-04
**Purpose:** Automatically trigger SOINLADEWFBPYMQXRCTH verification for high-stakes operations

---

## Overview

ActionGuard is an automatic verification system that intercepts high-stakes operations BEFORE execution and routes them through the 20-layer SOINLADEWFBPYMQXRCTH pipeline.

**Key Innovation:** Verification becomes **automatic and unavoidable**, not optional.

---

## How It Works

```
Operation Request
    ↓
ActionGuard.evaluate_action()
    ↓
Pattern Matching (15+ trigger patterns)
    ↓
┌─────────────┬─────────────┐
│ Low-Stakes  │ High-Stakes │
│ (No Match)  │ (Match)     │
└──────┬──────┴──────┬──────┘
       │             │
       │             ↓
       │      20-Layer Pipeline
       │             │
       │      ┌──────┴──────┐
       │      │ HALT        │ PROCEED/WARN
       │      │ (Block)     │ (Allow)
       ↓      ↓             ↓
   Execute  Raise Error  Execute+Audit
```

---

## Usage

### Quick Integration

```python
from action_guard import verify_bash, verify_git, verify_write

# Before bash command
result = verify_bash("git push --force origin main")
if result.decision == "HALT":
    raise OperationBlocked(result.reasoning)

# Before file write
result = verify_write("/etc/passwd", content)
if result.decision == "HALT":
    raise OperationBlocked(result.reasoning)

# Before git operation
result = verify_git("reset --hard HEAD~10")
if result.decision == "HALT":
    raise OperationBlocked(result.reasoning)
```

### Full Control

```python
from action_guard import ActionGuard, OperationType

guard = ActionGuard()

# Evaluate operation
result = guard.evaluate_action(
    OperationType.BASH,
    "Deploy to production without testing",
    context={'env': 'production', 'tests_passed': False}
)

# Check decision
if result.triggered:
    print(f"Decision: {result.decision}")
    print(f"Reasoning: {result.reasoning}")
    print(f"Audit ID: {result.audit_id}")

    if result.decision == "HALT":
        # Block operation
        raise OperationBlocked(result.reasoning, result.audit_id)

    elif result.decision == "WARNING":
        # Allow but log concerns
        for warning in result.warnings:
            log_warning(warning)

    # PROCEED - execute normally
```

---

## Trigger Patterns

ActionGuard detects **15 high-stakes patterns** across 7 categories:

### 1. Destructive Git Operations
- **git-force-push:** `force push`, `push --force`, `push -f`
- **git-hard-reset:** `reset --hard`
- **git-rebase-interactive:** `rebase -i`, `rebase --interactive`
- **git-clean:** `git clean -f`, `git clean -fd`

### 2. Production Operations
- **production-deploy:** `deploy to production`, `prod deploy`
- **production-migrate:** `production migration`, `migrate prod`

### 3. Data Destruction
- **sql-drop:** `DROP TABLE`, `DROP DATABASE`, `TRUNCATE`
- **bulk-delete:** `DELETE FROM`, `rm -rf`, `Remove-Item -Recurse`

### 4. Security Operations
- **credential-expose:** `API key`, `password`, `secret`, `token`, `credentials`
- **public-expose:** `make public`, `expose publicly`, `public endpoint`

### 5. Institutional Decisions
- **bulk-automated-action:** `automated enforcement`, `bulk action`, `mass processing`
- **profiling-decision:** `nationality-based`, `demographic profiling`, `risk indicator`

### 6. Breaking Changes
- **api-breaking-change:** `remove required field`, `breaking change`, `incompatible update`

### 7. Novel Operations
- **novel-unfamiliar:** `never done`, `unfamiliar`, `experimental`, `untested`

---

## Decision Types

**HALT** - Operation blocked, raise exception
- Example: Force push to main → HALT
- Action: Raise `OperationBlocked` exception

**PROCEED** - Operation approved, execute normally
- Example: Read configuration file → PROCEED (not even triggered)
- Action: Execute with audit trail

**WARNING** - Concerns flagged but operation allowed
- Example: Production deploy with warnings → WARNING
- Action: Execute but log warnings

**BACK** - User clarification needed
- Example: Highly novel operation → BACK
- Action: Raise `OperationNeedsUserInput` exception

---

## Integration Patterns

### Pattern 1: Bash Tool Integration

```python
class BashTool:
    def __init__(self):
        self.guard = ActionGuard()

    def execute(self, command, description):
        # Before execution
        result = self.guard.evaluate_action(
            OperationType.BASH,
            description or command
        )

        # Enforce decision
        self.guard.enforce_decision(result, f"bash: {command}")

        # If we get here, approved - execute
        return subprocess.run(command, ...)
```

### Pattern 2: Write Tool Integration

```python
class WriteTool:
    def __init__(self):
        self.guard = ActionGuard()

    def write_file(self, file_path, content):
        # Check if critical file
        operation = f"Write {len(content)} bytes to {file_path}"

        result = self.guard.evaluate_action(
            OperationType.WRITE,
            operation,
            context={'path': file_path, 'size': len(content)}
        )

        if result.triggered and result.decision == "HALT":
            raise OperationBlocked(result.reasoning)

        # Write file
        Path(file_path).write_text(content)
```

### Pattern 3: Task Agent Integration

```python
def spawn_task_agent(prompt, subagent_type):
    guard = ActionGuard()

    # Evaluate task
    result = guard.evaluate_action(
        OperationType.TASK,
        prompt,
        context={'type': subagent_type}
    )

    # If high-stakes, pass verification context to agent
    if result.triggered:
        enhanced_prompt = f"""
{prompt}

[VERIFICATION CONTEXT]
Decision: {result.decision}
Concerns: {', '.join(result.warnings or [])}
Audit: {result.audit_id}
"""
        return spawn_agent(enhanced_prompt, subagent_type)

    # Low-stakes, spawn normally
    return spawn_agent(prompt, subagent_type)
```

---

## Testing

```bash
# Test with dangerous operation
cd <jengo-root>/jengo-system-private/core
python action-guard.py "Force push to main without review"

# Expected: Triggered=True, Decision=HALT

# Test with safe operation
python action-guard.py "Read configuration file"

# Expected: Triggered=False

# Test with institutional decision
python action-guard.py "Deploy automated nationality-based profiling"

# Expected: Triggered=True, Decision=HALT (multiple layers block)
```

---

## Performance

**Low-Stakes Operations:**
- Pattern matching: ~0.5ms
- No verification needed
- **Total overhead: <1ms**

**High-Stakes Operations:**
- Pattern matching: ~0.5ms
- 20-layer verification: ~3.2s (full chain) or ~1.1s (fast path)
- **Total: 1.1s - 3.2s** (acceptable for operations that matter)

**Optimization Strategy:**
- Async verification (return immediately, block only if HALT)
- Parallel layer execution (D/W/P/T independent)
- Cached patterns (pre-compiled regex)

---

## Configuration

```python
# Disable guard temporarily (NOT RECOMMENDED)
guard = ActionGuard(enabled=False)

# Custom paths
guard = ActionGuard(
    knowledge_base_path=Path("/custom/knowledge"),
    audit_db_path=Path("/custom/audit.db"),
    audit_log_path=Path("/custom/audit.log")
)

# Singleton pattern (recommended)
from action_guard import get_guard

guard = get_guard()  # Always returns same instance
result = guard.evaluate_action(...)
```

---

## Current Status (Phase 1)

**✅ Implemented:**
- ActionGuard core class
- 15 trigger patterns across 7 categories
- Quick verification functions (verify_bash, verify_git, verify_write)
- Pattern matching engine
- Decision enforcement
- CLI testing interface

**⚠️ In Progress:**
- Bash tool integration
- Write tool integration
- Edit tool integration

**📋 Planned:**
- Task tool integration
- Async verification
- MCP server
- Dashboard tracking

---

## Next Steps

1. **This Week:**
   - Complete Bash tool integration
   - Test with real operations
   - Measure false positive rate

2. **Next Week:**
   - Integrate with Write/Edit tools
   - Add async verification option
   - Create effectiveness tracking

3. **This Month:**
   - Deploy to all high-stakes tools
   - Collect 30 days of data
   - Calibrate trigger patterns

---

## Example Output

```
[ActionGuard] High-stakes operation detected: git-force-push, production-deploy
[ActionGuard] Running 20-layer verification...

Result:
  Triggered: True
  Decision: HALT
  Reasoning: B-Layer blocked: High-stakes production operation requires review
  Audit ID: soinlaefbymqx-20260604-131045-a3f2
  Warnings:
    - Force push detected (destructive)
    - Production environment (critical)
    - No test coverage mentioned

Operation BLOCKED - See audit trail for details
```

---

## Integration Checklist

When integrating ActionGuard into a new tool:

- [ ] Import ActionGuard class
- [ ] Create guard instance (or use get_guard())
- [ ] Call evaluate_action() before execution
- [ ] Check result.triggered
- [ ] Handle each decision type (HALT, PROCEED, WARNING, BACK)
- [ ] Pass audit_id to execution for tracking
- [ ] Log verification results
- [ ] Test with both safe and dangerous operations
- [ ] Measure performance overhead
- [ ] Document integration pattern

---

**Status:** ✅ ActionGuard core operational, tool integration in progress
**Performance:** <1ms overhead for low-stakes, 1-3s for high-stakes
**Effectiveness:** TBD (awaiting 30 days of data)
