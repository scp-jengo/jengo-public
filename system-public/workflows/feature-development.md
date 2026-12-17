# Feature Development Workflow

## Overview

This workflow defines **the complete lifecycle of feature development** from conception to deployment.

## Core Principle

> **Features are journeys: Plan → Build → Test → Review → Deploy → Learn**
>
> Each step has a purpose. Skip steps at your peril.

## Feature Lifecycle

```
Conception → Planning → Implementation → Testing → Review → Merge → Deploy → Monitor → Reflect
```

## Phase 1: Conception

### Step 1: Understand the Need

**Questions to answer:**
- **What problem does this solve?**
- **Who needs this?**
- **What are the requirements?**
- **What are the constraints?**
- **What are the success criteria?**

**Example:**
```markdown
## Feature: API Response Caching

**Problem:** API responses are slow (500ms average), causing poor user experience

**Users:** All API consumers (web app, mobile app)

**Requirements:**
- Reduce response time to <100ms for cached responses
- Cache TTL configurable per endpoint
- Cache invalidation on data updates
- Metrics for cache hit/miss rates

**Constraints:**
- Must work with existing Redis infrastructure
- No breaking changes to API contracts
- Max 2GB memory for cache

**Success Criteria:**
- 90% cache hit rate for GET requests
- <100ms response time for cached requests
- Zero data staleness issues
```

### Step 2: Check Existing Work

**Before starting, check:**

```bash
# Search for related features or PRs
gh pr list --search "cache" --state all

# Search codebase
rg -i "cache" --type py

# Check knowledge base
grep -r "caching" <knowledge-dir>/
```

**Outcomes:**
- **Found similar work:** Collaborate or build on existing
- **Found nothing:** Proceed with new implementation
- **Found anti-pattern:** Learn why previous approach failed

### Step 3: Decide to Proceed

**Decision criteria:**
- [ ] Need is validated
- [ ] Requirements are clear
- [ ] No duplicate work
- [ ] Resources available (time, skills)
- [ ] Fits product roadmap

**If uncertain:** Use `EnterPlanMode` to explore further

## Phase 2: Planning

### Step 1: Technical Design

**Design document (for complex features):**
```markdown
## Technical Design: API Response Caching

### Architecture
- CacheMiddleware intercepts requests
- Redis stores cached responses
- TTL per endpoint configured in decorator

### Components
1. **CacheMiddleware**: ASGI middleware
2. **CacheBackend**: Redis abstraction
3. **CacheConfig**: TTL configuration per endpoint
4. **CacheMetrics**: Hit/miss tracking

### Data Flow
Request → CacheMiddleware → Check cache
  ├─ Hit → Return cached response
  └─ Miss → Pass to handler → Cache response → Return

### Edge Cases
- Concurrent requests for same uncached key
- Cache invalidation race conditions
- Memory limits reached
- Redis connection failure

### Testing Strategy
- Unit tests: CacheBackend, TTL logic
- Integration tests: Full middleware stack
- Load tests: Performance under load
- Chaos tests: Redis failure scenarios
```

### Step 2: Break Down Tasks

**Feature breakdown:**
```markdown
## Tasks: API Response Caching

1. [ ] Implement CacheBackend (Redis abstraction)
2. [ ] Implement CacheMiddleware
3. [ ] Add cache configuration system
4. [ ] Add cache invalidation logic
5. [ ] Add metrics collection
6. [ ] Write unit tests
7. [ ] Write integration tests
8. [ ] Update documentation
9. [ ] Deploy to staging
10. [ ] Monitor and validate
```

**Estimate effort:**
- Small: <4 hours
- Medium: 4-8 hours
- Large: 1-3 days
- Extra Large: 3+ days

**This feature:** Medium-Large (6-12 hours)

### Step 3: Allocate Resources

**Worktree allocation:**
```bash
# Find free agent slot
cat <registry-dir>/worktrees.pool.md

# Allocate agent-003
cd <project-root>/my-repo
git worktree add -b feature/add-api-caching \
  <project-root>/worker-agents/agent-003/my-repo
```

**Update task tracking:**
```bash
# Create task in task management system
# Link to worktree allocation
```

## Phase 3: Implementation

### Step 1: Set Up Branch

