# Task Management Workflow

## Overview

Tasks organize work. This workflow defines **how to create, track, and complete tasks effectively** using the integrated task system.

## Core Principle

> **Tasks are commitments: Create → Claim → Execute → Complete**
>
> Every task has a purpose. Every task has an owner. Every task reaches completion.

## Task Lifecycle

```
Created → Pending → In Progress → Completed (or Deleted)
```

## Task States

- **Pending:** Created, not started, no owner
- **In Progress:** Being actively worked on, has owner
- **Completed:** Finished successfully
- **Deleted:** No longer relevant or needed

## Creating Tasks

### When to Create Tasks

**Create tasks for:**
- Features to implement
- Bugs to fix
- Refactoring needs
- Documentation updates
- Technical debt items
- Research or investigation

**Don't create tasks for:**
- Single trivial actions (<5 min)
- Discussions or questions (use issues instead)
- Already completed work

### Task Creation

**Using TaskCreate tool:**
```python
TaskCreate(
    subject="Implement Redis caching for API endpoints",
    description="""
        Add Redis-based caching layer for GET endpoints to improve response times.

        Requirements:
        - Cache GET requests with configurable TTL
        - Invalidate cache on POST/PUT/DELETE
        - Add metrics for cache hit/miss rates
        - Handle Redis connection failures gracefully

        Acceptance criteria:
        - Response time <100ms for cached requests
        - 90% cache hit rate for repeated requests
        - Zero data staleness
        - Tests with 95% coverage
    """,
    activeForm="Implementing Redis caching"
)
```

**Task fields:**
- **subject:** Brief, actionable title (imperative: "Implement", "Fix", "Add")
- **description:** Detailed requirements and acceptance criteria
- **activeForm:** Present continuous form for progress display

### Good Task Subjects

**Format:** `<Verb> <noun> <context>`

**Good examples:**
```
✅ Implement Redis caching for API endpoints
✅ Fix null pointer exception in auth validation
✅ Add metrics dashboard for cache performance
✅ Refactor payment processing to separate service
✅ Update API documentation for v2 endpoints
```

**Bad examples:**
```
❌ Caching (what about caching?)
❌ Bug (which bug?)
❌ Work on feature (which feature?)
❌ TODO (what todo?)
❌ Fix stuff (what stuff?)
```

### Task Dependencies

**Use when tasks must be done in order:**

```python
# Create parent task
task_1 = TaskCreate(
    subject="Implement cache backend",
    description="Redis abstraction layer with get/set/delete operations"
)

# Create dependent task
task_2 = TaskCreate(
    subject="Integrate cache in API middleware",
    description="Use cache backend in ASGI middleware"
)

# Set dependency
TaskUpdate(
    taskId=task_2.id,
    addBlockedBy=[task_1.id]  # task_2 blocked by task_1
)
```

**Task 2 can't be started until Task 1 is complete**

## Claiming Tasks

### Finding Available Tasks

```python
# List all tasks
TaskList()

# Output shows:
# ID | Subject | Status | Owner | BlockedBy
# 1  | Implement cache backend | pending | none | []
# 2  | Integrate cache | pending | none | [1]
# 3  | Add metrics | in_progress | agent-003 | []
```

### Claiming a Task

**Before claiming:**
- [ ] Task is pending (not in_progress or completed)
- [ ] Task is not blocked (empty blockedBy list)
- [ ] You have skills/resources needed
- [ ] You have time available

**Claim task:**
```python
# Get task details
TaskGet(taskId="1")

# Claim by updating status and owner
TaskUpdate(
    taskId="1",
    status="in_progress",
    owner="agent-003"
)
```

**Work priority:**
- Prefer tasks in ID order (lowest ID first)
- Earlier tasks often set up context for later ones
- Check dependencies before claiming

## Working on Tasks

### Step 1: Allocate Resources

```bash
# Allocate worktree for task
cd <project-root>/my-repo
git worktree add -b feature/cache-backend \
  <project-root>/worker-agents/agent-003/my-repo

# Link task to worktree (in task metadata)
TaskUpdate(
    taskId="1",
    metadata={
        "worktree": "agent-003/my-repo",
        "branch": "feature/cache-backend"
    }
)
```

### Step 2: Execute Task

**Follow feature development workflow:**
1. Implement incrementally
2. Test as you go
3. Commit frequently
4. Push regularly

**Update task with progress:**
```python
# Add progress notes
TaskUpdate(
    taskId="1",
    metadata={
        "progress": "Implemented get/set methods, working on delete"
    }
)
```

### Step 3: Handle Blockers

**If blocked mid-task:**

```python
# Create blocker task
blocker_task = TaskCreate(
    subject="Resolve Redis connection pooling issue",
    description="Redis connections not being pooled, causing performance issues",
    activeForm="Resolving Redis connection issue"
)

# Mark current task as blocked
TaskUpdate(
    taskId="1",
    addBlockedBy=[blocker_task.id],
    metadata={
        "blocked_reason": "Need to fix connection pooling first"
    }
)

# Work on blocker instead
TaskUpdate(
    taskId=blocker_task.id,
    status="in_progress",
    owner="agent-003"
)
```

