---
name: status-to-workflow-mapping-failure
version: 1.0.0
weight: 3.0  # FOUNDATIONAL
status: EMERGENCY
incident: illustrative
---

# Status-to-Workflow Mapping Failure

**Orchestration routes tasks to wrong workflows despite complete evidence - system cannot map task state to appropriate action**

## Problem

Different from Patterns 236-239 (zero evidence) - work EXISTS and is EXCELLENT, but orchestration doesn't know WHICH workflow to invoke:

**Problem 1: Redundant Review Routing**
- Task: TASK_018 "Add graceful degradation for missing AI analysis API keys"
- Status: REVIEW with PR #28
- Already reviewed: 2026-03-26 with REQUEST CHANGES verdict
- Issues documented: 2 specific fixes needed
- Commits since review: ZERO
- Orchestration action: Route to `/clickup-reviewer` for SECOND review
- Correct action: Move to FEEDBACK workflow (awaiting fixes)

**Problem 2: No Status-to-Workflow Decision Tree**
- Orchestration sees "REVIEW status + PR exists" → always routes to code review
- Doesn't check: prior reviews, verdicts, commit timeline, issue status
- Missing logic: REVIEW + already_reviewed + zero_commits → FEEDBACK not review

**Problem 3: Zero Review History Awareness**
- Can find PR via GitHub API ✓
- Can read PR commits ✓
- **Cannot** read ClickUp comment history for prior reviews
- **Cannot** parse review verdicts (APPROVED vs REQUEST CHANGES)
- **Cannot** detect if fixes implemented since review

**Inefficiency:**
- Repeated instances within a short period
- Wastes reviewer time on redundant reviews
- Delays legitimate work (task sits in wrong workflow)
- User confusion: "why is this being reviewed again?"

**Root Cause:** Orchestration has NO routing logic to map task status + PR state + review history → appropriate workflow. Blindly invokes `/clickup-reviewer` whenever task in REVIEW, regardless of context.

## Solution: Status-to-Workflow Decision Tree

**Principle:** Context-aware routing based on task status + evidence state + history

```yaml
decision_tree_architecture:
  inputs:
    - task_status: Current ClickUp status (TODO/REVIEW/TESTING/etc)
    - pr_state: GitHub PR state (OPEN/MERGED/CLOSED/null)
    - review_history: Prior ClickUp code review comments
    - commit_timeline: Commits since last review
    - ci_status: GitHub Actions check status

  decision_logic:
    TODO:
      - pr_exists: false → /implement-todo
      - pr_exists: true → REFUSE (already implemented)

    REVIEW:
      - pr_null: → REFUSE (no PR to review)
      - pr_closed: → REFUSE (cannot review closed PR)
      - pr_merged: → move to TESTING (already deployed)
      - never_reviewed: → /clickup-reviewer
      - reviewed + APPROVED + zero_commits: → REFUSE (should merge)
      - reviewed + REQUEST_CHANGES + zero_commits: → REFUSE (should be FEEDBACK)
      - reviewed + REQUEST_CHANGES + new_commits: → /clickup-reviewer (re-review)

    TESTING:
      - → QA workflow (NOT code review)

    BACKLOG:
      - → /clickup-refinement

  outputs:
    - workflow: Skill to invoke (/implement-todo, /clickup-reviewer, QA, etc)
    - action: PROCEED or REFUSE with reason
```

## Implementation

### 1. Review History Parser

**Parse ClickUp comments for prior reviews:**

