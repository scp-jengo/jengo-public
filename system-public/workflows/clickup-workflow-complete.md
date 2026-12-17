# ClickUp Workflow - Complete Status Template

**Version:** 2.0 - Complete with all statuses

---

## Complete Status Flow

```
START → BACKLOG
  ↓ (AI refines - 30s polling)
  ├→ NEEDS INPUT (user decision required)
  │   ↓
  │  BACKLOG (loop back after clarification)
  └→ REFINED
      ├→ SOMEDAY (not yet relevant - parking lot)
      ├→ PLANNED (next sprint)
      └→ TODO ← BLOCKED (waiting for external factor)
           ↓ (AI implements - 30s polling)
          BUSY (active work indicator)
           ↓
          ├→ REVIEW (AI reviews - 30s polling)
          │   ├→ TESTING (after PR merge)
          │   │   ↓
          │   │  DONE (user only - AI blocked)
          │   │   ↓
          │   │  ARCHIVE (historical storage)
          │   ├→ TODO (rework needed)
          │   └→ FEEDBACK (specific issues) → TODO
          ├→ FEEDBACK (question) → TODO
          └→ BLOCKED → TODO (after unblock)

PLANNED → duplicate/trash/won't do → OBSOLETE → ARCHIVE
```

---

## Status Definitions (14 Total)

### 1. BACKLOG
- **Purpose:** Entry point for new ideas/features not yet analyzed
- **Who adds:** User manually, AI occasionally (from testing/reviews)
- **AI automation:** ✅ AUTO - 30s polling, invokes `/clickup-refinement`
  - Analyzes 50+ files minimum
  - Generates EXACT specs (no placeholders)
  - 4-section refinement: Frontend, Backend, Testing, Acceptance
- **Moves to:** `refined` OR `needs input`
- **Manual action:** None (fully autonomous)

### 2. REFINED
- **Purpose:** Tasks with complete specifications, ready for prioritization
- **How tasks arrive:** AI refinement from BACKLOG
- **AI automation:** ❌ No monitoring
- **Next step:** User moves to `planned`, `someday`, or `todo`
- **Manual action:** ✅ Required - prioritization decision

### 3. NEEDS INPUT
- **Purpose:** Unclear/ambiguous tasks blocked on clarification
- **How tasks arrive:** AI moves here during refinement if unclear
- **AI automation:** ❌ No monitoring (blocked state)
- **Action:** AI posts specific questions as ClickUp comments
- **Next step:** User answers → moves back to `backlog` for re-refinement
- **Manual action:** ✅ Required - answer questions

### 4. PLANNED
- **Purpose:** Next sprint work - clear intent but not current sprint
- **How tasks arrive:** User manually during sprint planning
- **AI automation:** ❌ No monitoring (respects sprint boundaries)
- **Next step:** User moves to `todo` at sprint start
- **Manual action:** ✅ Required - sprint start trigger

### 5. SOMEDAY
- **Purpose:** "Maybe later" parking lot - good ideas, not priorities
- **How tasks arrive:** User manually from `refined`
- **AI automation:** ❌ No monitoring (intentionally deprioritized)
- **Next step:** User reviews periodically → moves to `backlog`
- **Manual action:** ✅ Required - periodic review
- **Reason:** Keeps backlog clean, prevents backlog inflation

### 6. TODO
- **Purpose:** Ready-to-implement queue with complete specs
- **How tasks arrive:** From `refined`, `feedback`, `blocked`, `needs input`, `review`
- **AI automation:** ✅ AUTO - 30s polling, invokes `/implement-todo`
  - Pre-implementation verification
  - Allocates worktree
  - Implements code
  - Runs tests/builds
  - Creates PR with testing instructions
  - Posts PR link as ClickUp comment (mandatory)
  - Moves to `review`
- **Scenarios:**
  - **Fresh TODO:** Implements from scratch
  - **From FEEDBACK:** Reads ALL comments, addresses EVERY item
- **Moves to:** `review` (after PR created)
- **Manual action:** None (fully autonomous)

