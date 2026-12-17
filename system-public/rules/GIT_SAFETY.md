# Git Safety Rules

## Overview

Git is powerful. Git can also be dangerous. These rules prevent common git disasters and ensure safe version control practices.

## Core Principle

> **Git Safety: Preserve history. Protect main. Prevent data loss.**
>
> Mistakes in git can lose weeks of work. These rules prevent that.

## Critical Safety Rules

### Rule 1: Protected Branches

**Branches that must be protected:**
- `main` / `master` (production)
- `develop` (integration)

**Protection settings:**
```yaml
# GitHub branch protection
protected_branches:
  - name: main
    require_pull_request: true
    require_approvals: 2
    require_status_checks: true
    required_checks:
      - tests
      - lint
      - security-scan
    allow_force_push: false
    allow_deletions: false

  - name: develop
    require_pull_request: true
    require_approvals: 1
    require_status_checks: true
    required_checks:
      - tests
    allow_force_push: false
    allow_deletions: false
```

**Never:**
- ❌ Direct commits to protected branches
- ❌ Force push to protected branches
- ❌ Delete protected branches
- ❌ Bypass required reviews

**Always:**
- ✅ Create feature branches
- ✅ Open pull requests
- ✅ Get required approvals
- ✅ Merge via PR only

---

### Rule 2: No Force Push to Shared Branches

**What is force push:**
```bash
git push --force origin branch-name
# Rewrites history on remote
```

**Why it's dangerous:**
- Destroys commits others may have based work on
- Loses work permanently
- Breaks others' local branches
- Can't be undone

**Never force push to:**
- ❌ `main`
- ❌ `develop`
- ❌ Any branch others are working on

**When force push is OK:**
```bash
# Only on YOUR feature branch that no one else uses
git push --force-with-lease origin feature/my-solo-feature

# --force-with-lease is safer than --force
# Fails if remote has changes you don't have locally
```

**If you must update shared history:**
1. Get consensus from all users of that branch
2. Coordinate timing
3. Have everyone re-clone after change
4. Document in commit message why it was necessary

---

### Rule 3: Never Commit Secrets

**What are secrets:**
- API keys (`sk-`, `Bearer `, etc.)
- Passwords
- Private keys
- Database credentials
- OAuth tokens
- Encryption keys

**How to prevent:**

**1. Use environment variables:**
```python
# DON'T
API_KEY = "sk-proj-abc123..."  # ❌

# DO
import os
API_KEY = os.environ["API_KEY"]  # ✅
```

**2. Use .gitignore:**
```bash
# .gitignore
.env
.env.local
config/secrets.yaml
*.key
*.pem
credentials.json
```

**3. Use pre-commit hooks:**
```bash
#!/bin/bash
# .git/hooks/pre-commit

# Check for common secret patterns
if git diff --cached | grep -E '(sk-[a-zA-Z0-9]{32,}|Bearer [a-zA-Z0-9]+|password\s*=\s*["\x27])'; then
  echo "❌ SECRET DETECTED"
  echo "Commit blocked. Remove secrets and use environment variables."
  exit 1
fi
```

**If secret committed:**
```bash
# DO NOT just remove in next commit (still in history!)

# Option 1: Rotate secret immediately
# Change the API key/password so old one is invalid

# Option 2: Rewrite history (risky)
# Use git-filter-repo or BFG Repo-Cleaner
# Requires force push and everyone re-cloning

# Option 3: Contact security team
# For organizational repos, get help from security team
```

---

### Rule 4: Always Review Before Committing

**Pre-commit checklist:**
```bash
# 1. See what you're committing
git diff --staged

# 2. Review each file
git status

# 3. Verify no secrets
git diff --staged | grep -i -E '(password|secret|key|token)'

# 4. Verify no debug code
git diff --staged | grep -i -E '(console\.log|debugger|pdb\.set_trace)'

# 5. Verify no personal data
git diff --staged | grep -i -E '(@[a-z0-9.-]+\.[a-z]{2,})'

# All clear? Commit.
git commit -m "Your message"
```

**Use interactive staging:**
```bash
# Review and stage changes interactively
git add -p

# Shows each change, ask: stage this hunk?
# y = yes, n = no, s = split into smaller hunks
```

---

### Rule 5: Pull Before Push

**Why:**
- Prevents merge conflicts on remote
- Keeps local up to date
- Reduces chance of overwriting others' work

