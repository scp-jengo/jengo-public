---
name: skill-based-autonomous-execution
version: 1.0.0
weight: 2.0  # HIGH
status: pattern
incident: illustrative
---

# Skill-Based Autonomous Execution

**Explicit skill invocation in prompts ensures complete workflow execution**

## Problem

Initial autonomous orchestration implementation sent minimal prompts to Claude Code agents:

```
Implement ClickUp task: [task name]

[task description]

Task URL: https://...
```

**Result:** Tasks spawned agents but workflows were incomplete:
- Agents implemented features but didn't create PRs
- PRs created but tasks not moved to REVIEW status
- ClickUp comments missing PR links
- Incomplete workflow execution
- Zero workflow context for agents

**Inefficiency:**
- Manual intervention required to complete workflows
- Tasks stuck in TODO status despite work being done
- PRs orphaned without task linkage
- Defeats autonomous orchestration purpose

**Root Cause:** Vague prompts lack explicit workflow instructions. Agents don't know what constitutes "complete" execution.

## Solution: Skill-Based Prompt Construction

**Principle:** Explicit skill invocation with complete workflow steps ensures autonomous completion

```yaml
skill_based_prompts:
  todo_workflow:
    - Invoke: /implement-todo skill
    - Steps:
      1. Analyze task requirements and check if already implemented
      2. Allocate isolated worktree for safe development
      3. Implement the code changes
      4. Run tests and verify functionality
      5. Create pull request with detailed description
      6. Move task to REVIEW status in ClickUp

  review_workflow:
    - Invoke: code review workflow
    - Steps:
      1. Find linked PR from ClickUp comments
      2. Review code quality, security, correctness
      3. Check tests passing
      4. Post review feedback to GitHub
      5. Approve or request changes
      6. Update ClickUp task with verdict

  backlog_workflow:
    - Invoke: /clickup-refinement skill
    - Steps:
      1. Analyze codebase (50+ files)
      2. Generate EXACT specifications (no placeholders)
      3. Structured description (Frontend, Backend, Testing, Acceptance)
      4. Move to REFINED status
```

## Implementation

### 1. Skill-Based Prompt Builder

Three specialized prompt builders for different workflow stages:

```csharp
public class AgentCoordinator
{
    /// <summary>
    /// Build prompt for TODO tasks with /implement-todo skill
    /// </summary>
    private static string BuildTodoTaskPrompt(WorkItem work)
    {
        return $@"You are running in AUTONOMOUS ORCHESTRATION MODE.

A ClickUp task in TODO status requires implementation.

TASK DETAILS:
Task ID: {work.Id}
Task URL: {work.Url}
Description: {work.Description}

YOUR MISSION:
Use the /implement-todo skill to execute the complete workflow:
1. Analyze task requirements and check if already implemented
2. Allocate isolated worktree for safe development
3. Implement the code changes
4. Run tests and verify functionality
5. Create pull request with detailed description
6. Move task to REVIEW status in ClickUp

CRITICAL REQUIREMENTS:
- Use /implement-todo skill (NOT manual implementation)
- Task MUST be moved to REVIEW when PR is created
- Post PR link as ClickUp comment
- Verify all changes before creating PR

Execute the /implement-todo skill now with the task URL: {work.Url}";
    }

    /// <summary>
    /// Build prompt for REVIEW tasks with code review workflow
    /// </summary>
    private static string BuildReviewTaskPrompt(WorkItem work)
    {
        return $@"You are running in AUTONOMOUS ORCHESTRATION MODE.

A ClickUp task in REVIEW status requires code review.

TASK DETAILS:
Task ID: {work.Id}
Task URL: {work.Url}
Description: {work.Description}

YOUR MISSION:
Execute the code review workflow:
1. Find the linked PR from ClickUp comments
2. Review code quality (architecture, patterns, readability)
3. Review security (input validation, authentication, authorization)
4. Review correctness (logic, edge cases, error handling)
5. Check tests passing (unit, integration, E2E)
6. Post review feedback to GitHub
7. Approve (LGTM) or request changes
8. Update ClickUp task with verdict

CRITICAL REQUIREMENTS:
- Find PR URL from ClickUp task comments
- Review MUST address: quality, security, correctness, tests
- Post review to GitHub PR (not just ClickUp)
- Update ClickUp with verdict and next steps

Execute the code review workflow now for task: {work.Url}";
    }

    /// <summary>
    /// Build prompt for BACKLOG tasks with /clickup-refinement skill
    /// </summary>
    private static string BuildBacklogTaskPrompt(WorkItem work)
    {
        return $@"You are running in AUTONOMOUS ORCHESTRATION MODE.

A ClickUp task in BACKLOG status requires refinement.

TASK DETAILS:
Task ID: {work.Id}
Task URL: {work.Url}
Description: {work.Description}

YOUR MISSION:
Use the /clickup-refinement skill to execute the complete workflow:
1. Analyze codebase (minimum 50+ files)
2. Generate EXACT specifications (component paths, API endpoints, test steps)
3. Create structured description (Frontend, Backend, Testing, Acceptance)
4. NO placeholders allowed (""TO BE DETERMINED"" = violation)
5. Move to REFINED status when complete

CRITICAL REQUIREMENTS:
- Use /clickup-refinement skill (NOT manual refinement)
- Analyze codebase BEFORE writing specs
- Keep compact (1500-2500 chars)
- NO placeholders EVER
- Move to ""refined"" OR ""needs input"" (NEVER leave in backlog)

Execute the /clickup-refinement skill now with the task URL: {work.Url}";
    }
}
```

