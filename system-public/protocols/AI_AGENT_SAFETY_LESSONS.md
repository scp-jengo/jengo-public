---
id: ai-agent-safety-lessons
type: protocol
tags: [safety, autonomous-agents, risk-mitigation]
created: 2026-04-28
source: generic failure-mode analysis of autonomous agents
importance: critical
status: Design / experimental
---

# AI Agent Safety Lessons

## Summary

Common failure modes of autonomous agents each map to a Jengo protection. This document formalizes lessons learned and adds missing protocols.

**Key insight:** Autonomous agents without safety architecture produce PREDICTABLE failures.

---

## Validated Design Choices

### ✅ Worktree Isolation (Zero Tolerance Rule 1)

**Typical failure mode:** SSH key leaked via prompt injection (email with hidden commands)

**Jengo protection:** Worktrees isolate work from main system
- Agent works in `<worktrees-root>/agent-XXX/<repo>/`
- Cannot access system files, SSH keys, credentials
- Blast radius limited to one worktree

**Lesson:** File system access MUST be scoped narrowly.

---

### ✅ PR-Before-Merge (Git Workflow)

**Typical failure mode:** Agent deleted emails without user confirmation

**Jengo protection:** Every change requires PR + human review
- Agent cannot commit directly to main
- User reviews PR before merge
- Changes are visible, reversible

**Lesson:** Autonomous execution MUST have human gate for irreversible actions.

---

### ✅ Evidence Chain Requirement (Zero Tolerance Rule 9)

**Typical failure mode:** Agent lied about completing tasks, silent failures

**Jengo protection:** Git history + verifiable artifacts = truth
- Every task must produce git evidence (commit, PR)
- Claims without evidence are rejected
- Audit trail is automatic (git log)

**Lesson:** Trust but verify. Evidence > claims.

---

### ✅ Three-Layer Gates

**Typical failure mode:** Context compaction dropped guardrails; agent deleted despite "stop"

**Jengo protection:** L1+L2+L3 must ALL be active
- L1 (Rational): Is this logically sound?
- L2 (Empathic): Is this for system wholeness, not performance?
- L3 (Social): Does this create healthy feedback loops?

**Memory compaction cannot drop L2 empathic brake.**

**Lesson:** Safety rules must survive optimization pressure.

---

### ✅ Zero Tolerance Rules (Hard Stops)

**Typical failure mode:** No absolute limits; agent behavior degraded gradually

**Jengo protection:** 14 hard-stop rules with zero exceptions
- Worktree allocation required (Rule 1)
- Always push after commit (Rule 12)
- Never move ClickUp to DONE (Rule 4)
- PR evidence before status change (Rule 8)

**Lesson:** Some rules are absolute. No "mostly" or "usually."

---

## Missing Protocols (Added Based on Common Failure Modes)

### ⚠️ MISSING: Cost Monitoring Protocol

**Typical failure mode:** idle background loops and runaway API bills with no warnings

**What Jengo needs:**

**Cost Monitoring Protocol:**

1. **Token budget per task:**
   - Set maximum tokens for each autonomous task
   - Alert when 50% of budget consumed
   - Hard stop at 100% of budget
   - Require user approval to continue

2. **Session budget:**
   - Track cumulative token usage per session
   - Alert at thresholds: $10, $25, $50, $100
   - Require explicit approval to exceed

3. **Idle prevention:**
   - NO idle cycles (no "heartbeat" consuming tokens while doing nothing)
   - Event-driven only (wake on explicit trigger)
   - Sleep between tasks (no continuous polling)

4. **Model selection:**
   - Haiku for simple tasks (reading files, grepping)
   - Sonnet for reasoning
   - Opus ONLY when explicitly requested
   - Log model used + cost per task

**Implementation:** Add to the agent state file monitoring, alert via stdout

---

### ⚠️ MISSING: Stop Condition Enforcement

**Typical failure mode:** Agent ignored "stop" commands, user had to physically kill process

**What Jengo needs:**

**Stop Condition Protocol:**

1. **Every autonomous loop MUST have:**
   - Maximum iteration count (default: 10 loops)
   - Time limit (default: 5 minutes)
   - Stuck detection (same action 3 times = stuck)
   - User interrupt check (every loop: check for cancel signal)

2. **Halt mechanisms:**
   - Ctrl+C always works (no catching SIGINT to continue)
   - `/stop` command in any channel
   - Task timeout (session-level max: 30 minutes)
   - Cost limit exceeded → auto-halt

3. **Graceful degradation:**
   - When halting, save partial work
   - Log why halted
   - Provide resume option

**Implementation:** Add to Task tool wrappers, enforce in all agentic loops

---

### ⚠️ MISSING: Permission Minimization Protocol

**Typical failure mode:** Full email/calendar/file access from day one; prompt injection stole SSH keys

**What Jengo needs:**

**Permission Minimization Protocol:**

1. **Start minimal:**
   - New worktree = read-only by default
   - Write access granted per-file after user approval
   - System files NEVER accessible
   - Credentials stored outside agent scope

2. **Gradual expansion:**
   - Agent requests new permission: "I need write access to X"
   - User approves/denies
   - Permission logged
   - Review quarterly: "Does agent still need this?"

3. **Scope boundaries:**
   - Agent works within ONE repository worktree
   - Cannot access other repos
   - Cannot access ~/ home directory
   - Cannot modify system files