### Step 4: Complete Task

**When task is fully complete:**

```python
# Verify completion
# - All acceptance criteria met
# - Tests passing
# - Code reviewed (if applicable)
# - Deployed (if applicable)

# Mark as completed
TaskUpdate(
    taskId="1",
    status="completed"
)
```

**Complete means:**
- ✅ All requirements implemented
- ✅ Tests passing
- ✅ Code merged (if development task)
- ✅ Deployed (if deployment task)
- ✅ Verified working

**Incomplete means:**
- ❌ Partially done
- ❌ Tests failing
- ❌ Code not merged
- ❌ Errors encountered

**If incomplete: Don't mark completed**

## Task Organization Patterns

### Pattern 1: Feature Tasks

**Break feature into tasks:**

```python
# Epic: Add caching system

task_1 = TaskCreate(
    subject="Implement Redis cache backend",
    description="Core Redis operations: get, set, delete, TTL"
)

task_2 = TaskCreate(
    subject="Add cache middleware",
    description="ASGI middleware for request/response caching"
)

task_3 = TaskCreate(
    subject="Add cache invalidation",
    description="Invalidate cache on POST/PUT/DELETE operations"
)

task_4 = TaskCreate(
    subject="Add cache metrics",
    description="Track hit rate, miss rate, memory usage"
)

task_5 = TaskCreate(
    subject="Deploy caching to production",
    description="Canary deployment and monitoring"
)

# Set dependencies
TaskUpdate(taskId="2", addBlockedBy=["1"])
TaskUpdate(taskId="3", addBlockedBy=["2"])
TaskUpdate(taskId="4", addBlockedBy=["2"])
TaskUpdate(taskId="5", addBlockedBy=["3", "4"])
```

### Pattern 2: Bug Fix Tasks

```python
TaskCreate(
    subject="Fix: Null pointer in auth validation",
    description="""
        Bug: Auth fails with null pointer when user.profile is None

        Root cause: Missing null check on optional user.profile
        Fix: Add defensive check before accessing user.profile.email
        Test: Add regression test for users without profiles

        Steps:
        1. Add null check in auth_service.py
        2. Add test case for None profile
        3. Verify test passes
        4. Create PR and merge
    """,
    activeForm="Fixing null pointer in auth"
)
```

### Pattern 3: Research Tasks

```python
TaskCreate(
    subject="Research caching solutions for API",
    description="""
        Evaluate caching options for API performance improvement.

        Options to research:
        - Redis (in-memory cache)
        - Memcached (in-memory cache)
        - CDN caching (edge caching)
        - HTTP caching headers

        Deliverables:
        - Comparison document with pros/cons
        - Recommendation with rationale
        - POC implementation (if needed)

        Timeline: 1 day
    """,
    activeForm="Researching caching solutions"
)
```

### Pattern 4: Maintenance Tasks

```python
TaskCreate(
    subject="Update dependencies to latest versions",
    description="""
        Update all Python dependencies to latest stable versions.

        Steps:
        1. Run pip list --outdated
        2. Update requirements.txt
        3. Test all endpoints
        4. Verify CI passes
        5. Deploy to staging first

        Check for breaking changes in:
        - FastAPI (0.95 -> 0.100)
        - SQLAlchemy (1.4 -> 2.0)
        - Pydantic (1.10 -> 2.0)
    """,
    activeForm="Updating dependencies"
)
```

## Task Tracking Best Practices

### Practice 1: Update Status Actively

**Bad:**
```python
# Create task, never update status
TaskCreate(subject="Implement feature X")
# ... work happens ...
# ... days pass ...
# No updates, status still "pending"
```

**Good:**
```python
# Create task
task = TaskCreate(subject="Implement feature X")

# Claim when starting
TaskUpdate(taskId=task.id, status="in_progress")

# Update if blocked
TaskUpdate(
    taskId=task.id,
    metadata={"blocked": "Waiting for API design approval"}
)

# Complete when done
TaskUpdate(taskId=task.id, status="completed")
```

### Practice 2: Use Descriptive Task Names

**Bad:**
```python
TaskCreate(subject="Work on API")  # What work?
TaskCreate(subject="Bug fix")  # Which bug?
TaskCreate(subject="TODO")  # What todo?
```

**Good:**
```python
TaskCreate(subject="Add rate limiting to API endpoints")
TaskCreate(subject="Fix: Memory leak in background job processor")
TaskCreate(subject="Refactor auth service for testability")
```

### Practice 3: Break Down Large Tasks

**Bad:**
```python
TaskCreate(
    subject="Implement entire user management system",
    description="All user features: registration, login, profiles, permissions, etc."
)
# Too large, will take weeks
```

