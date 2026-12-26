# PR Dependency Analysis Workflow

**Version:** 1.0
**Created:** 2026-06-05
**Domain:** git-workflow + pr-management
**Purpose:** Systematic methodology for detecting PR dependencies and determining merge strategies

---

## Overview

When analyzing multiple open PRs in a repository, PRs can have hidden dependencies:
- One PR may be branched from another feature branch (contains all its changes)
- PRs may modify overlapping files (potential conflicts)
- PRs may incorrectly target wrong base branches

This workflow provides systematic detection and resolution strategies.

---

## Phase 1: Initial PR Discovery

### 1.1 List All Open PRs

```bash
gh pr list --repo OWNER/REPO --state open --json number,title,headRefName,baseRefName
```

**Check:**
- Are all PRs targeting the correct base branch (develop vs master)?
- Are there multiple PRs with similar feature names?

### 1.2 Get PR Metadata

For each PR of interest:

```bash
gh pr view <PR_NUMBER> --repo OWNER/REPO --json \
  title,body,state,headRefName,baseRefName,files,additions,deletions,commits
```

**Record:**
- Branch names (head/base)
- File count, line changes (+/-)
- Commit count

---

## Phase 2: Branch Target Validation

### 2.1 Check Base Branch

```bash
gh pr view <PR_NUMBER> --json baseRefName
```

**Expected:**
- Feature PRs → `develop` (Gitflow)
- Hotfixes → `master` (exceptional)

### 2.2 Fix Incorrect Target

If PR targets wrong branch:

```bash
gh pr edit <PR_NUMBER> --repo OWNER/REPO --base <correct-branch>
```

**Example:**
```bash
# Fix PR targeting master when it should target develop
gh pr edit 15 --repo a client-Insights/a client-platform --base develop
```

**Verify:**
```bash
gh pr view <PR_NUMBER> --json baseRefName,mergeStateStatus
```

---

## Phase 3: Dependency Detection

### 3.1 Compare Feature Branches

To check if PR_B was branched from PR_A:

```bash
gh api repos/OWNER/REPO/compare/BRANCH_A...BRANCH_B --jq '{ahead_by, behind_by, status}'
```

**Interpretation:**
- `behind_by: 0, ahead_by: N` → BRANCH_B contains all of BRANCH_A + N additional commits
- `behind_by: N, ahead_by: M` → Branches diverged, have independent changes
- `behind_by: 0, ahead_by: 0` → Branches are identical