**Workflow:**
```bash
# WRONG
git commit -m "My changes"
git push  # Might fail if remote updated

# RIGHT
git pull --rebase origin feature/my-branch
# Resolve any conflicts
git push origin feature/my-branch
```

**Handling conflicts:**
```bash
git pull --rebase origin develop
# Conflict!

# See conflicted files
git status

# Resolve conflicts (edit files)
# Remove conflict markers:
# <<<<<<< HEAD
# =======
# >>>>>>>

# Mark resolved
git add resolved-file.py

# Continue rebase
git rebase --continue

# Now push
git push origin feature/my-branch
```

---

### Rule 6: Never Work Directly on Protected Branches

**Problem:**
```bash
# DON'T DO THIS
git checkout develop
# make changes
git commit -m "changes"
git push origin develop  # ❌ Violates protection
```

**Solution:**
```bash
# DO THIS
git checkout develop
git pull origin develop
git checkout -b feature/my-feature
# make changes
git commit -m "changes"
git push origin feature/my-feature
# Create PR
gh pr create
```

**If you accidentally committed to develop:**
```bash
# You're on develop with uncommitted work
git status  # Oh no, I'm on develop!

# Create feature branch from current state
git checkout -b feature/my-feature

# Reset develop to remote state
git checkout develop
git reset --hard origin/develop

# Switch back to feature branch
git checkout feature/my-feature
# Your work is safe here
```

---

### Rule 7: Meaningful Commit Messages

**Bad commit messages:**
```bash
git commit -m "fix"  # ❌ What was fixed?
git commit -m "changes"  # ❌ What changed?
git commit -m "stuff"  # ❌ What stuff?
git commit -m "wip"  # ❌ Work in progress what?
```

**Good commit messages:**
```bash
git commit -m "fix: Resolve null pointer in auth validation"
git commit -m "feat: Add Redis caching for API responses"
git commit -m "refactor: Extract payment logic to separate service"
git commit -m "docs: Update API documentation for v2 endpoints"
```

**Format:**
```
<type>: <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code change (no feature or bug fix)
- `docs`: Documentation
- `test`: Tests
- `chore`: Maintenance

---

### Rule 8: Atomic Commits

**Principle:** One logical change per commit

**Bad (multiple changes in one commit):**
```bash
git add src/auth.py  # Auth fix
git add src/cache.py  # Cache feature
git add src/logging.py  # Logging update
git commit -m "Various changes"  # ❌ Not atomic
```

**Good (separate commits):**
```bash
git add src/auth.py
git commit -m "fix: Resolve auth timeout bug"

git add src/cache.py
git commit -m "feat: Add Redis caching layer"

git add src/logging.py
git commit -m "refactor: Update logging format"
```

**Why atomic commits matter:**
- Easy to understand what each commit does
- Easy to revert specific change
- Easy to cherry-pick to other branches
- Clear git history

---

### Rule 9: Don't Rewrite Published History

**Published history:** Commits pushed to remote

**Never:**
- ❌ `git commit --amend` after pushing
- ❌ `git rebase` after pushing (to shared branch)
- ❌ `git reset` after pushing
- ❌ Force push to shared branches

**Why:** Others may have based work on that history

**Exception:** Your personal feature branch (that no one else uses)
```bash
# OK for solo feature branches
git commit --amend
git push --force-with-lease origin feature/my-solo-branch
```

---

### Rule 10: Regular Backups

**Backup strategies:**

**1. Push frequently:**
```bash
# At least daily
git push origin feature/my-branch
```

**2. Multiple remotes:**
```bash
# Add backup remote
git remote add backup https://gitlab.com/user/repo.git
git push backup feature/my-branch
```

**3. Worktree backups:**
```bash
# Before risky operations, create backup branch
git branch backup/before-rebase
# Do risky operation
# If it goes wrong: git checkout backup/before-rebase
```

---

## Dangerous Git Commands

### Commands to NEVER use

**1. `git push --force origin main`**
- Destroys work
- Breaks others' branches
- Often irrecoverable

**Alternative:** Don't. Fix locally and push properly.

---

**2. `git reset --hard` (without backup)**
- Permanently deletes uncommitted work
- Can't undo

**Alternative:**
```bash
# Create backup first
git branch backup/before-reset
git reset --hard HEAD~1
```

---

**3. `git clean -fd` (without checking)**
- Deletes all untracked files
- Permanent deletion

**Alternative:**
```bash
# See what would be deleted (dry run)
git clean -fdn