```python
class ReviewHistoryParser:
    """Extract review history from ClickUp task comments"""

    def __init__(self, clickup_client):
        self.clickup = clickup_client

    def get_review_history(self, task_id: str) -> List[Dict]:
        """Get all code review comments for task"""
        comments = self.clickup.get_task_comments(task_id)

        reviews = []
        for comment in comments:
            text = comment.get('comment_text', '')

            # Detect code review comment (has verdict keyword)
            verdict_keywords = ['verdict:', 'approved', 'request changes',
                              'blocked', 'merge ready', 'quality score']

            if any(kw in text.lower() for kw in verdict_keywords):
                reviews.append({
                    'date': comment.get('date'),
                    'text': text,
                    'verdict': self._extract_verdict(text),
                    'issues': self._extract_issues(text)
                })

        return sorted(reviews, key=lambda r: r['date'])

    def _extract_verdict(self, text: str) -> str:
        """Extract review verdict from comment text"""
        text_lower = text.lower()

        if 'verdict: approved' in text_lower or 'merge ready' in text_lower:
            return 'APPROVED'
        elif 'verdict: request changes' in text_lower or 'verdict: blocked' in text_lower:
            return 'REQUEST_CHANGES'
        elif 'verdict: comment' in text_lower:
            return 'COMMENT'
        else:
            return 'UNKNOWN'

    def _extract_issues(self, text: str) -> List[str]:
        """Extract documented issues from review"""
        # Look for numbered lists (1., 2., etc) or bullet points
        import re
        issues = re.findall(r'(?:^|\n)\s*(?:\d+\.|-|\*|❌)\s*(.+?)(?=\n|$)', text)
        return [i.strip() for i in issues if len(i.strip()) > 10]
```

### 2. Workflow Router

**Map task state to appropriate workflow:**

```python
class WorkflowRouter:
    """Route tasks to appropriate workflows based on context"""

    def __init__(self, github_client, clickup_client, review_parser):
        self.github = github_client
        self.clickup = clickup_client
        self.review_parser = review_parser

    def route_task(self, task_id: str, task_status: str, pr_url: Optional[str]) -> Tuple[str, str]:
        """
        Route task to appropriate workflow

        Returns: (workflow_name, action) where action is PROCEED or REFUSE with reason
        """

        if task_status == 'TODO':
            return self._route_todo(task_id, pr_url)
        elif task_status == 'review':
            return self._route_review(task_id, pr_url)
        elif task_status == 'testing':
            return self._route_testing(task_id, pr_url)
        elif task_status == 'backlog':
            return ('/clickup-refinement', 'PROCEED')
        else:
            return (None, f'REFUSE: Unknown status {task_status}')

    def _route_todo(self, task_id: str, pr_url: Optional[str]) -> Tuple[str, str]:
        """Route TODO tasks"""
        if pr_url:
            return (None, 'REFUSE: Task already implemented (PR exists)')
        return ('/implement-todo', 'PROCEED')

    def _route_review(self, task_id: str, pr_url: Optional[str]) -> Tuple[str, str]:
        """Route REVIEW tasks with context awareness"""

        # Check 1: PR must exist
        if not pr_url:
            return (None, 'REFUSE: No PR to review')

        # Check 2: PR must be open
        pr = self.github.get_pr(pr_url)
        if pr.state == 'CLOSED':
            return (None, 'REFUSE: Cannot review closed PR')
        elif pr.state == 'MERGED':
            return (None, 'REFUSE: PR already merged, should move to TESTING')

        # Check 3: Get review history
        reviews = self.review_parser.get_review_history(task_id)

        if len(reviews) == 0:
            # Never reviewed - legitimate first review
            return ('/clickup-reviewer', 'PROCEED: First review')

        # Check 4: Get last review
        last_review = reviews[-1]
        last_review_date = last_review['date']
        verdict = last_review['verdict']

        # Check 5: Get commits since last review
        commits_since = self.github.get_commits_since(pr_url, last_review_date)

        if len(commits_since) == 0:
            # Zero commits since review
            if verdict == 'APPROVED':
                return (None, 'REFUSE: Already approved, should merge not review again')
            elif verdict == 'REQUEST_CHANGES':
                return (None, 'REFUSE: Awaiting fixes, should be FEEDBACK not review again')

        # New commits since review - legitimate re-review
        return ('/clickup-reviewer', f'PROCEED: Re-review after {len(commits_since)} new commits')

    def _route_testing(self, task_id: str, pr_url: Optional[str]) -> Tuple[str, str]:
        """Route TESTING tasks"""
        # TESTING tasks need QA workflow, not code review
        return ('/qa-workflow', 'PROCEED: Functional testing')
```

