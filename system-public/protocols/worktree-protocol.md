# Worktree Protocol

## Overview

Worktrees enable **isolated development environments** where multiple agents or features can be worked on simultaneously without interfering with each other or the main codebase.

This protocol defines **how to safely allocate, use, and release worktrees**.

## Core Principle

> **Never modify base repositories directly. Always use worktrees.**
>
> Base repos stay on `develop` branch. All work happens in worktrees.

## Why Worktrees?

**Problem without worktrees:**
- Multiple agents editing same repo → conflicts
- Feature work interferes with ongoing operations
- Can't test changes without affecting main environment
- Difficult to isolate failures

**Solution with worktrees:**
- Each agent gets isolated working directory
- Concurrent work without conflicts
- Easy to clean up (delete worktree)
- Base repo remains stable

## Architecture

```
Base Repositories (<project-root>\*)
├─ config-repo (always on develop)
├─ my-repo (always on develop)
├─ knowledge-repo (always on develop)
└─ ... (other repos)

Worktree Pool (<project-root>\worker-agents\*)
├─ agent-001\
│   ├─ my-repo\ (feature branch)
│   └─ knowledge-repo\ (feature branch)
├─ agent-002\
│   └─ config-repo\ (feature branch)
└─ agent-XXX\
    └─ ... (allocated worktrees)
```

## Worktree States

**FREE**: Available for allocation
**BUSY**: Currently allocated to an agent
**LOCKED**: Reserved, not available
**STALE**: Allocation timeout, needs cleanup

## Protocol Steps

### Step 1: Check Availability
**Before allocating a worktree:**

```bash
# Read worktree pool status
cat <project-root>\registry-repo\worktrees.pool.md
```

**Pool file format:**
```markdown
## agent-001
- Status: FREE
- Last used: 2026-05-15
- Worktrees: none

## agent-002
- Status: BUSY
- Allocated to: agent-process-42
- Since: 2026-05-19T14:00:00Z
- Worktrees: my-repo (feature/add-logging)
```

**Find FREE agent slot:**
- Look for `Status: FREE`
- Note the agent number (e.g., `agent-003`)

### Step 2: Allocate Worktree
**Atomic allocation process:**

1. **Mark as BUSY** (update pool file)
2. **Create worktree** (git worktree add)
3. **Log allocation** (activity log)

**Example:**
```bash
# 1. Update pool status
# Edit <project-root>\registry-repo\worktrees.pool.md
## agent-003
- Status: BUSY
- Allocated to: agent-process-[PID]
- Since: 2026-05-19T14:30:00Z
- Task: Implement feature X
- Worktrees: (pending creation)

# 2. Create worktree
cd <project-root>/my-repo
git worktree add -b feature/implement-x <project-root>/worker-agents/agent-003/my-repo

# 3. Update pool with worktree info
## agent-003
- Status: BUSY
- Allocated to: agent-process-[PID]
- Since: 2026-05-19T14:30:00Z
- Task: Implement feature X
- Worktrees: my-repo (feature/implement-x)

# 4. Log in activity log
echo "[2026-05-19T14:30:00Z] agent-003 ALLOCATED for feature/implement-x" >> \
  <project-root>/registry-repo/worktrees.activity.md
```

### Step 3: Work in Worktree
**All work happens in worktree directory:**

```bash
# Navigate to worktree
cd <project-root>/worker-agents/agent-003/my-repo

# Make changes
edit src/some-file.py

# Commit (stays local to worktree)
git add src/some-file.py
git commit -m "Implement feature X"

# Base repo remains untouched on develop branch
```

**Rules while working:**
- Never push directly to `develop` or `master`
- Create feature branches only
- Test changes in worktree before PR
- Don't modify other agents' worktrees

### Step 4: Create Pull Request
**When work is complete:**

```bash
# Push feature branch to remote
cd <project-root>/worker-agents/agent-003/my-repo
git push -u origin feature/implement-x

# Create PR
gh pr create --title "Implement feature X" --body "Description..."

# Record PR in tracking
# Edit <project-root>\registry-repo\pr-dependencies.md
```

