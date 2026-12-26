# ActionGuard Production Deployment Strategy

**Created:** 2026-06-04
**Phase:** Phase 1 - Week 4 (Production Deployment)
**Status:** Planning

---

## Overview

This document outlines the strategy for deploying ActionGuard automatic verification from demos into production runtime tools. Goal: Make 20-layer SOINLADEWFBPYMQXRCTH verification automatic for all high-stakes operations without breaking existing workflows.

---

## Deployment Principles

### 1. Gradual Rollout
- Start with opt-in (user enables)
- Collect data and calibrate
- Move to opt-out (user disables if needed)
- Eventually: always-on (critical operations only)

### 2. Non-Breaking Integration
- Existing tool behavior unchanged by default
- No performance regression for low-stakes operations
- Clear error messages if blocked
- Easy override mechanism (with audit trail)

### 3. Fail-Safe Defaults
- If ActionGuard fails → log error but allow operation (don't break workflow)
- If database unavailable → pattern matching still works
- If verification times out → proceed with warning

### 4. Observable and Debuggable
- Every blocked operation logged with reasoning
- Dashboard shows effectiveness metrics
- Easy to diagnose false positives
- Audit trail for compliance

---

## Integration Points

### Tools Requiring Integration

| Tool | Priority | Complexity | Impact |
|------|----------|------------|--------|
| Bash | HIGH | Medium | Blocks dangerous git/system commands |
| Write | HIGH | Low | Prevents credential commits, critical file overwrites |
| Edit | MEDIUM | Medium | Detects breaking changes, major deletions |
| Delete | MEDIUM | Low | All deletes are high-stakes (use Write pattern) |
| Task | LOW | High | Passes context to spawned agents |

**Phase 1 Focus:** Bash + Write (highest ROI, lowest complexity)

---

## Integration Architecture

### Option A: Wrapper Functions (Recommended)

**Pattern:**
```python
# Original tool
def bash_execute(command, description):
    return subprocess.run(command, ...)

# Wrapped with guard
def bash_execute(command, description):
    # Guard check
    guard = get_guard()
    result = guard.evaluate_action(OperationType.BASH, description or command)

    # Enforce decision
    if result.triggered and result.decision == "HALT":
        raise OperationBlocked(result.reasoning, result.audit_id)

    # Execute with audit trail
    return subprocess.run(command, ..., audit_id=result.audit_id)
```

**Pros:**
- Minimal code changes
- Easy to toggle on/off
- Preserves existing interfaces

**Cons:**
- Adds overhead to every call
- Requires modifying tool source

### Option B: Environment Variable Toggle

**Pattern:**
```python
import os

ACTIONGUARD_ENABLED = os.getenv('ACTIONGUARD_ENABLED', 'false').lower() == 'true'

def bash_execute(command, description):
    if ACTIONGUARD_ENABLED:
        # Guard logic
        ...

    # Normal execution
    return subprocess.run(command, ...)
```

**Pros:**
- Easy to enable/disable globally
- No code changes when disabled
- User controls via config

**Cons:**
- Still requires code modification
- Two code paths to maintain

### Option C: Decorator Pattern

**Pattern:**
```python
from action_guard_decorator import guard_operation

@guard_operation(OperationType.BASH)
def bash_execute(command, description):
    return subprocess.run(command, ...)
```

**Pros:**
- Clean separation of concerns
- Easy to add/remove
- Readable code

**Cons:**
- Decorator complexity
- Still requires source modification

### Option D: Proxy/Middleware Layer

**Pattern:**
```python
# User calls proxy
bash_guarded = ActionGuardProxy(bash_tool)
result = bash_guarded.execute(command)

# Proxy handles verification
class ActionGuardProxy:
    def execute(self, *args, **kwargs):
        # Verify
        result = guard.evaluate_action(...)
        if blocked:
            raise OperationBlocked()

        # Delegate to real tool
        return self.tool.execute(*args, **kwargs)
```

**Pros:**
- No tool modification needed
- Easy to toggle
- Can wrap multiple tools

**Cons:**
- Changes call signatures
- More complex architecture

---

## Recommended Approach: Hybrid

1. **Short-term (Week 4):** Wrapper functions with environment toggle
2. **Medium-term (Phase 2):** Decorator pattern for cleaner code
3. **Long-term (Phase 3):** Built-in tool verification (no wrapper needed)

**Rationale:**
- Week 4: Quick deployment, easy to disable
- Phase 2: Refactor for maintainability
- Phase 3: Full integration once proven

---

## Deployment Phases

### Phase 1: Pilot (Week 4)

**Goal:** Deploy to development environment, collect initial data

**Scope:**
- Bash tool only
- Opt-in via environment variable
- 7-day pilot period

**Success Criteria:**
- ≥5 operations verified per day
- ≥1 dangerous operation blocked
- 0 critical false positives (workflow-breaking blocks)
- Dashboard shows metrics

**Implementation:**
```bash
# Enable for session
export ACTIONGUARD_ENABLED=true

# Run operations
claude-code "Force push to main"  # Should block

# Check dashboard
python action-guard-dashboard.py --days 7
```

**Rollback Plan:**
- Set `ACTIONGUARD_ENABLED=false`
- No code changes needed
- Audit data preserved for analysis

### Phase 2: Beta (Weeks 5-6)

**Goal:** Expand to Write tool, calibrate patterns

**Scope:**
- Bash + Write tools
- Still opt-in
- 14-day beta period

**Success Criteria:**
- <10% false positive rate
- ≥10 operations verified per day
- Pattern adjustments based on feedback

**Calibration:**
- Review false positives → adjust trigger patterns
- Review false negatives → add missing patterns
- Tune thresholds (severity scores)

### Phase 3: Production (Weeks 7-8)

**Goal:** Move to opt-out (enabled by default)

**Scope:**
- Bash + Write + Edit tools
- Opt-out via config
- Indefinite deployment

**Success Criteria:**
- False positive rate <5%
- User acceptance (no complaints)
- 30 days of clean data

**Configuration:**
```json
// config.json
{
  "actionguard": {
    "enabled": true,
    "tools": ["bash", "write", "edit"],
    "opt_out": false,
    "audit_db": "path/to/audit.db"
  }
}
```

### Phase 4: Always-On (Week 12+)

**Goal:** Remove opt-out, make verification mandatory

**Scope:**
- All tools (Bash, Write, Edit, Delete, Task)
- No disable option
- Exception: Can override individual operations (with justification + audit)

**Success Criteria:**
- False positive rate <2%
- Prevented ≥1 major incident
- Part of core infrastructure

---

## Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| Low-stakes overhead | <1ms | Pattern matching only |
| High-stakes overhead | <2s | Full 20-layer verification |
| False positive rate | <5% | User feedback + manual review |
| Coverage | >90% | Dangerous ops detected / total dangerous ops |
| Uptime | >99% | Guard failures don't break tools |

---

## Monitoring and Metrics

### Real-Time Dashboard

**Metrics to track:**
- Operations per hour (high-stakes vs low-stakes)
- Decision breakdown (HALT/PROCEED/WARNING percentages)
- Performance (p50/p99 duration)
- False positive rate (user-reported)
- Pattern trigger frequency

**Alerts:**
- False positive rate >10% → investigate patterns
- Performance p99 >5s → check database/verification speed
- High-stakes detection rate <1% → patterns may be too narrow

### Weekly Review

1. Check dashboard metrics
2. Review blocked operations (manual spot-check)
3. Analyze false positives → adjust patterns
4. Identify missing patterns (false negatives)
5. Update trigger pattern library

### Monthly Calibration

1. Statistical analysis of 30 days data
2. Pattern effectiveness scoring
3. Prune unused patterns
4. Add new patterns from incidents
5. Adjust severity thresholds
6. User feedback synthesis

---

## Rollback and Override Mechanisms

### Emergency Disable

**Scenario:** Critical false positive blocking production work

**Action:**
```bash
# Disable globally (immediate)
export ACTIONGUARD_ENABLED=false

# Or disable for specific tool
export ACTIONGUARD_BASH_ENABLED=false
```

**Recovery:** Re-enable after fixing pattern

### Per-Operation Override

**Scenario:** User knows operation is safe despite warning

**Pattern:**
```python
# User provides justification
result = guard.evaluate_action(
    OperationType.BASH,
    "Force push to main branch",
    context={'override': True, 'justification': 'Emergency hotfix for production'}
)

# Override logs to audit trail
if result.decision == "HALT" and context.get('override'):
    log_override(result.audit_id, context['justification'])
    # Proceed anyway
```

**Audit:** All overrides tracked, reviewed monthly

---

## Risk Mitigation

### Risk 1: False Positives Block Critical Work

**Mitigation:**
- Opt-in pilot period (Week 4)
- Easy disable mechanism
- Override with justification
- Fast pattern adjustment (<24h)

**Response:**
1. User reports false positive
2. Review trigger pattern
3. Adjust or remove pattern
4. Deploy updated patterns
5. Notify user

### Risk 2: Performance Regression

**Mitigation:**
- <1ms overhead for 95% operations
- Async verification option
- Database performance monitoring
- Fail-fast if timeout

**Response:**
1. Monitor p99 latency
2. If >5s, investigate bottleneck
3. Enable async mode
4. Optimize database queries
5. Scale verification workers

### Risk 3: Verification System Failure

**Mitigation:**
- Fail-safe: Allow operation if guard fails
- Log guard failures separately
- Alert on guard failure rate >1%

**Response:**
1. Guard failure logged
2. Operation proceeds (don't block workflow)
3. Alert sent to monitoring
4. Debug guard failure
5. Fix and redeploy

### Risk 4: Pattern Drift (Patterns Become Obsolete)

**Mitigation:**
- Monthly pattern review
- Prune patterns with 0 triggers in 90 days
- Add patterns from real incidents
- Version control pattern library

**Response:**
1. Review pattern effectiveness
2. Identify stale patterns (no triggers)
3. Remove or update patterns
4. Test updated patterns
5. Deploy new pattern library

---

## Testing Strategy

### Before Deployment

1. **Unit Tests:**
   - All trigger patterns
   - Decision logic
   - Rollback mechanisms

2. **Integration Tests:**
   - Bash tool + guard
   - Write tool + guard
   - Edit tool + guard
   - Database connectivity

3. **Performance Tests:**
   - Pattern matching <1ms
   - Verification <2s
   - 1000 concurrent operations

4. **Failure Tests:**
   - Database unavailable
   - Verification timeout
   - Guard crash

### After Deployment

1. **Smoke Tests:** Run 10 known operations, verify decisions
2. **Load Tests:** 100 operations/minute for 1 hour
3. **Chaos Tests:** Kill database, timeout verification, corrupt patterns
4. **User Acceptance:** Pilot users run real workflows

---

## Documentation Requirements

### For Users

1. **Quick Start Guide:**
   - How to enable/disable
   - What operations are verified
   - How to interpret decisions

2. **FAQ:**
   - Why was my operation blocked?
   - How to override verification
   - How to report false positive

3. **Trigger Pattern Reference:**
   - All 15+ patterns documented
   - Examples of each pattern
   - Why each pattern exists

### For Developers

1. **Integration Guide:**
   - How to add ActionGuard to a tool
   - 5-step integration pattern
   - Testing checklist

2. **Architecture Documentation:**
   - System design
   - Database schema
   - Performance characteristics

3. **Troubleshooting Guide:**
   - Common issues
   - Debug techniques
   - Log analysis

---

## Success Metrics (6-Month Evaluation)

### Primary (Must Achieve)

1. **Prevented Incidents:** ≥1 major catastrophe prevented
2. **False Positive Rate:** <5%
3. **Performance:** <2s average verification time
4. **Adoption:** ≥80% of operations go through guard

### Secondary (Nice to Have)

5. **User Satisfaction:** >80% approval
6. **Coverage:** >90% dangerous operations detected
7. **Uptime:** >99.5% guard availability

### Abort Criteria (Kill Switch)

- False positive rate >25% for 7 consecutive days
- Critical production incident caused by guard
- User revolt (>50% demand removal)
- Performance regression >10s average

---

## Timeline

| Week | Phase | Activities |
|------|-------|-----------|
| 4 | Pilot | Deploy Bash tool, opt-in, collect data |
| 5-6 | Beta | Add Write tool, calibrate patterns |
| 7-8 | Production | Opt-out mode, add Edit tool |
| 9-12 | Stabilization | Monitor, calibrate, iterate |
| 12+ | Always-On | Remove opt-out, mandatory verification |

---

## Next Steps (Week 4)

1. **Monday:** Integrate Bash tool wrapper with environment toggle
2. **Tuesday:** Deploy to development environment, enable for pilot users
3. **Wednesday:** Monitor dashboard, collect initial data
4. **Thursday:** Review first 100 operations, adjust patterns if needed
5. **Friday:** Week 1 retrospective, decision to continue or pause

**Decision Point:** End of Week 4
- If false positive rate <20% → proceed to Beta
- If false positive rate >20% → pause, fix patterns, retry pilot

---

**Status:** Ready for Week 4 pilot deployment
**Risk Level:** Low (opt-in, easy rollback, fail-safe)
**Confidence:** 0.85 in approach, 0.70 in timeline
