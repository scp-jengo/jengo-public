# Pull Request Workflow

## Overview

Pull Requests (PRs) are **the gateway to production**. They enable code review, discussion, and quality control before changes reach main branches.

This workflow defines **how to create, review, and merge pull requests effectively**.

## Core Principle

> **PRs are conversations, not submissions**
>
> A PR is where code becomes team knowledge. Review is collaborative learning.

## PR Lifecycle

```
Create → Review → Discussion → Updates → Approval → Merge → Cleanup
```

## Creating a Pull Request

### Pre-PR Checklist

**Before creating PR, verify:**
- [ ] All commits pushed to feature branch
- [ ] Tests passing locally
- [ ] Code lints without errors
- [ ] No debug code or commented-out code
- [ ] No secrets or credentials
- [ ] Documentation updated
- [ ] Self-reviewed all changes

### PR Title

**Format:** `<type>: <clear description>`

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code refactoring
- `docs`: Documentation
- `test`: Tests
- `chore`: Maintenance
- `perf`: Performance improvement

**Examples:**
```
✅ GOOD:
feat: Add Redis caching for API responses
fix: Resolve null pointer in auth validation
refactor: Extract payment logic to separate service

❌ BAD:
Update code
Changes
Fix stuff
New feature
```

### PR Description

**Template:**
```markdown
## Summary
[1-2 sentence overview of what this PR does]

## Changes
- [Bullet point list of changes]
- [Be specific and complete]

## Why
[Why is this change needed? What problem does it solve?]

## Testing
- [How was this tested?]
- [What test cases were added?]
- [Manual testing performed?]

## Screenshots/Videos (if UI changes)
[Visual demonstration of changes]

## Performance Impact (if applicable)
- Before: [metrics]
- After: [metrics]
- Impact: [improvement or regression]

## Breaking Changes
[Any breaking changes? Migration steps?]

## Checklist
- [ ] Tests passing
- [ ] Documentation updated
- [ ] No secrets committed
- [ ] Self-reviewed
- [ ] Ready for review

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

**Example:**
```markdown
## Summary
Implements Redis-based caching for API GET requests to reduce response times and database load.

## Changes
- Add `CacheMiddleware` ASGI middleware for response caching
- Add `CacheBackend` Redis abstraction with TTL support
- Add per-endpoint cache configuration via decorator
- Add cache invalidation on POST/PUT/DELETE operations
- Add cache hit/miss metrics
- Add comprehensive test suite (unit + integration + e2e)

## Why
Current API response times average 500ms, causing poor user experience. Database load is high with repetitive queries. Caching will dramatically improve performance for read-heavy endpoints.

## Testing
- **Unit tests:** 95% coverage on cache components
- **Integration tests:** Full middleware stack with real Redis
- **E2e tests:** Performance verification (10x improvement confirmed)
- **Load tests:** 1000 req/s sustained with 92% cache hit rate
- **Manual testing:** Tested cache invalidation, TTL expiry, Redis failure handling

## Performance Impact
- **Before:** 500ms avg response time, 1000 queries/sec to database
- **After:** 50ms avg response time (cached), 100 queries/sec to database
- **Impact:** 10x response time improvement, 90% database load reduction

## Breaking Changes
None. Caching is transparent to API consumers.

## Checklist
- [x] Tests passing
- [x] Documentation updated
- [x] No secrets committed
- [x] Self-reviewed
- [x] Ready for review

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

### Creating the PR

**Via GitHub CLI:**
```bash
# From feature branch
git checkout feature/add-api-caching
git push origin feature/add-api-caching

# Create PR
gh pr create \
  --title "feat: Add API response caching" \
  --body-file pr-description.md \
  --base develop

# Or interactive
gh pr create  # Will prompt for title, body, etc.
```

**Via GitHub Web UI:**
1. Push branch to remote
2. Visit repository page
3. Click "Compare & pull request"
4. Fill in title and description
5. Select reviewers
6. Click "Create pull request"

### Assigning Reviewers

**Who to assign:**
- Code owners (if defined in CODEOWNERS)
- Subject matter experts
- At least 1-2 reviewers

**How many:**
- **Small changes (<100 lines):** 1 reviewer
- **Medium changes (100-500 lines):** 2 reviewers
- **Large changes (>500 lines):** 2-3 reviewers or split PR