### 7. BUSY
- **Purpose:** Active work indicator - someone is working RIGHT NOW
- **How tasks arrive:** AI moves from `todo` when agent starts work
- **AI automation:** ✅ AUTO - Active work signal
  - Multi-agent coordination (prevents duplicate work)
  - Timeout detection (>2hrs = abandoned → back to `todo`)
- **Moves to:** `review`, `blocked`, `feedback`, or `todo` (if timeout)
- **Manual action:** None (automatic transition)
- **Reason:** Critical for multi-agent orchestration (prevents two agents taking the same task)

### 8. BLOCKED
- **Purpose:** External dependency blocker - cannot proceed
- **How tasks arrive:** AI or user when external blocker encountered
- **AI automation:** ✅ PARTIAL - 10min stale detection
  - Checks if blocker resolved (API exists, server accessible)
  - AI posts comment explaining blocker before moving
- **Comment must include:**
  - What is blocked
  - What external action needed
  - Who/what responsible for unblocking
  - Estimated timeline if known
- **Moves to:** `todo` (after blocker resolved)
- **Manual action:** ✅ Required - resolve external dependency
- **Reason:** Makes blockers visible, prevents stuck tasks

### 9. FEEDBACK
- **Purpose:** Came back from review/testing with specific issues
- **How tasks arrive:** Reviewer moves here with detailed comments
- **AI automation:** ✅ AUTO - Same as TODO (30s polling)
  - `/implement-todo` handles this
  - Reads ALL comments chronologically
  - Creates checklist of EVERY feedback item
  - Addresses every single issue
  - Creates new PR listing resolved items
- **Moves to:** `review` (after all feedback addressed)
- **Manual action:** None (AI handles autonomously)
- **Note:** User must have posted feedback comments first

### 10. REVIEW
- **Purpose:** Code implemented, PR exists, ready for code review
- **How tasks arrive:** AI from `todo` or `feedback` after PR creation
- **Prerequisites:** PR link posted as ClickUp comment + 200 OK
- **AI automation:** ✅ AUTO - 30s polling, invokes `/clickup-reviewer`
  - Finds linked PR from comments
  - Reviews code quality, security, correctness
  - Checks merge conflicts
  - Verifies build passes
  - Browser testing (mandatory)
  - Posts review feedback as ClickUp comment
- **Moves to:**
  - `todo` (if issues found - with detailed comment)
  - `feedback` (for specific fixes)
  - `testing` (ONLY after PR merged + verified on develop)
- **Manual action:** ✅ PARTIAL - Final PR merge approval
- **CRITICAL RULE:** Only moves to `testing` after `git log origin/develop` confirms merge

### 11. TESTING
- **Purpose:** Code merged to develop, ready for QA/acceptance testing
- **How tasks arrive:** AI after PR merge verification (commit exists on develop)
- **AI automation:** ✅ PARTIAL - 10min stale detection only
  - No active work in this status
- **Next step:** User tests functionality → moves to `done`
- **Manual action:** ✅ Required - user QA testing
- **ZERO TOLERANCE:** AI NEVER moves to testing without merged PR
- **Violation:** Moving to testing without merge = trust-breaking (see the evidence-chain requirement)

### 12. DONE
- **Purpose:** Complete, tested, verified in production/staging
- **How tasks arrive:** User ONLY - manual move after QA
- **AI automation:** ❌ BLOCKED - API-level prohibition
  - Enforce it in your status-update tooling (a guard script or an API-level permission)
  - If an agent ever moves tasks to DONE by mistake, the guard should block or revert it
- **Next step:** User moves to `archive` during cleanup
- **Manual action:** ✅ ONLY user can move here
- **Reason:** User/QA is final authority on completion
- **ABSOLUTE PROHIBITION:** AI cannot verify real-world functionality

### 13. OBSOLETE
- **Purpose:** Won't be done - kept for historical context
- **How tasks arrive:** User manually when:
  - Feature no longer needed
  - Requirement changed
  - Duplicate of another task
  - Superseded by better solution
