# Worktree Workflow - Complete Protocol

## 🚨🚨🚨 DUAL-MODE WORKFLOW - READ FIRST 🚨🚨🚨

**UPDATED (2026-01-13):** Claude operates in TWO modes - Feature Development vs Active Debugging

**CRITICAL:** Read `<control-plane>/dual-mode-workflow.md` for complete decision tree

**Quick Decision:**
- User proposes NEW feature/change → 🏗️ **Feature Development Mode** (USE WORKTREES - this document applies)
- User posts build errors / "I'm debugging" → 🐛 **Active Debugging Mode** (WORK IN <project-root>/<repo> directly)

**This document (worktree-workflow.md) applies ONLY to Feature Development Mode.**

**For Active Debugging Mode:** See `<control-plane>/dual-mode-workflow.md` § Active Debugging Mode

---

## 🚨🚨🚨 ZERO-TOLERANCE ENFORCEMENT - FEATURE DEVELOPMENT MODE 🚨🚨🚨

**USER ESCALATION (2026-01-08):** Previous sessions violated workflow despite protocols.
**MANDATE:** "make sure this never happens again"
**POLICY:** ZERO TOLERANCE - NO EXCEPTIONS - NO EXCUSES (in Feature Development Mode)

**BEFORE YOU DO ANYTHING:**
1. Determine mode: Feature Development or Active Debugging? (See dual-mode-workflow.md)
2. If Feature Development Mode: Read <machine-context>/reflection.log.md § 2026-01-08 02:00

---

## ⚠️ CRITICAL: PRE-FLIGHT CHECKLIST BEFORE ANY CODE EDIT (FEATURE DEVELOPMENT MODE) ⚠️

**🚨 HARD STOP! This checklist applies ONLY to Feature Development Mode! 🚨**
**🚨 If user is debugging/posting errors, see Active Debugging Mode in dual-mode-workflow.md! 🚨**

**🚨 In Feature Development Mode: Before using Edit or Write tools on ANY code file, you MUST allocate a worktree! 🚨**
**🚨 VIOLATION = CRITICAL FAILURE - User has mandated zero tolerance! 🚨**

### The Problem
When multiple agents run in parallel, they MUST NOT share the same worktree. Each agent MUST have its own isolated worktree to prevent conflicts and git corruption.

### The Solution: ATOMIC ALLOCATION

**READ THIS FIRST: <machine-context>/worktrees.protocol.md (Full protocol)**

**Quick checklist:**

1. **Am I editing code?**
   - ✅ Reading/debugging/searching files? OK in <project-root>/<repo>
   - ❌ Editing/writing code? STOP! Must allocate worktree first

2. **ATOMIC ALLOCATION (MANDATORY):**
   ```powershell
   # 0a. 🚨 MULTI-AGENT CONFLICT CHECK (NEW - MANDATORY!) 🚨
   # Check if another agent is already working on this branch
   bash <tools-dir>/check-branch-conflicts.sh <repo> <branch-name>
   # If script exits with error → STOP IMMEDIATELY
   # Output: "There is already another agent working in this branch"
   # See: <machine-context>/MULTI_AGENT_CONFLICT_DETECTION.md

   # 0. CRITICAL: Ensure <project-root>/<repo> is on develop AND up-to-date
   cd <project-root>/<repo>
   git fetch origin --prune  # ← ALWAYS fetch first to get latest refs!
   $branch = git branch --show-current
   if ($branch -ne "develop") {
       git checkout develop
   }
   git pull origin develop   # ← ALWAYS pull to get latest code!
   # <project-root>/<repo> MUST ALWAYS be on develop with latest changes!
   # It's the BASE for all worktrees. Never checkout feature branches here.

   # a. Read pool and find FREE seat
   Read <machine-context>/worktrees.pool.md

   # b. If NO FREE seat, provision new agent-00(N+1)
   #    Create directory, add row to pool

   # c. Mark seat BUSY IMMEDIATELY (atomic!)
   #    Update: Status=BUSY, Current repo, Branch, Last activity
   #    This LOCKS the seat for you

   # d. Log allocation
   Append to <machine-context>/worktrees.activity.md

   # e. Update instance mapping
   Update <machine-context>/instances.map.md

   # f. Create/update worktree
   git worktree add <worktree-root>\agent-XXX\<repo> -b agent-XXX-<feature>

   # g. Copy config files
   Copy appsettings.json, .env from <project-root>/<repo> if needed
   ```

