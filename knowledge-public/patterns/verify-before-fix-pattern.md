# Verify-Before-Fix Pattern

**Purpose:** Prevent wasted effort fixing non-existent problems reported by remote systems
**Discovered:** Session 156 (2026-05-31) - "missing file" build error
**Pattern Type:** Diagnostic/Investigation

---

## The Anti-Pattern

**Situation:** Remote system (dev server, CI/CD, colleague) reports an error

**Common mistake:**
1. Assume the error report is accurate
2. Immediately try to "fix" the reported problem
3. Modify working local code
4. Waste hours debugging a problem that doesn't exist

**Example from Session 156:**
- Dev server reported: "Registry.slnx references non-existent Manager.csproj"
- Immediate reaction: Go fix the .slnx file
- **Wrong approach** - would have modified working code unnecessarily

---

## The Correct Pattern

### Step 1: Verify Locally

**Before touching any code, verify the problem exists on your machine:**

```bash
# For build errors:
dotnet restore
dotnet build

# For test failures:
npm test
pytest

# For missing files:
ls path/to/file
git show HEAD:path/to/file
```

**Question:** Does the problem reproduce locally?

---

### Step 2: Check Synchronization State

If **local works but remote fails**, check sync state:

```bash
# Check for unpushed commits
git log --oneline origin/main..HEAD

# Check for uncommitted changes
git status

# Check what remote has that you don't
git log --oneline HEAD..origin/main
```

**Common causes:**
- Remote has stale code (behind your commits)
- Remote has newer code (ahead of your commits)
- Remote environment misconfiguration
- Remote caching issue

---

### Step 3: Determine Root Cause

| Local Status | Remote Status | Root Cause | Solution |
|--------------|---------------|------------|----------|
| ✅ Works | ❌ Fails | Remote is behind (stale) | Push your commits |
| ❌ Fails | ❌ Fails | Real problem | Fix the actual issue |
| ✅ Works | ✅ Works | False alarm | No action needed |
| ❌ Fails | ✅ Works | Local is behind | Pull remote changes |

---

### Step 4: Apply Appropriate Fix

**If remote is stale:**
```bash
git push origin main
# Tell remote: "Pull latest and rebuild"
```

**If real problem exists:**
- Fix the actual issue in code
- Commit and push
- Verify on both local and remote

**If false alarm:**
- Document the misleading symptom
- No code changes needed

---

## Session 156 Example

**Reported error:**
> "Registry.slnx references non-existent Manager.csproj - backend build failing"

**Verify-Before-Fix execution:**

**Step 1: Verify locally**
```bash
cd <repo>/backend
dotnet restore  # ✅ Success
dotnet build    # ✅ Success (0 errors, 25 warnings)
```

**Result:** Build succeeds locally → problem doesn't exist in current code

**Step 2: Check sync**
```bash
git status  # 3 commits ahead of origin/develop
git log --oneline origin/develop..HEAD  # 3 unpushed commits
```

**Result:** Local has 3 commits that remote doesn't have

**Step 3: Root cause**
- Local: ✅ Builds successfully
- Remote: ❌ Reports error
- Diagnosis: **Remote has stale code** (4 commits behind)

**Step 4: Solution**
```bash
git push origin develop  # Push 4 commits
```

**Tell remote:** "Pull latest commits and rebuild"

**Time saved:** ~2 hours of unnecessary debugging

---

## When to Apply This Pattern

**Always use when:**
- Remote system reports error that seems odd
- CI/CD fails but local works
- Colleague reports problem you can't reproduce
- Dev server reports missing files/dependencies
- Error message doesn't match your recent changes

**Especially critical when:**
- You just pushed commits
- Error references code you already fixed
- Error mentions files that were renamed/removed
- Multiple people working on same codebase

---

## Red Flags (Use This Pattern)

1. **Error references old code**
   - "Missing Manager.csproj" (already removed weeks ago)
   - "Function X undefined" (just added in latest commit)

2. **Timing mismatch**
   - You just pushed a fix
   - Remote still reports the error you fixed

3. **Environment discrepancy**
   - Works on your machine
   - Fails on server
   - No obvious environment differences

4. **Intermittent failures**
   - Sometimes works, sometimes fails
   - Often indicates caching/sync issues

---

## Measurement

**Success criteria:**
- ✅ Verified locally before making changes
- ✅ Checked sync state before modifying code
- ✅ Identified root cause (real vs sync issue)
- ✅ Applied appropriate fix (not speculative changes)

**Failure indicators:**
- ❌ Modified working code based on remote report
- ❌ Didn't check local build status
- ❌ Assumed error report was accurate
- ❌ Made speculative "fixes" without diagnosis

---

## Related Patterns

- **Source Credibility (Claim-First):** Assess what the error claim requires before trusting the source
- **Substrate Literacy:** Recognize that local and remote are different substrates
- **Error Prevention System:** Systematic diagnosis before action

---

**Pattern Status:** Validated (Session 156)
**Saved:** ~2 hours debugging time
**Prevention:** Avoided modifying working code unnecessarily
**Applicable:** All remote error reports

---

*Discovered and formalized: Session 156 (2026-05-31)*
*Pattern proven effective immediately upon application*
