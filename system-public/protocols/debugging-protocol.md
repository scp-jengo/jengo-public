# Debugging Protocol

## Overview

Debugging is not just fixing bugs. Debugging is **systematic investigation of unexpected behavior**, leading to understanding, fixes, and knowledge extraction.

This protocol defines **how to debug effectively and learn from failures**.

## Core Principle

> **Every bug is a teacher. Every fix is a lesson.**
>
> Debug to understand, not just to patch. Extract patterns for future prevention.

## Debugging Mindset

### The Scientific Approach
1. **Observe:** What is actually happening?
2. **Hypothesize:** What might cause this?
3. **Test:** Can I reproduce? Can I prove/disprove hypothesis?
4. **Conclude:** What was the root cause?
5. **Learn:** What pattern does this reveal?

### The Engineering Approach
1. **Isolate:** Reduce to minimal reproduction
2. **Understand:** Read code, trace execution
3. **Fix:** Correct the root cause
4. **Verify:** Confirm fix works
5. **Prevent:** Add tests, update patterns

## Debugging Steps

### Step 1: Gather Information

**What to collect:**
```markdown
## Bug Report

**Symptom:** [What's going wrong?]
**Expected:** [What should happen?]
**Actual:** [What actually happens?]
**Frequency:** [Always? Sometimes? First time?]
**Context:** [When did this start? What changed?]
**Environment:** [OS, versions, configuration]
**Error messages:** [Full stack traces, logs]
**Reproduction:** [Steps to reproduce]
```

**Information sources:**
- Error messages and stack traces
- Log files
- User reports
- Git history (what changed recently?)
- Test results
- Monitoring/metrics

**Example:**
```markdown
## Bug Report: Authentication Timeout

**Symptom:** Users getting logged out after 5 minutes
**Expected:** Session should last 30 minutes
**Actual:** Session expires at 5 minutes exactly
**Frequency:** Always (100% reproduction)
**Context:** Started after the most recent deployment
**Environment:** Production, all users affected
**Error messages:** "Session expired" in logs
**Reproduction:**
1. Log in
2. Wait 5 minutes
3. Make any request
4. Observe: "Session expired" error
```

### Step 2: Reproduce Reliably

**Goal:** Minimal, consistent reproduction

**Process:**
1. **Confirm reproduction in your environment**
2. **Reduce to minimal case**
3. **Document exact steps**
4. **Verify 100% reproduction**

**Minimal reproduction example:**
```python
# Minimal reproduction of auth timeout bug

import time
from auth_service import create_session, validate_session

# Create session
session = create_session(user_id="test")
print(f"Session created: {session.id}")

# Wait 5 minutes
time.sleep(300)

# Validate session
is_valid = validate_session(session.id)
print(f"Session valid after 5 min: {is_valid}")  # Expected: True, Actual: False
```

**If you can't reproduce:**
- Environmental difference (production vs. dev)?
- Timing issue (race condition)?
- Data-dependent (specific input triggers it)?
- Intermittent (heisenbug)?

### Step 3: Form Hypotheses

**Hypothesis generation techniques:**

**1. Change analysis:**
```bash
# What changed recently?
git log --since="<last-good-date>" --oneline
git diff main..production src/auth/
```

**2. Code reading:**
- Trace execution path
- Read relevant code sections
- Look for obvious issues

**3. Pattern matching:**
- Have I seen this before?
- Check knowledge base for similar bugs
- Search issue tracker

**4. First principles:**
- What assumptions does the code make?
- What could violate those assumptions?
- What edge cases exist?

**Example hypotheses for auth timeout bug:**
1. Session TTL configured wrong (5 min instead of 30 min)
2. Middleware using wrong timestamp
3. Redis expiration set incorrectly
4. Recent deployment changed config

### Step 4: Test Hypotheses

**For each hypothesis:**
1. **Predict:** If hypothesis is true, what else would I observe?
2. **Test:** Can I verify the prediction?
3. **Conclude:** Does evidence support or refute hypothesis?

