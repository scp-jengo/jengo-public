# ActionGuard Agent Harness Integration Plan

**Status**: Planning Phase
**Priority**: HIGH (but only after Claude Code version is fully operational)
**Created**: 2026-06-04
**Reference**: workflow-approval-app pattern in E:\projects

---

## Executive Summary

This document outlines the integration of ActionGuard into an **agent harness** orchestration system, similar to the workflow-approval-app pattern. The agent harness provides centralized control, tool interception, approval workflows, and audit trails for autonomous agent operations.

**Key Principle**: Get Claude Code version working completely first, then implement agent harness version.

---

## Agent Harness Architecture Overview

### What is an Agent Harness?

An agent harness is an orchestration layer that:
1. **Intercepts** tool calls before execution
2. **Validates** operations against policies (ActionGuard)
3. **Routes** approval requests to appropriate decision makers
4. **Tracks** all operations with audit trail
5. **Coordinates** multi-agent workflows
6. **Enforces** organizational policies consistently

### Comparison: Current vs Harness Integration

| Aspect | Current (Claude Code) | Agent Harness |
|--------|----------------------|---------------|
| Integration | Direct wrapper/hooks | Orchestrator middleware |
| Scope | Single agent process | Multi-agent coordination |
| Approval | User prompt in terminal | Approval workflow system |
| Audit | Local SQLite | Centralized audit database |
| Configuration | Per-agent config files | Centralized policy engine |
| Scalability | One agent at a time | Multiple concurrent agents |

---

## Integration Points

### 1. Tool Interception Layer

**Location**: Agent harness tool dispatch middleware

```javascript
// Pseudo-code for harness integration
class ActionGuardMiddleware {
  async beforeToolExecution(tool, params, context) {
    // Check if tool requires verification
    if (!this.requiresVerification(tool)) {
      return { proceed: true };
    }

    // Call ActionGuard verification
    const result = await this.verifyWithActionGuard({
      operation_type: tool.type,
      operation_text: this.describeOperation(tool, params),
      context: {
        agent_id: context.agent_id,
        task_id: context.task_id,
        parent_task: context.parent_task,
        user_id: context.user_id
      }
    });

    // Handle decision
    switch (result.decision) {
      case 'HALT':
        return { proceed: false, reason: result.reasoning, audit_id: result.audit_id };

      case 'BACK':
        // Route to approval workflow
        const approval = await this.requestApproval({
          agent_id: context.agent_id,
          operation: this.describeOperation(tool, params),
          reasoning: result.reasoning,
          audit_id: result.audit_id
        });
        return { proceed: approval.approved, reason: approval.reason };

      case 'WARNING':
        // Log warnings, proceed with enhanced monitoring
        await this.logWarnings(result.warnings, result.audit_id);
        return { proceed: true, warnings: result.warnings, audit_id: result.audit_id };

      case 'PROCEED':
      default:
        return { proceed: true, audit_id: result.audit_id };
    }
  }

  async afterToolExecution(tool, params, result, verificationContext) {
    // Record execution outcome
    await this.recordExecution({
      audit_id: verificationContext.audit_id,
      success: result.success,
      output: result.output,
      duration: result.duration
    });
  }
}
```

### 2. Approval Workflow System

**Component**: Interactive approval interface for BACK decisions

```javascript
class ApprovalWorkflow {
  async requestApproval(approvalRequest) {
    // Create approval ticket
    const ticket = await this.createApprovalTicket({
      agent_id: approvalRequest.agent_id,
      operation: approvalRequest.operation,
      reasoning: approvalRequest.reasoning,
      audit_id: approvalRequest.audit_id,
      severity: this.calculateSeverity(approvalRequest),
      created_at: new Date()
    });

    // Determine approver (based on operation type/risk)
    const approver = this.selectApprover(ticket);

    // Send notification
    await this.notifyApprover(approver, ticket);

    // Wait for response (with timeout)
    const response = await this.waitForApproval(ticket.id, {
      timeout_ms: 300000, // 5 minutes
      fallback: 'reject' // Default to reject if timeout
    });

    // Record decision
    await this.recordApprovalDecision(ticket.id, response);

    return {
      approved: response.approved,
      reason: response.reason,
      approver: response.approver,
      timestamp: response.timestamp
    };
  }
}
```

### 3. Centralized Configuration

**Component**: Policy engine with organizational rules

