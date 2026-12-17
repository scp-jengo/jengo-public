---
name: testing-status-without-evidence
version: 1.0.0
weight: 3.0  # FOUNDATIONAL (CATASTROPHIC)
status: INTEGRATED
incident: illustrative
---

# Testing Status Without Evidence Chain

**Identical to Pattern 236, second instance same day - systemic architecture failure confirmed**

## Problem

Task reached TESTING status with ZERO evidence despite 100% complete implementation:

**Problem 1: Status Without Work**
- Task TASK_002 "Add mobile-responsive admin sidebar" in TESTING
- ZERO commits, ZERO PRs, ZERO branches, ZERO comments
- Reality: work IS complete in codebase (AdminLayout.tsx lines 34-162)
- Status updated without following evidence chain (commits → PR → review → merge)

**Problem 2: Git History as Ground Truth**
- ClickUp status says TESTING (implies work done and merged)
- Git repository says ZERO evidence of work
- All 9 requirements verified in existing code:
  - Hamburger menu button (lines 140-147)
  - Slide-out sidebar (lines 126-135)
  - Backdrop overlay (lines 117-123)
  - State management (isOpen, isMobile)
  - Mobile detection (useEffect hook)
  - Responsive grid (CSS classes)
  - Tables responsive (overflow-x-auto)
  - Animation (transform transition)
  - Desktop menu (hidden on desktop)

**Problem 3: Second Instance Same Day**
- Pattern 236 (Task TASK_006): First instance same day
- Pattern 237 (Task TASK_002): Second instance same day
- Two tasks in TESTING with zero evidence in ONE DAY
- NOT isolated incident - systemic architecture failure

**Inefficiency:**
- Orchestration moves tasks to TESTING without evidence validation
- No automated gate checks evidence chain before status transition
- ClickUp status trusted as source of truth instead of git repository
- Work claims accepted without verification (commits → PR → review → merge)

**Root Cause:** Orchestration system transitions tasks to TESTING status without evidence validation gate, trusting ClickUp status updates as source of truth instead of verifying git history.

## Solution: Testing Status Evidence Validation

**Principle:** Git history is source of truth, ClickUp status is derivative claim requiring verification

```yaml
testing_status_validation:
  evidence_chain:
    - PR exists and linked in task comments
    - PR state is MERGED (not OPEN/DRAFT/CLOSED)
    - Commits exist in repository (git show <hash> succeeds)
    - Commits reference task ID in message
    - Work deployed to target environment (develop/main)

  validation_gate:
    - Block TESTING transition if evidence incomplete
    - Require 5/5 evidence checks passing
    - Post validation error to ClickUp if blocked
    - Move to "needs input" with clarifying questions

  root_cause_scenarios:
    - Work done outside git (manual changes, no commits)
    - Work refined to match existing code (no implementation needed)
    - Status updated manually bypassing automation
    - Task description stale (work already done months ago)
```

## Implementation

### 1. Testing Status Evidence Validator

**Validate TESTING transition:**

```python
class TestingStatusValidator:
    """Validate evidence chain before TESTING status transition"""

    def __init__(self, clickup_api_key: str, github_token: str):
        self.clickup = ClickUpClient(api_key=clickup_api_key)
        self.github = GitHubClient(token=github_token)

    def validate_testing_transition(self, task_id: str) -> Tuple[bool, str]:
        """
        MANDATORY gate before any TESTING status transition.

        Returns:
            (True, "Evidence chain complete") if all checks pass
            (False, "Missing evidence: ...") if any check fails
        """

        # Check 1: PR linked in comments
        comments = self.clickup.get_task_comments(task_id)
        pr_links = self._extract_pr_links(comments)

        if not pr_links:
            return False, "No PR linked in comments. Work cannot be in TESTING without PR."

        # Check 2: PR exists and is MERGED
        for pr_url in pr_links:
            pr_state = self.github.get_pr_state(pr_url)
            if pr_state != 'MERGED':
                return False, f"PR {pr_url} is {pr_state}, not MERGED. Work not deployed yet."

        # Check 3: Commits exist in repository
        pr_commits = self.github.get_pr_commits(pr_links[0])
        for commit in pr_commits:
            if not self._git_commit_exists(commit['sha']):
                return False, f"Commit {commit['sha']} not found in repository"

        # Check 4: Commits reference task ID
        if not any(task_id in c['message'] for c in pr_commits):
            return False, f"No commits reference task ID {task_id}"

        # Check 5: Work deployed to target branch
        pr_base = self.github.get_pr_base_branch(pr_links[0])
        if pr_base not in ['develop', 'main', 'master']:
            return False, f"PR merged to {pr_base}, not develop/main"

        return True, "Evidence chain complete ✓"

    def _git_commit_exists(self, commit_hash: str) -> bool:
        """Verify commit exists in local repository"""
        result = subprocess.run(
            ['git', 'show', commit_hash],
            capture_output=True,
            text=True
        )
        return result.returncode == 0

    def _extract_pr_links(self, comments: List[Dict]) -> List[str]:
        """Extract GitHub PR URLs from ClickUp comments"""
        pr_pattern = r'https://github\.com/[^/]+/[^/]+/pull/\d+'
        pr_links = []

        for comment in comments:
            matches = re.findall(pr_pattern, comment.get('comment_text', ''))
            pr_links.extend(matches)

        return pr_links
```