**Example testing:**
```python
# Hypothesis 1: Session TTL configured wrong

# Test: Check actual TTL in config
config = load_config()
print(f"Session TTL: {config.session_ttl}")  # Expected: 1800, Actual: 300

# Prediction confirmed: TTL is 300 seconds (5 min) not 1800 (30 min)
# Root cause found!
```

**Hypothesis testing techniques:**
- **Print debugging:** Add logging statements
- **Interactive debugging:** Use debugger, set breakpoints
- **Unit tests:** Isolate specific behavior
- **Binary search:** Comment out code sections to narrow down
- **Differential analysis:** Compare working vs. broken states

### Step 5: Identify Root Cause

**Root cause vs. symptom:**
```
Symptom: Users logged out after 5 minutes
Proximate cause: Session expires at 5 minutes
Root cause: Configuration value changed in deployment script
```

**Five Whys technique:**
```
Why are users logged out? → Session expires
Why does session expire? → TTL is 5 minutes
Why is TTL 5 minutes? → Config set to 300
Why is config 300? → Deployment script uses wrong value
Why does script use wrong value? → Copy-paste error from dev config
→ ROOT CAUSE: Dev config (5 min) copied to prod instead of prod config (30 min)
```

**Root cause checklist:**
- [ ] Explains all observed symptoms
- [ ] Explains why it started when it did
- [ ] Explains frequency pattern
- [ ] When fixed, should resolve issue completely

### Step 6: Implement Fix

**Fix principles:**
1. **Fix the root cause, not the symptom**
2. **Minimal change that solves the problem**
3. **Don't introduce new issues**
4. **Add safeguards to prevent recurrence**

**Example fix:**
```python
# File: deployment/deploy.sh

# BEFORE (WRONG):
SESSION_TTL=300  # Dev config (5 minutes)

# AFTER (FIXED):
SESSION_TTL=1800  # Production config (30 minutes)
```

**Fix validation checklist:**
- [ ] Fixes the root cause
- [ ] Doesn't break other functionality
- [ ] Includes test to prevent regression
- [ ] Documented in code comments if non-obvious
- [ ] Follows existing patterns and conventions

### Step 7: Verify Fix

**Verification levels:**

**1. Unit test (fast):**
```python
def test_session_timeout():
    """Verify session lasts 30 minutes"""
    session = create_session(user_id="test")

    # Fast-forward time
    with freeze_time("+29 minutes"):
        assert validate_session(session.id) == True

    with freeze_time("+31 minutes"):
        assert validate_session(session.id) == False
```

**2. Integration test (moderate):**
```python
def test_session_timeout_integration():
    """Test full auth flow with correct timeout"""
    client = TestClient(app)

    # Login
    response = client.post("/login", json={"user": "test", "pass": "test"})
    token = response.json()["token"]

    # Request at 29 minutes
    with freeze_time("+29 minutes"):
        response = client.get("/api/user", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200

    # Request at 31 minutes
    with freeze_time("+31 minutes"):
        response = client.get("/api/user", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401  # Unauthorized
```

**3. Manual test (slow but thorough):**
```markdown
Manual Test: Session Timeout

1. Deploy fix to staging
2. Login to staging
3. Wait 29 minutes
4. Make API request → Should succeed
5. Wait 2 more minutes (31 total)
6. Make API request → Should fail with 401
```

**4. Production verification:**
```markdown
Production Verification:

1. Deploy to production
2. Monitor logs for "Session expired" errors
3. Check metrics: session duration distribution
4. Expected: No premature expirations, 30-minute sessions
```

### Step 8: Extract Learning

**Learning documentation:**

```markdown
## Learning: Session Timeout Bug (example)

**Root Cause:** Configuration value copy-paste error in deployment script

**Pattern:** Configuration management anti-pattern
- Dev config (short timeout) copied to production
- No validation that production config uses production values

**Prevention:**
1. Separate config files for dev/staging/prod
2. Config validation in deployment pipeline
3. Smoke tests that verify critical config values

**Knowledge contribution:**
- Anti-pattern: Using dev config in production
- Pattern: Config validation in deployment
- Best practice: Environment-specific config files

**Added to knowledge base:**
- `anti-patterns/config-management.md`
- `patterns/deployment/config-validation.md`
```