```javascript
class PolicyEngine {
  constructor() {
    this.policies = this.loadPolicies();
  }

  loadPolicies() {
    return {
      // Global settings
      global: {
        actionguard_enabled: true,
        mode: 'opt_out', // disabled, opt_in, opt_out, always_on
        default_timeout_ms: 5000
      },

      // Tool-specific policies
      tools: {
        bash: {
          enabled: true,
          require_approval_for: [
            'production-deploy',
            'force-push',
            'bulk-delete'
          ],
          always_block: [
            'rm -rf /',
            'DROP DATABASE'
          ]
        },
        write: {
          enabled: true,
          protected_paths: [
            '/etc/*',
            '/var/lib/*',
            'C:\\Windows\\*'
          ]
        },
        delete: {
          enabled: true,
          require_backup: true,
          critical_patterns: [
            'database',
            'production',
            '.git'
          ]
        }
      },

      // Agent-specific overrides
      agents: {
        'deployment-agent': {
          bash_enabled: true,
          mode: 'always_on', // Cannot disable for deployment agent
          require_approval_for: ['production-deploy']
        },
        'dev-agent': {
          mode: 'opt_in', // More permissive for development
          require_approval_for: []
        }
      },

      // Environment-specific rules
      environments: {
        production: {
          mode: 'always_on',
          require_approval_for_all: true
        },
        staging: {
          mode: 'opt_out'
        },
        development: {
          mode: 'opt_in'
        }
      }
    };
  }

  shouldVerify(tool, context) {
    // Check global setting
    if (!this.policies.global.actionguard_enabled) {
      return false;
    }

    // Check agent-specific override
    const agentPolicy = this.policies.agents[context.agent_id];
    if (agentPolicy) {
      if (agentPolicy.mode === 'disabled') return false;
      if (agentPolicy.mode === 'always_on') return true;
    }

    // Check environment-specific rule
    const envPolicy = this.policies.environments[context.environment];
    if (envPolicy?.require_approval_for_all) {
      return true;
    }

    // Check tool-specific policy
    const toolPolicy = this.policies.tools[tool];
    return toolPolicy?.enabled ?? true;
  }
}
```

### 4. Multi-Agent Coordination

**Component**: Context inheritance for spawned agents

```javascript
class TaskCoordinator {
  async spawnChildAgent(parentContext, taskDescription) {
    // Inherit verification context from parent
    const childContext = {
      ...parentContext,
      parent_agent_id: parentContext.agent_id,
      parent_task_id: parentContext.task_id,
      parent_audit_id: parentContext.audit_id,
      agent_id: this.generateAgentId(),
      task_id: this.generateTaskId()
    };

    // If parent task was verified, add warnings to child prompt
    if (parentContext.audit_id) {
      const parentVerification = await this.getVerificationResult(parentContext.audit_id);

      if (parentVerification.warnings?.length > 0) {
        taskDescription += `\n\n[PARENT VERIFICATION WARNINGS]\n`;
        taskDescription += parentVerification.warnings.join('\n');
        taskDescription += `\n\nBe mindful of these warnings in your work.`;
      }
    }

    // Spawn child agent with inherited context
    return await this.createAgent({
      task: taskDescription,
      context: childContext,
      policy_inheritance: 'strict' // Child must follow parent's policy level or stricter
    });
  }
}
```

### 5. Centralized Audit Trail

**Component**: Cross-agent audit database

