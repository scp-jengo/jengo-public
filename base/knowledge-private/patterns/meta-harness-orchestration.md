# Meta-Harness Orchestration Pattern

**Pattern Type:** Agent Architecture
**Created:** 2026-05-17
**Source:** Prospect Agentic Platform implementation
**Status:** Production-tested with proof-of-concept

## Problem

Complex agent workflows require:
1. **Context gathering** from multiple sources before execution
2. **User input mid-execution** (questions, clarifications, decisions)
3. **Main task execution** with full context
4. **Result formatting** and artifact preparation

Single-phase execution can't handle pause/resume for user input. Need orchestration layer above execution harness.

## Solution: 4-Phase Meta-Harness

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ META-HARNESS (Outer Orchestrator)                           │
│                                                              │
│  Phase 1: DATA COLLECTION                                   │
│  ┌──────────────────────────────────────────────┐           │
│  │ ImprovedAgentHarness                         │           │
│  │ - Call tools to gather context               │           │
│  │ - Trigger approvals if needed                │           │
│  │ - Output: List of questions                  │           │
│  └──────────────────────────────────────────────┘           │
│                                                              │
│  Phase 2: WAIT FOR ANSWERS                                  │
│  ┌──────────────────────────────────────────────┐           │
│  │ No harness - just polling database           │           │
│  │ - User answers questions via frontend        │           │
│  └──────────────────────────────────────────────┘           │
│                                                              │
│  Phase 3: EXECUTE INSTRUCTIONS                              │
│  ┌──────────────────────────────────────────────┐           │
│  │ ImprovedAgentHarness                         │           │
│  │ - Execute main task with full context        │           │
│  │ - Call tools to perform work                 │           │
│  │ - Trigger approvals if needed                │           │
│  │ - Output: Execution results                  │           │
│  └──────────────────────────────────────────────┘           │
│                                                              │
│  Phase 4: PREPARE ARTIFACTS                                 │
│  ┌──────────────────────────────────────────────┐           │
│  │ ImprovedAgentHarness                         │           │
│  │ - Format results                             │           │
│  │ - Create reports/documents                   │           │
│  │ - Trigger approvals for final output         │           │
│  │ - Output: Final artifacts                    │           │
│  └──────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

### Key Insight

**ImprovedAgentHarness is a reusable execution component instantiated with different instructions per phase.**

NOT duplicated. NOT copied. CALLED with phase-specific context.

This provides:
- ✅ Consistent tool-calling across all phases
- ✅ Consistent approval workflows across all phases
- ✅ Consistent error handling and retry logic
- ✅ Single component to maintain and test

### Phase Details

#### Phase 1: Data Collection
**Status:** `collecting_data`

```javascript
async executePhase1_DataCollection(runId, workItem, agentConfig, options) {
  const harness = new ImprovedAgentHarness(this.db);

  const dataCollectionTask = {
    instruction: `
      PHASE 1: DATA COLLECTION

      Analyze this work item: ${JSON.stringify(workItem)}

      Your task:
      1. Analyze the work item thoroughly
      2. Call any tools you need to gather context
      3. Identify information gaps
      4. Compile a list of questions for the user

      OUTPUT FORMAT: {analysis, context_gathered, questions: [...]}
    `
  };

  const result = await harness.execute(dataCollectionTask, agentConfig, {
    maxSteps: options.phase1MaxSteps || 10
  });

  return parsePhase1Result(result);
}
```

**Output:**
```javascript
{
  analysis: "Agent's analysis of the situation",
  context_gathered: { /* information collected */ },
  questions: [
    {
      question_text: "What is X?",
      context: "Why this information is needed",
      priority: 8  // 1-10 scale
    }
  ]
}
```

#### Phase 2: Wait for Answers
**Status:** `waiting_for_answers`

```javascript
async executePhase2_WaitForAnswers(runId, questions, options) {
  // Create question records in database
  for (const question of questions) {
    const questionId = uuidv4();
    this.db.prepare(`
      INSERT INTO questions (id, run_id, question_text, context, priority, status)
      VALUES (?, ?, ?, ?, ?, 'pending')
    `).run(questionId, runId, question.question_text, question.context, question.priority);
  }

  // Wait for all answers (polling with timeout)
  return await this.waitForAllAnswers(runId, options);
}
```

**No harness execution** - just database polling and frontend interaction.

Frontend flow:
1. User visits `/questions.html`
2. Sees pending questions sorted by priority
3. Clicks question → sees full context
4. Types answer and submits
5. Backend updates question record: `status = 'answered'`
6. Agent detects all questions answered → proceeds to Phase 3

#### Phase 3: Execute Instructions
**Status:** `executing_instructions`

```javascript
async executePhase3_ExecuteInstructions(runId, workItem, agentConfig, phase1Result, options) {
  const harness = new ImprovedAgentHarness(this.db);

  const executionTask = {
    instruction: `
      PHASE 3: EXECUTE INSTRUCTIONS

      Work Item: ${JSON.stringify(workItem)}

      Context from Data Collection:
      ${JSON.stringify(phase1Result.context_gathered)}

      User Answers:
      ${JSON.stringify(workItem.context.user_answers)}

      Your task: Perform the work described in the work item.
      Use all available tools and execute the complete workflow.
    `
  };

  const result = await harness.execute(executionTask, agentConfig, {
    maxSteps: options.phase3MaxSteps || 20
  });

  return result;
}
```

**Output:**
```javascript
{
  result: "What the agent accomplished",
  actions_performed: [...],
  status: "success" | "error",
  details: { /* execution details */ }
}
```

#### Phase 4: Prepare Artifacts
**Status:** `preparing_artifacts`

