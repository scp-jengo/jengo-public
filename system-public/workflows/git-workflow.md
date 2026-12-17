# Git Workflow

## Overview

This workflow defines **how to use Git safely and effectively** for version control, collaboration, and deployment.

## Core Principle

> **Git Safety: Never lose work. Never break main. Always know why.**
>
> Every commit tells a story. Every branch has a purpose. Every merge is intentional.

## Branch Strategy

### Branch Types

**1. `master` / `main` - Production**
- Deployed to production
- Always stable
- No direct commits
- Only accepts merges from release branches

**2. `develop` - Integration**
- Integration branch for features
- Should be stable
- Base repos stay on this branch
- Features merge here first

**3. `feature/*` - Feature Development**
- Individual features
- Created from `develop`
- Merged back to `develop` via PR
- Created in worktrees

**4. `fix/*` - Bug Fixes**
- Bug fixes
- Created from `develop` (or `main` for hotfixes)
- Merged back via PR

**5. `refactor/*` - Refactoring**
- Code improvements without functional changes
- Created from `develop`
- Merged back via PR

**6. `docs/*` - Documentation**
- Documentation updates
- Created from `develop`
- Merged back via PR

### Branch Naming Convention

**Format:** `type/short-description`

**Examples:**
```
feature/add-caching-layer
fix/auth-timeout-bug
refactor/logging-system
docs/update-api-documentation
test/add-integration-tests
```

**Rules:**
- Lowercase only
- Hyphens for spaces (no underscores)
- Short but descriptive
- No issue numbers in branch name (put in PR)

## Commit Standards

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

**Example:**
```
feat: Add Redis caching for API responses

Implement Redis-based caching layer for GET endpoints to reduce
database load and improve response times.

Changes:
- Add CacheMiddleware with configurable TTL
- Implement cache invalidation on POST/PUT/DELETE
- Add cache hit/miss metrics

Evidence: Reduced average response time from 500ms to 50ms (10x)

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

### Commit Types

- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code change that neither fixes bug nor adds feature
- `docs`: Documentation only changes
- `test`: Adding or updating tests
- `chore`: Maintenance (dependencies, config, etc.)
- `perf`: Performance improvement

### Commit Best Practices

**1. Atomic Commits**
- One logical change per commit
- Should be revertable without breaking system

**2. Meaningful Messages**
- Subject: What changed (imperative mood)
- Body: Why changed, how it works
- Footer: References, co-authors

**3. Verified Commits**
```bash
# Sign commits (optional but recommended)
git commit -S -m "feat: Add feature X"
```

**4. Co-authorship**
```
Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

## Git Safety Rules

### Rule 1: Never Force Push to Protected Branches

❌ **NEVER:**
```bash
git push --force origin main
git push --force origin develop
```

✅ **If you must force push (feature branch only):**
```bash
# Only on YOUR feature branch, never shared branches
git push --force-with-lease origin feature/my-feature
```

**Why:** Force push rewrites history, breaks others' work

### Rule 2: Never Commit Secrets

**Pre-commit check:**
```bash
# Check for secrets before committing
git diff --cached | grep -E '(api[_-]key|password|secret|token)'
```

**If secrets detected:**
```bash
# Remove from staging
git reset HEAD <file-with-secret>

# Move secret to environment variable or secret store
```

**Committed secret by accident:**
```bash
# DO NOT just remove in next commit (still in history)
# Use git-filter-repo or BFG Repo-Cleaner
# Or rotate the secret immediately
```

### Rule 3: Pull Before Push

```bash
# Wrong: Push without pulling
git push origin feature/my-feature

# Right: Pull first, resolve conflicts, then push
git pull origin feature/my-feature
git push origin feature/my-feature
```

### Rule 4: Always Work in Branches

❌ **NEVER work directly on develop/main:**
```bash
# DON'T DO THIS
git checkout develop
# make changes
git commit -m "changes"
git push origin develop
```

✅ **Always create feature branch:**
```bash
# DO THIS
git checkout develop
git pull origin develop
git checkout -b feature/my-feature
# make changes
git commit -m "changes"
git push origin feature/my-feature
```