### Step 5: Release Worktree
**After PR is created or work is abandoned:**

1. **Remove worktree** (cleanup)
2. **Mark as FREE** (update pool)
3. **Log release** (activity log)

**Example:**
```bash
# 1. Remove worktree
cd <project-root>/my-repo
git worktree remove <project-root>/worker-agents/agent-003/my-repo

# 2. Update pool status
## agent-003
- Status: FREE
- Last used: 2026-05-19T15:30:00Z
- Worktrees: none

# 3. Log in activity log
echo "[2026-05-19T15:30:00Z] agent-003 RELEASED after feature/implement-x" >> \
  <project-root>/registry-repo/worktrees.activity.md
```

## Pool Management

### Pool File: `worktrees.pool.md`
**Location:** `<project-root>\registry-repo\worktrees.pool.md`

**Structure:**
```markdown
# Worktree Pool Status

Last updated: 2026-05-19T15:30:00Z

## agent-001
- Status: FREE
- Last used: 2026-05-15T10:00:00Z
- Worktrees: none

## agent-002
- Status: BUSY
- Allocated to: agent-process-42
- Since: 2026-05-19T12:00:00Z
- Task: Fix authentication bug
- Worktrees: config-repo (fix/auth-bug)

## agent-003
- Status: BUSY
- Allocated to: agent-process-57
- Since: 2026-05-19T14:00:00Z
- Task: Add caching layer
- Worktrees: my-repo (feature/add-caching)

[... more agents ...]
```

### Activity Log: `worktrees.activity.md`
**Location:** `<project-root>\registry-repo\worktrees.activity.md`

**Structure:**
```markdown
# Worktree Activity Log

## 2026-05-19

[14:30:00] agent-003 ALLOCATED for feature/implement-x (my-repo)
[14:25:00] agent-007 RELEASED after feature/add-validation
[12:00:15] agent-002 ALLOCATED for fix/auth-bug (config-repo)
[10:45:30] agent-005 RELEASED after refactor/logging-system

## 2026-05-18

[...]
```

## Safety Rules

### Rule 1: Atomic Allocation
**Problem:** Race condition between agents

**Solution:**
```
Check pool → Mark BUSY → Create worktree
```
Must be atomic (all or nothing).

**Implementation:**
- Read pool file
- Check for FREE slot
- Update to BUSY immediately
- Then create worktree

### Rule 2: Never Bypass Pool
**Problem:** Agent creates worktree without marking BUSY

**Solution:** **ALWAYS update pool before creating worktree**

❌ WRONG:
```bash
git worktree add ...  # Created without updating pool
```

✅ RIGHT:
```bash
# 1. Update pool to BUSY
# 2. Create worktree
# 3. Confirm in pool
```

### Rule 3: Timeout Cleanup
**Problem:** Agent crashes, worktree left allocated

**Solution:** Stale allocation cleanup

```bash
# If worktree BUSY for >24 hours:
# 1. Check if process still alive
# 2. If dead: mark STALE, remove worktree
# 3. Mark FREE
```

**Automated cleanup (conceptual):**
```python
def cleanup_stale_worktrees():
    pool = load_pool()
    for agent in pool:
        if agent.status == "BUSY":
            allocated_time = parse_time(agent.since)
            if now() - allocated_time > timedelta(hours=24):
                if not process_alive(agent.process_id):
                    mark_stale(agent)
                    remove_worktrees(agent)
                    mark_free(agent)
                    log_cleanup(agent)
```

### Rule 4: Clean Releases
**Problem:** Worktree removed but not marked FREE

**Solution:** **Always update pool when removing worktree**

Checklist when releasing:
- [ ] Remove git worktree
- [ ] Update pool to FREE
- [ ] Log in activity log
- [ ] Verify base repo still on develop

### Rule 5: No Nested Worktrees
**Problem:** Creating worktree inside another worktree

**Solution:** **All worktrees at same level**

❌ WRONG:
```
agent-001/my-repo/nested-worktree/
```

✅ RIGHT:
```
agent-001/my-repo/
agent-001/knowledge-repo/
```