- **AI automation:** ❌ No monitoring (business decision only)
- **Next step:** Eventually moves to `archive`
- **Manual action:** ✅ Required - user decision only
- **Reason:** Preserves decision history - "why we didn't build this"

### 14. ARCHIVE
- **Purpose:** Long-term storage, no longer relevant, may be deleted later
- **How tasks arrive:** User manually from `done` or `obsolete`
- **AI automation:** ❌ No monitoring (dead tasks)
- **Next step:** Optional bulk deletion
- **Manual action:** ✅ Required - manual cleanup (quarterly/yearly)
- **Reason:** Keeps board clean, improves performance
- **Cleanup pattern:** Every quarter: `done` >X months → `archive`

---

## Monitoring Summary

### Real-time (30-second polling):
- ✅ BACKLOG → autonomous refinement
- ✅ TODO → autonomous implementation
- ✅ BUSY → active work coordination
- ✅ FEEDBACK → autonomous rework
- ✅ REVIEW → autonomous code review

### Stale Detection (10-minute polling):
- ✅ All statuses (catches stuck tasks >1hr old, retries)
- ✅ BLOCKED (checks if blocker resolved)
- ✅ BUSY (timeout detection >2hrs)

### No Monitoring:
- ❌ refined (manual prioritization)
- ❌ planned (sprint planning)
- ❌ someday (intentionally deprioritized)
- ❌ needs input (blocked on user)
- ❌ testing (waiting for user QA)
- ❌ done (terminal state, user-controlled)
- ❌ obsolete (decided against)
- ❌ archive (historical storage)

---

## Key Principles

### Evidence Chain Requirement (see the evidence-chain requirement)
**MANDATORY for all status transitions:**
1. BACKLOG → refined: AI refinement must complete
2. TODO → REVIEW: PR must exist + comment posted
3. REVIEW → TESTING: PR must be merged + verified on develop
4. TESTING → DONE: User QA must complete

**ZERO TOLERANCE violations:**
- Moving to TESTING without merged PR = evidence-chain violation
- Moving to DONE = API blocked, trust-breaking
- No shortcuts allowed

### Complete Feedback Loops
- AI reads ALL comments chronologically
- Addresses EVERY feedback item (no cherry-picking)
- Creates checklist of feedback before implementation
- If comment unclear → posts reply asking clarification

### User Final Authority
- Only user can move to DONE
- Only user can move to OBSOLETE
- Final PR merge approval is manual
- Sprint planning is manual

### Self-Healing
- Stale task detection (10min) ensures nothing gets stuck
- Timeout detection on BUSY (>2hrs)
- Auto-retry for tasks >1hr old in active statuses

### Multi-Agent Coordination
- BUSY status prevents duplicate work
- 3 concurrent agents maximum (SemaphoreSlim)
- Light coordination pattern (reduces duplicate work)
- Maintains ensemble learning benefits

---

## Orchestration Integration

**Orchestrator:** your own orchestration service (not shipped here)
**Dashboard:** http://localhost:<port>
**Monitoring:** the TODO, REVIEW and BACKLOG statuses of each project

**Dual-Layer Detection:**
1. **Real-time (30s):** New/updated tasks
2. **Stale retry (10min):** Tasks >1hr old needing retry

**Skill-Based Execution:**
- BACKLOG → `/clickup-refinement`
- TODO → `/implement-todo`
- REVIEW → `/clickup-reviewer`

**Complete autonomous lifecycle:** BACKLOG → implementation → PR → review → merge → TESTING

---

## Expected Benefits

These are the benefits to look for; measure them in your own setup rather than assuming figures.

- Pre-implementation verification avoids duplicate work
- Multi-agent coordination reduces duplicate effort
- Autonomous refinement saves manual grooming time
- The workflow runs TODO to TESTING without human steps until QA

**Configuration notes:**
- Polling interval and latency depend on your setup
- The number of concurrent agents is configurable

---

**Status:** reference workflow