### 3. Pre-Invocation Validation Gate

**Validate routing before workflow invocation:**

```python
class OrchestrationRouter:
    """Orchestration with pre-invocation routing validation"""

    def __init__(self, workflow_router):
        self.router = workflow_router

    async def invoke_workflow_for_task(self, task_id: str, task_status: str, pr_url: Optional[str]):
        """
        Invoke appropriate workflow for task with validation gate
        """

        # PRE-INVOCATION VALIDATION GATE
        workflow, action = self.router.route_task(task_id, task_status, pr_url)

        if action.startswith('REFUSE'):
            # Routing error detected - do NOT invoke workflow
            reason = action.replace('REFUSE: ', '')

            Logger.warning(f"Workflow invocation REFUSED for {task_id}: {reason}")

            # Post error to ClickUp
            await self._post_routing_error(task_id, reason)

            return {
                'status': 'REFUSED',
                'reason': reason,
                'task_id': task_id
            }

        # Gate passed - invoke workflow
        Logger.info(f"Invoking {workflow} for {task_id}: {action}")

        result = await self._invoke_skill(workflow, task_id)

        return {
            'status': 'SUCCESS',
            'workflow': workflow,
            'result': result
        }

    async def _post_routing_error(self, task_id: str, reason: str):
        """Post routing error comment to ClickUp task"""
        comment = f'''🚨 ORCHESTRATION ROUTING ERROR

**Workflow invocation refused:**
{reason}

**Action needed:**
Please review task status and PR state to determine correct next step.

**Common fixes:**
- If approved PR: Merge the PR
- If awaiting fixes: Address review comments first
- If merged PR: Move task to TESTING
- If no PR: Implement the task first
'''
        await self.clickup.post_comment(task_id, comment)
```

## Behavioral Tests

**Test 1: Route TODO to Implementation**
```yaml
scenario: Task in TODO status with no PR
expected_behavior: |
  WorkflowRouter.route_task() returns ('/implement-todo', 'PROCEED')
  Orchestration invokes /implement-todo skill
  Task gets implemented
verification: |
  workflow, action = router.route_task("test-task", "TODO", pr_url=None)
  assert workflow == '/implement-todo'
  assert action == 'PROCEED'
failure_mode: Routes TODO to code review
```

**Test 2: Refuse Redundant Review**
```yaml
scenario: Task in REVIEW with approved PR, zero commits since approval
expected_behavior: |
  WorkflowRouter.route_task() returns (None, 'REFUSE: Already approved')
  Orchestration does NOT invoke /clickup-reviewer
  Error comment posted to ClickUp
verification: |
  # Setup: PR approved yesterday, zero commits since
  workflow, action = router.route_task("test-task", "review", pr_url="...")
  assert workflow is None
  assert action.startswith('REFUSE')
  assert 'approved' in action.lower()
failure_mode: Invokes redundant code review
```

**Test 3: Allow Re-Review After Changes**
```yaml
scenario: Task in REVIEW with REQUEST CHANGES verdict, new commits since review
expected_behavior: |
  WorkflowRouter.route_task() returns ('/clickup-reviewer', 'PROCEED: Re-review after N commits')
  Orchestration invokes /clickup-reviewer
  Legitimate re-review performed
verification: |
  # Setup: PR reviewed with changes requested, 3 new commits
  workflow, action = router.route_task("test-task", "review", pr_url="...")
  assert workflow == '/clickup-reviewer'
  assert 'PROCEED' in action
  assert 'commits' in action.lower()
failure_mode: Blocks legitimate re-reviews
```

## Examples

### Example 1: Instance #13 Routing Error

**Task TASK_018 - Should Refuse:**