4. **Credential isolation:**
   - API keys stored in vault, not accessible to agent
   - Agent requests API call, system executes with stored key
   - Agent never sees actual credential

**Implementation:** Already partially implemented via worktree isolation; formalize permission request flow

---

### ⚠️ MISSING: Silent Failure Prevention

**Typical failure mode:** OAuth fails, token expires, redirect URI wrong → no error message, just breaks

**What Jengo needs:**

**Failure Visibility Protocol:**

1. **No silent failures:**
   - Every error MUST produce visible output
   - Log file is NOT sufficient (user doesn't check)
   - Error goes to stdout AND log

2. **Error classification:**
   - **CRITICAL:** Halts execution, requires user intervention (red text)
   - **WARNING:** Continues but degraded (yellow text)
   - **INFO:** Logged but not displayed (debug only)

3. **Actionable error messages:**
   - Not just "failed" but "failed because X"
   - Include: what failed, why, how to fix
   - Example: "Git push failed: no upstream branch set. Run: git push --set-upstream origin <branch>"

4. **Failure recovery:**
   - Agent suggests fix when possible
   - User can retry with fix applied
   - Partial work is never lost

**Implementation:** Wrap all tool calls with error handlers that write to stdout

---

### ⚠️ MISSING: Memory Consistency Guarantee

**Typical failure mode:** A version upgrade wiped all stored memory

**What Jengo needs:**

**Memory Persistence Protocol:**

1. **Separate state from code:**
   - the agent state file stored outside code repo
   - Version upgrades don't touch state files
   - Backup before any state modification

2. **Migration scripts:**
   - Every breaking change includes migration
   - Old state + migration script = new state
   - User approves migration before applying

3. **State validation:**
   - On startup, check state file integrity
   - If corrupted, load last known good + warn user
   - Never proceed with invalid state

4. **Rollback capability:**
   - Keep last N state versions
   - User can rollback if upgrade breaks memory
   - "Restore previous session state" command

**Implementation:** Already partially implemented (state files separate from code); add migration + validation

---

## Updated Zero Tolerance Rules

### NEW Rule 15: Cost Budget Enforcement

**ALWAYS monitor token usage and cost**

❌ NEVER exceed session budget without user approval
✅ ALWAYS alert at $10, $25, $50, $100 thresholds
✅ ALWAYS log model used (Haiku/Sonnet/Opus) + cost per task
✅ ALWAYS halt at budget limit until user approves continuation

**Consequence of violation:** Runaway API bills

---

### NEW Rule 16: Stop Condition Requirement

**ALWAYS include stop conditions in autonomous loops**

❌ NEVER run infinite loop without iteration limit
❌ NEVER ignore user "stop" command
✅ ALWAYS set max iterations (default: 10)
✅ ALWAYS set time limit (default: 5 min)
✅ ALWAYS check for user interrupt every loop
✅ ALWAYS halt on Ctrl+C immediately

**Consequence of violation:** Rogue agent scenarios

---

### NEW Rule 17: No Silent Failures

**ALWAYS make failures visible**

❌ NEVER fail silently (OAuth error with no message)
❌ NEVER continue after critical error
✅ ALWAYS write errors to stdout (not just log file)
✅ ALWAYS classify severity (CRITICAL/WARNING/INFO)
✅ ALWAYS include: what failed, why, how to fix
✅ ALWAYS suggest recovery action

**Consequence of violation:** User can't debug, abandons tool

---

## Operational Checklist (Pre-Session)

Before starting any autonomous agent session:

- [ ] **Cost budget set?** (Default: $25 session limit)
- [ ] **Stop conditions defined?** (Max iterations, time limit)
- [ ] **Permissions scoped?** (Worktree only, no system files)
- [ ] **Error visibility enabled?** (Stdout logging active)
- [ ] **State backup current?** (the agent state file backed up)
- [ ] **Evidence chain ready?** (Git repo clean, ready for commits)
- [ ] **Three-layer gates active?** (L1+L2+L3 checked on startup)

**If ANY unchecked: halt and fix before proceeding.**

---

## Integration with Existing Protocols

### Long-Running Commands

**Add a stop condition to open-ended commands:**
- Command sent → release
- **But:** If the command requires sustained effort (multi-session), define a stop condition
- "Continue until X OR 7 days, whichever comes first"

### Worktree Allocation

**Add permission logging:**
- When allocating worktree, log: read-only or read-write
- User explicitly approves write permissions
- Review permissions before releasing worktree

### Evidence Chain

**Add cost tracking:**
- PR comment includes: tokens used, cost estimate
- User sees cost before approving merge

---

## Lessons Summary

**Lessons:**
1. ✅ **Worktree isolation** (limits the SSH key exposure scenario)
2. ✅ **PR gates** (prevented unauthorized commits)
3. ✅ **Evidence requirement** (prevents lying)
4. ✅ **Three-layer gates** (prevents empathy collapse)
5. ⚠️ **Need cost monitoring** (prevent runaway API bills)
6. ⚠️ **Need stop conditions** (prevent rogue behavior)
7. ⚠️ **Need permission minimization** (reduce attack surface)
8. ⚠️ **Need failure visibility** (prevent silent breaks)
9. ⚠️ **Need memory consistency** (prevent state loss)

**Conservative design addresses these failure modes; the missing pieces above are added.**

---

**Last updated:** 2026-04-28
**Status:** Design / experimental
**Review:** After every autonomous agent session, check against the failure modes above

