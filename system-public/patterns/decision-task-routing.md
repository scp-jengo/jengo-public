---
name: decision-task-routing
version: 1.0.0
weight: 1.0  # DISCOVERED PRINCIPLE
status: CODIFIED
incident: illustrative
---

# Decision Task vs Implementation Task Routing

**Task content classification prevents premature implementation of unapproved decisions**

## Problem

Orchestration system routed task TASK_007 "Get approval for authentication architecture" to `/implement-todo`, but this is a **decision/approval task**, not a **code implementation task**.

**Task Classification Error:**
- System detected: TODO status → route to /implement-todo
- Reality: Stakeholder decision required → should route to decision workflow

**What the task actually needs:**
1. Decision document creation (research/analysis)
2. Stakeholder meeting coordination
3. Budget approval (€30K (custom build) vs €500/year (subscription), example figures)
4. Management sign-off
5. Status = "needs input" until approved

**What /implement-todo provides:**
1. Code implementation
2. Worktree allocation
3. Pull request creation
4. Status transition to REVIEW

**Mismatch:** Task requires business decision, not code changes. Implementing without approval would waste 6 weeks building potentially wrong solution.

**Inefficiency:**
- 6 weeks wasted on unapproved implementation
- €30K budget spent without authorization
- Rework when stakeholder chooses different approach
- Decision hierarchy violated (dev doesn't choose architecture budget)

**Root Cause:** Status-based routing alone is insufficient. Must analyze CONTENT to determine task type (decision vs implementation).

## Solution: Task Classification Before Routing

**Principle:** Analyze task content for decision indicators BEFORE routing to implementation workflow

```yaml
task_classification:
  decision_task_indicators:
    title_keywords:
      - approval
      - decision
      - stakeholder
      - budget
      - choose between
      - options
      - recommendation
      - meeting
      - sign-off
      - cost analysis

    description_indicators:
      - "Budget approved"
      - "Approval signature"
      - "Stakeholder decision"
      - "Management approval"
      - "DECISION REQUIRED"

    pattern_indicators:
      - Cost comparison regex: €\d+.*vs.*€\d+
      - Multiple options presented
      - Meeting agenda included
      - Approval checklist

    deliverables:
      - Decision document
      - Cost-benefit analysis
      - Stakeholder communication
      - Approval workflow

  implementation_task_indicators:
    title_keywords:
      - implement
      - build
      - create
      - develop
      - feature
      - endpoint
      - component
      - service
      - add
      - update
      - fix
      - refactor

    acceptance_criteria:
      - Code implemented
      - Tests passing
      - PR created
      - Code reviewed

    deliverables:
      - Working code
      - Pull request
      - Tests
      - Documentation

routing_decision_tree:
  step_1: "Is task in TODO status?"
  step_2: "Analyze task description"
  step_3_decision_check:
    - Contains decision keywords? → Create decision doc + needs-input
    - Contains approval requirement? → Create decision doc + needs-input
    - Contains budget approval? → Create decision doc + needs-input
    - Contains stakeholder meeting? → Create decision doc + needs-input
    - Has multiple options to choose? → Create decision doc + needs-input
  step_3_implementation: "None of above → /implement-todo workflow"
```

## Implementation

### 1. Task Classification Logic

**Detect decision task indicators:**

```python
class TaskClassifier:
    \"\"\"Classify tasks as decision or implementation before routing\"\"\"

    def __init__(self):
        self.decision_keywords = [
            "approval", "decision", "stakeholder", "budget",
            "choose between", "options", "recommendation",
            "meeting", "sign-off", "cost analysis"
        ]

        self.approval_indicators = [
            "Budget approved",
            "Approval signature",
            "Stakeholder decision",
            "Management approval"
        ]

    def classify_task(self, task: Dict) -> str:
        \"\"\"Return 'DECISION_TASK' or 'IMPLEMENTATION_TASK'\"\"\"
        content = f"{task['title']} {task['description']}".lower()

        # Check for decision keywords
        for keyword in self.decision_keywords:
            if keyword in content:
                return "DECISION_TASK"

        # Check for approval indicators
        for indicator in self.approval_indicators:
            if indicator in task['description']:
                return "DECISION_TASK"

        # Check for cost comparison pattern (€X vs €Y)
        import re
        if re.search(r'€\d+.*vs.*€\d+', task['description']):
            return "DECISION_TASK"

        # Check for multiple options
        if "Option 1:" in task['description'] and "Option 2:" in task['description']:
            return "DECISION_TASK"

        return "IMPLEMENTATION_TASK"
```

### 2. Routing Integration

**Route to appropriate workflow based on classification:**

```csharp
// Orchestrator/AgentCoordinator.cs

private bool IsDecisionTask(ClickUpTask task)
{
    var decisionKeywords = new[]
    {
        "approval", "decision", "stakeholder", "budget",
        "choose between", "options", "recommendation",
        "meeting", "sign-off", "cost analysis"
    };

    var approvalIndicators = new[]
    {
        "Budget approved",
        "Approval signature",
        "Stakeholder decision",
        "Management approval"
    };

    var content = $"{task.Name} {task.Description}".ToLower();

    // Check for decision keywords
    if (decisionKeywords.Any(kw => content.Contains(kw)))
        return true;

    // Check for approval indicators
    if (approvalIndicators.Any(ind => task.Description.Contains(ind)))
        return true;

    // Check for cost comparison pattern (€X vs €Y)
    if (Regex.IsMatch(task.Description, @"€\d+.*vs.*€\d+"))
        return true;

    return false;
}

private string BuildPromptForTask(ClickUpTask task)
{
    // Classify task BEFORE routing
    if (IsDecisionTask(task))
    {
        return BuildDecisionTaskPrompt(task);
    }

    // Existing implementation task prompt
    return $"/implement-todo {task.Url}";
}

private string BuildDecisionTaskPrompt(ClickUpTask task)
{
    return $@"DECISION TASK DETECTED: {task.Name}

This task requires stakeholder decision/approval, NOT code implementation.

Task URL: {task.Url}

REQUIRED ACTIONS:
1. Create comprehensive decision document
2. Post summary to ClickUp with stakeholder action items
3. Move task to 'needs input' status
4. Await stakeholder decision
5. Once decision made, task will return to TODO for implementation

DO NOT allocate worktree or create PR - this is a decision task.";
}
```

### 3. Decision Workflow

**Complete decision workflow pattern:**

```python
class DecisionWorkflow:
    \"\"\"Handle decision tasks requiring stakeholder approval\"\"\"

    def execute(self, task_id: str):
        \"\"\"Execute decision workflow\"\"\"
        # Step 1: Create decision document
        decision_doc = self.create_decision_document(task_id)

        # Step 2: Post to ClickUp
        stakeholder_items = self.extract_stakeholder_actions(decision_doc)
        self.post_clickup_comment(task_id, stakeholder_items)

        # Step 3: Move to "needs input"
        self.update_task_status(task_id, "needs input")

        # Step 4: Wait for decision
        # (Task remains in "needs input" until stakeholder responds)

        return {
            'workflow': 'decision',
            'status': 'awaiting_approval',
            'document': decision_doc,
            'next_action': 'stakeholder_decision'
        }

    def create_decision_document(self, task_id: str) -> str:
        \"\"\"Generate comprehensive decision document\"\"\"
        return f'''# [Decision Name]

**Date:** {datetime.now().strftime('%Y-%m-%d')}
**Status:** AWAITING STAKEHOLDER APPROVAL
**Decision Owner:** [Role/Team]
**Technical Lead:** [Name/Team]

---

## Executive Summary

**Decision Required:** [Clear statement of decision]

**Recommendation:** [Preferred option with brief reasoning]

---

## Decision Options

### Option 1: [Name]

**Cost:** [One-time + recurring]
**Timeline:** [Implementation time]
**Pros:** [Benefits]
**Cons:** [Drawbacks]

### Option 2: [Name]

**Cost:** [One-time + recurring]
**Timeline:** [Implementation time]
**Pros:** [Benefits]
**Cons:** [Drawbacks]

---

## Cost Analysis

[5-year and 10-year TCO comparison table]

---

## Feature Requirements

[What we need vs what each option provides]

---

## Risk Assessment

[Risks and mitigation strategies for each option]

---

## Recommendation

[Detailed reasoning for recommended approach]

---

## Decision Checklist

- [ ] Budget approved
- [ ] Timeline acceptable
- [ ] Team availability confirmed
- [ ] Risk mitigation reviewed
- [ ] Approval signature obtained

---

## Next Steps

[What happens after decision is made]
'''
```

## Behavioral Tests

**Test 1: Decision Task Detection**
```yaml
scenario: Task with "approval" in title + budget amounts in description
expected_behavior: |
  TaskClassifier.classify_task() returns "DECISION_TASK"
  Routed to decision workflow, NOT /implement-todo
  Decision document created
  ClickUp comment posted with stakeholder action items
  Status moved to "needs input"
  No worktree allocated
  No PR created
verification: |
  task = {
      'title': 'Get approval for authentication architecture',
      'description': 'DECISION REQUIRED... €30K (custom build) vs €500/year (subscription), example figures...'
  }
  assert classifier.classify_task(task) == "DECISION_TASK"
  assert workflow.execute(task_id)['workflow'] == 'decision'
  assert workflow.execute(task_id)['status'] == 'awaiting_approval'
failure_mode: Misclassified as implementation, code built without approval
```

**Test 2: Implementation Task Detection**
```yaml
scenario: Task "Implement JWT authentication service" with technical specs
expected_behavior: |
  TaskClassifier.classify_task() returns "IMPLEMENTATION_TASK"
  Routed to /implement-todo
  Worktree allocated
  Code implemented
  PR created
verification: |
  task = {
      'title': 'Implement JWT authentication service',
      'description': 'Build authentication service using JWT tokens...'
  }
  assert classifier.classify_task(task) == "IMPLEMENTATION_TASK"
failure_mode: Misclassified as decision, implementation blocked
```

**Test 3: Two-Phase Task Handling**
```yaml
scenario: Task has BOTH decision and implementation phases
expected_behavior: |
  Phase 1: Classified as DECISION_TASK → decision workflow
  After stakeholder approval: Classified as IMPLEMENTATION_TASK
  Phase 2: Routed to /implement-todo → implementation workflow
verification: |
  # Before decision
  task_before = {'title': 'Decide auth approach and implement'}
  assert classifier.classify_task(task_before) == "DECISION_TASK"

  # After decision (description updated)
  task_after = {'title': 'Implement Auth0 integration (APPROVED)'}
  assert classifier.classify_task(task_after) == "IMPLEMENTATION_TASK"
failure_mode: Both phases routed to same workflow
```

## Examples

### Example 1: Case Study Task TASK_007

**Task:** "Get approval for authentication architecture (Custom vs Auth0)"

**Classification:** DECISION TASK

**Evidence:**
- Title contains "approval" (stakeholder action)
- Description has "DECISION REQUIRED" (explicit)
- Two options presented (Custom vs Auth0)
- Budget amounts listed (€30K (custom build) vs €500/year (subscription), example figures)
- Meeting agenda included
- Checklist has "Budget approved", "Timeline acceptable", "Approval signature"

**Correct Action Taken:**
1. ✅ Created decision document (docs/Multi-Tenant_Auth_Decision.md)
2. ✅ Posted ClickUp comment with stakeholder action items
3. ✅ Task already in "needs input" status (correct)
4. ✅ No worktree allocated (not needed)
5. ✅ No PR created (not a code task)

**Incorrect Action Would Have Been:**
- ❌ Allocate worktree
- ❌ Implement custom JWT authentication (6 weeks work)
- ❌ Create PR
- ❌ Move to REVIEW

**Why This Would Be Wrong:**
- Implementing without stakeholder approval wastes 6 weeks
- Budget not approved (€30K expenditure)
- Might build wrong solution (Auth0 could be chosen instead)
- Violates decision hierarchy (dev doesn't choose architecture budget)

### Example 2: Implementation Task

**Task:** "Build user authentication API endpoint with JWT tokens"

**Classification:** IMPLEMENTATION TASK

**Evidence:**
- Title contains "Build" (implementation keyword)
- Technical specification (JWT tokens, API endpoint)
- Acceptance criteria: Code working, tests passing, PR created
- No approval/decision/stakeholder keywords
- No budget comparison
- No meeting agenda

**Correct Action:**
1. ✅ Allocate worktree
2. ✅ Implement AuthController with JWT
3. ✅ Write unit tests
4. ✅ Create PR
5. ✅ Move to REVIEW

### Example 3: Ambiguous Task

**Task:** "Review authentication options and implement chosen approach"

**Classification:** TWO-PHASE TASK

**Phase 1 (Decision):**
- "Review authentication options" → decision workflow
- Create decision document comparing options
- Post to ClickUp for stakeholder decision
- Status: "needs input"

**Phase 2 (Implementation):**
- After decision: "Implement [chosen approach]"
- Task description updated with chosen approach
- Now classified as IMPLEMENTATION_TASK
- Route to /implement-todo

## Integration

**When to Use Task Classification:**

```yaml
# Classify BEFORE routing when:
use_cases:
  - Task is in TODO status
  - Task has multiple execution paths (decision vs implementation)
  - Task contains approval/budget/stakeholder keywords
  - Task has cost comparisons or multiple options
  - Task description contains decision checklist

# Don't classify when:
avoid_cases:
  - Status is REVIEW (already routed to reviewer)
  - Status is TESTING (already implemented)
  - Status is "needs input" (already awaiting decision)
  - Task type is unambiguous (clear implementation spec)
```

**Success Criteria:**

```yaml
# Classification is successful when:
success_criteria:
  - 95%+ tasks routed to correct workflow
  - Zero decision tasks implemented without approval
  - Decision documents consistently comprehensive
  - Stakeholder action items always clear
  - Budget/cost analysis included when applicable
  - No premature implementation waste
```

## Version History

**v1.0.0** - Initial public release
- Decision task routing pattern
- TaskClassifier with keyword detection
- Decision workflow template
- Two-phase task handling
- Integration with AgentCoordinator
- Key innovation: Content analysis BEFORE status-based routing
- Behavioral change: Decision tasks routed to approval workflow, not implementation
- Status: CODIFIED (first instance, high confidence 0.85)