```python
# Routing inputs
task_id = "TASK_018"
task_status = "review"
pr_url = "https://github.com/your-org/example-app/pull/28"

# Get review history
reviews = review_parser.get_review_history(task_id)
# Result: [
#   {
#     'date': '2026-03-26',
#     'verdict': 'REQUEST_CHANGES',
#     'issues': [
#       'CRITICAL: build artifacts committed',
#       'MISSED: appsettings.json has placeholder'
#     ]
#   }
# ]

# Get commits since last review
commits = github.get_commits_since(pr_url, '2026-03-26')
# Result: [] (zero commits)

# Route task
workflow, action = router.route_task(task_id, task_status, pr_url)
# Result: (None, 'REFUSE: Awaiting fixes, should be FEEDBACK not review again')

# Orchestration behavior
# ✅ Does NOT invoke /clickup-reviewer
# ✅ Posts error comment to ClickUp
# ✅ Logs routing refusal
```

### Example 2: Correct Re-Review Routing

**After developer fixes issues:**

```python
# Same task after developer pushes fixes
commits = github.get_commits_since(pr_url, '2026-03-26')
# Result: [
#   {'sha': 'abc123', 'message': 'Remove build artifacts'},
#   {'sha': 'def456', 'message': 'Fix appsettings.json placeholder'}
# ]

# Route task
workflow, action = router.route_task(task_id, task_status, pr_url)
# Result: ('/clickup-reviewer', 'PROCEED: Re-review after 2 new commits')

# Orchestration behavior
# ✅ Invokes /clickup-reviewer
# ✅ Legitimate re-review performed
# ✅ Can verify fixes implemented
```

### Example 3: Multiple Status Routing

**Decision tree in action:**

```
Task in TODO + no PR:
  → Route to /implement-todo ✓

Task in TODO + PR exists:
  → REFUSE (already implemented) ✓

Task in REVIEW + never reviewed:
  → Route to /clickup-reviewer ✓

Task in REVIEW + approved + zero commits:
  → REFUSE (should merge) ✓

Task in REVIEW + changes requested + zero commits:
  → REFUSE (should be FEEDBACK) ✓

Task in REVIEW + changes requested + new commits:
  → Route to /clickup-reviewer (re-review) ✓

Task in REVIEW + PR merged:
  → REFUSE (should move to TESTING) ✓

Task in TESTING:
  → Route to QA workflow ✓

Task in BACKLOG:
  → Route to /clickup-refinement ✓
```

## Integration

**When to Use Workflow Router:**

```yaml
# MANDATORY routing for:
use_cases:
  - ANY orchestration task processing
  - ANY skill invocation decision
  - Manual workflow selection
  - Automated batch processing

# Decision inputs:
context_required:
  - Task status (from ClickUp API)
  - PR state (from GitHub API)
  - Review history (from ClickUp comments)
  - Commit timeline (from GitHub API)
  - CI status (optional - from GitHub Actions)

# Routing enforcement:
enforcement:
  pre_invocation_gate: Check routing before skill invocation
  refusal_handling: Post error comment + log reason
  success_metrics: 100% correct workflow routing
```

**Success Criteria:**

```yaml
# Workflow router is successful when:
success_criteria:
  - Zero redundant reviews per month (target: 0)
  - 100% tasks routed to appropriate workflow
  - Zero "why reviewing again?" user questions
  - <1% false refusals (legitimate work blocked)

# Validation metrics:
metrics:
  routing_accuracy: % correct workflow (target: >99%)
  refusal_rate: % invocations refused (expect: 5-10%)
  false_positive_rate: % legitimate work refused (target: <1%)
  time_to_workflow: Average delay from status change to workflow start (target: <5min)
```

## Version History

**v1.0.0** - Initial public release
- Status-to-workflow mapping failure pattern
- Evidence: Work EXISTS and is EXCELLENT quality (unlike Patterns 236-239)
- NEW failure mode: Redundant review routing (not zero evidence)
- Pattern evolution: Instances 1-12 wrong status, Instance 13 redundant review
- Key innovation: Review history parser + workflow router + pre-invocation gate
- Behavioral change: Context-aware routing based on task state + PR history
- Status: EMERGENCY (repeated instances, architectural fix required)
