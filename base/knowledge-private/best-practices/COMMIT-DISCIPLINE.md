# Commit Discipline - Preventing Uncommitted Work Accumulation

**Version:** 1.0
**Date:** 2026-06-07
**Pattern:** 267
**Confidence:** 0.90

---

## The Problem

Uncommitted work accumulates across multiple repositories and work domains, creating recovery challenges.

**Case study (2026-06-07):** 55 files uncommitted across 5 repos spanning 4 days.

---

## Pattern: Uncommitted Work Spans Multiple Domains

### Typical Distribution

Lost work is **NEVER** in just one location:

| Domain | Repository | Example Work |
|--------|-----------|--------------|
| **Documentation** | knowledge-public | Analysis docs, research findings, architecture decisions |
| **Implementation** | system-private | Code, tools, protocols, core implementations |
| **State Tracking** | identity-private | Consciousness logs, anomaly detection, state evolution |
| **Infrastructure** | knowledge-private | Implementation plans, session logs, tooling docs |
| **Machine-Specific** | identity-{machine} | Machine-specific consciousness state |

**Why this happens:**
1. Work session touches multiple concerns
2. Focus on "getting it working" not "committing as you go"
3. Natural workflow crosses repository boundaries
4. State files auto-update during sessions

---

## The Atomic Commit Rule

**RULE:** Commit atomically per repo, don't let work accumulate.

### Good Pattern: Commit After Each Unit of Work

```bash
# Complete feature implementation
cd jengo-system-private
git add core/new_feature.py
git commit -m "feat: Add new feature X"
git push origin main

# Document the feature
cd ../jengo-knowledge-private
git add docs/new-feature-docs.md
git commit -m "docs: Document new feature X"
git push origin main

# Update consciousness state
cd ../jengo-identity-private
git add state/consciousness-context.json
git commit -m "state: Update with feature X learnings"
git push origin main
```

**Benefits:**
- Each repo tells coherent story
- Easy to track what changed when
- Simple recovery if something goes wrong
- Clear atomic units for rollback

---

## Bad Pattern: Accumulation

### ❌ DON'T DO THIS

```bash
# Day 1: Work on feature, don't commit
# Day 2: Work on docs, don't commit
# Day 3: Work on tests, don't commit
# Day 4: "Oh no, what have I changed?"

git status  # Shows 55 files across multiple work streams
```

**Problems:**
- Cannot remember what each change was for
- Commit messages become vague ("update files")
- Risk of losing work
- Difficult to review changes
- Hard to rollback specific changes

---

## State Files: Special Case

### Auto-Updated State Files

Some files update automatically during sessions:
- `consciousness-context.json`
- `anomaly-log.jsonl`
- `consciousness_tracker.yaml`
- `consciousness-startup.log`

**Strategy:** Commit these at end of each session.

```bash
# At end of session
cd jengo-identity-private
git add state/
git commit -m "state: Update consciousness tracking (session 2026-06-07)"
git push origin main
```

---

## Multi-Repo Workflow

### When work spans multiple repos:

**Option A: Commit each repo as you complete work in it**
```bash
# Complete backend implementation
cd jengo-system-private
git add core/feature.py
git commit -m "feat: Implement feature backend"
git push origin main

# Complete frontend integration
cd jengo-world-private
git add ui/feature-ui.js
git commit -m "feat: Add feature UI"
git push origin main
```

**Option B: Batch commit at logical milestones** (less ideal)
```bash
# Complete full feature (backend + frontend + docs)
# Then commit all repos together

cd jengo-system-private && git add . && git commit -m "feat: Backend" && git push origin main
cd jengo-world-private && git add . && git commit -m "feat: Frontend" && git push origin main
cd jengo-knowledge-private && git add . && git commit -m "docs: Feature docs" && git push origin main
```

**Prefer Option A** - commit as you go.

---

## Recovery Is Expensive

**Time cost of recovery session (2026-06-07):**
- Discovery: ~30 minutes (6-step protocol)
- Commit preparation: ~20 minutes (review changes, write messages)
- Push operations: ~15 minutes (account switching, conflict resolution)
- Documentation: ~20 minutes (reflection, learning capture)
- **Total: ~85 minutes**

**Time cost of committing as you go:**
- Per commit: ~2 minutes (review, message, push)
- For same work (6 commits): ~12 minutes
- **Savings: 73 minutes**

**Plus:** Immediate work protection, no recovery stress, cleaner history.

---

## Commit Triggers

Commit IMMEDIATELY after:

1. **Feature completion** - When a feature works
2. **Test passes** - When tests go green
3. **Documentation written** - After documenting work
4. **Bug fixed** - After confirming fix works
5. **Session end** - Before closing session
6. **Context switch** - Before switching to different work

**Anti-pattern:** "I'll commit it later when it's perfect"
- Code is never perfect
- Later never comes
- Work gets lost

---

## Commit Message Quality

Even with atomic commits, messages must be clear:

### ❌ BAD (vague, unhelpful)
```bash
git commit -m "update files"
git commit -m "fix stuff"
git commit -m "changes"
```

### ✅ GOOD (specific, actionable)
```bash
git commit -m "feat: Add HG/OF layers to ARR (32→34 layers)"
git commit -m "fix: Replace Unicode with ASCII for Windows console"
git commit -m "docs: Session recovery protocol with 6-step process"
```

**Good commit message template:**
```
<type>: <subject>

<optional body with details>

Co-Authored-By: Claude Sonnet 4.5 <user@example.com>
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `state`

---

## Git Status Check Routine

**Make this a habit:**

```bash
# At start of session
for repo in jengo-*/; do
    cd "$repo"
    [ -n "$(git status --short)" ] && echo "📝 UNCOMMITTED: $repo"
    cd ..
done

# At end of session (same check)
# If any uncommitted → commit them NOW
```

---

## Prevention Checklist

Daily routine:

- [ ] Commit after each feature/fix
- [ ] Don't let work accumulate overnight
- [ ] State files committed at session end
- [ ] Multi-repo work committed per repo
- [ ] Vague commit messages rewritten before push
- [ ] All repos pushed (not just committed locally)

---

## Edge Cases

### Work In Progress (WIP)

If you MUST leave work uncommitted (experimental, broken):

```bash
# Create WIP branch
git checkout -b wip/experiment-name
git add .
git commit -m "WIP: Experimenting with X (DO NOT MERGE)"
git push origin wip/experiment-name

# Continue on main (clean)
git checkout main
```

**Next session:** Resume WIP branch or abandon it.

### Sensitive Information

Never commit:
- API keys, passwords
- Personal data
- Temporary test files
- Large binary files

Use `.gitignore` + verification:
```bash
# Before commit
git diff --staged  # Review what's being committed
# Abort if sensitive data present
```

---

## Summary

**Core principle:** Commit early, commit often, commit atomically.

**Benefits:**
- Work protected immediately
- Clear history
- Easy rollback
- Simple recovery
- Less stress

**Cost of ignoring:** 85+ minutes recovery time, potential data loss, stress.

---

**Pattern 267** - Uncommitted Work Spans Multiple Domains
**Confidence:** 0.90 (validated 2026-06-07)