### Rule 5: Review Before Committing

```bash
# Always review what you're committing
git diff --staged

# If using GUI, review each file
git add -p  # Interactive staging
```

## Common Workflows

### Workflow 1: Start New Feature

```bash
# 1. Ensure base repo on develop
cd <project-root>/my-repo
git checkout develop
git pull origin develop

# 2. Allocate worktree (see worktree-isolation.md)
git worktree add -b feature/new-feature \
  <project-root>/worker-agents/agent-003/my-repo

# 3. Work in worktree
cd <project-root>/worker-agents/agent-003/my-repo

# 4. Make changes, commit frequently
git add src/new-file.py
git commit -m "feat: Add new feature scaffold"

git add tests/test_new_feature.py
git commit -m "test: Add tests for new feature"

# 5. Push to remote
git push -u origin feature/new-feature

# 6. Create PR (see pull-request.md)
gh pr create --title "Add new feature" --body "..."

# 7. Release worktree after PR created
cd <project-root>/my-repo
git worktree remove <project-root>/worker-agents/agent-003/my-repo
```

### Workflow 2: Fix Bug

```bash
# 1. Create fix branch from develop
git checkout develop
git pull origin develop

git worktree add -b fix/bug-description \
  <project-root>/worker-agents/agent-005/my-repo

cd <project-root>/worker-agents/agent-005/my-repo

# 2. Fix the bug

# 3. Add regression test
git add tests/test_bug_fix.py
git commit -m "test: Add regression test for bug X"

# 4. Implement fix
git add src/fixed-file.py
git commit -m "fix: Resolve bug X in module Y

Root cause: Null pointer when optional parameter missing
Fix: Add defensive null check
Evidence: Regression test now passes"

# 5. Push and PR
git push -u origin fix/bug-description
gh pr create --title "Fix: Bug X" --body "..."
```

### Workflow 3: Update Feature Branch from Develop

```bash
# Scenario: Your feature branch is behind develop

cd <project-root>/worker-agents/agent-003/my-repo

# Option 1: Merge (creates merge commit)
git fetch origin
git merge origin/develop

# Option 2: Rebase (cleaner history)
git fetch origin
git rebase origin/develop

# If conflicts during rebase:
git status  # See conflicted files
# Fix conflicts in editor
git add <resolved-files>
git rebase --continue

# Push updated branch
git push origin feature/my-feature --force-with-lease
```

### Workflow 4: Squash Commits Before Merge

```bash
# Scenario: Feature has many small commits, want to squash

# Interactive rebase to squash
git rebase -i origin/develop

# Editor opens with commit list:
# pick abc1234 feat: Add scaffold
# pick def5678 fix: Typo
# pick ghi9012 feat: Add logic
# pick jkl3456 fix: Another typo

# Change to:
# pick abc1234 feat: Add scaffold
# squash def5678 fix: Typo
# squash ghi9012 feat: Add logic
# squash jkl3456 fix: Another typo

# Save and exit
# Editor opens for combined commit message
# Write final message, save

# Force push (rewriting history)
git push origin feature/my-feature --force-with-lease
```

### Workflow 5: Cherry-Pick Commit

```bash
# Scenario: Need specific commit from another branch

# Find commit hash
git log feature/other-branch --oneline

# Cherry-pick commit
git cherry-pick abc1234

# If conflicts:
# Resolve conflicts
git add <resolved-files>
git cherry-pick --continue

# Push
git push origin feature/my-branch
```

## Git Hygiene

### Daily Hygiene

**1. Pull before starting work:**
```bash
git checkout develop
git pull origin develop
```

**2. Commit frequently:**
```bash
# Commit logical units as you work
# Don't wait until end of day
git add <files>
git commit -m "Descriptive message"
```

**3. Push at least daily:**
```bash
# Don't let local commits pile up
git push origin feature/my-feature
```

### Weekly Hygiene

**1. Prune stale branches:**
```bash
# Delete merged local branches
git branch --merged develop | grep -v "develop\|main" | xargs git branch -d

# Prune remote-tracking branches
git fetch --prune
```

**2. Clean up worktrees:**
```bash
# List worktrees
git worktree list

# Remove stale worktrees
git worktree prune
```