## Error Handling

### Error: No FREE Agents
**Symptom:** All agents BUSY

**Solutions:**
1. **Wait:** Check if any releases soon
2. **Cleanup:** Run stale cleanup
3. **Add agents:** Expand pool (create agent-N+1)

### Error: Worktree Already Exists
**Symptom:** `git worktree add` fails, directory exists

**Solutions:**
1. **Check pool:** Is it actually allocated?
2. **Stale cleanup:** If stale, remove and re-create
3. **Manual cleanup:** Remove directory, prune worktrees

```bash
# Manual cleanup
rm -rf <project-root>/worker-agents/agent-003/my-repo
cd <project-root>/my-repo
git worktree prune
```

### Error: Base Repo Not on Develop
**Symptom:** Base repo on wrong branch

**Solution:** **Reset base repo to develop**

```bash
cd <project-root>/my-repo
git checkout develop
git pull origin develop

# Verify
git branch  # Should show * develop
```

### Error: Dirty Worktree on Release
**Symptom:** Uncommitted changes when trying to release

**Solutions:**
1. **Commit changes:** If work should be saved
2. **Stash changes:** If work in progress
3. **Discard changes:** If work should be abandoned

```bash
# Option 1: Commit
git add .
git commit -m "WIP: Save progress"

# Option 2: Stash
git stash push -m "WIP for later"

# Option 3: Discard
git reset --hard HEAD
```

## Integration with Other Systems

### With PR Dependencies
**When creating PR from worktree:**
```markdown
# In pr-dependencies.md

## PR #123: feature/implement-x
- Repo: my-repo
- Branch: feature/implement-x
- Agent: agent-003
- Depends on: None
- Blocks: None
- Status: Open
```

### With Task Management
**When allocating worktree for task:**
```markdown
# In task system

Task: Implement feature X
Status: In Progress
Agent: agent-003
Worktree: agent-003/my-repo (feature/implement-x)
```

### With Reflection Log
**When releasing worktree:**
```markdown
# In reflection.log.md

2026-05-19: Completed feature X in agent-003 worktree.
Learnings: Worktree isolation prevented conflicts with ongoing work.
Next time: Remember to run tests before creating PR.
```

## Best Practices

### Practice 1: Short-Lived Allocations
**Principle:** Allocate → Work → Release quickly

**Guidelines:**
- Target: <4 hours per allocation
- Maximum: 24 hours (then stale cleanup)
- Release immediately after PR created

### Practice 2: Clean State
**Principle:** Leave worktree in clean state

**Before releasing:**
- [ ] All changes committed or discarded
- [ ] No untracked files
- [ ] Tests passing
- [ ] PR created (if applicable)

### Practice 3: Descriptive Branch Names
**Principle:** Branch name describes work

**Format:** `type/short-description`

**Examples:**
- `feature/add-caching`
- `fix/auth-timeout`
- `refactor/logging-system`
- `docs/update-readme`

### Practice 4: One Worktree Per Task
**Principle:** One task = one worktree allocation

**Don't:**
- ❌ Allocate worktree, work on multiple unrelated changes
- ❌ Keep worktree allocated while working on something else

**Do:**
- ✅ Allocate for specific task
- ✅ Complete task, create PR, release
- ✅ Allocate new worktree for new task

## Summary

**Worktree Protocol:**
1. **Check availability** (read pool)
2. **Allocate atomically** (mark BUSY, create worktree)
3. **Work in isolation** (all changes in worktree)
4. **Create PR** (push branch, open PR)
5. **Release cleanly** (remove worktree, mark FREE)

**Safety rules:**
- Atomic allocation (no race conditions)
- Always update pool (never bypass)
- Timeout cleanup (handle stale allocations)
- Clean releases (always mark FREE)
- No nested worktrees (flat structure)

**Integration:**
- PR dependencies tracked
- Task management linked
- Reflection log updated
- Activity log maintained

**Remember:**
> Worktrees are ephemeral. Base repos are permanent.
> Always allocate. Always release. Never leave dangling.