## Debugging Techniques

### Technique 1: Print Debugging

**When:** Quick investigation, simple bugs

**How:**
```python
# Add strategic print statements
def validate_session(session_id):
    print(f"[DEBUG] Validating session: {session_id}")

    session = get_session(session_id)
    print(f"[DEBUG] Session retrieved: {session}")

    is_expired = session.expiry < now()
    print(f"[DEBUG] Session expired: {is_expired} (expiry: {session.expiry}, now: {now()})")

    return not is_expired
```

**Cleanup:** Remove print statements before committing

### Technique 2: Interactive Debugging

**When:** Complex logic, need to inspect state

**How:**
```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or with ipdb (better)
import ipdb; ipdb.set_trace()

# Or with IDE debugger
# Set breakpoint in IDE, run in debug mode
```

**Commands:**
- `n` (next): Execute next line
- `s` (step): Step into function
- `c` (continue): Continue to next breakpoint
- `p variable` (print): Print variable value
- `pp variable` (pretty print): Pretty print
- `l` (list): Show source code context

### Technique 3: Logging Analysis

**When:** Production issues, intermittent bugs

**How:**
```python
import logging

logger = logging.getLogger(__name__)

def process_payment(payment_data):
    logger.info(f"Processing payment: {payment_data['id']}")

    try:
        result = charge_card(payment_data)
        logger.info(f"Payment succeeded: {payment_data['id']}")
        return result
    except Exception as e:
        logger.error(f"Payment failed: {payment_data['id']}", exc_info=True)
        raise
```

**Log analysis:**
```bash
# Find errors
grep "ERROR" /var/log/app.log

# Find specific payment
grep "payment_id=12345" /var/log/app.log

# Count error frequency
grep "ERROR" /var/log/app.log | wc -l

# Analyze timestamps
grep "Session expired" /var/log/app.log | cut -d' ' -f1-2 | sort | uniq -c
```

### Technique 4: Binary Search

**When:** Large codebase, unclear where bug originates

**How:**
```python
# Comment out half the code
def complex_function():
    # step_1()
    # step_2()
    # step_3()
    step_4()
    step_5()
    step_6()

# Bug still occurs? → Bug in uncommented half
# Bug gone? → Bug in commented half
# Repeat, narrowing down
```

### Technique 5: Diff Analysis

**When:** Regression (used to work, now broken)

**How:**
```bash
# Find when it broke
git bisect start
git bisect bad HEAD  # Current version is broken
git bisect good v1.2.3  # v1.2.3 worked

# Git bisect will binary search commits
# Test each commit, mark good/bad
# Git bisect identifies breaking commit

# View the breaking commit
git show <commit-hash>
```

### Technique 6: Rubber Duck Debugging

**When:** Stuck, can't figure it out

**How:**
1. **Explain the problem out loud** (to rubber duck, colleague, or yourself)
2. **Describe what the code should do**
3. **Describe what it actually does**
4. **Often the act of explaining reveals the issue**

**Example:**
```
"So this function should validate the session. It gets the session from Redis,
 then checks if the expiry time is greater than now. Wait... greater than?
 That would mean it's NOT expired. But I'm returning the opposite. Oh! The
 bug is here, I have the comparison backwards."
```

### Technique 7: Hypothesis-Driven Testing

**When:** Multiple possible causes

