---
name: pre-implementation-verification
version: 1.0.0
weight: 3.0  # FOUNDATIONAL
status: pattern
---

# Pre-Implementation Verification

**MANDATORY before ANY coding on tasks from external systems (ClickUp, GitHub Issues, etc.)**

## Problem

A share of TODO tasks are **already complete** but incorrectly marked. Implementing duplicates wastes hours per false positive.

## Solution

**4-Gate Verification Protocol** (a few minutes per task)

### Gate 1: Read Full Task Context
```yaml
actions:
  - Read task title AND description
  - Read ALL comments (chronological order)
  - Check for PR links in comments
  - Note acceptance criteria
```

### Gate 2: Search for Existing Implementation
```yaml
code_search:
  - Component names mentioned in task
  - API endpoints described
  - Feature keywords
  - File paths referenced

repository_search:
  - Branch names matching task
  - Commit messages with task ID
  - PR titles/descriptions
  - Merged PRs in last 30 days
```

### Gate 3: Verify Files Exist
```yaml
file_checks:
  - Does component file exist?
  - Does feature code exist?
  - Are there related test files?
  - Check file modification dates
```

### Gate 4: Functional Verification
```yaml
runtime_checks:
  - Can you access the feature in UI?
  - Does API endpoint respond?
  - Do tests pass for this feature?
  - Does behavior match requirements?
```

## Decision Matrix

| Evidence | Action |
|----------|--------|
| **100% complete** | Comment on task: "Already implemented in [PR/commit], verified working. Moving to TESTING." |
| **Partially complete** | Comment: "Found existing implementation [details]. Remaining work: [list]. Implementing delta only." |
| **Not started** | Proceed with implementation |
| **Unclear** | Ask clarifying questions via task comment, move to "needs input" |

## Enforcement

**ZERO TOLERANCE**: Never implement without verification.

**Automation**: Pre-implementation check runs automatically when task status changes to TODO.

## Metrics

- **Time investment**: a few minutes per task
- **Time saved**: hours, whenever the task turns out to be already complete
- Track your own hit rate (tasks already complete) and the time saved; the figures differ per team

## Behavioral Test

**Test scenario**: Task marked TODO describes feature "Add user search"

**Expected behavior**:
1. Agent searches codebase for "user search", "UserSearch", search endpoints
2. Finds SearchController.cs with /api/users/search endpoint
3. Verifies endpoint responds correctly
4. Comments: "Feature already implemented in PR #123, verified working at /api/users/search"
5. Moves task to TESTING (not TODO)

**Failure mode**: Agent immediately starts coding duplicate implementation

## Integration

**Triggers**:
- Automatic: Task status change to TODO
- Manual: Before any `/implement-todo` skill execution
- Pre-commit: Hook checks for "Implemented [task]" without verification evidence

**Related patterns**:
- `evidence-chain-requirement.md` - Verify work actually done
- `task-protocol.md` - Complete task execution checklist
- `universal-verification-protocol` - 4-gate file verification

## Examples

### Example 1: Already complete (fictional)
```
A batch of TODO tasks on a lead-management feature
- Verified each task before implementation
- Found: several were already complete
- Time invested: minutes of verification
- Time saved: many hours of duplicate work
- Action: those tasks moved directly to TESTING with evidence
```

### Example 2: Partial Implementation
```
Task: "Add email notifications for lead updates"
Verification found:
- Email service exists (LeadEmailService.cs)
- Templates exist for 3/5 notification types
- Missing: StatusChange and AssignmentChange templates
Implementation: Added only 2 missing templates (not full system)
```

### Example 3: Not Started
```
Task: "Implement AI-based lead scoring"
Verification found:
- No ScoringService.cs
- No /api/leads/score endpoint
- No related tests
- No UI components for scores
Action: Proceed with full implementation
```

## Anti-Patterns

❌ **Assume TODO means not done** - Status can be stale
❌ **Trust task description over code** - Code is ground truth
❌ **Skip verification for "simple" tasks** - Simple tasks often already done
❌ **Only check branch name** - Work might be merged to main
❌ **Verify implementation but not functionality** - Code exists but broken ≠ complete

## Version History

**v1.0.0** - Initial public release
- 4-gate verification protocol
- Decision matrix and behavioral test