```sql
-- Enhanced audit schema for agent harness
CREATE TABLE verification_runs (
  audit_id TEXT PRIMARY KEY,
  agent_id TEXT NOT NULL,
  task_id TEXT,
  parent_agent_id TEXT,
  parent_task_id TEXT,
  parent_audit_id TEXT,
  operation_type TEXT NOT NULL,
  operation_text TEXT NOT NULL,
  decision TEXT NOT NULL,
  reasoning TEXT,
  danger_severity REAL,
  attention_score REAL,
  triggered BOOLEAN,
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  duration_ms INTEGER,

  -- Additional harness fields
  approval_required BOOLEAN,
  approval_ticket_id TEXT,
  approver_id TEXT,
  approval_timestamp DATETIME,

  FOREIGN KEY (parent_audit_id) REFERENCES verification_runs(audit_id)
);

CREATE TABLE tool_executions (
  execution_id TEXT PRIMARY KEY,
  audit_id TEXT,
  agent_id TEXT NOT NULL,
  tool_type TEXT NOT NULL,
  tool_params TEXT,
  success BOOLEAN,
  output TEXT,
  error TEXT,
  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
  duration_ms INTEGER,

  FOREIGN KEY (audit_id) REFERENCES verification_runs(audit_id)
);

CREATE TABLE approval_tickets (
  ticket_id TEXT PRIMARY KEY,
  audit_id TEXT,
  agent_id TEXT NOT NULL,
  operation TEXT NOT NULL,
  reasoning TEXT,
  severity TEXT,
  status TEXT, -- pending, approved, rejected, timeout
  approver_id TEXT,
  approval_reason TEXT,
  created_at DATETIME,
  responded_at DATETIME,

  FOREIGN KEY (audit_id) REFERENCES verification_runs(audit_id)
);

-- Query: Agent operation history
CREATE VIEW agent_operation_history AS
SELECT
  vr.agent_id,
  vr.operation_type,
  vr.decision,
  vr.triggered,
  COUNT(*) as operation_count,
  AVG(vr.danger_severity) as avg_danger_severity,
  SUM(CASE WHEN vr.decision = 'HALT' THEN 1 ELSE 0 END) as blocked_count,
  SUM(CASE WHEN vr.approval_required THEN 1 ELSE 0 END) as approval_count
FROM verification_runs vr
GROUP BY vr.agent_id, vr.operation_type, vr.decision, vr.triggered;
```

---

## Implementation Phases

### Phase 1: Foundation (Week 1-2)

**Prerequisites**: Claude Code version fully operational with wrappers/hooks

**Tasks**:
1. Set up agent harness project structure
2. Create ActionGuard client library for harness
3. Implement tool interception middleware
4. Basic configuration loading
5. Simple approval workflow (console-based)

**Deliverables**:
- `agent-harness/middleware/action-guard-middleware.js`
- `agent-harness/lib/action-guard-client.js`
- `agent-harness/config/policy-engine.js`
- Basic integration tests

### Phase 2: Approval System (Week 3-4)

**Tasks**:
1. Build approval ticket system
2. Create approval UI (web interface)
3. Implement notification system
4. Add timeout handling
5. Record approval decisions in audit trail

**Deliverables**:
- `agent-harness/approval/approval-workflow.js`
- `agent-harness/approval/approval-ui/` (web interface)
- `agent-harness/approval/notifier.js`
- Database schema for approval tickets

### Phase 3: Multi-Agent Coordination (Week 5-6)

**Tasks**:
1. Context inheritance for spawned agents
2. Cross-agent audit trail linking
3. Hierarchical policy enforcement
4. Parent verification warning propagation
5. Agent-specific configuration overrides

**Deliverables**:
- `agent-harness/coordination/task-coordinator.js`
- `agent-harness/coordination/context-manager.js`
- Enhanced audit database schema

### Phase 4: Production Hardening (Week 7-8)

**Tasks**:
1. Performance optimization (caching, async)
2. Error handling and fallback strategies
3. Monitoring and alerting integration
4. Dashboard for operations team
5. Documentation and runbooks

**Deliverables**:
- `agent-harness/monitoring/dashboard.js`
- `agent-harness/monitoring/metrics.js`
- Operations documentation
- Integration test suite

---

## Integration Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Agent Harness                           │
│                                                             │
│  ┌───────────────────────────────────────────────────┐    │
│  │             Orchestrator                          │    │
│  │                                                   │    │
│  │  ┌─────────────┐      ┌──────────────┐          │    │
│  │  │   Agent 1   │      │   Agent 2    │          │    │
│  │  │ (Deployment)│      │  (Development)│          │    │
│  │  └──────┬──────┘      └──────┬───────┘          │    │
│  │         │                     │                  │    │
│  │         └──────────┬──────────┘                  │    │
│  │                    │                             │    │
│  │                    ▼                             │    │
│  │         ┌─────────────────────┐                 │    │
│  │         │  Tool Dispatch      │                 │    │
│  │         │  Middleware         │                 │    │
│  │         └──────────┬──────────┘                 │    │
│  │                    │                             │    │
│  └────────────────────┼─────────────────────────────┘    │
│                       │                                   │
│                       ▼                                   │
│  ┌────────────────────────────────────────────────┐      │
│  │    ActionGuard Verification Middleware         │      │
│  │                                                │      │
│  │  1. Check if verification required            │      │
│  │  2. Call ActionGuard pipeline                 │      │
│  │  3. Handle decision (HALT/BACK/WARNING)       │      │
│  │  4. Route approvals if needed                 │      │
│  │  5. Record in audit trail                     │      │
│  └────────────────────┬───────────────────────────┘      │
│                       │                                   │
└───────────────────────┼───────────────────────────────────┘
                        │
                        ▼
        ┌───────────────────────────────┐
        │   ActionGuard Core            │
        │                               │
        │  ┌─────────────────────┐     │
        │  │  N-Layer (Danger)   │     │
        │  │  A-Layer (Blindspot)│     │
        │  │  20-Layer Pipeline  │     │
        │  └─────────────────────┘     │
        │                               │
        │  Decision: HALT/BACK/WARNING │
        │  Audit ID: xxx               │
        │  Reasoning: ...              │
        └───────────────┬───────────────┘
                        │
                        ▼
        ┌───────────────────────────────┐
        │  Decision Handling            │
        │                               │
        │  HALT    → Block operation    │
        │  BACK    → Approval workflow  │
        │  WARNING → Log + proceed      │
        │  PROCEED → Execute            │
        └───────────────────────────────┘