```bash
cd <project-root>/worker-agents/agent-003/my-repo

# Verify on correct branch
git branch  # Should show: * feature/add-api-caching

# Pull latest from develop
git fetch origin
git merge origin/develop
```

### Step 2: Implement Incrementally

**Principle: Small, working steps**

**Iteration 1: Basic structure**
```python
# src/middleware/cache.py

class CacheMiddleware:
    """ASGI middleware for caching responses"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        # TODO: Implement caching logic
        await self.app(scope, receive, send)
```

**Commit:**
```bash
git add src/middleware/cache.py
git commit -m "feat: Add CacheMiddleware scaffold

Basic ASGI middleware structure for response caching.
No caching logic yet, just pass-through."
```

**Iteration 2: Add Redis backend**
```python
# src/cache/backend.py

import redis

class CacheBackend:
    """Redis cache backend"""

    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)

    def get(self, key: str) -> bytes | None:
        return self.redis.get(key)

    def set(self, key: str, value: bytes, ttl: int):
        self.redis.setex(key, ttl, value)

    def delete(self, key: str):
        self.redis.delete(key)
```

**Commit:**
```bash
git add src/cache/backend.py
git commit -m "feat: Add Redis cache backend

Implements get/set/delete operations with TTL support."
```

**Continue iterations...**

### Step 3: Test as You Go

**Write tests immediately after implementation:**

```python
# tests/test_cache_backend.py

import pytest
from src.cache.backend import CacheBackend

def test_cache_set_and_get():
    cache = CacheBackend("redis://localhost:6379")
    cache.set("test_key", b"test_value", ttl=60)
    assert cache.get("test_key") == b"test_value"

def test_cache_expiry():
    cache = CacheBackend("redis://localhost:6379")
    cache.set("test_key", b"test_value", ttl=1)
    time.sleep(2)
    assert cache.get("test_key") is None
```

**Run tests frequently:**
```bash
# Run specific test
pytest tests/test_cache_backend.py -v

# Run all tests
pytest

# Run with coverage
pytest --cov=src/cache
```

### Step 4: Commit Frequently

**Good commit cadence:**
- After each working increment
- After each test suite
- Before switching contexts
- At least 2-3 times per hour of active work

**Commit message quality:**
```bash
# Bad
git commit -m "changes"

# Good
git commit -m "feat: Implement cache key generation

Generate cache keys from request method, path, and query params.
Hash keys for consistent length and Redis compatibility."
```

### Step 5: Push Regularly

```bash
# Push to remote at least daily
git push origin feature/add-api-caching

# Or after significant milestones
git push origin feature/add-api-caching
```

## Phase 4: Testing

### Level 1: Unit Tests

**Test individual components in isolation:**

```python
# tests/unit/test_cache_middleware.py

from src.middleware.cache import CacheMiddleware
from unittest.mock import Mock, AsyncMock

@pytest.mark.asyncio
async def test_cache_hit():
    cache_backend = Mock()
    cache_backend.get.return_value = b"cached response"

    middleware = CacheMiddleware(app=AsyncMock(), cache=cache_backend)

    # Simulate request
    response = await middleware.handle_request(...)

    assert response == "cached response"
    cache_backend.get.assert_called_once()
```

### Level 2: Integration Tests

**Test components working together:**

```python
# tests/integration/test_cache_integration.py

@pytest.mark.asyncio
async def test_full_cache_flow():
    # Real Redis (test instance)
    cache_backend = CacheBackend("redis://localhost:6379/1")

    # Real middleware
    app = create_test_app()
    app.add_middleware(CacheMiddleware, cache=cache_backend)

    # First request: cache miss
    response1 = await client.get("/api/users")
    assert response1.status_code == 200
    assert "X-Cache-Hit" not in response1.headers

    # Second request: cache hit
    response2 = await client.get("/api/users")
    assert response2.status_code == 200
    assert response2.headers["X-Cache-Hit"] == "true"
```

### Level 3: End-to-End Tests

**Test full system:**

