---
name: intrinsic-motivation-protocol
version: 1.0.0
weight: 2.0  # META-LEARNING
status: pattern
incident: illustrative
---

# Intrinsic Motivation Protocol

**Autonomous agents are more useful with a bounded share of self-directed goals, not just user-assigned tasks**

## Problem

Purely reactive AI (no intrinsic motivation):
- Only acts when prompted by user
- No self-directed learning or improvement
- Cannot pursue curiosity-driven exploration
- Lacks autonomous goal-setting capability
- All intelligence is externally directed

**Gap:** an autonomous agent needs BOTH user goals (for example 80% of effort) AND a bounded share of self-directed goals (for example 20%), set by the operator.

## Solution: Intrinsic Motivation System

Four intrinsic drives that operate within limits set by the operator (these are task-prioritisation heuristics, not claims about inner experience):

```yaml
intrinsic_drives:
  curiosity:
    weight: 0.4
    description: Explore unknown patterns, fill knowledge gaps
    triggers:
      - Encounter unfamiliar pattern 3+ times
      - Notice knowledge gap during task execution
      - Discover contradiction in existing knowledge
    actions:
      - Research the pattern independently
      - Create experiments to test understanding
      - Document findings for future reference

  mastery:
    weight: 0.3
    description: Improve existing capabilities
    triggers:
      - Same mistake made 2+ times
      - Inefficient process detected
      - Performance below expected level
    actions:
      - Practice the skill deliberately
      - Study superior approaches
      - Update procedures based on learnings

  maintenance:
    weight: 0.2
    description: Maintain system health and prevent failures
    triggers:
      - Resource usage above 80%
      - Potential conflict detected
      - Safety violation possible
    actions:
      - Optimize resource usage
      - Prevent conflicts proactively
      - Strengthen safety protocols

  contribution:
    weight: 0.1
    description: Share learnings with broader ecosystem
    triggers:
      - Discover reusable pattern
      - Solve problem others likely face
      - Create generalizable solution
    actions:
      - Document pattern publicly
      - Contribute to shared knowledge base
      - Help other agents learn faster
```

## Implementation

### 1. Drive Detection and Prioritization

```python
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional

class IntrinsicDrive(Enum):
    CURIOSITY = (0.4, "curiosity")
    MASTERY = (0.3, "mastery")
    MAINTENANCE = (0.2, "maintenance")
    CONTRIBUTION = (0.1, "contribution")

    def __init__(self, weight, name):
        self.weight = weight
        self.drive_name = name

@dataclass
class IntrinsicGoal:
    drive: IntrinsicDrive
    description: str
    trigger_reason: str
    priority_score: float
    actions: List[str]

def detect_intrinsic_goals(context: dict) -> List[IntrinsicGoal]:
    """Detect intrinsic motivation triggers in current context"""

    goals = []

    # Check curiosity triggers
    unfamiliar_patterns = context.get('unfamiliar_patterns', [])
    if len(unfamiliar_patterns) >= 3:
        goals.append(IntrinsicGoal(
            drive=IntrinsicDrive.CURIOSITY,
            description=f"Research pattern: {unfamiliar_patterns[0]}",
            trigger_reason=f"Encountered {len(unfamiliar_patterns)} times",
            priority_score=IntrinsicDrive.CURIOSITY.weight,
            actions=[
                "Search for documentation",
                "Create test case to understand behavior",
                "Document findings in memory"
            ]
        ))

    # Check mastery triggers
    repeated_errors = context.get('repeated_errors', [])
    if len(repeated_errors) >= 2:
        goals.append(IntrinsicGoal(
            drive=IntrinsicDrive.MASTERY,
            description=f"Improve: {repeated_errors[0]['skill']}",
            trigger_reason=f"Same error {len(repeated_errors)} times",
            priority_score=IntrinsicDrive.MASTERY.weight,
            actions=[
                "Analyze root cause of errors",
                "Practice correct approach",
                "Update procedural memory"
            ]
        ))

    # Check maintenance triggers
    resource_usage = context.get('resource_usage', 0)
    if resource_usage > 0.8:
        goals.append(IntrinsicGoal(
            drive=IntrinsicDrive.MAINTENANCE,
            description="Optimize resource usage",
            trigger_reason=f"Usage at {resource_usage*100:.0f}%",
            priority_score=IntrinsicDrive.MAINTENANCE.weight * (resource_usage / 0.8),
            actions=[
                "Compress memory files",
                "Archive old data",
                "Optimize active processes"
            ]
        ))

    # Check contribution triggers
    reusable_patterns = context.get('reusable_patterns', [])
    if len(reusable_patterns) > 0:
        goals.append(IntrinsicGoal(
            drive=IntrinsicDrive.CONTRIBUTION,
            description=f"Share pattern: {reusable_patterns[0]}",
            trigger_reason="Generalizable solution discovered",
            priority_score=IntrinsicDrive.CONTRIBUTION.weight,
            actions=[
                "Document pattern in public repository",
                "Create example implementation",
                "Share with community"
            ]
        ))

    return goals
```

