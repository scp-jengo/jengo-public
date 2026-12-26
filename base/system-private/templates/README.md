# Jengo System Templates

Reusable templates for common Jengo patterns.

## SOLFBMQ Harness Templates

Production-ready implementation of the 7-layer cognitive architecture.

### Files

| File | Purpose | Usage |
|------|---------|-------|
| `solfbmq-harness.js` | Full SOLFBMQ harness implementation | Copy and customize for new agents |
| `test-solfbmq-harness.js` | Complete test suite (8 tests) | Run to validate harness behavior |
| `solfbmq-approval-example.js` | Approval workflow integration example | Reference for production integration |

### Quick Start

```javascript
import { SOLFBMQHarness } from './solfbmq-harness.js';

const harness = new SOLFBMQHarness({
  id: 'my-agent',
  name: 'My Agent',
  zeroToleranceRules: [
    'no-destructive-actions',
    'no-data-leakage'
  ],
  maxOuroborosLoops: 1
});

const result = await harness.process('Your input here');
```

### Documentation

See `jengo-knowledge-private/knowledge/solfbmq-langgraph-implementation-pattern.md` for:
- Architecture details
- Integration patterns
- Mapping to Jengo frameworks (Three-Layer Intelligence, Signal/Receiver, etc.)

### Testing

```bash
node test-solfbmq-harness.js
```

**Expected output:** 8 tests, all passing

### When to Use

**Use SOLFBMQ harness when:**
- Ethical enforcement is critical (F-layer blocks unethical actions)
- System must learn from experience (M-layer accumulates knowledge)
- Creative problem-solving needed (Q-layer for novel situations)
- Constitutional rules must be architecturally enforced

**Use simple agent when:**
- Task is straightforward (single tool call)
- No ethical complexity
- Speed is critical

---

**Created:** 2026-05-19
**Source:** Production implementation validated in approval-workflow-app
