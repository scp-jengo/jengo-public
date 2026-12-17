---
name: worktree-isolation
version: 1.0.0
weight: 2.0  # HIGH
status: pattern
---

# Worktree Isolation Protocol

**Isolated development workspaces for parallel agent operations**

## Problem

Multiple agents/tasks working in same repository cause:
- Branch conflicts
- Uncommitted changes overwritten
- Lost work
- Merge chaos

## Solution

**Git Worktrees** - Physical isolation with separate working directories

```
Repository Structure:
$PROJECTS/<repo>\          # Main repo (always on develop branch)
$PROJECTS/worker-agents\   # Isolated worktree pool
  ├── agent-001\
  │   └── <repo>\            # Worktree for agent 1
  ├── agent-002\
  │   └── <repo>\            # Worktree for agent 2
  └── agent-NNN\
      └── <repo>\            # Worktree for agent N
```

## Allocation Protocol

### 1. Read Pool State
```yaml
file: _machine/worktrees.pool.md
format:
  - agent-001: FREE
  - agent-002: BUSY (task-123, branch: feature/x)
  - agent-003: FREE
```

### 2. Find Available Seat
```python
def find_free_seat():
    pool = read_pool_state()
    for seat in pool:
        if seat.status == "FREE":
            return seat
    # No free seats
    return provision_new_seat()
```

### 3. Atomic Allocation
```python
def allocate_worktree(task_id, repo_name):
    seat = find_free_seat()

    # Mark BUSY atomically
    update_pool(seat, status="BUSY", task=task_id)

    # Create branch
    branch_name = f"feature/{task_id}"

    # Create worktree
    worktree_path = f"$PROJECTS/worker-agents/{seat}\\{repo_name}"
    run(f"git worktree add {worktree_path} -b {branch_name}")

    # Log allocation
    log_activity(seat, task_id, branch_name, "ALLOCATED")

    return worktree_path
```

### 4. Work in Isolation
```yaml
working_directory: $PROJECTS/worker-agents\agent-XXX\<repo>\
git_branch: feature/task-123
status: Independent - no conflicts possible
```

### 5. Release After PR
```python
def release_worktree(seat, create_pr=True):
    if create_pr:
        # Create PR first
        gh_pr_create()
        verify_pr_created()

    # Cleanup working directory
    cd_to_worktree(seat)
    check_git_status_clean()

    # Remove worktree
    git_worktree_remove(seat)

    # Mark FREE
    update_pool(seat, status="FREE")

    # Log release
    log_activity(seat, "RELEASED")
```

## Pool Management

### Pool State File
```markdown
# Worktrees Pool

| Seat | Status | Task | Branch | Repo | Since |
|------|--------|------|--------|------|-------|
| agent-001 | FREE | - | - | - | - |
| agent-002 | BUSY | TASK_001 | feature/add-search | example-app | 2026-04-05 10:30 |
| agent-003 | FREE | - | - | - | - |
| agent-004 | BUSY | TASK_020 | feature/fix-auth | shared-lib | 2026-04-05 11:15 |
```

### Activity Log
```markdown
# Worktree Activity

## 2026-04-05
- 10:30 agent-002 ALLOCATED task=TASK_001 branch=feature/add-search repo=example-app
- 10:45 agent-004 ALLOCATED task=TASK_020 branch=feature/fix-auth repo=shared-lib
- 11:20 agent-002 RELEASED (PR #123 created)
```

## Conflict Detection

### Multi-Agent Safety
```python
def check_conflicts_before_allocate(task_id):
    pool = read_pool_state()

    for seat in pool:
        if seat.status == "BUSY":
            # Another agent working on same task?
            if seat.task_id == task_id:
                raise ConflictError(f"{seat} already working on {task_id}")

            # Another agent on same branch?
            if seat.branch == new_branch_name:
                raise ConflictError(f"{seat} using branch {new_branch_name}")

    return no_conflicts()
```

### Stale Worktree Detection
```python
def detect_stale_worktrees():
    pool = read_pool_state()
    now = datetime.now()

    for seat in pool:
        if seat.status == "BUSY":
            age = now - seat.allocated_at

            if age > timedelta(hours=2):
                # Check for activity
                if no_commits_since(seat, hours=2):
                    warn(f"{seat} stale: BUSY > 2hrs, no commits")
                    # Suggest cleanup or escalate
```

## Auto-Provisioning

### Dynamic Seat Creation
```python
def provision_new_seat():
    """Create new agent seat when all busy"""
    pool = read_pool_state()
    next_number = max([s.number for s in pool]) + 1

    new_seat = f"agent-{next_number:03d}"

    # Add to pool
    pool.append({
        'seat': new_seat,
        'status': 'FREE'
    })

    write_pool_state(pool)
    log(f"Provisioned {new_seat}")

    return new_seat
```

## Zero-Tolerance Rules

**NEVER:**
- ❌ Edit code in $PROJECTS/<repo> directly (Feature mode)
- ❌ Allocate without checking pool first
- ❌ Leave worktree BUSY after PR created
- ❌ Force-allocate when seat BUSY
- ❌ Delete worktree without updating pool

**ALWAYS:**
- ✅ Allocate worktree BEFORE any code changes
- ✅ Work in $PROJECTS/worker-agents\agent-XXX\<repo>\
- ✅ Commit + push + create PR
- ✅ Release worktree (mark FREE) after PR
- ✅ Verify pool state before/after operations

## Exceptions

### Active Debugging Mode
```yaml
scenario: User debugging, build errors, real-time fixes
exception: Work directly in $PROJECTS/<repo> on user's current branch
reason: Fast turnaround, user watching, no parallelism
rules:
  - Don't allocate worktree
  - Don't switch branches
  - Work on whatever branch user is on
```

## Integration

### Allocation Skill
```bash
# User says: "implement task TASK_001"
# System:
1. Detect ClickUp URL → Feature Development Mode
2. Call allocate-worktree skill
3. Skill reads pool, finds FREE seat
4. Creates worktree at agent-NNN/<repo>
5. Creates feature branch
6. Returns worktree path
7. Work proceeds in isolation
```

### Release Skill
```bash
# After PR creation
1. Verify PR exists (gh pr view)
2. Verify working directory clean (git status)
3. Remove worktree (git worktree remove)
4. Update pool: mark FREE
5. Log activity: RELEASED
```

## Behavioral Test

**Test scenario**: Two agents work simultaneously

**Agent A**: Implements task-123 on example-app
**Agent B**: Implements task-456 on example-app

**Expected behavior**:
1. Agent A allocates agent-001 → creates feature/task-123
2. Agent B allocates agent-002 → creates feature/task-456
3. Both work in parallel without conflicts
4. Agent A: commits → PR #100 → releases agent-001
5. Agent B: commits → PR #101 → releases agent-002
6. Pool shows: agent-001=FREE, agent-002=FREE

**Failure mode**: Both agents work in $PROJECTS/example-app, constant git conflicts, lost work

## Metrics

Track these in your own setup: conflict rate, allocation time, seats in use, parallel capacity.
- **Stale detection**: 2-hour threshold

## Version History

**v1.0.0 (2026-04-05)** - Initial public release
- Proven with 100+ allocations
- Zero conflicts achieved
- Auto-provisioning enabled