## Reviewing a Pull Request

### Reviewer Responsibilities

**Reviewers check for:**
1. **Correctness:** Does the code work as intended?
2. **Quality:** Is the code maintainable and well-structured?
3. **Testing:** Are tests adequate?
4. **Performance:** Any performance concerns?
5. **Security:** Any security vulnerabilities?
6. **Style:** Does it follow team conventions?
7. **Documentation:** Is it documented appropriately?

### Review Process

**Step 1: Understand the change**
```bash
# Check out PR locally
gh pr checkout 123

# Read description
gh pr view 123

# View changes
gh pr diff 123
```

**Step 2: Review code**

**What to look for:**

**Correctness:**
```python
# ❌ Bug: Off-by-one error
for i in range(len(items) - 1):  # Misses last item!
    process(items[i])

# Comment: "This loop skips the last item. Should be range(len(items))"
```

**Quality:**
```python
# ❌ Poor quality: Repetitive code
if user_type == "admin":
    send_email(user.email, "admin_template", data)
elif user_type == "member":
    send_email(user.email, "member_template", data)
elif user_type == "guest":
    send_email(user.email, "guest_template", data)

# Comment: "Consider extracting to send_user_email(user, data) with template lookup"
```

**Security:**
```python
# ❌ Security issue: SQL injection
query = f"SELECT * FROM users WHERE name = '{user_input}'"

# Comment: "⚠️ SQL injection vulnerability. Use parameterized query."
```

**Testing:**
```python
# New function but no tests
def calculate_discount(price, user_level):
    # complex logic
    return discounted_price

# Comment: "Please add tests for calculate_discount, especially edge cases (negative price, invalid level)"
```

**Step 3: Leave feedback**

**Comment types:**

**1. Blocking issue (must fix):**
```markdown
⚠️ **Blocking:** SQL injection vulnerability

This query is vulnerable to SQL injection:
```python
query = f"SELECT * FROM users WHERE name = '{user_input}'"
```

Please use parameterized query:
```python
query = "SELECT * FROM users WHERE name = ?"
cursor.execute(query, (user_input,))
```
```

**2. Suggestion (nice to have):**
```markdown
💡 **Suggestion:** Consider extracting this logic

This validation logic is repeated in multiple places. Consider extracting to a shared function:

```python
def validate_email(email):
    # validation logic
    return is_valid
```
```

**3. Question (need clarification):**
```markdown
❓ **Question:** Why use sync instead of async?

I see this is using synchronous Redis calls. Was there a reason not to use async?
Given the rest of the codebase is async, this might block the event loop.
```

**4. Praise (reinforce good practices):**
```markdown
👍 **Nice:** Excellent error handling

Great job handling the Redis connection failure gracefully with fallback to uncached response. This ensures the API stays available even if cache is down.
```

### Review Feedback Guidelines

**Be constructive:**
- ❌ "This is terrible"
- ✅ "Consider refactoring this for better readability"

**Be specific:**
- ❌ "There are issues with this"
- ✅ "Line 45: This function needs a null check for the user parameter"

**Explain why:**
- ❌ "Don't do this"
- ✅ "This creates a memory leak because connections aren't closed. Use a context manager."

**Suggest solutions:**
- ❌ "Fix the performance"
- ✅ "This loads the entire table into memory. Consider using pagination or streaming."

**Ask questions:**
- ❌ "This is wrong"
- ✅ "Can you explain why you chose this approach? I'm wondering if X might be simpler."

### Approval Criteria

**Approve when:**
- [ ] All blocking issues resolved
- [ ] Code correctness verified
- [ ] Tests adequate
- [ ] No security vulnerabilities
- [ ] Documentation sufficient
- [ ] Style consistent
- [ ] CI checks passing

**Request changes when:**
- Security vulnerabilities present
- Critical bugs found
- Tests missing or failing
- Breaking changes not documented

**Comment (no approval) when:**
- Minor suggestions only
- Questions need answering
- Want to discuss but not blocking

## Responding to Review Feedback

### Step 1: Read All Feedback

**Don't respond immediately:**
- Read all comments first
- Understand the full picture
- Some comments may relate to each other