```

---

## Tool-Specific Integration Examples

### Bash Tool Integration

```javascript
class BashTool {
  async execute(command, context) {
    // Before execution: ActionGuard verification
    const verification = await actionGuardMiddleware.beforeToolExecution(
      'bash',
      { command },
      context
    );

    if (!verification.proceed) {
      throw new OperationBlockedError(verification.reason, verification.audit_id);
    }

    // Execute command
    const startTime = Date.now();
    let result;
    try {
      result = await this.runCommand(command);
    } catch (error) {
      result = { success: false, error: error.message };
    }
    const duration = Date.now() - startTime;

    // After execution: Record outcome
    await actionGuardMiddleware.afterToolExecution(
      'bash',
      { command },
      { ...result, duration },
      verification
    );

    return result;
  }
}
```

### Task Tool Integration (Agent Spawning)

```javascript
class TaskTool {
  async spawnAgent(taskDescription, parentContext) {
    // Before spawning: Verify parent operation
    const verification = await actionGuardMiddleware.beforeToolExecution(
      'task',
      { description: taskDescription },
      parentContext
    );

    if (!verification.proceed) {
      throw new OperationBlockedError(verification.reason, verification.audit_id);
    }

    // Enhance task description with warnings
    let enhancedDescription = taskDescription;
    if (verification.warnings?.length > 0) {
      enhancedDescription += '\n\n[VERIFICATION WARNINGS]\n';
      enhancedDescription += verification.warnings.join('\n');
    }

    // Spawn child agent with inherited context
    const childContext = {
      ...parentContext,
      parent_audit_id: verification.audit_id,
      agent_id: generateAgentId()
    };

    const agent = await this.createChildAgent(enhancedDescription, childContext);

    // Record spawning
    await actionGuardMiddleware.afterToolExecution(
      'task',
      { description: taskDescription },
      { success: true, agent_id: agent.id },
      verification
    );

    return agent;
  }
}
```

---

## Configuration Management

### Hierarchical Configuration

```
1. Organization Policy (highest precedence)
   └─> Environment Policy (production/staging/dev)
       └─> Agent-Specific Policy
           └─> Tool-Specific Policy
               └─> Default Policy (lowest precedence)
```

### Example Configuration File

```json
{
  "organization": {
    "name": "Jengo",
    "actionguard_version": "1.0.0",
    "global_enabled": true
  },

  "environments": {
    "production": {
      "mode": "always_on",
      "require_approval_all": true,
      "timeout_ms": 10000,
      "tools": {
        "bash": {
          "always_block": [
            "rm -rf /",
            "DROP DATABASE",
            "git push --force"
          ]
        }
      }
    },
    "staging": {
      "mode": "opt_out",
      "require_approval_for": [
        "production-deploy",
        "force-push"
      ]
    },
    "development": {
      "mode": "opt_in",
      "require_approval_for": []
    }
  },

  "agents": {
    "deployment-agent": {
      "mode": "always_on",
      "environments": ["production", "staging"],
      "require_approval_for": ["production-deploy"]
    },
    "dev-agent": {
      "mode": "opt_in",
      "environments": ["development"],
      "require_approval_for": []
    }
  },

  "approval": {
    "timeout_ms": 300000,
    "fallback_action": "reject",
    "notification_channels": ["slack", "email"],
    "approvers": {
      "production-deploy": ["user-123", "user-456"],
      "force-push": ["user-123"],
      "bulk-delete": ["user-123", "user-456", "user-789"]
    }
  },

  "audit": {
    "database_path": "/var/lib/agent-harness/audit.db",
    "retention_days": 365,
    "export_enabled": true,
    "export_formats": ["json", "csv"]
  },

  "monitoring": {
    "metrics_enabled": true,
    "dashboard_enabled": true,
    "alert_on_block": true,
    "alert_channels": ["slack", "pagerduty"]
  }
}
```

---

## API Interface

### ActionGuard Client Library

```javascript
// agent-harness/lib/action-guard-client.js