# Review list, then:
git clean -fd  # Only if sure
```

---

**4. `git checkout .` (without stashing)**
- Discards all uncommitted changes
- Can't undo

**Alternative:**
```bash
# Stash changes first
git stash push -m "Before checkout"
git checkout .
# Can restore: git stash pop
```

---

### Commands to use CAREFULLY

**1. `git rebase`**
- Can create conflicts
- Rewrites history

**Safe use:**
```bash
# On feature branch only
git checkout feature/my-branch
git rebase develop

# If conflicts, can abort
git rebase --abort
```

---

**2. `git commit --amend`**
- Rewrites last commit
- Changes commit hash

**Safe use:**
```bash
# Only if not pushed yet
git commit --amend -m "Better message"

# If already pushed to solo branch:
git push --force-with-lease origin feature/my-branch
```

---

**3. `git cherry-pick`**
- Can create duplicate commits
- May cause conflicts

**Safe use:**
```bash
# Know what you're picking
git log feature/other-branch --oneline
git cherry-pick abc1234
```

---

## Recovery Procedures

### Scenario 1: Accidentally committed secret

```bash
# 1. Rotate secret immediately (make old one invalid)

# 2. Remove from history
# Option A: If not pushed yet
git reset HEAD~1  # Uncommit
# Remove secret from file
git add file
git commit -m "Add config (without secret)"

# Option B: If already pushed
# Contact security team
# May need to rewrite history (requires coordination)
```

---

### Scenario 2: Accidentally deleted important file

```bash
# If not committed yet
git checkout HEAD -- deleted-file.py

# If was in previous commit
git log -- deleted-file.py  # Find commit that had it
git checkout abc1234 -- deleted-file.py  # Restore from that commit
```

---

### Scenario 3: Need to undo last commit

```bash
# Keep changes (un-commit)
git reset --soft HEAD~1

# Discard changes (dangerous!)
git reset --hard HEAD~1

# If already pushed (need to coordinate)
git revert HEAD  # Creates new commit that undoes last one
git push origin branch
```

---

### Scenario 4: Accidentally pushed to wrong branch

```bash
# 1. Create feature branch from current state
git branch feature/correct-branch

# 2. Reset wrong branch to before your commits
git checkout wrong-branch
git reset --hard origin/wrong-branch

# 3. Continue work on correct branch
git checkout feature/correct-branch
```

---

## Git Safety Checklist

**Before committing:**
- [ ] Reviewed `git diff --staged`
- [ ] No secrets in changes
- [ ] No debug code
- [ ] No personal data
- [ ] Meaningful commit message ready
- [ ] Commit is atomic (one logical change)

**Before pushing:**
- [ ] Pulled latest changes
- [ ] Resolved any conflicts
- [ ] Tests pass locally
- [ ] Pushing to correct branch
- [ ] Not force pushing to shared branch

**Before force push:**
- [ ] This is MY solo feature branch
- [ ] No one else is using this branch
- [ ] Using `--force-with-lease` not `--force`
- [ ] Have backup of current state

**Before destructive operations:**
- [ ] Created backup branch
- [ ] Know how to undo operation
- [ ] Communicated with team if shared work

## Integration with Other Rules

### With Zero Tolerance Rules
Git safety prevents:
- Committing secrets (Rule 1.1)
- Force push to protected branches (Rule 3.1)

### With Worktree Protocol
Git safety in worktrees:
- Each worktree isolated (can't break others)
- Feature branches only (not develop/main)
- Safe to experiment

### With Pull Request Workflow
Git safety ensures:
- Clean history for review
- No secrets in PR
- Meaningful commit messages
- Tests passing before merge

## Summary

**Critical Git Safety Rules:**
1. **Protected branches:** No direct commits, no force push
2. **No force push** to shared branches
3. **Never commit secrets**
4. **Always review** before committing
5. **Pull before push**
6. **Never work on protected branches directly**
7. **Meaningful commit messages**
8. **Atomic commits** (one change per commit)
9. **Don't rewrite published history**
10. **Regular backups** (push frequently)

**Dangerous commands:**
- `git push --force origin main` ← NEVER
- `git reset --hard` ← Backup first
- `git clean -fd` ← Dry run first
- `git checkout .` ← Stash first

**Recovery:**
- Committed secret → Rotate immediately
- Deleted file → `git checkout HEAD -- file`
- Wrong commit → `git reset` or `git revert`
- Wrong branch → Create branch, reset original

**Remember:**
> Git saves your work. Git safety saves your work from yourself.
> When in doubt: backup first, then act.
> If it seems risky, it probably is. Ask for help.
