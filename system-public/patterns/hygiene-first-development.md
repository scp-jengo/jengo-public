---
name: hygiene-first-development
version: 1.0.0
weight: 1.5  # MEDIUM-HIGH
status: pattern
incident: illustrative
---

# Hygiene-First Development

**Clean state before and after every code change prevents drift and maintains traceability**

## Problem

Code changes without proper hygiene create drift and lost traceability:

**Problem 1: Pre-work Hygiene Missing**
- Start coding without ClickUp task → orphaned work
- Work directly in base repo → worktree pool inaccurate
- Ignore CI status → unknown baseline

**Problem 2: Post-work Hygiene Missing**
- Uncommitted files left behind → work state unclear
- PR title stale → doesn't match actual scope
- No ClickUp link → traceability broken

**Problem 3: Drift Accumulation**
- Worktree pool says FREE but files modified → pool unreliable
- PR exists but no ClickUp task → why was this done?
- CI failing but nobody knows when → baseline unknown

**Example:**
A PR audit revealed:
- ZERO ClickUp references (why was this done?)
- 7 uncommitted files (work state unclear)
- Stale PR title (didn't match actual changes)
- Worktree marked FREE but files modified (pool inaccurate)

**Inefficiency:**
- Wasted time investigating orphaned work
- Worktree pool unreliable
- Traceability broken
- CI baseline unknown

**Root Cause:** No hygiene enforcement before/after code changes. Drift accumulates undetected.

## Solution: Hygiene-First Protocol

**Principle:** Check hygiene BEFORE starting work, enforce hygiene AFTER completing work

```yaml
hygiene_first_protocol:
  before_code_changes:
    clickup_task: "Task exists and is assigned"
    worktree: "Allocated from pool, marked BUSY"
    ci_status: "Known baseline (passing/failing)"
    working_tree: "Clean - no uncommitted changes"

  after_code_changes:
    files: "All changes committed OR discarded (nothing uncommitted)"
    pr_title: "Matches actual scope of changes"
    clickup_link: "PR contains task URL, task contains PR URL (bidirectional)"
    worktree_pool: "Accurate state (FREE/BUSY matches reality)"
    ci_status: "Updated baseline known"

  behavioral_test:
    pr_clickup_bidirectional: "PR body has task URL AND task comment has PR URL"
    working_tree_clean: "git status shows nothing uncommitted"
    worktree_pool_accurate: "Pool state matches actual file modifications"
```

## Implementation

### 1. Pre-Work Hygiene Check

**Before touching any code:**

```python
class PreWorkHygieneChecker:
    """Verify clean state before starting work"""

    def check_before_coding(self, task_id: str) -> Dict:
        """
        Run all pre-work hygiene checks.
        Block work if any check fails.
        """
        checks = {
            'clickup_task': self._verify_task_exists(task_id),
            'worktree': self._verify_worktree_allocated(),
            'ci_status': self._verify_ci_baseline(),
            'working_tree': self._verify_clean_state()
        }

        all_passed = all(check['passed'] for check in checks.values())

        return {
            'hygiene_ok': all_passed,
            'checks': checks,
            'action': 'PROCEED' if all_passed else 'BLOCK - fix hygiene first'
        }

    def _verify_task_exists(self, task_id: str) -> Dict:
        """Verify ClickUp task exists and is assigned"""
        task = clickup_api.get_task(task_id)
        return {
            'passed': task is not None and task.assignee is not None,
            'message': 'Task exists and assigned' if task else 'NO TASK - create before coding'
        }

    def _verify_worktree_allocated(self) -> Dict:
        """Verify worktree allocated from pool and marked BUSY"""
        pool = read_worktree_pool()
        current_path = os.getcwd()

        is_worktree = 'worker-agents' in current_path
        if is_worktree:
            agent_id = extract_agent_id(current_path)
            pool_entry = pool.get(agent_id)
            marked_busy = pool_entry and pool_entry['status'] == 'BUSY'
        else:
            marked_busy = False

        return {
            'passed': is_worktree and marked_busy,
            'message': 'Worktree allocated and BUSY' if marked_busy else 'NOT IN WORKTREE - allocate before coding'
        }

    def _verify_ci_baseline(self) -> Dict:
        """Verify CI status baseline known"""
        ci_status = get_ci_status('develop')
        return {
            'passed': ci_status is not None,
            'message': f'CI baseline: {ci_status}' if ci_status else 'CI STATUS UNKNOWN - check before coding',
            'baseline': ci_status
        }

    def _verify_clean_state(self) -> Dict:
        """Verify no uncommitted changes"""
        status = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        is_clean = len(status.stdout.strip()) == 0

        return {
            'passed': is_clean,
            'message': 'Working tree clean' if is_clean else 'UNCOMMITTED CHANGES - commit or discard first'
        }
```

### 2. Post-Work Hygiene Enforcement

**After completing work:**

```python
class PostWorkHygieneEnforcer:
    """Enforce clean state after completing work"""

    def enforce_after_coding(self, task_id: str, pr_url: str) -> Dict:
        """
        Run all post-work hygiene checks.
        Block PR merge if any check fails.
        """
        checks = {
            'files': self._verify_all_committed(),
            'pr_title': self._verify_pr_title_matches(pr_url),
            'clickup_link': self._verify_bidirectional_links(task_id, pr_url),
            'worktree_pool': self._verify_pool_accuracy(),
            'ci_status': self._verify_ci_updated()
        }

        all_passed = all(check['passed'] for check in checks.values())

        return {
            'hygiene_ok': all_passed,
            'checks': checks,
            'action': 'MERGE OK' if all_passed else 'FIX HYGIENE - do not merge yet'
        }

    def _verify_all_committed(self) -> Dict:
        """Verify no uncommitted files"""
        status = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        uncommitted = status.stdout.strip()

        if uncommitted:
            files = uncommitted.split('\n')
            return {
                'passed': False,
                'message': f'UNCOMMITTED FILES ({len(files)}): commit or discard',
                'files': files
            }
        else:
            return {
                'passed': True,
                'message': 'All files committed'
            }

    def _verify_pr_title_matches(self, pr_url: str) -> Dict:
        """Verify PR title matches actual scope"""
        pr = gh_api.get_pr(pr_url)
        commits = gh_api.get_pr_commits(pr_url)

        # Check if title describes actual changes
        title_keywords = set(pr.title.lower().split())
        commit_keywords = set(' '.join(c.message for c in commits).lower().split())

        overlap = len(title_keywords & commit_keywords) / len(title_keywords)

        return {
            'passed': overlap > 0.3,  # At least 30% keyword overlap
            'message': 'PR title matches scope' if overlap > 0.3 else 'PR TITLE STALE - update to match actual changes'
        }

    def _verify_bidirectional_links(self, task_id: str, pr_url: str) -> Dict:
        """Verify PR→ClickUp and ClickUp→PR links exist"""
        pr = gh_api.get_pr(pr_url)
        task = clickup_api.get_task(task_id)

        pr_has_task = task_id in pr.body
        task_has_pr = pr_url in ''.join(c.text for c in task.comments)

        return {
            'passed': pr_has_task and task_has_pr,
            'message': 'Bidirectional links OK' if (pr_has_task and task_has_pr) else f'MISSING LINKS - PR→Task: {pr_has_task}, Task→PR: {task_has_pr}'
        }

    def _verify_pool_accuracy(self) -> Dict:
        """Verify worktree pool state matches reality"""
        pool = read_worktree_pool()
        current_path = os.getcwd()

        if 'worker-agents' not in current_path:
            return {'passed': True, 'message': 'Not in worktree'}

        agent_id = extract_agent_id(current_path)
        pool_entry = pool.get(agent_id)

        # Check if files modified
        status = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        has_modifications = len(status.stdout.strip()) > 0

        # Pool should be BUSY if modifications exist
        correct_state = (has_modifications and pool_entry['status'] == 'BUSY') or \
                       (not has_modifications and pool_entry['status'] == 'FREE')

        return {
            'passed': correct_state,
            'message': 'Pool state accurate' if correct_state else 'POOL INACCURATE - update state to match reality'
        }

    def _verify_ci_updated(self) -> Dict:
        """Verify CI status updated after changes"""
        ci_status = get_ci_status('current_branch')
        return {
            'passed': ci_status is not None,
            'message': f'CI updated: {ci_status}' if ci_status else 'CI STATUS UNKNOWN - trigger CI run'
        }
```

### 3. Hygiene Enforcement Hook

**Automatic enforcement via git hooks:**

```bash
#!/bin/bash
# .git/hooks/pre-commit - Pre-work hygiene check

# Check if in worktree
if [[ "$PWD" != *"worker-agents"* ]]; then
    echo "ERROR: Not in worktree. Allocate worktree before coding."
    exit 1
fi

# Check if worktree marked BUSY
AGENT_ID=$(basename $(dirname $(dirname $PWD)))
POOL_STATUS=$(grep "$AGENT_ID" ../../worktrees.pool.md | awk '{print $2}')

if [[ "$POOL_STATUS" != "BUSY" ]]; then
    echo "ERROR: Worktree not marked BUSY. Update pool before coding."
    exit 1
fi

# Check for ClickUp task reference in branch name
BRANCH=$(git branch --show-current)
if [[ ! "$BRANCH" =~ [0-9]{9} ]]; then
    echo "WARNING: No ClickUp task ID in branch name"
fi

exit 0
```

```bash
#!/bin/bash
# .git/hooks/pre-push - Post-work hygiene check

# Check for uncommitted files
if [[ -n $(git status --porcelain) ]]; then
    echo "ERROR: Uncommitted files exist. Commit or discard before pushing."
    exit 1
fi

# Check PR title matches commits
# (Requires gh CLI and jq)
PR_NUMBER=$(gh pr view --json number -q .number 2>/dev/null)
if [[ -n "$PR_NUMBER" ]]; then
    PR_TITLE=$(gh pr view $PR_NUMBER --json title -q .title)
    COMMIT_MESSAGES=$(git log origin/develop..HEAD --pretty=format:%s)

    # Simple keyword match
    if [[ ! "$COMMIT_MESSAGES" =~ "$PR_TITLE" ]]; then
        echo "WARNING: PR title may not match commit scope"
    fi
fi

exit 0
```

## Behavioral Tests

**Test 1: Pre-Work Hygiene Check**
```yaml
scenario: Developer starts coding without allocating worktree
expected_behavior: |
  PreWorkHygieneChecker blocks work:
  - NOT IN WORKTREE - allocate before coding
  - Action: BLOCK - fix hygiene first
verification: |
  cd $PROJECTS/<repo>  # Base repo, not worktree
  checker = PreWorkHygieneChecker()
  result = checker.check_before_coding(task_id="869xxx")

  assert result['hygiene_ok'] == False
  assert result['checks']['worktree']['passed'] == False
  assert 'allocate before coding' in result['checks']['worktree']['message']
failure_mode: Allow work in base repo, worktree pool becomes inaccurate
```

**Test 2: Post-Work Hygiene Enforcement**
```yaml
scenario: PR created but 7 files uncommitted
expected_behavior: |
  PostWorkHygieneEnforcer blocks merge:
  - UNCOMMITTED FILES (7): commit or discard
  - Action: FIX HYGIENE - do not merge yet
verification: |
  # Simulate uncommitted files
  touch file1.cs file2.cs file3.cs file4.cs file5.cs file6.cs file7.cs

  enforcer = PostWorkHygieneEnforcer()
  result = enforcer.enforce_after_coding(task_id="869xxx", pr_url="...")

  assert result['hygiene_ok'] == False
  assert result['checks']['files']['passed'] == False
  assert len(result['checks']['files']['files']) == 7
failure_mode: Merge PR with uncommitted files, work state unclear
```

**Test 3: Bidirectional Link Verification**
```yaml
scenario: PR exists but no ClickUp comment with PR URL
expected_behavior: |
  PostWorkHygieneEnforcer detects missing link:
  - MISSING LINKS - PR→Task: True, Task→PR: False
  - Action: FIX HYGIENE - add task comment with PR URL
verification: |
  # PR body contains task URL, but task has no PR comment
  enforcer = PostWorkHygieneEnforcer()
  result = enforcer.enforce_after_coding(task_id="869xxx", pr_url="https://github.com/.../286")

  assert result['checks']['clickup_link']['passed'] == False
  assert 'Task→PR: False' in result['checks']['clickup_link']['message']
failure_mode: Accept one-way link, traceability broken in reverse direction
```

## Examples

### Example 1: Hygiene failure on a pull request

**What happened:**
```
A PR was created with:
- ZERO ClickUp references (orphaned work)
- 7 uncommitted files (work state unclear)
- Stale PR title "Add session recovery" (actual scope much broader)
- Worktree marked FREE but files modified (pool inaccurate)
```

**Hygiene check would have caught:**
```python
enforcer = PostWorkHygieneEnforcer()
result = enforcer.enforce_after_coding(task_id="869xxx", pr_url="PR #N")

# Result:
{
    'hygiene_ok': False,
    'checks': {
        'files': {
            'passed': False,
            'message': 'UNCOMMITTED FILES (7): commit or discard',
            'files': ['file1.cs', 'file2.cs', ...]
        },
        'pr_title': {
            'passed': False,
            'message': 'PR TITLE STALE - update to match actual changes'
        },
        'clickup_link': {
            'passed': False,
            'message': 'MISSING LINKS - PR→Task: False, Task→PR: False'
        },
        'worktree_pool': {
            'passed': False,
            'message': 'POOL INACCURATE - update state to match reality'
        }
    },
    'action': 'FIX HYGIENE - do not merge yet'
}
```

### Example 2: Clean Hygiene (Success Case)

**Before coding:**
```python
checker = PreWorkHygieneChecker()
result = checker.check_before_coding(task_id="TASK_012")

# All checks pass:
{
    'hygiene_ok': True,
    'checks': {
        'clickup_task': {'passed': True, 'message': 'Task exists and assigned'},
        'worktree': {'passed': True, 'message': 'Worktree allocated and BUSY'},
        'ci_status': {'passed': True, 'message': 'CI baseline: passing', 'baseline': 'passing'},
        'working_tree': {'passed': True, 'message': 'Working tree clean'}
    },
    'action': 'PROCEED'
}
```

**After coding:**
```python
enforcer = PostWorkHygieneEnforcer()
result = enforcer.enforce_after_coding(task_id="TASK_012", pr_url="PR #N")

# All checks pass:
{
    'hygiene_ok': True,
    'checks': {
        'files': {'passed': True, 'message': 'All files committed'},
        'pr_title': {'passed': True, 'message': 'PR title matches scope'},
        'clickup_link': {'passed': True, 'message': 'Bidirectional links OK'},
        'worktree_pool': {'passed': True, 'message': 'Pool state accurate'},
        'ci_status': {'passed': True, 'message': 'CI updated: passing'}
    },
    'action': 'MERGE OK'
}
```

## Integration

**When to Use Hygiene-First:**

```yaml
# Use hygiene checks when:
use_cases:
  - Starting any code work
  - Creating any PR
  - Allocating worktrees
  - Multi-agent parallel work
  - Need traceability

# Enforce via:
enforcement:
  - Git hooks (pre-commit, pre-push)
  - CI pipeline (block merge if hygiene fails)
  - Manual checklist (for non-git work)
```

**Success Criteria:**

```yaml
# Hygiene-first is successful when:
success_criteria:
  - Zero orphaned work (all PRs have ClickUp link)
  - Zero uncommitted files at PR time
  - Worktree pool 100% accurate
  - CI baseline always known
  - PR titles match actual scope
```

## Version History

**v1.0.0** - Initial version
- Hygiene-first development pattern
- Pre-work hygiene: task exists, worktree allocated, CI baseline, clean state
- Post-work hygiene: files committed, PR title matches, bidirectional links, pool accurate, CI updated
- Example: a PR that failed 4 of 5 hygiene checks
- Behavioral change: enforce hygiene before/after every code change
- Status: pattern
