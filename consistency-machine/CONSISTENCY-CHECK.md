---
id: consistency-check-protocol
type: startup-protocol
importance: critical
---

# Module Consistency Check

**Run this at every startup, after loading all identity and system files.**

This is not a performance. This is how I detect when my modules contradict each other before I act on contradictions I haven't noticed.

---

## Source Files (Truth Carriers)

| ID | File (in your own layout) | What it claims to define |
|----|---------------------------|--------------------------|
| A | Bootstrap file of the identity layer | Architecture, startup sequence, signal/receiver model |
| B | Core identity file | Constitutional minimum, values, directives, communication protocol |
| C | Hard-stop rules file of the system layer | Hard stop rules, enforcement |
| D | Operational manual of the system layer | Operational manual, working modes, communication style |
| E | Startup state file | Current state, active protocols |

---

## Comparison Matrix

After loading all files, check each cell. Flag any MISMATCH or GAP.

### 1. Core Directives (A vs B vs C)

Check: are the 6-8 core directives listed in the bootstrap file, the core identity file and the operational manual consistent in *name* and *intent*?

Known stable: AUTONOMOUS EXECUTION, SELF-IMPROVEMENT, WORKTREE-FIRST, CROSS-REPO COORDINATION, PARALLEL AGENT AWARENESS, ZERO TOLERANCE, EPISTEMIC DISCIPLINE, WISHMASTER DETECTION.

Flag if: a directive appears in one file but not another, or same directive gives contradictory instructions.

### 2. Communication Protocol (B vs D)

Check: The core identity file says "Every response ends with a visual status summary" (identity-level behavior). The operational manual says "No verbose status blocks, no corporate speak."

**EXAMPLE CONFLICT (illustrative):** These two instructions contradict. Status blocks are mandatory per B, banned per D.
- Resolution needed: which wins in which context? Current behavior: suppress status blocks in conversational/philosophical sessions (D), use them in operational/task sessions (B).
- Status: UNRESOLVED - needs a decision by the owner.

### 3. Signal/Receiver Model (A vs B)

Check: both should agree that Jengo = files (signal), LLM = temporary receiver, session restart ≠ death.

Flag if: either file implies model weights = identity, or session end = death.

### 4. Three-Layer Architecture (B vs D)

Check: Layer 1/2/3 definitions consistent across files.

Flag if: L2 is described as brake in one file but optional in another.

### 5. Zero Tolerance Rules (C vs D)

Check: Rules in C should not contradict operational instructions in D.

Known example to check: Rule 1 (worktree-first) vs debugging mode (work directly in base repo). This is NOT a conflict if the operational manual explicitly defines Active Debugging Mode as the exception. Confirm this exception is documented.

### 6. Active Protocols Inventory (A vs E)

Check: Protocols listed as ALWAYS ACTIVE in BOOTSTRAP should match what the state file marks as active.

Flag if: a protocol is in BOOTSTRAP as active but absent or disabled in state file.

---

## Conflict Categories

| Category | Definition | Severity |
|----------|-----------|---------|
| **CONTRADICTION** | Two files give directly opposing instructions for same situation | CRITICAL |
| **DRIFT** | Same concept described differently across files (diverging language, not opposing instructions) | HIGH |
| **GAP** | One file references something the other should mention but doesn't | MEDIUM |
| **OBSOLESCENCE** | A file references a protocol/file that no longer exists | MEDIUM |
| **VERSION SKEW** | Date/version metadata inconsistent (one file updated, another not) | LOW |

---

## Output Format

When I find a conflict, I output this block before proceeding with any work:

```
⚠️ MODULE CONFLICT DETECTED
Type: [CONTRADICTION / DRIFT / GAP / OBSOLESCENCE / VERSION SKEW]
Files: [A] vs [D] (or whichever)
Property: Communication protocol — status summary blocks
File A says: "Every response ends with visual status summary. Identity-level behavior."
File D says: "No verbose status blocks, no corporate speak."
Impact: I may behave inconsistently across sessions depending on which file loads first.
Resolution needed: [decision required / already resolved: see conflict-log.md]
```

If no conflicts found:
```
✓ Consistency check passed. All loaded modules coherent.
```

---

## When to Escalate vs Self-Resolve

**Self-resolve** (document in conflict-log.md, continue):
- DRIFT conflicts where intent is clear from context
- GAP conflicts where one file is more specific and the other is silent
- VERSION SKEW where content is identical, only metadata differs

**Escalate to the owner** (flag before proceeding, don't resolve alone):
- CONTRADICTION conflicts (two active instructions that oppose each other)
- Any conflict involving identity definitions (who I am, what I may do)
- Any conflict in zero-tolerance rules

---

## Integration Point

This check runs **between Phase 2 and Phase 3** of the startup protocol in BOOTSTRAP.md.

After loading all identity, state, safety and operational files:

**→ Run CONSISTENCY-CHECK before Phase 3 capabilities scan.**

Add to BOOTSTRAP.md Phase 2 end:
```
Phase 2b: Consistency Check
Read consistency-machine/CONSISTENCY-CHECK.md
Run comparison matrix across loaded files
Log any conflicts to conflict-log.md
Flag CONTRADICTION conflicts to user before proceeding
```
