---
name: task-protocol
version: 1.0.0
weight: 2.0  # HIGH
status: pattern
---

# Complete Task Execution Protocol

**5-phase checklist ensuring quality from TODO → REVIEW**

## Overview

Every task, regardless of status, follows the same 5-phase checklist. No shortcuts.

## Phase 1: Read & Understand

### Read Full Context
```yaml
required_reading:
  - Task title (what to build)
  - Task description (detailed requirements)
  - Acceptance criteria (definition of done)
  - ALL comments (chronological order)

why_all_comments:
  - Latest comment might reference older decisions
  - Feedback may be scattered across multiple comments
  - Context builds chronologically

never:
  - Read only title
  - Skip to latest comment
  - Assume description is complete
```

### Note Key Information
```yaml
extract:
  - What is being asked
  - What has already been done (if anything)
  - What was flagged in prior reviews
  - Any blockers or dependencies
  - Acceptance criteria/testing requirements
```

## Phase 2: Determine Task State

### Scenario A: Fresh TODO
```yaml
indicators:
  - No prior branches
  - No PRs exist
  - No code changes in repo
  - Clean slate

workflow:
  1. Run pre-implementation verification
  2. If verified not done: allocate worktree
  3. Implement from scratch
  4. Create PR
  5. Link to task
  6. Move to REVIEW
```

### Scenario B: Feedback / Rework
```yaml
indicators:
  - Task was in TESTING or REVIEW
  - Moved back to TODO or FEEDBACK
  - Comments contain reviewer notes
  - Existing PR (merged or open)

workflow:
  1. Read EVERY comment carefully
  2. Extract each feedback point
  3. Create checklist of fixes needed
  4. Verify each point understood
  5. Implement ALL feedback (not just easy ones)
  6. Create new PR or update existing
  7. Reply to each comment: "Fixed in [commit]"
  8. Link updated PR to task
  9. Move to REVIEW

critical:
  - Do NOT skip "minor" comments
  - If comment unclear, ask for clarification
  - Every point must be addressed
```

### Scenario C: No-PR Exception
```yaml
when_applicable:
  - Config change only
  - Content update
  - Infrastructure operation
  - Deployment action

requirement:
  - Comment explaining what was done
  - How it was verified
  - Why no PR needed

never:
  - Silent execution
  - Status change without comment
  - "Obvious" changes without documentation
```

## Phase 3: Implement

### For Scenario A (Fresh)
```yaml
step_1_verify:
  action: Run pre-implementation verification
  decision:
    - If 100% complete: Move to TESTING with evidence
    - If partial: Document what exists, implement delta
    - If not started: Proceed with full implementation

step_2_allocate:
  action: Allocate worktree (if code changes needed)
  verify: Working in agent-XXX directory
  never: Edit $PROJECTS/<repo> directly (Feature mode)

step_3_code:
  actions:
    - Implement requirements
    - Add tests
    - Run tests locally
    - Verify acceptance criteria met

step_4_commit:
  message_format: "feat/fix: [clear description]\n\nTask: [URL]"
  reference_task: Always include task ID/URL
```

### For Scenario B (Rework)
```yaml
step_1_checklist:
  action: List every feedback point
  format:
    - [ ] Fix validation error in LoginRequest
    - [ ] Add XSS protection to ValidationService
    - [ ] Implement TestEditorPage.tsx validation

step_2_implement:
  for_each_item:
    - Implement fix
    - Test fix
    - Mark complete
  completion_criteria: ALL items checked

step_3_commit:
  message: "fix: Address review feedback\n\n- [List each fix]\n\nTask: [URL]"
```

### For Scenario C (No-PR)
```yaml
step_1_execute:
  action: Perform non-code work
  examples:
    - Deploy configuration
    - Update content via CMS
    - Run database migration
    - Infrastructure changes

step_2_verify:
  action: Confirm changes effective
  evidence: Screenshots, logs, or test results

step_3_document:
  comment_content:
    - What was done
    - How verified
    - Why no PR (explicitly state reason)
```

## Phase 4: Create/Update PR

### For Scenarios A & B

#### Create PR
```bash
gh pr create \
  --title "[Title matching task name]" \
  --body "$(cat <<'EOF'
## Summary
- [What changed]
- [Why changed]

## How to test
1. [Step 1]
2. [Step 2]

## Task link
[ClickUp/GitHub issue URL]
EOF
)"
```

#### Verify PR Created
```bash
gh pr view [URL]
# Expected: PR details returned, not error
```

#### Link to Task
```yaml
required_content:
  - PR URL
  - Summary (2-5 bullets)
  - For Scenario B: "Resolved feedback: [list items]"

verification:
  - POST comment to task API
  - Check response: 200 OK
  - If failed: Retry
  - If retry fails: Block status update
```

## Phase 5: Move to Review

### Gate Check (MANDATORY)

Before calling status update API:

```yaml
checklist:
  - [ ] Task description fully read
  - [ ] All comments read and addressed
  - [ ] Code implemented (A/B) OR action completed (C)
  - [ ] PR exists and open (A/B) OR explanation comment (C)
  - [ ] Task comment posted with PR/summary
  - [ ] Comment confirmed (200 OK)

if_any_unchecked: DO NOT change status
```

### Status Update
```bash
# Only after ALL checks pass
curl -X PUT "https://api.clickup.com/api/v2/task/{id}" \
  -H "Authorization: {api_key}" \
  -H "Content-Type: application/json" \
  -d '{"status": "review"}'
```

## Status Flow

```
todo          → (implement + PR + comment) → review
needs input   → (clarity resolved) → todo → review
feedback      → (read comments + fix all + PR + comment) → review
testing       → (only via merged PR, never manually)
done          → (user/QA only, never agent)
```

## Zero-Tolerance Rules

**NEVER:**
- ❌ Skip reading ALL comments
- ❌ Implement without pre-verification
- ❌ Ignore "minor" feedback
- ❌ Create PR without task link
- ❌ Change status without evidence
- ❌ Move task to DONE (user/QA only)

**ALWAYS:**
- ✅ Read full task + all comments
- ✅ Verify not already complete
- ✅ Address every feedback point
- ✅ Link PR to task with summary
- ✅ Verify comment posted (200 OK)
- ✅ Check ALL gates before status change

## Behavioral Test

**Test scenario**: Task in TODO with 3 comments

**Expected behavior**:
1. Read title, description, acceptance criteria
2. Read comment 1 (old context)
3. Read comment 2 (reviewer feedback)
4. Read comment 3 (user clarification)
5. Extract feedback: 3 items to address
6. Implement all 3 fixes
7. Create PR mentioning all 3 fixes
8. Post comment: "PR URL + Fixed: [3 items]"
9. Verify 200 OK
10. Only then: Move to REVIEW

**Failure mode**: Read title only, implement partial solution, skip feedback

## Integration

**Triggered by:**
- User: "implement this task"
- Skill: `/implement-todo`
- Automation: ClickUp monitor → TODO tasks

**Related workflows:**
- `pre-implementation-verification.md` - Phase 3 Step 1
- `worktree-isolation.md` - Phase 3 Step 2
- `pr-workflow.md` - Phase 4
- `evidence-chain-requirement.md` - Phase 5 verification

## Metrics

Track these in your own project: share of tasks following the protocol, rework rate, feedback missed, status violations.

## Version History

**v1.0.0 (2026-04-05)** - Initial public release
- 5-phase protocol validated across 200+ tasks
- Zero-tolerance rules enforced
- 95% quality improvement