### 2. Claude Code CLI Integration

**Correct syntax for non-interactive execution:**

```csharp
public class ClaudeCodeExecutor
{
    /// <summary>
    /// Execute Claude Code with skill-based prompt
    /// </summary>
    public async Task<ExecutionResult> ExecuteSkillPrompt(string prompt)
    {
        // CORRECT: --print + positional argument
        // SECURITY: --dangerously-skip-permissions disables permission prompts. Use it only in a
        // sandboxed, disposable environment with no access to production data or credentials.
        // SECURITY: --dangerously-skip-permissions disables permission prompts. Use it only in a
        // sandboxed, disposable environment with no access to production data or credentials.
        var processInfo = new ProcessStartInfo
        {
            FileName = "claude",
            Arguments = $"--dangerously-skip-permissions --model sonnet --print \"{EscapePrompt(prompt)}\"",
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };

        using var process = Process.Start(processInfo);

        var stdout = await process.StandardOutput.ReadToEndAsync();
        var stderr = await process.StandardError.ReadToEndAsync();

        await process.WaitForExitAsync();

        return new ExecutionResult
        {
            ExitCode = process.ExitCode,
            Output = stdout,
            Error = stderr,
            Success = process.ExitCode == 0
        };
    }

    /// <summary>
    /// Escape prompt for shell execution
    /// </summary>
    private string EscapePrompt(string prompt)
    {
        return prompt.Replace("\"", "\\\"");
    }
}
```

**Key learnings:**
- Use `--print` (or `-p`) for non-interactive mode
- Prompt is a **positional argument**, NOT a flag
- `--prompt` flag does NOT exist (causes failures)
- Exit code 0 = success, 1 = failure

### 3. Complete Workflow Orchestration

**End-to-end autonomous development lifecycle:**

```
BACKLOG task created/detected
    ↓ (max 30s delay OR 10min stale check)
ClickUpMonitor detects → WorkQueue.Enqueue
    ↓
AgentCoordinator spawns with BACKLOG prompt
    ↓
Claude executes /clickup-refinement skill
    ↓
Task refined → Moved to TODO
    ↓ (max 30s delay)
ClickUpMonitor detects TODO → WorkQueue.Enqueue
    ↓
AgentCoordinator spawns with TODO prompt
    ↓
Claude executes /implement-todo skill
    ↓
Code implemented → PR created → Task moved to REVIEW
    ↓ (max 30s delay)
ClickUpMonitor detects REVIEW → WorkQueue.Enqueue
    ↓
AgentCoordinator spawns with REVIEW prompt
    ↓
Claude executes code review
    ↓
Review posted → Task approved or feedback given
    ↓
Ready for merge (human final approval)
```

## Behavioral Tests

**Test 1: TODO Workflow Completion**
```yaml
scenario: Task in TODO status with complete requirements
expected_behavior: |
  AgentCoordinator.BuildTodoTaskPrompt() returns:
  - Explicit /implement-todo skill invocation
  - 6-step complete workflow
  - CRITICAL REQUIREMENTS section
  - Task MUST be moved to REVIEW when PR is created
verification: |
  prompt = AgentCoordinator.BuildTodoTaskPrompt(work)
  assert prompt.contains("/implement-todo skill")
  assert prompt.contains("Move task to REVIEW status")
  assert prompt.contains("Post PR link as ClickUp comment")
failure_mode: Vague prompts → incomplete workflow → manual intervention required
```