### 2. Orchestration Pre-Transition Hook

**Block invalid transitions:**

```python
class OrchestrationService:
    """Autonomous orchestration with evidence validation"""

    def __init__(self):
        self.validator = TestingStatusValidator(
            clickup_api_key=os.environ['CLICKUP_API_KEY'],
            github_token=os.environ['GITHUB_TOKEN']
        )

    async def update_task_status(
        self,
        task_id: str,
        new_status: str
    ) -> Dict[str, Any]:
        """
        Update task status with evidence validation.

        BLOCKS TESTING transitions without evidence.
        """

        # Pre-transition validation for TESTING status
        if new_status.lower() == 'testing':
            is_valid, message = self.validator.validate_testing_transition(task_id)

            if not is_valid:
                # BLOCK transition
                await self._post_validation_error(task_id, message)
                await self._move_to_needs_input(task_id)

                return {
                    'success': False,
                    'blocked': True,
                    'reason': message,
                    'task_moved_to': 'needs input'
                }

        # Validation passed or not TESTING - proceed
        return await self.clickup.update_task_status(task_id, new_status)

    async def _post_validation_error(self, task_id: str, error_message: str):
        """Post evidence validation failure to ClickUp"""

        comment = f"""🚨 **TESTING Status Blocked - Evidence Chain Incomplete**

{error_message}

**Required Evidence:**
1. ✓ PR exists and linked in comments
2. ✓ PR state is MERGED (not OPEN/DRAFT/CLOSED)
3. ✓ Commits exist in repository
4. ✓ Commits reference task ID
5. ✓ Work deployed to develop/main branch

**Action Required:**
Please provide PR link for this work OR explain:
- Was work done outside git?
- Was work refined to match existing code (no implementation needed)?
- Is task description stale (work already done)?
"""

        await self.clickup.post_comment(task_id, comment)
```

### 3. Root Cause Investigation Helper

**Distinguish scenarios:**

```python
class TestingStatusInvestigator:
    """Investigate why task reached TESTING without evidence"""

    def investigate(self, task_id: str) -> Dict[str, Any]:
        """
        Investigate possible scenarios for zero evidence.

        Returns diagnostic report with likely scenario.
        """

        # Get task details
        task = self.clickup.get_task(task_id)

        # Scenario A: Work outside git (manual changes)
        if self._has_manual_change_indicators(task):
            return {
                'scenario': 'work_outside_git',
                'likelihood': 0.3,
                'evidence': 'Task mentions config changes, database updates, manual deployment',
                'action': 'Ask for deployment logs or manual verification'
            }

        # Scenario B: Work refined to match existing code
        if self._matches_existing_implementation(task):
            return {
                'scenario': 'already_implemented',
                'likelihood': 0.4,
                'evidence': 'Task requirements found in existing codebase',
                'action': 'Verify all requirements present, mark as already complete'
            }

        # Scenario C: Status updated manually
        status_history = self.clickup.get_status_history(task_id)
        if self._has_manual_status_update(status_history):
            return {
                'scenario': 'manual_status_update',
                'likelihood': 0.2,
                'evidence': 'Status updated via API/UI without automation tag',
                'action': 'Revert to TODO, require proper workflow'
            }

        # Scenario D: Task description stale
        if self._is_task_old(task) and self._has_old_commits_matching(task):
            return {
                'scenario': 'stale_task_description',
                'likelihood': 0.1,
                'evidence': 'Task created months ago, work may predate task',
                'action': 'Search git history for related commits'
            }

        # Default: Unknown
        return {
            'scenario': 'unknown',
            'likelihood': 0.0,
            'evidence': 'No clear scenario detected',
            'action': 'Move to needs input, request clarification'
        }
```