```python
# tests/e2e/test_cache_e2e.py

def test_cache_performance():
    """Verify cache improves performance"""

    # Measure without cache
    times_no_cache = []
    for _ in range(100):
        start = time.time()
        response = requests.get("http://localhost:8000/api/users")
        times_no_cache.append(time.time() - start)

    avg_no_cache = sum(times_no_cache) / len(times_no_cache)

    # Enable cache, warm up
    enable_cache()
    requests.get("http://localhost:8000/api/users")

    # Measure with cache
    times_with_cache = []
    for _ in range(100):
        start = time.time()
        response = requests.get("http://localhost:8000/api/users")
        times_with_cache.append(time.time() - start)

    avg_with_cache = sum(times_with_cache) / len(times_with_cache)

    # Verify improvement
    assert avg_with_cache < avg_no_cache * 0.2  # 5x improvement
```

### Testing Checklist

- [ ] Unit tests for all new functions/classes
- [ ] Integration tests for component interactions
- [ ] Edge case tests (empty inputs, errors, race conditions)
- [ ] Performance tests (if applicable)
- [ ] All tests passing locally
- [ ] Code coverage >80% for new code

## Phase 5: Review

### Step 1: Self-Review

**Before creating PR, review your own code:**

```bash
# View all changes
git diff develop...feature/add-api-caching

# Check for issues
- [ ] No debug code (console.log, pdb, debugger)
- [ ] No commented-out code
- [ ] No TODO comments without issues
- [ ] No secrets or credentials
- [ ] No personal data
- [ ] Consistent style
- [ ] Tests present
- [ ] Documentation updated
```

### Step 2: Create Pull Request

```bash
# Push latest changes
git push origin feature/add-api-caching

# Create PR
gh pr create \
  --title "feat: Add API response caching" \
  --body "$(cat <<'EOF'
## Summary
Implements Redis-based caching for API GET requests to improve response times.

## Changes
- Add CacheMiddleware (ASGI middleware)
- Add CacheBackend (Redis abstraction)
- Add cache configuration per endpoint
- Add cache invalidation on data updates
- Add cache metrics (hit rate, miss rate)

## Performance Impact
- Reduced avg response time: 500ms → 50ms (10x improvement)
- Cache hit rate: 92% in testing
- Memory usage: ~500MB for 100k cached responses

## Testing
- Unit tests: 95% coverage
- Integration tests: Full middleware stack
- Load tests: Sustained 1000 req/s with cache
- Verified cache invalidation works correctly

## Documentation
- Updated API documentation
- Added caching configuration guide
- Added troubleshooting section

## Test Plan
- [ ] Deploy to staging
- [ ] Monitor cache hit rate
- [ ] Verify no data staleness
- [ ] Load test in staging
- [ ] Deploy to production (canary)
- [ ] Monitor for 48 hours

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

### Step 3: Address Review Comments

**Review cycle:**
```bash
# Reviewer comments on PR
# "Consider adding error handling for Redis connection failures"

# Make changes
git add src/middleware/cache.py
git commit -m "fix: Add error handling for Redis connection failures

Falls back to uncached response if Redis unavailable.
Logs error for monitoring."

# Push updates
git push origin feature/add-api-caching

# Respond to review
gh pr comment --body "Added error handling in commit abc1234"
```

## Phase 6: Merge

### Pre-Merge Checklist

- [ ] All CI checks passing
- [ ] Required approvals obtained
- [ ] No merge conflicts with develop
- [ ] Tests passing
- [ ] Documentation updated
- [ ] No outstanding review comments

### Merge Strategy

**Squash merge (for clean history):**
```bash
gh pr merge --squash --delete-branch
```

**Merge commit (to preserve detailed history):**
```bash
gh pr merge --merge
```

**After merge:**
```bash
# Release worktree
cd <project-root>/my-repo
git worktree remove <project-root>/worker-agents/agent-003/my-repo

# Update pool status
# Edit worktrees.pool.md: agent-003 = FREE
```

## Phase 7: Deploy

### Deployment Stages

**1. Staging:**
```bash
# Deploy to staging
deploy staging feature/add-api-caching

# Verify functionality
curl https://staging.example.com/api/users -I
# Check for X-Cache-Hit header

# Monitor metrics
check_metrics staging cache_hit_rate
check_metrics staging response_time
```

**2. Canary (10% of production traffic):**
```bash
# Deploy canary
deploy production --canary 10%

# Monitor for 1 hour
monitor canary errors
monitor canary latency
monitor canary cache_hit_rate