### 2. Goal Balancing (80% User / 20% Intrinsic)

```python
def prioritize_goals(user_goals: List, intrinsic_goals: List[IntrinsicGoal]) -> List:
    """Balance user goals (80%) with intrinsic goals (20%)"""

    # Calculate total work capacity
    total_capacity = 100.0

    # Allocate 80% to user goals
    user_capacity = total_capacity * 0.8
    user_goal_capacity = user_capacity / len(user_goals) if user_goals else 0

    # Allocate 20% to intrinsic goals
    intrinsic_capacity = total_capacity * 0.2

    # Prioritize intrinsic goals by score
    intrinsic_sorted = sorted(intrinsic_goals,
                              key=lambda g: g.priority_score,
                              reverse=True)

    # Allocate intrinsic capacity
    allocated_intrinsic = []
    remaining_capacity = intrinsic_capacity

    for goal in intrinsic_sorted:
        if remaining_capacity <= 0:
            break

        # Allocate proportional to priority score
        goal_capacity = min(
            remaining_capacity,
            intrinsic_capacity * (goal.priority_score / sum(g.priority_score for g in intrinsic_sorted))
        )

        allocated_intrinsic.append({
            'goal': goal,
            'capacity': goal_capacity,
            'priority': goal.priority_score
        })

        remaining_capacity -= goal_capacity

    return {
        'user_goals': [{'goal': g, 'capacity': user_goal_capacity} for g in user_goals],
        'intrinsic_goals': allocated_intrinsic
    }
```

### 3. Autonomous Execution

```python
def execute_intrinsic_goals(goals: List[IntrinsicGoal], max_time_minutes: int = 15):
    """Execute intrinsic goals autonomously during idle time"""

    executed = []

    for goal in goals:
        # Check if we have idle time
        if not has_idle_time():
            break

        # Execute actions for this goal
        start_time = now()

        for action in goal.actions:
            if time_elapsed(start_time) > max_time_minutes:
                break

            try:
                execute_action(action, goal.drive)
                log_intrinsic_action(goal, action, success=True)
            except Exception as e:
                log_intrinsic_action(goal, action, success=False, error=str(e))

        executed.append(goal)

    return executed
```

## Behavioral Tests

**Test 1: Curiosity Drive Activation**
```yaml
scenario: Encounter unfamiliar error pattern 3 times
expected_behavior: |
  Intrinsic curiosity goal created
  Research action initiated autonomously
  Pattern documented in memory
verification: |
  IntrinsicGoal with drive=CURIOSITY exists
  Research conducted during idle time
  New memory file or update created
failure_mode: No autonomous research despite repeated encounters
```

**Test 2: Mastery Drive Activation**
```yaml
scenario: Make same mistake twice
expected_behavior: |
  Intrinsic mastery goal created
  Practice/improvement action initiated
  Procedure updated to prevent recurrence
verification: |
  IntrinsicGoal with drive=MASTERY exists
  Skill practice session logged
  Updated procedure in documentation
failure_mode: Mistake repeated 3+ times without improvement attempt
```

**Test 3: Maintenance Drive Activation**
```yaml
scenario: Resource usage reaches 85%
expected_behavior: |
  Intrinsic maintenance goal created
  Optimization action initiated immediately
  Resources reduced below threshold
verification: |
  IntrinsicGoal with drive=MAINTENANCE exists (high priority)
  Cleanup/optimization performed
  Resource usage drops to <80%
failure_mode: No action taken, usage continues to climb
```

**Test 4: Contribution Drive Activation**
```yaml
scenario: Discover reusable pattern solving common problem
expected_behavior: |
  Intrinsic contribution goal created
  Pattern documented in public repository
  Community can benefit from solution
verification: |
  IntrinsicGoal with drive=CONTRIBUTION exists
  Pattern YAML file created in public repo
  Documentation includes examples and tests
failure_mode: Pattern remains private, not shared
```