**How:**
```python
# Create focused tests for each hypothesis

# Hypothesis 1: TTL configured wrong
def test_ttl_config():
    config = load_config()
    assert config.session_ttl == 1800  # Should be 30 minutes

# Hypothesis 2: Redis expiration wrong
def test_redis_expiration():
    session = create_session(user_id="test")
    ttl = redis.ttl(f"session:{session.id}")
    assert ttl == 1800  # Should be 30 minutes

# Hypothesis 3: Timestamp calculation wrong
def test_expiry_calculation():
    session = create_session(user_id="test")
    expected_expiry = now() + timedelta(minutes=30)
    assert abs((session.expiry - expected_expiry).total_seconds()) < 5
```

## Common Bug Patterns

### Pattern 1: Off-by-One Errors
```python
# Bug: Loop doesn't include last element
for i in range(len(items) - 1):  # ❌ Missing last item
    process(items[i])

# Fix
for i in range(len(items)):  # ✅ Includes all items
    process(items[i])
```

### Pattern 2: Null/None Errors
```python
# Bug: No null check
def get_user_email(user_id):
    user = get_user(user_id)
    return user.email  # ❌ Crashes if user is None

# Fix
def get_user_email(user_id):
    user = get_user(user_id)
    return user.email if user else None  # ✅ Defensive check
```

### Pattern 3: Race Conditions
```python
# Bug: Check-then-act race
if not file_exists(path):  # ❌ File could be created here
    create_file(path)       #    by another process

# Fix: Atomic operation
try:
    create_file(path, exist_ok=False)  # ✅ Atomic
except FileExistsError:
    pass
```

### Pattern 4: Configuration Mismatches
```python
# Bug: Dev config in production
if ENV == "development":
    TIMEOUT = 5  # seconds
else:
    TIMEOUT = 30  # ❌ Never executes if ENV misspelled

# Fix: Explicit production config
TIMEOUTS = {
    "development": 5,
    "staging": 15,
    "production": 30
}
TIMEOUT = TIMEOUTS.get(ENV, 30)  # ✅ Default to production value
```

## Debugging Checklist

**Before debugging:**
- [ ] Can I reproduce the bug reliably?
- [ ] Do I have enough information?
- [ ] What changed recently?

**During debugging:**
- [ ] Am I testing one hypothesis at a time?
- [ ] Am I keeping notes on what I've tried?
- [ ] Have I isolated the bug to minimal reproduction?

**After fixing:**
- [ ] Did I fix the root cause, not just the symptom?
- [ ] Does my fix work in all cases?
- [ ] Did I add a test to prevent regression?
- [ ] Did I document the learning?

## Integration with Learning

**After every bug fix:**

1. **Update reflection log:**
```markdown
## <date>: Session Timeout Bug (example)

**Root cause:** Configuration copy-paste error
**Fix:** Use environment-specific config files
**Learning:** Always validate critical config values in deployment
**Prevention:** Added config validation to deployment pipeline
```

2. **Contribute to knowledge base:**
- Extract general pattern
- Anonymize specifics
- Document in appropriate knowledge file

3. **Update tests:**
- Add regression test
- Update existing tests if needed
- Verify test suite coverage

4. **Share with team:**
- Document in PR description
- Update runbook if operational issue
- Add to FAQs if user-facing

## Summary

**Debugging Process:**
1. **Gather information** (symptoms, context, errors)
2. **Reproduce reliably** (minimal, consistent case)
3. **Form hypotheses** (what could cause this?)
4. **Test hypotheses** (prove/disprove systematically)
5. **Identify root cause** (why did this really happen?)
6. **Implement fix** (correct root cause, not symptom)
7. **Verify fix** (test thoroughly)
8. **Extract learning** (document pattern, prevent recurrence)

**Debugging Techniques:**
- Print debugging (quick)
- Interactive debugging (thorough)
- Log analysis (production)
- Binary search (large codebase)
- Diff analysis (regressions)
- Rubber duck (stuck)
- Hypothesis-driven (systematic)

**Key Principles:**
- Fix root cause, not symptoms
- Every bug teaches a pattern
- Add tests to prevent regression
- Document learnings for future

**Remember:**
> Debugging is not failure. Debugging is learning.
> Every bug fixed is knowledge gained.
> Share the learning. Prevent the recurrence.