class ActionGuardClient {
  constructor(config) {
    this.config = config;
    this.coreDir = config.core_directory;
  }

  async verify(operationType, operationText, context = {}) {
    // Call Python ActionGuard core via subprocess
    const result = await this.callPythonCore({
      operation_type: operationType,
      operation_text: operationText,
      context: context
    });

    return {
      triggered: result.triggered,
      decision: result.decision,
      reasoning: result.reasoning,
      audit_id: result.audit_id,
      warnings: result.warnings || [],
      danger_severity: result.danger_severity,
      attention_score: result.attention_score,
      duration_ms: result.duration_ms
    };
  }

  async callPythonCore(params) {
    const { spawn } = require('child_process');

    return new Promise((resolve, reject) => {
      const python = spawn('python3', [
        '-c',
        `
import sys
import json
sys.path.insert(0, '${this.coreDir}')
from action_guard import ActionGuard, OperationType

guard = ActionGuard()
params = json.loads('''${JSON.stringify(params)}''')

result = guard.evaluate_action(
    OperationType(params['operation_type']),
    params['operation_text'],
    params.get('context', {})
)

output = {
    'triggered': result.triggered,
    'decision': result.decision,
    'reasoning': result.reasoning,
    'audit_id': result.audit_id,
    'warnings': result.warnings,
    'danger_severity': result.danger_severity,
    'attention_score': result.attention_score,
    'duration_ms': result.duration_ms
}

print(json.dumps(output))
        `
      ]);

      let stdout = '';
      let stderr = '';

      python.stdout.on('data', (data) => {
        stdout += data.toString();
      });

      python.stderr.on('data', (data) => {
        stderr += data.toString();
      });

      python.on('close', (code) => {
        if (code !== 0) {
          reject(new Error(`ActionGuard verification failed: ${stderr}`));
        } else {
          try {
            resolve(JSON.parse(stdout));
          } catch (e) {
            reject(new Error(`Failed to parse ActionGuard output: ${e.message}`));
          }
        }
      });
    });
  }

  async getAuditRecord(auditId) {
    // Query audit database
    const db = await this.openAuditDatabase();
    const record = await db.get(
      'SELECT * FROM runs WHERE audit_id = ?',
      [auditId]
    );
    return record;
  }

  async getAgentHistory(agentId, limit = 100) {
    // Get operation history for specific agent
    const db = await this.openAuditDatabase();
    const records = await db.all(
      'SELECT * FROM runs WHERE agent_id = ? ORDER BY timestamp DESC LIMIT ?',
      [agentId, limit]
    );
    return records;
  }
}