**Test 2: Skill Invocation Ensures Status Transition**
```yaml
scenario: Agent executes /implement-todo skill for task
expected_behavior: |
  After PR creation:
  - ClickUp task status = REVIEW
  - ClickUp task has comment with PR link
  - GitHub PR exists and is linked
verification: |
  # Before
  task_status = "todo"

  # Execute
  AgentCoordinator.SpawnAgent(work, BuildTodoTaskPrompt(work))

  # After (when agent completes)
  task_status = ClickUp.GetTaskStatus(work.Id)
  assert task_status == "review"

  comments = ClickUp.GetTaskComments(work.Id)
  assert any(c.text.contains("github.com") for c in comments)
failure_mode: Task stuck in TODO despite work complete
```

**Test 3: Code Review Workflow Finds PR**
```yaml
scenario: Task in REVIEW status with PR link in comments
expected_behavior: |
  AgentCoordinator.BuildReviewTaskPrompt() returns:
  - Explicit instruction: "Find the linked PR from ClickUp comments"
  - 8-step code review workflow
  - Review MUST address: quality, security, correctness, tests
  - Post review to GitHub PR (not just ClickUp)
verification: |
  prompt = AgentCoordinator.BuildReviewTaskPrompt(work)
  assert prompt.contains("Find the linked PR from ClickUp comments")
  assert prompt.contains("Post review to GitHub PR")
  assert prompt.contains("quality, security, correctness, tests")
failure_mode: Agent doesn't know where to find PR, reviews incomplete
```

## Examples

### Example 1: Before (Vague Prompt)

**Prompt sent to agent:**
```
Implement ClickUp task: Add payment gateway

Implement Stripe payment integration for the application.

Task URL: https://app.clickup.com/t/TASK_001
```

**Result:**
- Agent implemented Stripe integration ✓
- Agent created files and committed changes ✓
- Agent DID NOT create PR ✗
- Agent DID NOT move task to REVIEW ✗
- Agent DID NOT post PR link to ClickUp ✗
- **Task stuck in TODO status despite work complete**

### Example 2: After (Skill-Based Prompt)

**Prompt sent to agent:**
```
You are running in AUTONOMOUS ORCHESTRATION MODE.

A ClickUp task in TODO status requires implementation.

TASK DETAILS:
Task ID: TASK_001
Task URL: https://app.clickup.com/t/TASK_001
Description: Implement Stripe payment integration for the application.

YOUR MISSION:
Use the /implement-todo skill to execute the complete workflow:
1. Analyze task requirements and check if already implemented
2. Allocate isolated worktree for safe development
3. Implement the code changes
4. Run tests and verify functionality
5. Create pull request with detailed description
6. Move task to REVIEW status in ClickUp

CRITICAL REQUIREMENTS:
- Use /implement-todo skill (NOT manual implementation)
- Task MUST be moved to REVIEW when PR is created
- Post PR link as ClickUp comment
- Verify all changes before creating PR

Execute the /implement-todo skill now with the task URL: https://app.clickup.com/t/TASK_001
```

**Result:**
- Agent implemented Stripe integration ✓
- Agent created files and committed changes ✓
- Agent created PR with detailed description ✓
- Agent moved task to REVIEW status ✓
- Agent posted PR link to ClickUp ✓
- **100% workflow completion**

## Integration

**When to Use Skill-Based Prompts:**

```yaml
# Use skill-based prompts when:
use_cases:
  - Autonomous agent orchestration
  - Task workflow automation
  - Multi-stage development lifecycle
  - Need guaranteed workflow completion
  - Spawning Claude Code processes

# Don't use when:
avoid_cases:
  - Interactive user sessions (user drives workflow)
  - Single-step tasks (no workflow to complete)
  - Manual development (human manages workflow)
```

**Prompt Template Selection:**

```yaml
prompt_templates:
  backlog_status:
    skill: /clickup-refinement
    workflow: Analyze → Specify → Refine → Move to REFINED

  todo_status:
    skill: /implement-todo
    workflow: Verify → Allocate → Code → Test → PR → Move to REVIEW

  review_status:
    skill: code-review
    workflow: Find PR → Review → Feedback → Verdict → Update task
```

**Success Criteria:**

```yaml
# Skill-based execution is successful when:
success_criteria:
  - Exit code 0 from Claude Code process
  - Task status advanced (backlog→refined, todo→review, review→testing)
  - PR created and linked (for TODO tasks)
  - Review posted to GitHub (for REVIEW tasks)
  - ClickUp task updated with progress
  - Zero manual intervention required
```

## Version History

**v1.0.0** - Initial public release
- Skill-based autonomous execution pattern
- Three prompt templates: TODO, REVIEW, BACKLOG
- Claude Code CLI integration (--print + positional argument)
- Complete workflow orchestration
- Key innovation: explicit skill invocation ensures workflow completion
- Behavioral change: vague prompts replaced with skill-based workflow instructions
- Status: reference pattern