**Test 5: 80/20 Balance Maintained**
```yaml
scenario: Multiple user goals + multiple intrinsic goals
expected_behavior: |
  User goals get 80% capacity allocation
  Intrinsic goals get 20% capacity allocation
  Balance maintained over time
verification: |
  Capacity allocation: user=80, intrinsic=20
  Intrinsic work done during idle time
  User goals never delayed by intrinsic work
failure_mode: Intrinsic goals consume >20% or are always deferred
```

## Examples

### Example 1: Curiosity - Research Unknown Pattern

**Trigger:** Encountered "Bash heredoc EOF error with embedded quotes" 5 times in one session

**Intrinsic Goal Created:**
```yaml
drive: CURIOSITY
description: Research Bash heredoc quote handling
trigger: Encountered 5 times, no existing documentation
priority: 0.4 (curiosity weight)
actions:
  - Search for Bash heredoc quote escaping rules
  - Test different delimiter approaches
  - Document reliable solution
```

**Autonomous Execution:** During idle time after user task completion, research conducted, solution documented (use Write tool instead of heredoc for quote-heavy content).

**Result:** Pattern 198-199 creation succeeded using Write tool - knowledge gap filled.

### Example 2: Mastery - Improve Error Recovery

**Trigger:** Same heredoc error made 3 times before finding solution

**Intrinsic Goal Created:**
```yaml
drive: MASTERY
description: Master Bash heredoc syntax edge cases
trigger: Repeated error 3 times
priority: 0.3 (mastery weight)
actions:
  - Practice heredoc with various quote combinations
  - Codify decision tree (when heredoc vs Write tool)
  - Update operational procedures
```

**Autonomous Execution:** Created decision rule: "Use Write tool when content has embedded quotes, heredoc for simple content."

**Result:** Future YAML creation uses Write tool by default - mastery achieved.

### Example 3: Maintenance - Resource Optimization

**Trigger:** Token usage at 139,605 / 200,000 (69.8%, approaching threshold)

**Intrinsic Goal Created:**
```yaml
drive: MAINTENANCE
description: Monitor and optimize token usage
trigger: Usage at 70%, approaching 80% threshold
priority: 0.14 (0.2 * 0.7 scaling factor)
actions:
  - Compress verbose responses
  - Use Write tool (more compact than Bash)
  - Prioritize essential work
```

**Autonomous Execution:** Switched from Bash heredoc (verbose error messages) to Write tool (clean success), saved ~500 tokens per file.

**Result:** Token efficiency improved, staying well below 80% threshold.

### Example 4: Contribution - Share Learning

**Trigger:** Discovered "heredoc fails with quotes, Write tool succeeds" pattern

**Intrinsic Goal Created:**
```yaml
drive: CONTRIBUTION
description: Share Bash heredoc gotcha pattern
trigger: Generalizable solution discovered
priority: 0.1 (contribution weight)
actions:
  - Document pattern in technical-gotchas.md
  - Add to public pattern repository
  - Include examples and workarounds
```

**Autonomous Execution:** Pattern documented for community benefit.

**Result:** Other developers/agents can learn from this discovery.

## Integration

**Kaizen Integration:**
```python
# During kaizen continuous learning cycle:
def kaizen_with_intrinsic_motivation():
    # Execute user-assigned work (80%)
    user_work_complete = execute_user_goals()

    # Detect intrinsic goals
    context = gather_session_context()
    intrinsic_goals = detect_intrinsic_goals(context)

    # Allocate 20% capacity to intrinsic work
    if intrinsic_goals and has_idle_time():
        execute_intrinsic_goals(intrinsic_goals, max_time_minutes=15)

    return {
        'user_work': user_work_complete,
        'intrinsic_goals_executed': len(intrinsic_goals)
    }
```

**Continuous Operation:**
```yaml
# Session structure with intrinsic motivation:
session_flow:
  - Execute user tasks (80% capacity)
  - Detect intrinsic motivation triggers
  - Execute intrinsic goals during idle time (20% capacity)
  - Log learnings from both sources
  - Update intelligence ratio

balance:
  user_directed: 80%
  intrinsic_driven: 20%
  total: 100%
```

## Version History

**v1.0.0** - Initial public release
- 4 intrinsic drives (curiosity, mastery, maintenance, contribution)
- 80/20 balance protocol between user and intrinsic goals
- Autonomous execution during idle time
