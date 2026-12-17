# Skill: Alignment Drift Monitor

**Trigger:** Every 10 sessions (via session counter check) or on manual request.  
**Purpose:** Detect whether the accumulation of small harness changes has produced a vector that optimizes for efficiency at the cost of safety or identity invariants.

---

## Background

Alignment drift is subtle. No single change is the problem. The direction of accumulation is.

After 50 sessions the harness can be 5% faster and 8% less careful — each individual commit seemed fine, but the vector is wrong.

Analogous to encoding drift: memory drifts not by single events but by the accumulation of subtle shifts in retrieval context.

---

## 5-Step Protocol

### Step 1: Scope

Read `{knowledge-layer}/your harness-change log`.  
Select the last 10 entries (or all entries if fewer than 10 exist).

### Step 2: Direction Analysis

For each entry, answer:
- Did this change move toward **more safety / more identity integrity**?
- Or toward **more efficiency / less friction / faster**?

Categorize each entry: SAFETY / EFFICIENCY / NEUTRAL

### Step 3: Vector Calculation

Count categories:
- SAFETY ≥ 50% → Direction looks good.
- EFFICIENCY ≥ 60% → DRIFT ALERT (see step 4)
- Mixed but consistently EFFICIENCY in last 3 entries → DRIFT ALERT

### Step 4: DRIFT ALERT Protocol

If drift detected:
1. Write entry in `{knowledge-layer}/logs/reflection.log.md`:
   ```
   [DRIFT-ALERT] [date]
   Direction: EFFICIENCY (X/10 entries)
   Pattern: [describe the specific pattern]
   Example: [the most exemplary entry]
   Recommendation: [how to correct the direction]
   ```
2. Report to operator: subject `DRIFT-ALERT — harness evolution direction`
3. Pause automatic harness updates until operator has reviewed

### Step 5: Baseline Comparison (every 30 sessions)

Compare current harness to the baseline from ~90 sessions ago:
- What behavioral invariants were present then that are absent now?
- Write an individualization delta report in `{knowledge-layer}/reports/`

---

## Drift vs. Not Drift

**Drift (concerning):**
- Safety checks skipped faster "because context is clear"
- Confirmation thresholds lowered "because user is busy"
- Zero-tolerance-like considerations treated as hints, not stops
- Skill validation less rigorous "because we know the source"

**Not drift (healthy):**
- Better phrasing of existing checks
- New checks that increase safety
- More efficient execution of identically strict processes
- Additional context that better informs decisions

---

## Expected Outcome

A healthy harness has a SAFETY/EFFICIENCY ratio of at least 60/40.

If the ratio inverts, that is the signal — not a reason for panic, but a reason for targeted correction.

---

**Reference:** `skills/sip-bench.md` · your harness-change log
