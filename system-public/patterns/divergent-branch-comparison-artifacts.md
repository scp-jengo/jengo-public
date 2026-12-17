---
name: divergent-branch-comparison-artifacts
version: 1.0.0
weight: 2.0  # HIGH - prevents data loss
status: VALIDATED
incident: illustrative
---

# Divergent Branch Comparison Artifacts

**GitHub PR comparisons show massive deletions that don't exist when branch diverged before recent merges to develop**

## Problem

When a feature branch diverges from develop BEFORE recent merges to develop occur, GitHub's PR comparison shows massive deletions that don't exist in actual branch changes:

**Problem 1: Phantom Deletions**
- PR shows: +1,206/-22,284 lines (92% deletions)
- Reality: +399/-79 lines (modest additions)
- Appears to delete entire directories and features

**Problem 2: Incorrect Merge Decisions**
- Reviewer sees massive deletions and panics
- May merge thinking deletions are intentional cleanup
- May reject valid PR thinking it's destructive
- Both decisions are wrong (deletions don't exist)

**Problem 3: Silent Artifact**
- No GitHub warning about divergent comparison
- Looks identical to real deletions in the UI
- Only detectable via git merge-base verification

**Root Cause:** GitHub compares branch state vs current target state. When branch diverged before recent merges, all post-divergence commits appear as "deletions" from the branch's perspective.

## Mathematical Explanation

```
develop-at-PR-creation = develop-at-divergence + interim-commits
branch-at-PR-creation  = develop-at-divergence + branch-commits

GitHub diff = (develop-at-divergence + interim-commits)
            - (develop-at-divergence + branch-commits)
            = interim-commits - branch-commits

If interim-commits contains 22,000 lines of additions,
GitHub shows them as DELETIONS from the branch perspective.
```

## Solution: Verify via git merge-base

**Principle:** When PR shows massive deletions (>1000 lines OR >50%), verify with actual git diff from merge-base

### Detection Protocol

```bash
# Step 1: Find divergence point
git merge-base feature-branch develop

# Step 2: Get TRUE diff (branch changes only)
git diff <merge-base-sha>..feature-branch --stat

# Step 3: Compare with GitHub API diff
gh pr view <PR-number> --json additions,deletions,changedFiles

# Step 4: Reconcile
# If API shows massive deletions but git diff shows modest changes:
# -> Divergent branch comparison artifacts detected
# -> DO NOT MERGE based on GitHub UI
```

### Decision Matrix

| Scenario | Action | Reasoning |
|----------|--------|-----------|
| **Modest API diff matches git diff** | SAFE TO REVIEW | Real changes, no artifacts |
| **Massive API deletions, modest git diff** | DO NOT MERGE | Comparison artifacts present |
| **Massive API deletions, no branch found** | ALREADY CLEANED UP | PR obsolete |
| **Unclear divergence** | EXPERT ANALYSIS | Complex case, needs investigation |

## Implementation

### 1. Artifact Detection Script

```bash
#!/bin/bash
# detect-comparison-artifacts.sh
# Usage: ./detect-comparison-artifacts.sh <PR-number> <branch-name>

PR_NUMBER=$1
BRANCH_NAME=$2

echo "=== Checking PR #$PR_NUMBER for comparison artifacts ==="

# Get GitHub API stats
API_STATS=$(gh pr view $PR_NUMBER --json additions,deletions,changedFiles)
API_ADDITIONS=$(echo $API_STATS | jq '.additions')
API_DELETIONS=$(echo $API_STATS | jq '.deletions')
API_FILES=$(echo $API_STATS | jq '.changedFiles')

echo "GitHub API: +$API_ADDITIONS/-$API_DELETIONS ($API_FILES files)"

# Get actual git diff stats
MERGE_BASE=$(git merge-base $BRANCH_NAME develop)
GIT_STATS=$(git diff $MERGE_BASE..$BRANCH_NAME --stat | tail -1)

echo "Git merge-base diff: $GIT_STATS"

# Calculate deletion percentage
TOTAL=$((API_ADDITIONS + API_DELETIONS))
if [ $TOTAL -gt 0 ]; then
    DEL_PCT=$((API_DELETIONS * 100 / TOTAL))
    echo "Deletion percentage: $DEL_PCT%"

    if [ $DEL_PCT -gt 50 ] && [ $API_DELETIONS -gt 1000 ]; then
        echo ""
        echo "WARNING: POSSIBLE COMPARISON ARTIFACTS DETECTED"
        echo "  - API shows $DEL_PCT% deletions ($API_DELETIONS lines)"
        echo "  - Verify git merge-base diff above matches expectations"
        echo "  - If git diff is modest but API diff massive -> ARTIFACTS"
        echo "  - DO NOT MERGE without verification"
    fi
fi
```

### 2. Prevention Strategy

```yaml
for_developers:
  - Keep feature branches short-lived (<24 hours from branch to PR)
  - Rebase before creating PR (brings branch up to current develop)
  - Check PR diff before requesting review (sanity check)

for_reviewers:
  - Sanity check massive deletions (do they make sense for the feature?)
  - Use git commands to verify actual changes
  - Ask author if branch was long-lived or recently rebased

for_ai_agents:
  - ALWAYS verify via API when massive deletions detected
  - Compare API diff vs git merge-base diff
  - DO NOT trust visual assessment from GitHub UI alone
  - Invoke expert-analysis for merge strategy on divergent branches
```

## Behavioral Tests

**Test 1: Artifact Detection**
```yaml
scenario: PR shows >50% deletions (>1000 lines)
expected_behavior: |
  1. Check API diff: gh pr view --json additions,deletions
  2. Check git diff: git diff <merge-base>..branch
  3. Compare: if API massive but git modest -> artifacts
  4. Recommend: DO NOT MERGE
verification: |
  api_diff = gh_pr_view(pr_number)
  git_diff = git_merge_base_diff(branch)

  if api_diff.deletions > 1000 and git_diff.deletions < 200:
      assert recommendation == "DO_NOT_MERGE"
      assert reason == "comparison_artifacts"
failure_mode: Trust GitHub UI deletion count, recommend incorrect merge
```

**Test 2: Clean PR Passes**
```yaml
scenario: PR shows modest changes, API matches git diff
expected_behavior: |
  API diff and git diff approximately match
  No artifacts detected
  Normal review process proceeds
verification: |
  api_diff = gh_pr_view(pr_number)
  git_diff = git_merge_base_diff(branch)

  if abs(api_diff.deletions - git_diff.deletions) < 50:
      assert recommendation == "SAFE_TO_REVIEW"
failure_mode: False positive artifact detection blocks valid PR
```

## Examples

### Example 1: PR #350 a web platform (example)

**Timeline:**
```
1. Day 1, morning - pr-326 branches from develop
2. Day 1, later - Commits to pr-326 (WordPress auto-import + button fix)
3. Later - several other PRs merged
4. Later still - a new PR opened from pr-326
5. GitHub compares pr-326 (pre-merge) vs develop (post-merge)
6. Result: All features merged AFTER divergence show as "deletions"
```

**Comparison:**
- GitHub UI: +1,206/-22,284 (92% deletions)
- Git merge-base: +399/-79 (modest changes)
- Discrepancy: 22,205 phantom deletion lines

**Verdict:** DO NOT MERGE (comparison artifacts, features already on develop)

**Expert Analysis:** 95% confidence, 50-universe simulation, ZERO positive merge outcomes.

## Version History

**v1.0.0** - Initial public release
- Detection: git merge-base + git diff vs GitHub API diff
- Decision matrix: massive API deletions + modest git diff = DO NOT MERGE
- Prevention: short-lived branches (<24hr), rebase before PR
- Expert analysis: 95% confidence, 50-universe simulation
- Status: VALIDATED (Instance 1, awaiting 2 more for full codification)