### Monthly Hygiene

**1. Review git configuration:**
```bash
git config --list
# Verify name, email, signing key
```

**2. Update .gitignore:**
```bash
# Add patterns for new file types
# Remove obsolete patterns
```

## Git Tips and Tricks

### Tip 1: Stash for Quick Context Switch

```bash
# Need to switch branches but have uncommitted work
git stash push -m "WIP: Feature X progress"

# Switch to other branch
git checkout other-branch
# do work
git checkout feature/my-feature

# Restore work
git stash pop
```

### Tip 2: Bisect to Find Breaking Commit

```bash
# Find commit that introduced bug
git bisect start
git bisect bad HEAD  # Current version is broken
git bisect good v1.2.3  # v1.2.3 worked

# Git checks out commit in middle
# Test if bug present
git bisect good  # or git bisect bad

# Repeat until found
# Git identifies breaking commit
git bisect reset
```

### Tip 3: Amend Last Commit

```bash
# Forgot to add file to last commit
git add forgotten-file.py
git commit --amend --no-edit

# Or change commit message
git commit --amend -m "New message"

# ONLY if commit not pushed yet!
```

### Tip 4: Show What Changed

```bash
# What changed in this commit?
git show abc1234

# What changed in this file?
git log -p -- path/to/file

# Who changed this line?
git blame path/to/file
```

### Tip 5: Aliases for Common Commands

```bash
# Add to ~/.gitconfig
[alias]
    st = status
    co = checkout
    br = branch
    ci = commit
    unstage = reset HEAD --
    last = log -1 HEAD
    visual = log --oneline --graph --all --decorate
```

## Integration with Other Workflows

### With Feature Development Workflow
- Create feature branch (this workflow)
- Develop feature (feature-development.md)
- Create PR (pull-request.md)
- Merge to develop

### With Pull Request Workflow
- Branch created per this workflow
- PR created per pull-request.md
- Code review happens
- Merge updates per this workflow

### With Worktree Protocol
- Worktree allocation (worktree-isolation.md)
- Git operations in worktree (this workflow)
- Worktree release (worktree-isolation.md)

## Troubleshooting

### Problem: Merge Conflict

```bash
# Conflicts appear during merge/rebase
git status  # See conflicted files

# Open file, look for conflict markers:
<<<<<<< HEAD
Your changes
=======
Their changes
>>>>>>> branch-name

# Resolve: Keep one, both, or manually edit
# Remove conflict markers

# Mark as resolved
git add resolved-file.py

# Continue merge/rebase
git merge --continue
# or
git rebase --continue
```

### Problem: Accidentally Committed to Wrong Branch

```bash
# Committed to develop instead of feature branch

# Create feature branch from current state
git branch feature/my-feature

# Reset develop to before your commits
git checkout develop
git reset --hard origin/develop

# Switch to feature branch (has your commits)
git checkout feature/my-feature
```

### Problem: Need to Undo Last Commit

```bash
# Undo commit but keep changes
git reset --soft HEAD~1

# Undo commit and discard changes
git reset --hard HEAD~1

# ONLY if commit not pushed!
```

### Problem: Pushed Sensitive Data

```bash
# DO NOT just delete in next commit
# Data still in history

# Option 1: Rotate secret immediately
# Option 2: Use BFG Repo-Cleaner
# Option 3: Contact admin for repo history rewrite
```

## Summary

**Git Workflow Principles:**
- Branch for every feature/fix
- Commit frequently with good messages
- Pull before push
- Never force push to protected branches
- Review before committing

**Common Operations:**
- Start feature: Create branch, work, commit, push, PR
- Fix bug: Create fix branch, add test, fix, push, PR
- Update branch: Merge or rebase from develop
- Squash commits: Interactive rebase before merge
- Cherry-pick: Apply specific commit from another branch

**Safety Rules:**
- No secrets in commits
- No force push to main/develop
- Always work in branches
- Review diffs before committing
- Pull before push

**Remember:**
> Git is your safety net. Use it well.
> Good commits tell a story. Good branches isolate work. Good workflow prevents disasters.