```javascript
async executePhase4_PrepareArtifacts(runId, workItem, agentConfig, phase3Result, options) {
  const harness = new ImprovedAgentHarness(this.db);

  const artifactTask = {
    instruction: `
      PHASE 4: PREPARE ARTIFACTS

      Execution Results: ${JSON.stringify(phase3Result)}

      Your task:
      1. Format the results in a user-friendly way
      2. Create any necessary reports or documents
      3. Ensure all artifacts are ready for delivery

      You can call tools to generate PDFs, send emails, etc.

      OUTPUT FORMAT: {formatted_result, artifacts: [...], summary}
    `
  };

  const result = await harness.execute(artifactTask, agentConfig, {
    maxSteps: options.phase4MaxSteps || 10
  });

  return parsePhase4Result(result);
}
```

**Output:**
```javascript
{
  formatted_result: "User-friendly summary of what was done",
  artifacts: [
    {
      type: "pdf_report",
      location: "path/to/report.pdf",
      description: "Executive summary report"
    },
    {
      type: "email_sent",
      recipients: ["user@example.com"],
      description: "Confirmation email sent"
    }
  ],
  summary: "One-line completion summary"
}
```

### Database Schema

```sql
-- Main execution records
CREATE TABLE runs (
  id TEXT PRIMARY KEY,
  agent_id TEXT NOT NULL,
  work_item_id TEXT NOT NULL,
  status TEXT,  -- collecting_data, waiting_for_answers, executing_instructions, preparing_artifacts, completed
  result TEXT,
  started_at TEXT,
  completed_at TEXT
);

-- Individual phase tracking
CREATE TABLE meta_phases (
  id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  phase_name TEXT NOT NULL,        -- data_collection, waiting_for_answers, executing_instructions, preparing_artifacts
  phase_number INTEGER NOT NULL,   -- 1, 2, 3, 4
  status TEXT DEFAULT 'pending',   -- pending, running, completed, failed
  sub_run_id TEXT,                 -- Links to improved harness run (for phases 1, 3, 4)
  started_at TEXT,
  completed_at TEXT,
  result TEXT,
  FOREIGN KEY (run_id) REFERENCES runs(id)
);

-- User questions and answers
CREATE TABLE questions (
  id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  question_text TEXT NOT NULL,
  context TEXT,                    -- Why this info is needed
  priority INTEGER DEFAULT 5,      -- 1-10 scale
  status TEXT DEFAULT 'pending',   -- pending, answered
  answer TEXT,
  answered_by TEXT,
  answered_at TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (run_id) REFERENCES runs(id)
);
```

## When to Use

### Use Meta-Harness When:
- ✅ Need to gather requirements from user first
- ✅ Complex workflow with distinct phases
- ✅ Want to prepare polished artifacts at the end
- ✅ Task requires user input mid-execution
- ✅ Workflow benefits from structured progression

### Use Standard Harness When:
- ✅ Task is straightforward
- ✅ No user input needed mid-execution
- ✅ Single execution context sufficient
- ✅ Simpler workflow without distinct phases

## Benefits

1. **Component Reuse:** Single harness implementation benefits all phases
2. **Consistent Capabilities:** Every phase has same tool-calling, approval, retry logic
3. **Clear Separation:** Orchestration logic separate from execution logic
4. **Flexibility:** Each phase can skip if not needed, have different configs
5. **User Engagement:** Natural pause point for interaction ensures complete context

## Implementation Example

```javascript
const MetaHarness = require('./meta-harness');

const metaHarness = new MetaHarness('./database.db');

// Create work item
const workItemId = createWorkItem({
  type: 'complex_invoice',
  priority: 8,
  context: { customer_id: 'CUST-123', amount: 5000.00 }
});

// Define agent configuration
const agentConfig = {
  id: 'meta-agent-001',
  name: 'Meta Agent',
  system_prompt: 'You are an expert at complex workflows',
  tools: ['read_file', 'write_file', 'send_email', 'generate_pdf']
};

// Execute all phases
const result = await metaHarness.execute(workItemId, agentConfig, {
  phase1MaxSteps: 10,   // Max steps for data collection
  phase3MaxSteps: 20,   // Max steps for execution
  phase4MaxSteps: 10,   // Max steps for artifact preparation
  pollInterval: 5000,   // How often to check for answers (ms)
  timeout: 1800000      // Max wait time for answers (30 min)
});

console.log(result);
// {
//   runId: '...',
//   status: 'completed',
//   phases: {
//     dataCollection: { analysis, context_gathered, questions },
//     waitForAnswers: { answers },
//     executeInstructions: { result, actions_performed },
//     prepareArtifacts: { formatted_result, artifacts, summary }
//   }
// }
```

## Related Patterns

- **ImprovedAgentHarness:** Single-phase execution engine used within meta-harness
- **Policy Engine:** ALLOW/DENY/REQUIRE_APPROVAL decisions per tool per agent
- **Approval Workflows:** Pause/resume mechanism for user approvals
- **State Management:** LangGraph checkpointing for workflow state

## References

- `E:\projects\approval-workflow-app\meta-harness.js` - Full implementation
- `E:\projects\approval-workflow-app\META-HARNESS-README.md` - Complete documentation
- `E:\projects\approval-workflow-app\INTEGRATION-GUIDE-META-HARNESS.md` - Integration guide
- `E:\projects\prospect\PLAN-VAN-AANPAK-DEFINITIEF.html` - Real-world usage in production plan

## Status

✅ **Production-tested** with proof-of-concept implementation
✅ **Documented** with full integration guide
✅ **Reusable** across multiple agent architectures