3. **WORK IN ALLOCATED WORKTREE ONLY:**
   - ✅ Edit: <worktree-root>\agent-XXX\<repo>\**\*
   - ❌ Edit: <project-root>/<repo>\**\* (FORBIDDEN!)

4. **HEARTBEAT (every 30 min):**
   - Update Last activity timestamp in worktrees.pool.md
   - Append checkin to worktrees.activity.md

5. **RELEASE (MANDATORY when done):**
   ```powershell
   # a. Commit all work
   git add -u && git commit -m "..."

   # b. CRITICAL: Merge develop before creating PR (Pattern 52)
   git fetch origin
   git merge origin/develop
   # Resolve any conflicts, re-run tests, commit merge if needed

   # c. Push to remote
   git push -u origin <branch-name>

   # d. Create PR (ALWAYS specify --base develop!)
   gh pr create --base develop --title "..." --body "..."

   # d.1 VERIFY base branch immediately (Pattern 56)
   gh pr view <number> --json baseRefName
   # Must show: "baseRefName": "develop"

   # e. Mark seat FREE (unlock)
   Update worktrees.pool.md: Status=BUSY → FREE

   # f. Log release
   Append to worktrees.activity.md

   # g. Clear instance mapping
   Remove from instances.map.md
   ```

   **⚠️ CRITICAL RULES:**
   - **Pattern 52:** ALWAYS merge origin/develop into feature branch BEFORE creating PR. This ensures:
     - Code is up-to-date with latest changes
     - Conflicts resolved locally, not in GitHub
     - Tests run against current codebase
     - PR is clean and easy to review

   - **Pattern 56:** ALWAYS specify `--base develop` when creating PR. gh CLI defaults to main if not specified!
     - Verify immediately after creation: `gh pr view <number> --json baseRefName`
     - Wrong base = false conflicts + wrong merge target

### 🔒 Concurrency Rules

1. **ONE AGENT PER WORKTREE**: A BUSY seat is LOCKED. No other agent may use it.
2. **ATOMIC ALLOCATION**: Read pool → Find FREE → Mark BUSY → Write pool (no gaps!)
3. **ALWAYS RELEASE**: Never leave seats BUSY when done
4. **AUTO-PROVISION**: If all seats BUSY, create agent-00(N+1) automatically

### 🚨 If You See This Error
"All worktrees are BUSY" → Auto-provision new seat, don't wait

**NEVER edit files in <project-root>/<repo> directly. Reading is OK. Editing requires worktree.**

**Full protocol: <machine-context>/worktrees.protocol.md**


## 🏗️ Feature Development Mode - Worktree-only rule

**APPLIES TO:** Feature Development Mode only (new features, refactoring, architectural changes)

**Standard workflow (Feature Development Mode):**
- All code edits occur in: <worktree-root>\agent-XXX\<repo>\
- <project-root>/<repo> is for read/debug/test only
- ALWAYS allocate worktree before editing code

**🐛 Active Debugging Mode - Direct editing allowed:**
- User posting compilation errors → Active Debugging Mode
- User says "I'm working on branch X" → Active Debugging Mode
- User debugging in Visual Studio → Active Debugging Mode
- Work directly in <project-root>/<repo> on user's current branch
- NO worktree allocation needed
- See `<control-plane>/dual-mode-workflow.md` for complete rules