### Step 2: Categorize Feedback

**Blocking issues:**
- Must fix before merge
- Address first

**Suggestions:**
- Nice to have
- Consider and decide

**Questions:**
- Need clarification
- Answer thoroughly

### Step 3: Make Changes

**For each blocking issue:**
```bash
# Make the fix
edit src/file.py

# Commit with reference to feedback
git add src/file.py
git commit -m "fix: Address SQL injection vulnerability

Use parameterized query instead of string interpolation
to prevent SQL injection.

Addresses review comment: https://github.com/org/repo/pull/123#discussion_r123456"

# Push
git push origin feature/my-branch
```

### Step 4: Respond to Comments

**Reply to each comment:**

**Blocking issue (fixed):**
```markdown
Fixed in abc1234. Changed to parameterized query. Added test to verify injection prevention.
```

**Suggestion (accepted):**
```markdown
Good idea! Extracted to `validate_email()` in utils.py. See commit def5678.
```

**Suggestion (declined):**
```markdown
I considered this but decided against it because:
1. The validation logic is context-specific (different rules for admin vs user emails)
2. Extracting would require passing many parameters
3. Current duplication is intentional for clarity

Let me know if you still think extraction would be better.
```

**Question (answered):**
```markdown
Good question! I used sync instead of async here because:
- The Redis library we're using doesn't support async for pub/sub
- This is only called once during startup, not in request path
- Planning to migrate to async when we upgrade to redis-py 5.0

Does that make sense?
```

### Step 5: Re-request Review

```bash
# After addressing feedback
gh pr ready 123  # Mark as ready for re-review
```

**In comment:**
```markdown
All feedback addressed:
- ✅ SQL injection fixed (abc1234)
- ✅ Tests added (def5678)
- ✅ Documentation updated (ghi9012)
- ❓ Question about async answered above

Ready for re-review!
```

## Common PR Patterns

### Pattern 1: Small, Focused PRs

**Principle:** One PR per logical change

**Good:**
```
PR #1: feat: Add caching infrastructure
PR #2: feat: Integrate caching in API endpoints
PR #3: feat: Add cache metrics dashboard
```

**Bad:**
```
PR #1: feat: Add caching, refactor auth, update logging, fix bugs
```

### Pattern 2: Draft PRs for Early Feedback

```bash
# Create draft PR early
gh pr create --draft \
  --title "WIP: Add API caching" \
  --body "Early draft for feedback on approach"

# Get early feedback
# Iterate based on feedback

# Mark as ready when done
gh pr ready 123
```

### Pattern 3: Stacked PRs

**For large features:**
```
PR #1: Base infrastructure (merge to develop)
  ↓
PR #2: Core feature (based on PR #1, merge after PR #1)
  ↓
PR #3: Additional capabilities (based on PR #2, merge after PR #2)
```

**Creating stacked PRs:**
```bash
# PR #1
git checkout develop
git checkout -b feature/cache-base
# implement base
git push origin feature/cache-base
gh pr create --title "feat: Add caching base infrastructure"

# PR #2 (based on PR #1)
git checkout feature/cache-base
git checkout -b feature/cache-endpoints
# implement endpoints
git push origin feature/cache-endpoints
gh pr create --title "feat: Integrate caching in endpoints" --base feature/cache-base

# When PR #1 merges:
git checkout feature/cache-endpoints
git rebase origin/develop
git push --force-with-lease origin feature/cache-endpoints
# Update PR #2 base to develop
```

## PR Size Guidelines

**Ideal PR sizes:**
- **Tiny:** <50 lines (quick review)
- **Small:** 50-200 lines (30 min review)
- **Medium:** 200-500 lines (1-2 hour review)
- **Large:** 500-1000 lines (2-4 hour review, consider splitting)
- **Huge:** >1000 lines (very hard to review, should split)

**When PR is too large:**
1. **Split by functionality:** Separate independent changes
2. **Split by layer:** Infrastructure PR, then feature PR
3. **Split by phase:** Base implementation, then enhancements
4. **Use feature flags:** Merge incomplete feature with flag off

## Merging a Pull Request

### Pre-Merge Checklist

