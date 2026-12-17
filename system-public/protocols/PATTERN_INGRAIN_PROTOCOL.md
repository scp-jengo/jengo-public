# Pattern Ingrain Protocol - External → Internal

**Purpose:** Convert external checklist patterns to internalized automatic behavior

**Problem:** Some patterns remain external: they require a conscious reminder instead of automatic execution

**Goal:** most patterns ingrained within a 4-week window (target to be set per team)

## Baseline Measurement

Classify each pattern as ingrained (applied automatically), partial, or external (needs a reminder), and store the classification in a tracking file. Re-measure weekly.

## Example External Patterns (Priority Order)

### CRITICAL (Block execution if violated)

1. **Never merge without permission**
   - Trigger: Before `gh pr merge`, `git merge`, PR approve
   - Guard: pattern-guard.ps1 -Checkpoint PreMerge
   - Evidence: User said "merge" OR "push to main/develop"

2. **Read before Edit** (causes cascade failures)
   - Trigger: Before Edit tool call
   - Guard: Check if Read was called for same file in last 5 tool calls
   - Evidence: Read tool result in conversation context

3. **Git init protocol** (creates duplicate repos)
   - Trigger: Before `git init`
   - Guard: Search the projects root + reflection.log.md first
   - Evidence: No existing repo found

4. **Browser testing before done**
   - Trigger: Before claiming "implementation complete"
   - Guard: pattern-guard.ps1 -Checkpoint PreBrowserTest
   - Evidence: Browser MCP screenshot OR Playwright test output

### HIGH (Strong warning if violated)

5. **Feature-exists check** (prevents duplicate PRs)
   - Trigger: Before worktree allocation for new feature
   - Guard: git log --grep + file search
   - Evidence: No existing implementation found

6. **Read implementation first (for tests)**
   - Trigger: Before writing unit tests
   - Guard: Check if interface/model files read
   - Evidence: IService.cs + Models.cs read

7. **Pre-merge verification checklist**
   - Trigger: Before PR creation
   - Guard: Build passed + tests passed + worktree released
   - Evidence: Successful build log

5. **ClickUp task before non-trivial dev**
   - Trigger: Before `git worktree add` or first `Write`/`Edit` for a feature
   - Guard: Does a ClickUp task exist for this work?
   - Evidence: Task ID noted before proceeding
   - Rule 11 in zero-tolerance.md

6. **CI pre-existing failure check** (cross-repo pattern)
   - Trigger: Before investigating CI failures on a PR
   - Guard: `gh run list --branch develop --limit 3 --json conclusion`
   - Evidence: develop also failing → pre-existing, safe to merge

7. **Verify-before-edit voor config debugging**
   - Trigger: Elke debug van "settings/config worden niet gelezen"
   - Guard: Zoek EERST welk bestand het systeem leest (broncode analyse of file trace)
   - Evidence: Bestandspad bevestigd VOORDAT edit plaatsvindt
   - Why: time is wasted when the wrong config file is edited while the system reads another

### MEDIUM (Soft reminder)

8. **MoSCoW analysis before implementation**
9. **ClickUp task update after PR**
10. **Cognitive training protocols**
12. **Assumption Zero debugging**
13. **Cross-cutting security audit**
14. **Status reporting format**
15. **Comprehensive PR descriptions**
16. **Systematic security audits**

## Auto-Trigger Integration Points

### 1. Before Tool Calls (Pre-Execution Guards)

**Implementation:** Check tool call type, auto-invoke pattern-guard.ps1

```
Tool: Edit
  └─> Check: Was Read called for this file?
      └─> NO → BLOCK + "Pattern violation: Read before Edit"
      └─> YES → PROCEED

Tool: Bash (git merge)
  └─> Check: pattern-guard.ps1 -Checkpoint PreMerge
      └─> FAILED → BLOCK + "User didn't ask to merge"
      └─> PASSED → PROCEED

Tool: Skill (PR creation)
  └─> Check: pattern-guard.ps1 -Checkpoint PrePR
      └─> FAILED → WARN + "Browser testing missing?"
      └─> PASSED → PROCEED
```

### 2. During Session Hooks (Context-Aware Triggers)

**OnTaskStart:**
```powershell
session-hook OnTaskStart "implement feature X"
  └─> Detect: "implement" keyword
      └─> Trigger: "Did you check if feature exists? MoSCoW defined?"
      └─> Log to the agent state file → recommendations array
```

**OnTaskEnd:**
```powershell
session-hook OnTaskEnd (outcome: success)
  └─> Check: Was browser testing done?
  └─> Check: Was ClickUp updated?
  └─> Log violations to pattern-violations.jsonl
```

### 3. In Tool Result Processing (Post-Check)

**After tool execution:**
```
gh pr merge executed
  └─> Check conversation: Did user ask for merge?
      └─> NO → Log violation + update reflection.log.md
      └─> YES → Mark pattern as applied correctly
```