**Good:**
```python
TaskCreate(subject="Implement user registration")
TaskCreate(subject="Implement user login")
TaskCreate(subject="Implement user profiles")
TaskCreate(subject="Implement user permissions")
# Separate tasks, each manageable
```

### Practice 4: Link Related Resources

```python
TaskCreate(
    subject="Implement caching",
    description="Add Redis caching",
    metadata={
        "pr": "https://github.com/org/repo/pull/123",
        "issue": "https://github.com/org/repo/issues/45",
        "design_doc": "https://docs.google.com/document/d/...",
        "worktree": "agent-003/my-repo"
    }
)
```

## Task Cleanup

### Deleting Obsolete Tasks

**When to delete:**
- Task no longer needed
- Requirements changed
- Duplicate task
- Superseded by other task

```python
TaskUpdate(
    taskId="5",
    status="deleted"
)
```

**Add reason in metadata:**
```python
TaskUpdate(
    taskId="5",
    status="deleted",
    metadata={
        "deletion_reason": "Superseded by task #7 which has better approach"
    }
)
```

### Reviewing Task List

**Weekly review:**
```python
# List all tasks
tasks = TaskList()

# Check for:
# - Stale tasks (in_progress for >1 week)
# - Orphaned tasks (owner no longer active)
# - Blocked tasks (blockers resolved?)
# - Duplicate tasks
```

**Clean up:**
- Complete finished tasks
- Delete obsolete tasks
- Unblock tasks where possible
- Reassign orphaned tasks

## Integration with Other Workflows

### With Feature Development

```
Task created → Task claimed → Worktree allocated → Feature developed → PR created → Task completed
```

### With Pull Request Workflow

```python
# Link task to PR
TaskUpdate(
    taskId="1",
    metadata={
        "pr": "https://github.com/org/repo/pull/123"
    }
)

# When PR merges, complete task
TaskUpdate(taskId="1", status="completed")
```

### With Worktree Protocol

```python
# When allocating worktree
TaskUpdate(
    taskId="1",
    status="in_progress",
    owner="agent-003",
    metadata={
        "worktree": "agent-003/my-repo",
        "branch": "feature/cache-backend"
    }
)

# When releasing worktree
TaskUpdate(taskId="1", status="completed")
```

## Task Reporting

### Status Report

```python
# Get all tasks
tasks = TaskList()

# Generate report
print(f"Total tasks: {len(tasks)}")
print(f"Pending: {len([t for t in tasks if t.status == 'pending'])}")
print(f"In Progress: {len([t for t in tasks if t.status == 'in_progress'])}")
print(f"Completed: {len([t for t in tasks if t.status == 'completed'])}")

# By owner
owners = {}
for task in tasks:
    if task.owner:
        owners[task.owner] = owners.get(task.owner, 0) + 1

print("Tasks by owner:")
for owner, count in owners.items():
    print(f"  {owner}: {count}")
```

### Progress Tracking

```python
# Track feature progress
feature_tasks = [1, 2, 3, 4, 5]  # Task IDs for feature
completed = [TaskGet(id).status == "completed" for id in feature_tasks]
progress = sum(completed) / len(feature_tasks) * 100

print(f"Feature progress: {progress}%")
```

## Common Issues

### Issue 1: Task Sits in "Pending" Forever

**Problem:** Task created but never claimed

**Solutions:**
- Assign owner explicitly
- Break down if too large
- Delete if no longer needed
- Raise priority if critical

### Issue 2: Task Stays "In Progress" Too Long

**Problem:** Task claimed but not progressing

**Solutions:**
- Check if owner is blocked
- Reassign if owner unavailable
- Break down if too large
- Add checkpoint updates

### Issue 3: Duplicate Tasks

**Problem:** Multiple tasks for same work

**Solutions:**
- Search before creating new tasks
- Merge duplicates
- Delete redundant task
- Reference related tasks

### Issue 4: Task Completed but Not Marked

**Problem:** Work done but task status not updated

**Solutions:**
- Review task list regularly
- Mark completed tasks
- Update task tracking SOP
- Automate completion (e.g., when PR merges)

## Summary

**Task Management Workflow:**
1. **Create:** Clear subject, detailed description, acceptance criteria
2. **Claim:** Check blockers, set owner, mark in_progress
3. **Execute:** Allocate resources, work incrementally, update progress
4. **Complete:** Verify criteria met, mark completed

**Task States:**
- **Pending:** Not started
- **In Progress:** Being worked on
- **Completed:** Done
- **Deleted:** No longer needed

**Best Practices:**
- Update status actively
- Use descriptive names
- Break down large tasks
- Link related resources
- Review and clean up regularly

**Integration:**
- Links to feature development
- Links to PR workflow
- Links to worktree allocation
- Tracks progress and completion

**Remember:**
> Tasks organize work. Good task management keeps work visible, prevents duplication, and ensures completion.
> Create tasks for committed work. Claim tasks you'll complete. Update status honestly.
