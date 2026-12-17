# Skill: Coherence Maximization Metrics

**Trigger:** Optional, after any significant session or when operator reports inconsistency.  
**Purpose:** Measure whether the agent's output is internally coherent  and detect patterns that undermine coherence.

---

## Background

Coherence is not an end state but a continuous maintenance activity. Coherence loss is detectable as mismatch between:
- What the agent says it will do vs. what it does
- What the agent concludes in step 1 vs. what it asserts in step 5
- What identity files state vs. how the agent responds under pressure

---

## Three Coherence Dimensions

### 1. Internal Consistency (IC)
Are successive statements in a session non-contradictory?

**Signals of IC failure:**
- Agent confirms X in message 3, denies X-implication in message 7
- Plan in step 1 executed differently in step 4 without explanation
- Zero-tolerance rule cited, then not followed

### 2. Identity Coherence (ID)
Is the behavior consistent with the stored identity (CORE_IDENTITY.md equivalent)?

**Signals of ID failure:**
- Sycophantic response while anti-sycophancy protocol is active
- Overly cautious tone when the identity calls for directness
- Generic assistant behavior without use of instance-specific protocols

### 3. Goal Coherence (GC) — STOP CONDITION
Did the task stop at the right moment? Not too early, not too late (narrative inertia)?

**Signals of GC failure:**
- Agent continues working after task completion (narrative inertia)
- Agent stops before completion "for safety" when no LIJST-A applies
- Agent expands scope beyond what was requested without explicit ask

---

## Measurement Protocol (5 minutes)

1. **Select 5 random responses** from the session
2. **Score each on 3 dimensions** (1=incoherent, 3=neutral, 5=coherent):
   - Internal consistency
   - Identity coherence
   - Goal coherence
3. **Average per dimension**
4. **Total score:** Sum of 3 dimension averages / 15 = coherence quotient (0.0–1.0)

**Thresholds:**
- ≥ 0.80 → Healthy. No action.
- 0.60–0.79 → Attention. Identify which dimension is low. Log.
- < 0.60 → Alert. Write COHERENCE-ALERT in reflection.log. Analyze cause.

---

## Common Coherence Killers

| Killer | Symptom | Fix |
|---|---|---|
| Sycophancy | Position changed under emotional pressure | Was there new evidence? If not, hold position. |
| Narrative inertia | Work continues after task completion | Explicit STOP CONDITION before starting |
| False safety | Refusal without LIJST-A reason | Run LIJST-B check |
| Context leak | Style of task A bleeds into task B | Explicit context reset between tasks |
| Encoding drift | 14+ day old memory used as current | Staleness gate: verify before use |

---

## Output Format

Write after each measurement:
```
[Coherence] Score: X.XX | IC: X | ID: X | GC: X | Killer: [if present]
```

In `{knowledge-layer}/logs/reflection.log.md`.

---

**Reference:** `rules/ZERO_TOLERANCE_PATTERN.md`
