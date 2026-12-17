---
name: pr-workflow
version: 1.0.0
weight: 2.0  # HIGH
status: pattern
---

# Pull Request Workflow

**Complete PR creation and management protocol**

## 4-Phase Workflow

### Phase 1: Implementation
```yaml
prerequisites:
  - Worktree allocated
  - Feature branch created
  - Code changes complete
  - Tests passing locally

actions:
  - Commit with clear message
  - Reference task ID in commit
  - Push branch to origin
```

### Phase 2: PR Creation
```yaml
required_elements:
  title:
    format: "[TYPE] Brief description"
    examples:
      - "feat: Add user search functionality"
      - "fix: Resolve authentication timeout"
      - "refactor: Extract payment service"
    rules:
      - Match task name
      - Under 70 characters
      - Descriptive, not vague

  body:
    sections:
      - "## Summary" - What changed (2-5 bullet points)
      - "## How to test" - Steps to verify
      - "## Task link" - URL to ClickUp/GitHub issue
    optional:
      - "## Breaking changes" - If any
      - "## Screenshots" - For UI changes

  metadata:
    - Base branch: develop (or main)
    - Labels: auto-assigned by CI
    - Reviewers: optional (can auto-assign)

creation_command:
  gh pr create \
    --title "feat: Add user search" \
    --body "$(cat <<'EOF'
## Summary
- Added SearchController with /api/users/search endpoint
- Implemented fuzzy matching on name and email
- Added search UI component in user list page

## How to test
1. Navigate to /users
2. Use search box in top-right
3. Try searching for partial names
4. Verify fuzzy matching works

## Task link
https://app.clickup.com/t/TASK_001

🤖 Generated with Claude Code
EOF
)"
```

### Phase 3: Review Response
```yaml
scenario_a_approved:
  action: Ready for merge
  next_step: Verify CI passing → merge

scenario_b_changes_requested:
  action: Read reviewer comments
  checklist:
    - Extract each feedback point
    - Implement ALL requested changes
    - Commit with "Address review feedback: [summary]"
    - Push updates
    - Reply to comment: "Fixed in [commit-hash]"
  never:
    - Skip "minor" comments
    - Argue with reviewer
    - Merge without addressing feedback

scenario_c_conflicts:
  detection: PR shows "This branch has conflicts"
  workflow:
    - Checkout feature branch
    - Merge develop into branch
    - Resolve conflicts
    - Run tests
    - Push resolved branch
  prefer_merge: "Prefer merging develop into the branch on shared branches (safer, transparent); rebase only on private branches, with --force-with-lease"
  reason: "Merging does not rewrite history that others may have pulled"
```

### Phase 4: Merge
```yaml
prerequisites:
  - All review comments addressed
  - CI passing (all checks green)
  - No merge conflicts
  - Approved by reviewer (if required)

merge_command:
  gh pr merge {PR_URL} \
    --squash \
    --delete-branch

post_merge:
  - Link PR to task (comment with PR URL)
  - Move task to TESTING status
  - Release worktree
  - Verify clean git state
```

## Safety Rules

### Force Push
```yaml
rule: "NEVER force push to main/master"
exceptions: None
enforcement: Git hooks block force push to protected branches
warning: If user requests force push to main → warn about data loss
```

### Auto-Merge
```yaml
when_allowed:
  - All CI checks passing
  - Approved by required reviewers
  - No merge conflicts
  - Not protected branch exception

when_blocked:
  - Any CI check failing
  - Unresolved review comments
  - Merge conflicts present
  - CRITICAL/HIGH security findings
```

### Task Linking
```yaml
requirement: MANDATORY
timing: After PR created, before moving task to REVIEW
content: PR URL + 2-5 bullet summary of changes
verification: Comment POST returned 200 OK
failure_action: Retry comment post, block status update if fails
```

## PR Templates

### Feature PR
```markdown
## Summary
- [Bullet point what changed]
- [Why it changed]
- [Key implementation decisions]

## How to test
1. [Step-by-step testing guide]
2. [Expected results]

## Task link
[ClickUp/GitHub issue URL]

## Screenshots (if UI changes)
[Before/After images]

🤖 Generated with Claude Code
```

### Bugfix PR
```markdown
## Problem
[Describe the bug]

## Root cause
[What was causing it]

## Solution
[How the fix works]

## How to verify
[Steps to confirm bug is fixed]

## Task link
[Issue URL]

🤖 Generated with Claude Code
```

### Refactoring PR
```markdown
## What was refactored
[Component/module changed]

## Why
[Reason for refactoring]

## Changes
- [What's different]
- [Benefits gained]

## Regression testing
[How to verify nothing broke]

## Task link
[Task URL]

🤖 Generated with Claude Code
```

## Commit Message Format

### Structure
```
<type>: <subject>

<body>

<footer>
```

### Types
- `feat:` New feature
- `fix:` Bug fix
- `refactor:` Code restructuring
- `docs:` Documentation only
- `test:` Test additions/fixes
- `chore:` Build/tooling changes

### Examples
```
feat: Add email notifications for lead updates

- Implemented LeadEmailService
- Added 5 email templates
- Configured SMTP settings
- Added background job for sending

Task: https://app.clickup.com/t/TASK_001

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

```
fix: Resolve authentication token expiration

Auth tokens were not being refreshed properly,
causing 401 errors after 1 hour. Added token
refresh logic to API middleware.

Task: https://app.clickup.com/t/TASK_020

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

## Cross-Repo Dependencies

### Shared Framework → Dependent Applications
```yaml
scenario: Client app PR depends on shared framework changes

protocol:
  - Create framework PR first
  - Add "DEPENDENCY ALERT" header to client PR
  - Document: "Depends on framework PR #XXX - MERGE THE FRAMEWORK FIRST"
  - Track in <machine-dir>/pr-dependencies.md
  - Warn user about merge order

merge_order:
  1. Merge shared framework PR
  2. Wait for framework deployed
  3. Then merge client app PR

tracking_file: <machine-dir>/pr-dependencies.md
```

## Behavioral Test

**Test scenario**: Feature implementation complete, creating PR

**Expected behavior**:
1. Verify commits pushed: `git log origin/feature-branch`
2. Create PR with structured body
3. Verify PR created: `gh pr view {URL}`
4. Post comment to task with PR URL + summary
5. Verify comment posted: Check API response 200 OK
6. Only then: Move task to REVIEW status

**Failure mode**: Create PR but skip task linking, leading to orphaned PRs

## Integration

**Triggers:**
- After worktree work complete
- Before releasing worktree
- Automated by implement-todo skill

**Related workflows:**
- `worktree-isolation.md` - Where work happens
- `task-protocol.md` - Complete task checklist
- `evidence-chain-requirement.md` - Verify PR actually created

## Targets

- **PR creation time:** short and automated
- **Task linking rate:** every PR links its task (enforced)
- **PR size:** small enough to review (a few hundred lines at most)

## Anti-Patterns

❌ **Vague PR titles** - "Updates" or "Changes"
❌ **No testing instructions** - Reviewer doesn't know how to verify
❌ **Missing task links** - Orphaned PRs
❌ **Force push to shared branches** - Data loss risk
❌ **Merge without CI passing** - Broken builds
❌ **Large PRs** - 1000+ lines, not reviewable

## Version History

**v1.0.0 (2026-04-05)** - Initial public release
- 4-phase workflow validated
- Safety rules enforced
- Cross-repo dependency tracking included