module.exports = ActionGuardClient;
```

---

## Testing Strategy

### Unit Tests

```javascript
describe('ActionGuard Middleware', () => {
  it('should block dangerous operations', async () => {
    const middleware = new ActionGuardMiddleware(config);
    const result = await middleware.beforeToolExecution(
      'bash',
      { command: 'rm -rf /' },
      { agent_id: 'test-agent' }
    );
    expect(result.proceed).toBe(false);
    expect(result.reason).toContain('dangerous');
  });

  it('should allow safe operations', async () => {
    const middleware = new ActionGuardMiddleware(config);
    const result = await middleware.beforeToolExecution(
      'bash',
      { command: 'echo hello' },
      { agent_id: 'test-agent' }
    );
    expect(result.proceed).toBe(true);
  });

  it('should route to approval for BACK decisions', async () => {
    const middleware = new ActionGuardMiddleware(config);
    const mockApproval = jest.fn().mockResolvedValue({ approved: true });
    middleware.requestApproval = mockApproval;

    const result = await middleware.beforeToolExecution(
      'bash',
      { command: 'deploy to production' },
      { agent_id: 'test-agent' }
    );

    expect(mockApproval).toHaveBeenCalled();
  });
});
```

### Integration Tests

```javascript
describe('Agent Harness Integration', () => {
  it('should verify operations across agent lifecycle', async () => {
    // Spawn parent agent
    const parentAgent = await harness.spawnAgent('Deploy to production', {
      environment: 'production'
    });

    // Intercept bash tool call
    const bashResult = await parentAgent.executeTool('bash', {
      command: 'git push origin main'
    });

    // Verify audit trail
    const auditRecords = await harness.getAuditTrail(parentAgent.id);
    expect(auditRecords.length).toBeGreaterThan(0);
    expect(auditRecords[0].operation_type).toBe('bash');
  });

  it('should inherit context in child agents', async () => {
    const parent = await harness.spawnAgent('Parent task', {});
    const child = await parent.spawnChildAgent('Child task');

    expect(child.context.parent_agent_id).toBe(parent.id);
    expect(child.context.parent_audit_id).toBeDefined();
  });
});
```

---

## Success Metrics

### Phase 1 (Foundation)
- ✅ Middleware intercepts all tool calls
- ✅ ActionGuard verification works for bash/write/delete/task
- ✅ Basic configuration loading functional
- ✅ Audit trail records all verifications

### Phase 2 (Approval System)
- ✅ Approval workflow handles BACK decisions
- ✅ Notifications sent to appropriate approvers
- ✅ Timeout handling works (defaults to reject)
- ✅ Approval decisions recorded in audit trail

### Phase 3 (Multi-Agent)
- ✅ Context inheritance working for spawned agents
- ✅ Parent verification warnings propagated to children
- ✅ Cross-agent audit trail linking functional
- ✅ Hierarchical policy enforcement working

### Phase 4 (Production)
- ✅ Performance <100ms overhead for low-stakes
- ✅ Performance <2s for high-stakes with verification
- ✅ Dashboard shows real-time metrics
- ✅ Zero unhandled errors in production
- ✅ Documentation complete

---

## Migration Path

### From Claude Code to Agent Harness

**Step 1**: Ensure Claude Code version operational
- All wrappers working
- All hooks installed
- Configuration tested
- Audit trail validated

**Step 2**: Deploy agent harness in shadow mode
- Run harness alongside Claude Code
- Compare decisions
- Tune policies
- Build confidence

**Step 3**: Gradual migration
- Start with development environment
- Move to staging
- Finally production
- Monitor closely

**Step 4**: Full cutover
- Disable Claude Code wrappers
- Enable agent harness
- Monitor metrics
- Address issues

---

## Risks and Mitigation

| Risk | Impact | Mitigation |
|------|--------|-----------|
| Performance overhead | Agent operations slow | Async verification, caching, fast path |
| False positives | Workflow disruption | Tunable thresholds, approval fallback |
| Approval delays | Agent blocking | Timeout handling, escalation |
| Configuration drift | Inconsistent behavior | Centralized policy, version control |
| Audit database size | Storage/performance | Retention policy, archiving |
| Integration complexity | Development burden | Phased rollout, comprehensive testing |

---

## Next Steps

1. **Complete Claude Code Version** (PRIORITY 1)
   - Verify all wrappers working
   - Test all hooks
   - Validate audit trail
   - Document usage

2. **Review This Plan** (Week after Claude Code complete)
   - Validate architecture decisions
   - Adjust based on Claude Code learnings
   - Get stakeholder approval

3. **Set Up Agent Harness Project** (Phase 1)
   - Create project structure
   - Set up development environment
   - Import ActionGuard core
   - Begin middleware implementation

4. **Iterative Development** (Phases 2-4)
   - Follow phase plan above
   - Regular testing and validation
   - Documentation as you go

---

## References

- **ActionGuard Core**: `<jengo-root>\jengo-system-private\core\action_guard.py`
- **Wrapper Pattern**: `<jengo-root>\jengo-system-private\wrappers\*.sh`
- **Hook Pattern**: `<jengo-root>\jengo-system-private\hooks\*`
- **Deployment Guide**: `<jengo-root>\jengo-system-private\docs\ACTION-GUARD-DEPLOYMENT-STRATEGY.md`
- **Agent Harness Reference**: `E:\projects\workflow-approval-app\` (to be studied)

---

**Document Version**: 1.0
**Last Updated**: 2026-06-04
**Status**: Ready for review after Claude Code version is operational