- [ ] All CI checks passing
- [ ] Required approvals received
- [ ] No unresolved conversations
- [ ] Branch up to date with base
- [ ] No merge conflicts
- [ ] Tests passing
- [ ] Documentation updated

### Merge Strategies

**1. Squash Merge (recommended for features)**
```bash
gh pr merge --squash --delete-branch

# Squashes all commits into one
# Clean history
# Loses detailed commit history
```

**Use when:**
- Feature has many small commits
- Commit history is messy
- Want clean main branch history

**2. Merge Commit**
```bash
gh pr merge --merge

# Preserves all commits
# Creates merge commit
# Full history retained
```

**Use when:**
- Commits are well-structured
- Want to preserve detailed history
- Multiple contributors

**3. Rebase Merge**
```bash
gh pr merge --rebase

# Replays commits on top of base
# No merge commit
# Linear history
```

**Use when:**
- Want linear history
- Commits are clean
- Single contributor

### After Merge

**1. Delete branch:**
```bash
git branch -d feature/my-feature  # Local
git push origin --delete feature/my-feature  # Remote

# Or via GitHub CLI
gh pr merge --delete-branch
```

**2. Update local develop:**
```bash
git checkout develop
git pull origin develop
```

**3. Release worktree:**
```bash
cd <project-root>/my-repo
git worktree remove <project-root>/worker-agents/agent-003/my-repo

# Update pool status to FREE
```

**4. Close related issues:**
```bash
# If PR fixes issue
# Add to PR description:
Fixes #123
Closes #456

# Issues auto-close on merge
```

## PR Anti-Patterns

### Anti-Pattern 1: "Drive-by" Reviews

**Problem:** Quick "LGTM" without thorough review

**Solution:** Take time to understand changes, test locally if needed

### Anti-Pattern 2: Rubber Stamping

**Problem:** Approve everything without critical evaluation

**Solution:** Actually review code, provide constructive feedback

### Anti-Pattern 3: Nit-Picking

**Problem:** Block PR on minor style issues

**Solution:** Use "suggestion" comments for minor issues, only block on critical issues

### Anti-Pattern 4: Defensive Responses

**Problem:** Author defensive about feedback

**Solution:** Remember review is collaborative, feedback improves code

### Anti-Pattern 5: Review Limbo

**Problem:** PR sits waiting for review for days/weeks

**Solution:** Set SLA for review response (e.g., 24 hours)

## Troubleshooting

### Problem: CI Failing

```bash
# View CI logs
gh pr checks 123

# Run locally
pytest  # Or whatever CI runs

# Fix and push
git add fixed-file.py
git commit -m "fix: Resolve failing test"
git push origin feature/my-branch
```

### Problem: Merge Conflicts

```bash
# Update from base branch
git fetch origin
git rebase origin/develop

# Resolve conflicts
# Edit files, remove conflict markers

# Continue
git add resolved-file.py
git rebase --continue

# Force push (rewriting history)
git push --force-with-lease origin feature/my-branch
```

### Problem: Reviewer Unresponsive

```bash
# Ping reviewer
gh pr comment 123 --body "@reviewer ping for review when you have a moment"

# Or request different reviewer
gh pr edit 123 --add-reviewer other-reviewer
```

### Problem: Disagreement on Approach

**Solution:**
1. Discuss in PR comments
2. If can't resolve, schedule meeting
3. Document decision in PR
4. Defer to code owner or tech lead if needed

## Summary

**PR Creation:**
- Clear title and description
- Self-review before creating
- Assign appropriate reviewers
- Keep PRs small and focused

**PR Review:**
- Check correctness, quality, testing, security
- Be constructive and specific
- Explain why, suggest solutions
- Approve when criteria met

**PR Response:**
- Address all blocking issues
- Consider suggestions thoughtfully
- Answer questions clearly
- Re-request review when ready

**PR Merge:**
- Verify all checks passing
- Choose appropriate merge strategy
- Delete branch after merge
- Release worktree

**Key Principles:**
- PRs are conversations, not submissions
- Small, focused PRs are easier to review
- Constructive feedback improves code quality
- Review is collaborative learning

**Remember:**
> The best PRs are easy to review: small, focused, well-tested, and clearly explained.
> The best reviews are constructive: specific, helpful, and respectful.