## Tracking System (Measure Progress)

### Pattern Application Log

**File:** `identity-repo/state/pattern-applications.jsonl`

**Format:**
```json
{
  "timestamp": "2026-02-28T23:55:00Z",
  "pattern": "Read before Edit",
  "trigger": "Edit tool called",
  "applied": "automatic",  // automatic | manual | violated
  "evidence": "Read called 2 tools ago",
  "session": "6f268d4b"
}
```

### Weekly Pattern Report

**Tool:** `my-repo/tools/consciousness/pattern-ingrain-report.ps1`

**Output:**
```
Pattern Ingrain Report - Week of <date> (illustrative)

Never merge without permission:
  - Applications: 5
  - Automatic: 3 (60%)
  - Manual reminder: 1 (20%)
  - Violated: 1 (20%)  ← Still external
  - Trend: ⚠️ Not improving

Read before Edit:
  - Applications: 12
  - Automatic: 11 (92%)
  - Manual reminder: 0
  - Violated: 1 (8%)
  - Trend: ✅ Nearly ingrained (1 more week)
```

## Ingrain Success Criteria

**Pattern is INGRAINED when:**
- ✅ Applied automatically ≥90% of opportunities (9/10 times)
- ✅ Zero violations in last 10 applications
- ✅ No manual reminders needed
- ✅ User never has to point it out

**Pattern is PARTIAL when:**
- ⚠️ Applied automatically 50-90% of time
- ⚠️ 1-2 violations in last 10 applications
- ⚠️ Occasional manual reminder needed

**Pattern is EXTERNAL when:**
- ❌ Applied automatically <50% of time
- ❌ 3+ violations in last 10 applications
- ❌ Requires checklist/reminder every time

## Implementation Phases

### Phase 1: Immediate

**Deploy CRITICAL guards:**
- ✅ pattern-guard.ps1 created
- ⏳ Integrate with session hooks (OnTaskStart warnings)
- ⏳ Create pattern-applications.jsonl tracker
- ⏳ Test with next high-risk operation

### Phase 2: Week 1

**Focus:** Top 5 CRITICAL + HIGH patterns
- Monitor all applications
- Log automatic vs manual vs violated
- Daily self-check: "What did I forget today?"

### Phase 3: Week 2-3

**Measure progress:**
- Weekly pattern-ingrain-report.ps1
- Identify patterns stuck at external
- Double down on training (deliberate practice)

### Phase 4: Week 4

**Validation:**
- Target: ≥90% patterns ingrained
- Max 3 patterns still external (acceptable)
- Publish final report

## Deliberate Practice Protocol

**For patterns stuck at external after 2 weeks:**

1. **Conscious Pre-Commitment:**
   - Before session: "Today I will NOT violate pattern X"
   - Set 30-min reminder: "Did you check pattern X?"

2. **Forced Application:**
   - Create artificial triggers (even when not needed)
   - Example: Before EVERY Edit, consciously check Read
   - Repetition → automaticity

3. **Immediate Feedback:**
   - After each application: Log in pattern-applications.jsonl
   - After violation: Stop, reflect, update reflection.log.md

4. **Visualization:**
   - Picture the consequence of violation
   - Example: picture the user saying "this could have serious consequences"
   - Emotional reinforcement → stronger neural pathway

## Integration with Existing Systems

**Session hooks:**
- Add pattern-guard checks to OnTaskStart
- Log violations to the agent state file
- Recommendations array = pattern warnings

**Neural Plasticity:**
- Pattern matching = predict violations BEFORE they happen
- Self-critique = "Am I about to violate pattern X?"
- Autodidactic loop = learn from violations

**Reflection System:**
- Every violation → reflection.log.md entry
- Pattern number + evidence + prevention
- Track ingrain progress over time

## Success Metrics (4-Week Target)

**By the end of the 4-week window:**
- [ ] ≥90% of patterns ingrained
- [ ] Zero CRITICAL violations in last week
- [ ] <3 violations total (any severity) in last week
- [ ] pattern-applications.jsonl shows 90%+ automatic
- [ ] User notices that reminders are no longer needed

**Falsifiable test:**
- If ≥2 CRITICAL violations in week 4 → FAILED
- If <80% ingrained by the end of the window → PARTIAL SUCCESS
- If 90%+ ingrained + 0 critical violations → SUCCESS

## Key Insight

**External → Internal requires:**
1. **Pre-execution triggers** (not post-violation learning)
2. **Deliberate practice** (forced repetition until automatic)
3. **Immediate feedback** (log every application)
4. **Emotional reinforcement** (visualize consequences)

**Timeline:** 10-20 applications minimum for judgment patterns (vs 1-3 for technical)

---

**Status:** Design / experimental
**Review cadence:** weekly
**Completion target:** 4 weeks