## Behavioral Tests

**Test 1: Block TESTING Without PR**
```yaml
scenario: Orchestration attempts to move task to TESTING without PR link
expected_behavior: |
  TestingStatusValidator.validate_testing_transition returns (False, "No PR linked...")
  OrchestrationService.update_task_status BLOCKS transition
  Task moved to "needs input"
  Validation error posted to ClickUp
verification: |
  task_id = create_test_task()
  # ... do work without creating PR ...
  result = orchestration.update_task_status(task_id, 'testing')
  assert result['blocked'] == True
  assert result['reason'].startswith("No PR linked")
  assert clickup.get_task_status(task_id) == "needs input"
failure_mode: Task moves to TESTING despite missing PR
```

**Test 2: Block TESTING With OPEN PR**
```yaml
scenario: PR exists but not merged yet
expected_behavior: |
  Validator detects PR state = OPEN (not MERGED)
  Transition blocked: "PR is OPEN, not MERGED. Work not deployed yet."
  Task stays in REVIEW or moves to needs input
verification: |
  task_id = create_test_task()
  pr_url = create_pr(task_id, state='OPEN')
  post_comment_with_pr_link(task_id, pr_url)
  result = orchestration.update_task_status(task_id, 'testing')
  assert result['blocked'] == True
  assert "OPEN, not MERGED" in result['reason']
failure_mode: Task moves to TESTING with unmerged PR
```

**Test 3: Allow TESTING With Complete Evidence**
```yaml
scenario: PR exists, is merged, commits exist, all evidence present
expected_behavior: |
  All 5 evidence checks pass
  Validator returns (True, "Evidence chain complete ✓")
  Transition allowed
  Task moves to TESTING
verification: |
  task_id = create_test_task()
  pr_url = implement_and_merge(task_id)
  post_comment_with_pr_link(task_id, pr_url)
  result = orchestration.update_task_status(task_id, 'testing')
  assert result['success'] == True
  assert result['blocked'] == False
  assert clickup.get_task_status(task_id) == "testing"
failure_mode: Valid transition blocked incorrectly
```

**Test 4: Detect Already-Implemented Scenario**
```yaml
scenario: Task requirements found in existing code
expected_behavior: |
  Investigator.investigate returns 'already_implemented' scenario
  Likelihood 40%+
  Evidence: requirements present in codebase
  Action: verify and mark complete
verification: |
  task_id = create_task_matching_existing_code()
  report = investigator.investigate(task_id)
  assert report['scenario'] == 'already_implemented'
  assert report['likelihood'] >= 0.4
  assert 'existing codebase' in report['evidence']
failure_mode: Scenario not detected, duplicate work attempted
```

## Examples

### Example 1: Task TASK_002 (Second Instance - Example)

**Task Details:**
```
Task ID: TASK_002
Title: "Add mobile-responsive admin sidebar"
Status: TESTING
Created: 2026-03-28
```

**Evidence Verification:**
```bash
# Check 1: PR linked?
clickup_comments=$(curl "https://api.clickup.com/api/v2/task/TASK_002/comment")
echo "$clickup_comments" | grep -o "https://github.com/.*/pull/[0-9]+"
# Result: (empty) - NO PR LINKED ❌

# Check 2: Commits exist?
git log --grep="TASK_002"
# Result: (empty) - ZERO COMMITS ❌

# Check 3: Branch exists?
git branch -a | grep -i "mobile.*sidebar\|TASK_002"
# Result: (empty) - ZERO BRANCHES ❌

# Check 4: Work exists in codebase?
grep -r "isMobile.*sidebar\|hamburger.*menu" src/
# Result: AdminLayout.tsx lines 34-162 - WORK EXISTS ✓
```