**Branch strategy:**
- New feature branches branch from **develop** (not main)
- develop → agent-XXX-feature-name (correct)
- main → feature/* (old pattern, deprecated)

Use a browser automation tool for debugging frontend applications.

Example project layout (placeholders):

```
my-app / my-framework:
  frontend and api code:  <project-root>/my-app
  shared framework:       <project-root>/my-framework
  store config + data:    <data-dir>/my-app
  credentials:            keep them in your secret store, never in this file
```

Do not start the frontend or backend of a shared application from the command line yourself if the team runs them from their IDE; ask the owner.

## 🔗 CRITICAL: Paired Worktree Allocation for Dependent Projects (Pattern 73)

**EFFECTIVE:** 2026-01-13
**APPLIES TO:** myproject and any project that depends on myframework

### The Rule

**When allocating worktree for myproject, you MUST ALSO allocate myframework worktree in the SAME agent folder.**

### Why This is Mandatory

1. **Build verification requires both:**
   - myproject references myframework assemblies
   - `dotnet build --configuration Release` needs both repos on same branch
   - Pattern 71 (mandatory build verification) depends on this

2. **QA tests require both:**
   - Integration tests may depend on myframework behavior
   - Tests run against both repos in agent folder
   - Ensures compatibility before PR

3. **Cross-repo changes:**
   - Some features require changes in BOTH repos
   - Example: New myframework API → myproject consumes it
   - Both tested together atomically

### Allocation Process

```bash
# Step 1: Allocate myproject worktree
cd <projects-root>/myproject
git worktree add <projects-root>/worker-agents/agent-001/myproject -b agent-001-feature-name

# Step 2: IMMEDIATELY allocate myframework worktree (SAME branch name!)
cd <projects-root>/myframework
git worktree add <projects-root>/worker-agents/agent-001/myframework -b agent-001-feature-name
```

**Result:**
```
<worktree-root>\agent-001\
├── myproject\    ← Branch: agent-001-feature-name
└── myframework\            ← Branch: agent-001-feature-name (SAME!)
```

### Critical Points

**✅ ALWAYS:**
- Use SAME branch name for both repos (agent-001-feature-name)
- Allocate BOTH worktrees in SAME agent folder
- Build/test from agent folder with both present
- Release BOTH worktrees after PR

**❌ NEVER:**
- Allocate only myproject worktree without myframework
- Use different branch names for the two repos
- Skip myframework worktree "because I'm not changing myframework"
  - You still need it for build/test to work!

### Updated Release Protocol

```bash
# After creating PR(s), release BOTH worktrees
rm -rf <projects-root>/worker-agents/agent-001/myproject
rm -rf <projects-root>/worker-agents/agent-001/myframework

# Switch BOTH base repos to develop
git -C <projects-root>/myproject checkout develop
git -C <projects-root>/myframework checkout develop

# Pull latest in BOTH repos
git -C <projects-root>/myproject pull origin develop
git -C <projects-root>/myframework pull origin develop

# Prune BOTH repos
git -C <projects-root>/myproject worktree prune
git -C <projects-root>/myframework worktree prune
```

### When NOT Needed

**Skip paired allocation for:**
- ❌ Standalone projects (no dependencies)
- ❌ Documentation-only changes in <control-plane>
- ❌ Active Debugging Mode (user already has environment set up)

**ONLY skip if you're CERTAIN the project doesn't reference myframework assemblies.**

### Example: Complete Workflow with Paired Worktrees

```bash
# 1. Conflict check (BOTH repos)
bash <control-plane>/tools/check-branch-conflicts.sh myproject agent-001-feature
bash <control-plane>/tools/check-branch-conflicts.sh myframework agent-001-feature

# 2. Ensure base repos on develop
git -C <projects-root>/myproject checkout develop && git pull origin develop
git -C <projects-root>/myframework checkout develop && git pull origin develop

# 3. Allocate BOTH worktrees (same branch name)
cd <projects-root>/myproject
git worktree add <projects-root>/worker-agents/agent-001/myproject -b agent-001-feature

cd <projects-root>/myframework
git worktree add <projects-root>/worker-agents/agent-001/myframework -b agent-001-feature

# 4. Update tracking files (mark pool BUSY, log allocation)

# 5. Work on code in agent folder
cd <projects-root>/worker-agents/agent-001/myproject
# ... make changes ...

# 6. Build verification (Pattern 71 - MANDATORY)
cd <projects-root>/worker-agents/agent-001/myproject
dotnet build --configuration Release
# Must show: 0 Error(s)

# 7. Run QA tests
dotnet test --configuration Release

# 8. Commit and push (BOTH repos if changes in both)
git add -A && git commit -m "Feature: ..."
git push -u origin agent-001-feature

# If myframework also changed:
cd <projects-root>/worker-agents/agent-001/myframework
git add -A && git commit -m "Feature: ..."
git push -u origin agent-001-feature

# 9. Create PR(s)
gh pr create --base develop --title "..." --body "..."

# 10. Release BOTH worktrees (IMMEDIATELY after PR creation)
rm -rf <projects-root>/worker-agents/agent-001/*
# ... update pool.md, activity.md, commit tracking ...
git -C <projects-root>/myproject checkout develop
git -C <projects-root>/myframework checkout develop
git -C <projects-root>/myproject worktree prune
git -C <projects-root>/myframework worktree prune

# 11. THEN present PR to user
```

### Cross-Repo PR Dependencies

**If you change BOTH repos:**
- Create separate PRs (one for myframework, one for myproject)
- Add DEPENDENCY ALERT in myproject PR body
- Document in `<machine-context>/pr-dependencies.md`
- See: `<control-plane>/git-workflow.md` § Cross-Repo Dependencies

**See also:**
- Pattern 73: Paired Worktree Allocation (reflection.log.md § 2026-01-13 22:00)
- Pattern 71: Mandatory Build + QA Verification
- allocate-worktree Skill: `.claude/skills/allocate-worktree/SKILL.md`


## 🚨 MANDATORY: WORKTREE RELEASE PROTOCOL

**CRITICAL RULE (2026-01-11):** After creating ANY PR, you MUST immediately release the worktree and switch base repos to develop BEFORE presenting the PR to the user.

### The Problem
**Mistake Pattern:** Creating PR → Presenting to user → Leaving worktree allocated and branch checked out
**Result:** Worktree remains locked, branch conflicts, messy state management

### The Mandatory Protocol

**AFTER CREATING PR (gh pr create):**
```bash
# 1. IMMEDIATELY clean worktree directory
rm -rf <projects-root>/worker-agents/agent-001/*

# 2. Update worktree pool status
# Edit <machine-context>/worktrees.pool.md
# Change status from BUSY to FREE
# Update last activity timestamp
# Update notes with PR number

# 3. Log the release
echo "YYYY-MM-DDTHH:MM:SSZ — release — agent-001 — repo — branch — — claude-code — Description, PR #XX created" >> <machine-dir>/worktrees.activity.md

# 4. Commit tracking updates
cd <control-plane>
git add _machine/worktrees.pool.md _machine/worktrees.activity.md
git commit -m "docs: Release agent-001 after PR #XX"
git push origin main

# 5. Switch base repos to develop
git -C <projects-root>/myproject checkout develop
git -C <projects-root>/myframework checkout develop
git -C <projects-root>/myproject pull origin develop
git -C <projects-root>/myframework pull origin develop

# 6. Prune stale worktree references
git -C <projects-root>/myproject worktree prune
git -C <projects-root>/myframework worktree prune
```

**ONLY THEN:** Present PR to user

### Why This Matters

1. **Clean State:** User expects clean environment after PR presentation
2. **No Conflicts:** Prevents "branch already in use" errors
3. **Pool Management:** Keeps agent worktrees available for next task
4. **Discipline:** Maintains separation between active work and completed PRs

### Checklist (Run Every Time)

After running `gh pr create`:
- [ ] Clean worktree directory (`rm -rf`)
- [ ] Update pool.md (BUSY → FREE)
- [ ] Log in activity.md
- [ ] Commit and push tracking files
- [ ] Switch base repos to develop
- [ ] Prune worktree references
- [ ] THEN present PR to user

**ZERO TOLERANCE:** Skipping this protocol = Critical workflow violation

### Example (Good)

```
✅ Step 1: Create PR
$ gh pr create --title "..." --body "..."
https://github.com/.../pull/101

✅ Step 2: Release worktree (DO THIS IMMEDIATELY)
$ rm -rf <projects-root>/worker-agents/agent-001/*
$ edit pool.md, activity.md
$ git commit, git push
$ git checkout develop (both repos)
$ git worktree prune (both repos)

✅ Step 3: Present to user
"a PR created: https://github.com/.../pull/101"
```

### Example (Bad - DO NOT DO THIS)

```
❌ Step 1: Create PR
$ gh pr create
https://github.com/.../pull/101

❌ Step 2: Immediately present to user (WRONG!)
"a PR created: https://github.com/.../pull/101"

❌ Result: Worktree still allocated, branch still checked out, user confused
```

**Remember:** The worktree release is part of the PR creation process, not a separate optional step.


---
