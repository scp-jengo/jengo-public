---
name: evidence-chain-requirement
version: 1.0.0
weight: 3.0  # FOUNDATIONAL
severity: CATASTROPHIC  # Prevents trust-breaking violations
status: pattern
origin: repeated cases of tasks moved to review with no evidence
---

# Evidence Chain Requirement

**ZERO TOLERANCE**: THE EVIDENCE IS THE WORK

## Core Principle

Claims of completion are **meaningless** without verifiable evidence chain. In autonomous systems, work that cannot be verified **did not happen**.

## The 6-Link Evidence Chain

Every completed task MUST have ALL six links:

```yaml
link_1_commits:
  what: Git commits with task reference
  verification: "git log --grep='TASK-ID' OR git log --author --since"

link_2_branch:
  what: Feature branch with clear name
  verification: "git branch --list | grep TASK-ID OR feature-name"

link_3_pr:
  what: Pull request created and linked
  verification: "gh pr list --search 'TASK-ID in:title,body'"

link_4_comment:
  what: Task comment with PR link + summary
  verification: "GET /task/{id}/comments | grep 'github.com.*pull'"

link_5_state:
  what: PR merged OR task in correct status
  verification: "gh pr view {url} --json state"

link_6_files:
  what: Actual code changes in repository
  verification: "git show {commit-hash} -- path/to/file"
```

## Verification Protocol

**Before claiming work complete:**

```bash
# Check 1: Commits exist?
git log --oneline --grep="TASK-123" | wc -l
# Expected: >= 1

# Check 2: Branch exists or merged?
git branch --list "*TASK-123*" --all
# Expected: feature branch OR merged to main

# Check 3: PR exists?
gh pr list --search "TASK-123" --state all
# Expected: 1 PR found

# Check 4: Task has PR comment?
# Query task management API for comments
# Expected: Comment with PR URL + summary

# Check 5: PR state appropriate?
gh pr view {PR_URL} --json state,mergedAt
# Expected: MERGED or OPEN (if still in review)

# Check 6: Files changed match task scope?
gh pr view {PR_URL} --json files
# Expected: Relevant files modified
```

## Failure Modes (Typical Examples)

### Pattern A: Zero Evidence 
```yaml
symptoms:
  - Task in REVIEW/TESTING status
  - ZERO commits found
  - ZERO branches
  - ZERO PRs
  - ZERO comments
  - Complete absence of work

root_cause:
  - Status transitions without evidence validation
  - No pre-status-change gates
  - Claims accepted without verification

prevention:
  - validate_review_evidence() gate MANDATORY
  - Status update API checks evidence before allowing transition
```

### Pattern B: Wrong PR Linked 
```yaml
symptoms:
  - PR exists but unrelated to task
  - Example: Dependabot dependency update linked as feature implementation

root_cause:
  - No PR content validation
  - Accepted any PR with number in comment

prevention:
  - Verify PR files match task scope
  - Check PR title/description relevance
  - Diff analysis against task requirements
```

### Pattern C: Work Done, Documentation Missing 
```yaml
symptoms:
  - Commits exist
  - PR merged
  - Task mentions PR number
  - BUT: No comment posted to task linking PR

root_cause:
  - Comment API call failed silently
  - Status updated despite comment failure

prevention:
  - Verify comment POST returned 200 OK
  - Retry failed comments
  - Block status update if comment fails
```

### Pattern D: Merged PR, Still in REVIEW 
```yaml
symptoms:
  - PR merged days/weeks/months ago
  - Task status still "REVIEW"
  - Correct action: Move to TESTING

root_cause:
  - No PR state awareness
  - Status-to-workflow routing ignores merge state

prevention:
  - Check PR merge state before routing
  - Auto-transition to TESTING when PR merged
  - Time-based staleness detection
```

## Enforcement Architecture

### Pre-Status-Change Gate
```python
def validate_review_evidence(task_id, new_status):
    """MANDATORY gate before allowing status transition"""
    if new_status in ['review', 'testing', 'done']:
        evidence = check_evidence_chain(task_id)

        if evidence.missing_links:
            raise BlockedTransition(
                f"Cannot move to {new_status}: Missing {evidence.missing_links}"
            )

        if evidence.quality_score < 0.8:
            raise BlockedTransition(
                f"Evidence quality {evidence.quality_score} below threshold 0.8"
            )

    return allow_transition()
```

### Evidence Quality Score
```python
def calculate_evidence_quality(task_id):
    """Score 0.0-1.0 based on evidence completeness"""
    score = 0.0

    # Link 1: Commits (0.2 points)
    if has_commits(task_id):
        score += 0.2

    # Link 2: Branch (0.1 points)
    if has_branch(task_id):
        score += 0.1

    # Link 3: PR (0.3 points)
    if has_pr(task_id):
        score += 0.3

    # Link 4: Comment (0.2 points)
    if has_task_comment_with_pr_link(task_id):
        score += 0.2

    # Link 5: Appropriate state (0.1 points)
    if pr_state_matches_task_status(task_id):
        score += 0.1

    # Link 6: Files match scope (0.1 points)
    if files_match_task_scope(task_id):
        score += 0.1

    return score

# Thresholds:
# 1.0 = Perfect evidence
# 0.8+ = Acceptable for REVIEW/TESTING
# 0.5-0.8 = Needs clarification
# <0.5 = Insufficient, block status change
```

## Scenario Exceptions

### Scenario C: No-PR Tasks
```yaml
examples:
  - Configuration changes
  - Content updates
  - Infrastructure operations
  - Documentation only

evidence_requirement:
  - Comment explaining what was done
  - Verification steps performed
  - Reason why no PR

note: Comment is MANDATORY - silence is never acceptable
```

## Behavioral Test

**Test scenario**: Autonomous system attempts to move task to REVIEW

**Expected behavior**:
1. System calls validate_review_evidence(task_id, 'review')
2. Gate checks all 6 evidence links
3. If ANY link missing: Raise BlockedTransition exception
4. If evidence_quality < 0.8: Raise BlockedTransition exception
5. Only if ALL checks pass: Allow status transition

**Failure mode**: Status transitions without evidence validation, allowing tasks to reach REVIEW/TESTING with zero proof of work

## Integration

**Required for:**
- ClickUp status update API
- GitHub issue state transitions
- Any task management system with autonomous workflows

**Hooks:**
- Pre-status-change validation
- Post-commit verification
- PR creation confirmation
- Comment posting confirmation

## Anti-Patterns

❌ **Trust status field** - Status can be wrong
❌ **Accept verbal/text claims** - Claims without evidence are meaningless
❌ **Circular references** - "Task A merged into Task B" where B also has zero evidence
❌ **Retry same workflow indefinitely** - Infinite loops without backoff/escalation
❌ **Route based on status alone** - Ignores PR state, review history, conflicts

## Version History

**v1.0.0 (2026-04-05)** - Initial public release
- Prevents tasks moving to review without evidence
- Weight: 3.0 FOUNDATIONAL
- Severity: CATASTROPHIC