**Example (a client Platform PR #14 vs #15):**
```bash
gh api repos/a client-Insights/a client-platform/compare/feature/869djabd8-image-upload...feature/869djryzg-registry-filters

# Result: {"ahead_by": 32, "behind_by": 0}
# Meaning: PR #15 contains ALL of PR #14 + 32 additional commits
```

### 3.2 Detect File Overlaps

Extract file lists from both PRs:

```bash
# PR A files
gh pr diff <PR_A> --repo OWNER/REPO --name-only | sort > /tmp/pr_a_files.txt

# PR B files
gh api repos/OWNER/REPO/pulls/<PR_B>/files --paginate | jq -r '.[].filename' | sort > /tmp/pr_b_files.txt

# Find common files
grep -Fx -f /tmp/pr_a_files.txt /tmp/pr_b_files.txt
```

### 3.3 Compare File Changes

For overlapping files, check if changes are identical:

```bash
# Get specific file details from both PRs
gh api repos/OWNER/REPO/pulls/<PR_A>/files | jq '.[] | select(.filename == "path/to/file.js") | {additions, deletions, status}'
gh api repos/OWNER/REPO/pulls/<PR_B>/files | jq '.[] | select(.filename == "path/to/file.js") | {additions, deletions, status}'
```

**If additions/deletions match:** Likely same code (PR B contains PR A's changes)
**If different:** Potential merge conflict requiring manual resolution

---

## Phase 4: Merge Conflict Analysis

### 4.1 Check Merge Status

```bash
gh pr view <PR_NUMBER> --json mergeable,mergeStateStatus
```

**Status Values:**
- `CLEAN` - No conflicts, ready to merge
- `CONFLICTING` - Has merge conflicts with base branch OR overlapping PRs
- `DIRTY` - Needs refresh/rebase
- `UNSTABLE` - CI failing
- `BLOCKED` - Blocked by branch protection rules

### 4.2 Distinguish Conflict Types

If status is `CONFLICTING`:

1. **Check if conflicts are with base branch:**
   ```bash
   git fetch origin
   git checkout <feature-branch>
   git merge origin/develop --no-commit --no-ff
   # Check for conflicts
   git merge --abort
   ```

2. **Check if conflicts are due to overlapping PRs:**
   - Compare file lists (Phase 3.2)
   - If file overlaps exist with another open PR → PR-to-PR conflict

---

## Phase 5: Merge Strategy Decision

### Scenario A: PR B Contains All of PR A

**Detection:** `behind_by: 0, ahead_by: N` from Phase 3.1

**Options:**

#### Option 1: Merge PR B Only (Recommended)
```bash
# Close PR A as superseded
gh pr close <PR_A> --comment "Closing - all changes included in PR #<PR_B>"

# Merge PR B (contains both features)
gh pr merge <PR_B> --squash  # or --merge or --rebase
```

**Pros:**
- Single merge operation
- No duplicate commits
- Maintains dependency relationship in history

**Cons:**
- Larger PR review scope
- Mixed features in one merge

#### Option 2: Sequential Merge with Rebase
```bash
# 1. Merge PR A first
gh pr merge <PR_A>

# 2. Rebase PR B onto updated develop
git checkout <feature-branch-B>
git fetch origin
git rebase origin/develop
git push --force-with-lease

# 3. Merge PR B (now only contains incremental changes)
gh pr merge <PR_B>
```

**Pros:**
- Clean feature separation
- Easier to review incremental changes
- Easier to revert individual features

**Cons:**
- Requires force-push (rewrites history)
- More steps, more potential for conflicts
- Rebase must be done carefully

#### Option 3: Sequential Merge Without Rebase
```bash
# 1. Merge PR A
gh pr merge <PR_A>

# 2. Merge PR B (git automatically handles duplicate commits)
gh pr merge <PR_B>
```

**Pros:**
- No force-push needed
- Git handles duplicates

**Cons:**
- Messy commit history
- Duplicate commit references

### Scenario B: PRs Have File Overlaps But Are Independent

**Detection:** File overlaps exist but branches show divergence (`behind_by: N, ahead_by: M`)

**Strategy:**
1. Determine priority (which should merge first)
2. Merge higher priority PR
3. Other PR author rebases and resolves conflicts
4. Review conflict resolution carefully

### Scenario C: PRs Are Fully Independent

**Detection:** No file overlaps, no branch dependency

**Strategy:**
- Merge in any order
- Consider CI/test impact
- Merge smaller/safer PRs first

---

## Phase 6: Post-Merge Verification

After merging:

```bash
# Verify base branch state
git checkout develop
git pull origin develop
git log --oneline -5

# Check remaining open PRs for new conflicts
gh pr list --state open --json number,title,mergeStateStatus
```

**Update tracking:**
- Update `pr-dependencies.md` registry
- Log learnings in `reflection.log.md`
- Close superseded PRs

---

## Decision Matrix

| Condition | Recommended Strategy |
|-----------|---------------------|
| PR B contains all of PR A (behind_by=0) | Merge PR B only, close PR A |
| PR B partially overlaps with PR A | Merge by priority, rebase other |
| PRs are independent (no file overlap) | Merge in any order |
| PR targets wrong base branch | Fix with `gh pr edit --base` first |
| Large PR (>10k additions) | Request split if possible, else careful review |
| CI failing on both PRs | Fix CI blockers before merge analysis |

---

## Case Studies

### Case Study 1: a client Platform PRs #14 and #15 (2026-06-05)

**Scenario:**
- PR #14: Image upload feature (7 files, +308/-28, 1 commit)
- PR #15: Registry filters (90+ files, +43k/-1.9k, 19 commits)
- PR #15 incorrectly targeted `master` instead of `develop`

**Detection Process:**
1. Checked branch targets → PR #15 targeting master (WRONG)
2. Fixed: `gh pr edit 15 --base develop`
3. Compared branches: `compare/feature-A...feature-B` → ahead_by=32, behind_by=0
4. Found 5 overlapping files with identical line counts
5. Conclusion: PR #15 branched from PR #14

**Resolution:**
- User chose to handle externally
- Recommended: Merge PR #15 only (contains both features)
- Alternative: Merge PR #14 first, rebase PR #15

**Outcome:**
- Both PRs handled
- Methodology documented for future use

---

## Common Pitfalls

### ❌ Mistake 1: Assuming CONFLICTING Status Means Base Branch Conflicts
- Reality: May be due to overlapping open PRs
- Fix: Check file overlaps between PRs first

### ❌ Mistake 2: Merging Both PRs When One Contains the Other
- Reality: Creates duplicate commits
- Fix: Use `compare` API to detect containment first

### ❌ Mistake 3: Not Checking Branch Targets
- Reality: PRs can target wrong branches (master vs develop)
- Fix: Always verify `baseRefName` first

### ❌ Mistake 4: Force-Pushing Without --force-with-lease
- Reality: Can overwrite others' work
- Fix: Always use `--force-with-lease` for safety

### ❌ Mistake 5: Analyzing Large PRs via Web UI
- Reality: GitHub API limits, slow, incomplete
- Fix: Use `gh api` with `--paginate` for programmatic access

---

## Automation Opportunities

Future enhancement: Create a script that:
1. Lists all open PRs
2. Auto-detects branch target issues
3. Generates dependency graph
4. Suggests merge order
5. Flags potential conflicts

**Script location:** `jengo-system-private/tools/pr-dependency-analyzer.sh` (TODO)

---

## References

- **PR Dependencies Registry:** `jengo-registry-machine/pr-dependencies.md`
- **Reflection Logs:** `jengo-knowledge-private/logs/reflection.log.md`
- **GitHub CLI Docs:** https://cli.github.com/manual/gh_pr
- **Git Compare API:** https://docs.github.com/en/rest/commits/commits#compare-two-commits

---

*Workflow established: 2026-06-05*
*Based on: a client Platform PR analysis session*
*Maintained by: JENGO autonomous agent*