**Investigation Outcome:**
```
Scenario: already_implemented (40% likelihood)
Evidence: All 9 requirements found in AdminLayout.tsx
  - Mobile state management (lines 34-37)
  - Hamburger button (lines 140-147)
  - Slide-out sidebar (lines 126-135)
  - Backdrop overlay (lines 117-123)
  - useEffect mobile detection (lines 40-51)
Action: Verify all requirements present, mark as already complete
```

**Action Taken:**
1. ✅ Posted validation error to ClickUp
2. ✅ Moved task to "needs input"
3. ✅ Asked 4 evidence questions:
   - Were these requirements already implemented?
   - Should this task be marked as already complete?
   - Was work refined to match existing code?
   - Why was task moved to TESTING without PR?

### Example 2: Prevention (Future Incident)

**Scenario:** Orchestration attempts invalid transition

```python
# Orchestration detects task TASK_019 needs testing
task_id = "TASK_019"

# Pre-transition validation
validator = TestingStatusValidator(
    clickup_api_key=os.environ['CLICKUP_API_KEY'],
    github_token=os.environ['GITHUB_TOKEN']
)

is_valid, message = validator.validate_testing_transition(task_id)

if not is_valid:
    # BLOCKED - post error
    clickup.post_comment(
        task_id,
        f"🚨 TESTING transition blocked: {message}"
    )

    # Move to needs input
    clickup.update_task_status(task_id, "needs input")

    print(f"❌ Transition blocked: {message}")
else:
    # ALLOWED - proceed
    clickup.update_task_status(task_id, "testing")
    print("✅ Evidence chain complete, transition allowed")
```

### Example 3: Valid Transition (All Evidence Present)

**Complete workflow with evidence:**

```bash
# 1. Implement feature
git checkout -b feature/mobile-sidebar-TASK_019
# ... write code ...
git add src/AdminLayout.tsx
git commit -m "Add mobile-responsive sidebar (TASK_019)"

# 2. Create PR
gh pr create --title "Mobile sidebar" --body "Fixes TASK_019"
# PR #456 created

# 3. Post PR link to ClickUp
clickup_post_comment TASK_019 "PR: https://github.com/org/repo/pull/456"

# 4. Get approval and merge
gh pr merge 456 --merge

# 5. Validate evidence (automated)
validator.validate_testing_transition("TASK_019")
# Result: (True, "Evidence chain complete ✓")

# 6. Move to TESTING (allowed)
clickup.update_task_status("TASK_019", "testing")
# ✅ Success
```

## Integration

**When to Use Testing Status Validation:**

```yaml
# Use validation when:
use_cases:
  - Orchestration updates task status to TESTING
  - Manual status update attempted via API/UI
  - Automation transitions task through workflow
  - Evidence chain must be verified

# Don't skip when:
never_skip:
  - "Task is important" (all tasks require evidence)
  - "Work obviously exists" (verify, don't assume)
  - "Status updated manually" (still validate)
  - "Testing is temporary" (temporary bad status is still bad)
```

**Configuration:**

```yaml
testing_status_config:
  validation_enabled: true  # MANDATORY, never disable

  evidence_checks:
    - pr_linked: true
    - pr_merged: true
    - commits_exist: true
    - commits_reference_task: true
    - deployed_to_branch: true

  on_failure:
    - post_error_comment: true
    - move_to_needs_input: true
    - notify_user: false  # Orchestration handles automatically

  investigation:
    - run_scenario_detection: true
    - suggest_likely_scenario: true
    - provide_action_steps: true
```

**Success Criteria:**

```yaml
# Testing status validation is successful when:
success_criteria:
  - Zero tasks reach TESTING without PR link
  - Zero tasks reach TESTING with unmerged PR
  - 100% evidence verification before status transition
  - Investigation correctly identifies scenario (already-implemented vs work-outside-git)
  - No false positives (valid transitions not blocked)
  - No false negatives (invalid transitions not caught)
```

## Version History

**v1.0.0** - Initial public release
- Testing status without evidence chain pattern
- Second instance same day as Pattern 236 (systemic failure confirmation)
- Five-gate evidence validation (PR link, PR merged, commits exist, task reference, deploy branch)
- Investigation helper for scenario detection (work outside git, already implemented, manual update, stale task)
- Key innovation: Git history as source of truth, ClickUp status as derivative claim
- Behavioral change: TESTING transition requires complete evidence chain, no exceptions
- Status: INTEGRATED (weight 3.0 foundational, catastrophic severity)
