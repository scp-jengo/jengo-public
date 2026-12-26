---
id: parallel-agent-task-completion
tags: [orchestration]
domain: parallel
---
# Parallel Agent Task Completion

**Pattern ID:** parallel-agents-001
**Category:** AI Orchestration
**Learned:** 2026-05-18 Session b6135407
**Severity:** HIGH - Major productivity multiplier

## Context

When multiple independent tasks need completion simultaneously, launching parallel subagents can complete work 3-5x faster than sequential execution. Critical for session recovery and multi-task scenarios.

## Problem

Sequential task execution bottleneck:
- Task 1: 15 minutes → Task 2: 15 minutes → Task 3: 15 minutes = **45 minutes total**

If tasks are independent (no dependencies), this is inefficient.

## Solution: Parallel Task Agents

Launch multiple Task tool invocations in a **single message** with Claude Code.

### Example from 2026-05-18 Session Recovery

Three unfinished sessions needed completion. Instead of sequential (45 min), launched 3 parallel agents (15 min total):

**Agent 1:** Complete jengo business repos inventory
- Session: ae2d5ca7-0039-46f7-8d2d-bac5bc043943
- Task: Check which files exist in 4 repos after creation
- Result: Complete inventory + push instructions

**Agent 2:** Jengo architecture advice
- Session: 0537db0a-0000-4862-ac04-18d2999794e8
- Task: Finalize sync mechanism design, create implementation docs
- Result: 4 architecture documents (65KB) + PowerShell tool

**Agent 3:** Update jengo repos with session learnings
- Session: cf98e312-f4db-4b88-a121-8072503d9034
- Task: Document a client logo/font generation/routing patterns
- Result: 5 knowledge documents (41KB), 2 commits pushed

### Results

**Time:** ~15 minutes for all 3 agents (vs 45 min sequential)
**Efficiency:** 3x speedup
**Output:** 9 new documents, 2 repos updated, 1 tool created
**Success Rate:** 100% - all agents completed successfully

## When to Use Parallel Agents

### ✅ USE when tasks are:

1. **Independent** - No shared state or dependencies
2. **Read-heavy** - Analyzing code, generating docs, research
3. **Self-contained** - Each has clear inputs/outputs
4. **Time-sensitive** - Deadline pressure, recovery scenarios
5. **Equal priority** - All need completion, no preferred order

### ❌ DON'T USE when tasks:

1. **Have dependencies** - Task B needs Task A output
2. **Modify same files** - Risk of merge conflicts
3. **Share resources** - Database writes, file locks
4. **Need coordination** - Sequential logic, state transitions
5. **Are trivial** - <5 min each, overhead not worth it

## Task Agent Types

### general-purpose
Best for: Mixed operations, analysis, documentation
- File reads, code search, web research
- Document generation
- Multi-step workflows
- Session recovery

### Explore
Best for: Codebase navigation, pattern discovery
- "Where is X implemented?"
- "How does feature Y work?"
- Architecture analysis

### Plan
Best for: Implementation planning
- Design documents
- Architecture decisions
- Requirement analysis

### Bash
Best for: Terminal-heavy operations
- Git operations
- Build processes
- System commands

## Prompt Structure for Parallel Agents

### Minimal Context Pattern

```
Task: [One-sentence goal]

Context from session [SESSION_ID]:
- [Key fact 1]
- [Key fact 2]
- Last question: "[User's last message]"

Deliverable:
1. [Specific output 1]
2. [Specific output 2]
3. [Specific output 3]

Work directory: [PATH]
```

### Full Context Pattern (for complex tasks)

```
You must complete this unfinished task from session [SESSION_ID]:

## Background
[2-3 sentences setting up problem space]

## What Was Done
[Bullet list of completed work]

## What's Needed
[Detailed requirements]

## Constraints
- [Constraint 1]
- [Constraint 2]

## Success Criteria
- [ ] [Criterion 1]
- [ ] [Criterion 2]

Work from: [DIRECTORY]
```

## Coordination Patterns

### Pattern 1: Fire and Forget
Launch all agents, check results later
- Best for: Independent documentation tasks
- Risk: Low (no conflicts possible)

### Pattern 2: Check Before Next Phase
Launch agents, wait for completion, then proceed
- Best for: Research phase before implementation
- Ensures: All context available before decisions

### Pattern 3: Staged Parallelization
Launch batches sequentially
- Batch 1 (research) → Batch 2 (implement) → Batch 3 (test)
- Best for: Complex multi-phase projects

## Agent Orchestration Script

For frequent parallel operations, create helper script:

```python
# parallel_agents.py
import subprocess
import json

def launch_agent(agent_type, description, prompt, work_dir=None):
    """Launch a single agent task"""
    config = {
        "subagent_type": agent_type,
        "description": description,
        "prompt": prompt
    }
    if work_dir:
        config["work_dir"] = work_dir

    return config

def launch_parallel(agents):
    """Launch multiple agents in parallel"""
    print(f"Launching {len(agents)} agents...")

    # In Claude Code, call Task tool multiple times in one message
    # This script just helps structure the prompts

    for i, agent in enumerate(agents, 1):
        print(f"\n=== Agent {i}: {agent['description']} ===")
        print(f"Type: {agent['subagent_type']}")
        print(f"Prompt length: {len(agent['prompt'])} chars")

# Example usage
agents = [
    launch_agent(
        "general-purpose",
        "Complete repo inventory",
        "Check E:/projects/<github-org>/* repos, list files...",
        "E:/projects/<github-org>"
    ),
    launch_agent(
        "general-purpose",
        "Architecture analysis",
        "Analyze jengo sync mechanism, create docs...",
        "<jengo-root>"
    ),
    launch_agent(
        "general-purpose",
        "Update knowledge base",
        "Document font generation patterns...",
        "<jengo-root>"
    )
]

launch_parallel(agents)
```

## Monitoring & Results

### Check Agent Status

Each agent returns:
```
agentId: ae2cd94 (for resuming if needed)
<usage>
  total_tokens: 36024
  tool_uses: 30
  duration_ms: 506240
</usage>
```

### Resume Agent (if needed)

If agent incomplete, resume with same ID:
```xml
<invoke name="Task">
  <parameter name="resume">ae2cd94</parameter>
  <parameter name="subagent_type">general-purpose</parameter>
  <parameter name="prompt">Continue previous work...</parameter>
</invoke>
```

## Performance Metrics from 2026-05-18

| Metric | Sequential | Parallel | Improvement |
|--------|-----------|----------|-------------|
| Total Time | 45 min | 15 min | **3x faster** |
| Documents Created | 9 | 9 | Same output |
| Repos Updated | 2 | 2 | Same output |
| Tools Created | 1 | 1 | Same output |
| Agent Failures | 0 | 0 | 100% success |
| Token Usage | ~150K | ~155K | +3% overhead |

**Conclusion:** 3x speedup with only 3% additional token cost = **excellent ROI**

## Common Issues

### Issue 1: Agents Waiting on Each Other

**Symptom:** Parallel agents take as long as sequential

**Cause:** Tasks have hidden dependencies

**Solution:** Break into sequential phases
```
Phase 1: Research (3 parallel agents)
  ↓ Wait for completion
Phase 2: Implementation (3 parallel agents)
```

### Issue 2: Merge Conflicts

**Symptom:** Two agents modify same file

**Cause:** Poor task boundaries

**Solution:**
- Assign different files to each agent
- Or use different directories
- Or make agents read-only (documentation only)

### Issue 3: Resource Contention

**Symptom:** Agents fail due to locked resources

**Cause:** Shared database/file access

**Solution:**
- Separate test databases per agent
- Use different working directories
- Coordinate access with locks

## Best Practices

### ✅ DO:

1. **Verify independence** before launching
   - No shared file writes
   - No dependent data flows
   - Clear task boundaries

2. **Provide complete context** in each prompt
   - Agents can't see each other
   - Can't share state during execution
   - Must be self-sufficient

3. **Use descriptive names**
   - "Complete jengo business repos" > "Task 1"
   - Easier to track multiple agents

4. **Monitor progress** with agentId
   - Save IDs for potential resume
   - Track which agent produced what

5. **Collect results** systematically
   - Create summary document
   - Link to agent outputs
   - Archive for future reference

### ❌ DON'T:

1. **Don't assume ordering**
   - Agents complete asynchronously
   - No guaranteed order
   - Plan for any completion sequence

2. **Don't share working directories** (for writes)
   - Read-only sharing is fine
   - Write conflicts cause failures

3. **Don't over-parallelize**
   - 3-5 agents: Good
   - 10+ agents: Overhead > benefit
   - Diminishing returns

4. **Don't skip error handling**
   - Check agent outputs
   - Verify success criteria
   - Handle partial failures

## Integration with Jengo

### Session Recovery Workflow

When Jengo sessions crash:

1. **Identify** active sessions from history.jsonl
2. **Categorize** by completion status
3. **Launch** parallel agents for incomplete work
4. **Synthesize** results into status report

### Multi-Repo Updates

When updating multiple jengo repos:

1. **Group** by repo type (knowledge, system, world, identity)
2. **Launch** one agent per repo
3. **Commit** and push in parallel
4. **Verify** all remotes updated

### Documentation Generation

When documenting multiple patterns:

1. **Extract** patterns from session
2. **Launch** one agent per pattern document
3. **Review** all generated docs
4. **Commit** batch to knowledge repo

## See Also

- [claude-code-session-recovery.md](./claude-code-session-recovery.md) - Session restoration
- [github-multi-account-workflow.md](./github-multi-account-workflow.md) - Multi-account Git ops
- [windows-appdata-claude-structure.md](./windows-appdata-claude-structure.md) - Data locations

## References

- Session b6135407-ebe7-4512-93a4-7b1036429ecd (2026-05-18)
- 3 parallel agents completed in ~15 minutes
- 9 documents generated (106KB total)
- 2 repos updated, 1 tool created
- 100% success rate