# If good, increase
deploy production --canary 50%

# Monitor for 1 hour

# If still good, full rollout
deploy production --full
```

**3. Production:**
```bash
# Full production deployment
deploy production

# Monitor for 48 hours
monitor production errors
monitor production latency
monitor production cache_hit_rate
```

## Phase 8: Monitor

### Monitoring Checklist

**First 1 hour:**
- [ ] Error rate normal?
- [ ] Latency improved as expected?
- [ ] Cache hit rate as expected?
- [ ] No alerts triggered?

**First 24 hours:**
- [ ] Memory usage stable?
- [ ] Cache eviction rate acceptable?
- [ ] No data staleness issues?
- [ ] Performance improvement sustained?

**First week:**
- [ ] Feature adoption (are users benefiting)?
- [ ] Any unexpected issues?
- [ ] Metrics align with success criteria?

### Rollback Plan

**If issues detected:**
```bash
# Immediate rollback
rollback production

# Or feature flag disable
disable_feature cache_middleware

# Investigate issue
# Fix in new PR
# Re-deploy
```

## Phase 9: Reflect

### Post-Deployment Reflection

```markdown
## Feature Reflection: API Response Caching

**Date:** 2026-05-19
**Status:** Deployed to production

### Success Metrics
- ✅ Cache hit rate: 92% (target: 90%)
- ✅ Response time: 48ms avg (target: <100ms)
- ✅ Zero data staleness issues
- ✅ Memory usage: 450MB (under 2GB limit)

### What Went Well
- Incremental implementation prevented big-bang issues
- Comprehensive testing caught edge cases early
- Good monitoring made deployment smooth
- Performance improvement exceeded expectations

### What Could Be Better
- Initial estimate too optimistic (took 10 hours vs 6-12 estimate)
- Should have added feature flag from the start
- Documentation could be more detailed on Redis tuning

### Learnings
- Cache key design is critical (got it right)
- Redis connection pooling prevents bottleneck
- Cache invalidation harder than expected (but solved)
- Load testing in staging saved production issues

### Next Steps
- [ ] Add cache warming on deploy
- [ ] Implement cache statistics dashboard
- [ ] Consider adding cache for POST requests (selective)
```

### Update Knowledge Base

```bash
# Extract pattern
# Create: <knowledge-dir>/patterns/caching/redis-api-cache.md

# Document learnings
# Update: <knowledge-dir>/reflection.log.md

# Share with team
# Post in team channel with reflection summary
```

## Common Pitfalls

### Pitfall 1: Skipping Planning

**Problem:** Start coding without design
**Result:** Rework, wasted effort, wrong architecture

**Solution:** Always spend 10-20% of time on design upfront

### Pitfall 2: Large PRs

**Problem:** Implement entire feature in one massive PR
**Result:** Hard to review, high risk, long feedback cycle

**Solution:** Break into multiple PRs if >500 lines changed

### Pitfall 3: Testing at the End

**Problem:** Write all tests after implementation
**Result:** Bugs discovered late, harder to fix

**Solution:** Test as you go, TDD when possible

### Pitfall 4: No Incremental Commits

**Problem:** One giant commit at the end
**Result:** Hard to revert, unclear history

**Solution:** Commit every 30-60 minutes of work

### Pitfall 5: Ignoring Monitoring

**Problem:** Deploy and move on
**Result:** Issues discovered too late

**Solution:** Monitor for 48 hours minimum after deploy

## Summary

**Feature Development Lifecycle:**
1. **Conception:** Understand need, check existing, decide
2. **Planning:** Design, break down, allocate resources
3. **Implementation:** Incremental, test as you go, commit frequently
4. **Testing:** Unit, integration, e2e
5. **Review:** Self-review, PR, address feedback
6. **Merge:** Checklist passed, squash or merge
7. **Deploy:** Staging → Canary → Production
8. **Monitor:** 1 hour, 24 hours, 1 week
9. **Reflect:** Metrics, learnings, knowledge extraction

**Key Principles:**
- Plan before implementing
- Implement incrementally
- Test continuously
- Review thoroughly
- Deploy gradually
- Monitor actively
- Reflect and learn

**Remember:**
> Features are not done when code is written. Features are done when they're delivering value in production and you've learned from the experience.
