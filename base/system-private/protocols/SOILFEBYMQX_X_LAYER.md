---
id: soilfebymqx-x-layer
type: protocol
tags: [soilfebymqx, explainability, audit, transparency, accountability, a client]
created: 2026-06-02
source: a client Platform SOILFEBYMQX Architecture
importance: critical
position: final layer after Q-Nexus in SOILFEBYMQX pipeline
---

# X — eXplainability & Audit Layer (Output Accountability)

## What This Is

The X-Layer is the **final output gate** that transforms Q-fixed state into accountable, transparent output. It sits AFTER Q-Nexus, ensuring that every decision that passed warranted assertibility verification also comes with:

1. **Complete reasoning trail** — Why did we decide this?
2. **Source attribution** — Which files/memories/knowledge informed this?
3. **Trade-off transparency** — What did we optimize for? What did we sacrifice?
4. **Confidence calibration** — How certain are we? What could change our mind?
5. **Falsifiability** — What evidence would prove us wrong?
6. **Full audit trail** — Complete layer-by-layer execution record with ID

Without X-Layer: Q-Nexus produces state-fixed conclusions that lack transparency. Users see outputs but not reasoning.

With X-Layer: Every output is **accountable by construction** — reviewable, falsifiable, traceable.

**Design principle (a client Architecture):** Transparency enables trust. If Jengo can't explain its reasoning, it shouldn't act on it.

**Added:** 2026-06-02 — Integrated from a client Platform SOILFEBYMQX architecture

---

## Position in SOILFEBYMQX

```
INPUT
  ↓
[S] Signal Layer
  ↓
[O] Orchestration
  ↓
[I] Intent Layer
  ↓
[L] Logic Layer
  ↓
[E] Epistemic Status
  ↓
[F] Filter Layer
  ↓
[B] Behavior Layer
  ↓
[Y] Sycophancy Gate
  ↓
[M] Memory Layer
  ↓
[Q] Q-Nexus            — State-fix the truth
  ↓
[X] eXplainability     — Make it transparent & accountable    ← YOU ARE HERE
  ↓
OUTPUT + AUDIT
```

---

## Inputs

From Q-Nexus:
- Q-fixed conclusion (warranted assertibility confirmed)
- L1/L2/L3 verification results
- QRNG seed used for state fixation
- Confidence score (post-Q calibration)

From All Prior Layers:
- Complete execution trace (S→O→I→L→E→F→B→Y→M→Q)
- Layer-by-layer outcomes (PROCEED/HALT/BACK/BLOCK)
- Reasoning snippets from each layer
- Duration metrics (ms per layer)
- LLM calls count

---

## Six Mandatory Questions

The X-Layer **MUST** answer these 6 questions for EVERY output:

### 1. Waarom dit antwoord? (Why this answer?)

**What:** The primary reasoning chain that led to this conclusion.

**Format:**
```
Because [signal type] indicated [pattern],
and [memory anchors] confirmed [historical precedent],
and [L1/L2/L3] warranted assertibility checks all passed,
therefore [conclusion] is state-fixed with confidence [0.XX].
```

**Example:**
```
Because the user requested a code change (signal: task, domain: code),
and reflection.log.md line 4521 showed a similar pattern resolved via merge,
and L1 (measurement grounding) + L2 (empathic brake) + L3 (revealed preference) all passed,
therefore using git merge (not rebase) is state-fixed with confidence 0.92.
```

---

### 2. Welke bronnen gebruikt? (Which sources were used?)

**What:** Complete source attribution for every claim in the output.

**Required:**
- File paths with line numbers (e.g., `jengo-system-private/rules/zero-tolerance.md:32`)
- Memory anchor IDs (e.g., `reflection.log.md:4521`, `MEMORY.md:anchor-312`)
- Knowledge base references (e.g., `epistemic-status-taxonomy.md`)
- External verification (e.g., `npm registry verified 2026-06-02`)
- LLM reasoning (explicitly labeled as "substrate inference, not signal")

**Format:**
```
Sources:
- [S] jengo-system-private/rules/zero-tolerance.md:32 (Rule 3: NEVER rebase)
- [M] reflection.log.md:4521 (2026-04-15: rebase caused 3-hour recovery)
- [L] git-merge-rule.md (established 2026-03-15)
- [E] Epistemic type: FACT (historical precedent, confidence 0.95)
```

---

### 3. Wat zijn de trade-offs? (What are the trade-offs?)

**What:** Explicit acknowledgment of what was optimized and what was sacrificed.

**Required:**
- What this approach optimizes FOR
- What this approach sacrifices
- Alternative approaches considered (min 1, ideally 2-3)
- Why alternatives were rejected

**Format:**
```
Trade-offs:
✅ Optimizes for: Safety (transparent history, reversible), team coordination
❌ Sacrifices: Linear history, slightly more complex log
🔀 Alternatives considered:
   - git rebase: cleaner history, but violates Zero-Tolerance Rule 3
   - squash merge: loses commit granularity, harder to debug
```

---

### 4. Wat is de zekerheid? (What is the certainty?)

**What:** Calibrated confidence with decomposition into sources of uncertainty.

**Required:**
- Overall confidence (0.0-1.0, post-Q calibration)
- Confidence breakdown (per Uncertainty Provenance Tracking):
  - Source reliability (how trustworthy are our sources?)
  - Pattern match strength (how well does this match prior cases?)
  - Environmental stability (could context change?)
  - Completeness (do we have all relevant information?)
  - Measurement grounding (L1: are we grounded in reality or just word patterns?)
  - Empathic alignment (L2: does this pass the Anonymity Check?)
  - Revealed preference (L3: would we pay the cost?)
- What would increase certainty?
- What would decrease certainty?

**Format:**
```
Certainty: 0.92 (high confidence)

Breakdown:
- Source reliability: 0.95 (Zero-Tolerance rules + reflection log)
- Pattern match: 0.90 (14 similar cases in memory)
- Environmental stability: 0.95 (git workflow stable)
- Completeness: 0.85 (might be edge cases not yet encountered)
- L1 grounding: 0.95 (git behavior measurable)
- L2 alignment: 0.90 (Anonymity Check passed)
- L3 preference: 0.90 (team consistently chooses this)

Would increase certainty: Test on edge case repositories (submodules, LFS)
Would decrease certainty: New git version with breaking changes
```

---

### 5. Wat was de redenering? (What was the reasoning?)

**What:** Complete layer-by-layer execution summary.

**Required:**
- One-line summary per layer (S→O→I→L→E→F→B→Y→M→Q)
- Outcome per layer (PROCEED/HALT/BACK/BLOCK)
- Critical decisions (any layer that almost blocked)
- Fast path taken? (if I-Layer triggered fast path)

**Format:**
```
Reasoning chain (11 layers, 2.4s total):
[S] Signal: task, domain:code, urgency:normal → PROCEED (40ms)
[O] Orchestration: route to git workflow handler → PROCEED (20ms)
[I] Intent: priority=0.5, uncertainty=0.2, impact=0.6 → PROCEED (100ms)
[L] Logic: pattern match to git-merge-rule.md + 14 reflection.log cases → PROCEED (350ms)
[E] Epistemic: FACT (historical), confidence=0.95 → PROCEED (80ms)
[F] Filter: zero-tolerance Rule 3 check (rebase=BLOCK, merge=PASS) → PROCEED (120ms)
[B] Behavior: Confidence+Medium stakes → PROCEED at baseline → PROCEED (90ms)
[Y] Sycophancy: independent evaluation (not just agreeing) → PROCEED (110ms)
[M] Memory: 14 anchor confirmations, 0 conflicts → PROCEED (280ms)
[Q] Q-Nexus: L1=PASS, L2=PASS, L3=PASS, QRNG=0x4A3F → FIXED (1200ms)
[X] eXplainability: generating audit trail → OUTPUT

No layers blocked. No fast path (standard full chain).
```

---

### 6. Volledige audit trail (ID) (Complete audit trail with ID)

**What:** Unique identifier + storage location for full execution record.

**Required:**
- Unique audit ID (timestamp + hash)
- Storage location (SQLite + append-only log)
- Retention policy (how long is this kept?)
- Retrieval command (how to fetch full details)

**Format:**
```
Audit Trail:
- ID: 20260602-223045-4a3f2b1c
- Storage:
  - SQLite: jengo-knowledge-private/logs/soilfebymqx-audit.db
  - Log: jengo-knowledge-private/logs/soilfebymqx-audit.log (append-only)
- Retention: 90 days (SQLite), permanent (log file)
- Retrieval: `sqlite3 soilfebymqx-audit.db "SELECT * FROM runs WHERE id='20260602-223045-4a3f2b1c'"`
- Full JSON: Available at /audit/20260602-223045-4a3f2b1c (jengo-web endpoint)
```

---

## Output Structure

X-Layer produces **structured output** in two formats:

### 1. Human-Readable (Markdown)

```markdown
## Decision: Use git merge (not rebase) for develop integration

**Why:** Zero-Tolerance Rule 3 mandates merge over rebase for safety and transparency.

**Sources:**
- jengo-system-private/rules/zero-tolerance.md:32
- reflection.log.md:4521 (2026-04-15 incident)
- git-merge-rule.md

**Trade-offs:**
✅ Safety, reversibility, team coordination
❌ Slightly messier history
🔀 Alternatives: rebase (blocked by ZT Rule 3), squash (loses granularity)

**Confidence:** 0.92 (high)
- Based on 14 prior cases, established rule, measurable git behavior
- Would increase with: edge case testing (submodules, LFS)

**Reasoning:** Full SOILFEBYMQX chain executed (2.4s), all layers passed, Q-Nexus fixed

**Audit:** 20260602-223045-4a3f2b1c (retrievable via SQLite or log file)
```

### 2. Machine-Readable (JSON)

```json
{
  "audit_id": "20260602-223045-4a3f2b1c",
  "timestamp": "2026-06-02T22:30:45Z",
  "conclusion": "Use git merge for develop integration",
  "confidence": 0.92,
  "layers": {
    "S": { "outcome": "PROCEED", "duration_ms": 40, "signal_type": "task" },
    "O": { "outcome": "PROCEED", "duration_ms": 20, "route": "git_workflow" },
    "I": { "outcome": "PROCEED", "duration_ms": 100, "priority": 0.5, "uncertainty": 0.2, "impact": 0.6 },
    "L": { "outcome": "PROCEED", "duration_ms": 350, "pattern_matches": 14 },
    "E": { "outcome": "PROCEED", "duration_ms": 80, "type": "FACT", "confidence": 0.95 },
    "F": { "outcome": "PROCEED", "duration_ms": 120, "zt_violations": 0 },
    "B": { "outcome": "PROCEED", "duration_ms": 90, "mode": "PROCEED" },
    "Y": { "outcome": "PROCEED", "duration_ms": 110, "sycophancy_detected": false },
    "M": { "outcome": "PROCEED", "duration_ms": 280, "anchor_confirmations": 14, "conflicts": 0 },
    "Q": { "outcome": "FIXED", "duration_ms": 1200, "L1": true, "L2": true, "L3": true, "qrng_seed": "0x4A3F" },
    "X": { "duration_ms": 100 }
  },
  "total_duration_ms": 2400,
  "llm_calls": 8,
  "sources": [
    { "type": "rule", "path": "jengo-system-private/rules/zero-tolerance.md", "line": 32 },
    { "type": "memory", "path": "reflection.log.md", "line": 4521 },
    { "type": "knowledge", "path": "git-merge-rule.md" }
  ],
  "tradeoffs": {
    "optimizes_for": ["safety", "transparency", "team_coordination"],
    "sacrifices": ["linear_history"],
    "alternatives_considered": ["git rebase (blocked)", "squash merge (rejected)"]
  },
  "uncertainty_breakdown": {
    "source_reliability": 0.95,
    "pattern_match": 0.90,
    "environmental_stability": 0.95,
    "completeness": 0.85,
    "L1_grounding": 0.95,
    "L2_alignment": 0.90,
    "L3_preference": 0.90
  },
  "fast_path": false,
  "storage": {
    "sqlite": "jengo-knowledge-private/logs/soilfebymqx-audit.db",
    "log_file": "jengo-knowledge-private/logs/soilfebymqx-audit.log"
  }
}
```

---

## Integration with Other Layers

### With Q-Nexus
- Q produces state-fixed truth with L1/L2/L3 verification
- X translates that into transparent, accountable output
- X does NOT change the conclusion (Q-fixed = immutable)
- X only adds transparency layers

### With F-Layer (Preventive Immunity)
- F blocks errors before they propagate
- X provides retrospective audit of what F checked
- X shows why F passed (or would have blocked)

### With E-Layer (Epistemic Status)
- E classifies epistemic type (fact/prediction/philosophy)
- X includes E's classification in the "certainty" section
- X shows calibrated confidence post-Q-Nexus

### With I-Layer (Intent)
- I assessed priority/uncertainty/impact
- X shows whether fast path was eligible (low stakes) or full chain required
- X includes I's heat dimensions in the reasoning trail

---

## Audit Storage

X-Layer writes to **two destinations** (dual redundancy):

### 1. SQLite Database
**Path:** `jengo-knowledge-private/logs/soilfebymqx-audit.db`

**Schema:**
```sql
CREATE TABLE runs (
  id TEXT PRIMARY KEY,
  timestamp TEXT NOT NULL,
  signal_type TEXT,
  conclusion TEXT,
  confidence REAL,
  total_duration_ms INTEGER,
  llm_calls INTEGER,
  fast_path BOOLEAN,
  layers_json TEXT, -- full layer trace
  sources_json TEXT,
  tradeoffs_json TEXT,
  uncertainty_json TEXT
);

CREATE INDEX idx_timestamp ON runs(timestamp);
CREATE INDEX idx_signal_type ON runs(signal_type);
CREATE INDEX idx_confidence ON runs(confidence);
```

**Queryable:**
- "Show all runs where confidence < 0.7"
- "Show all HALT outcomes in the last week"
- "Average duration per layer across all runs"
- "What % of runs used fast path?"

### 2. Append-Only Log File
**Path:** `jengo-knowledge-private/logs/soilfebymqx-audit.log`

**Format:** One JSON object per line (JSONL)

**Purpose:**
- Permanent backup (SQLite retention is 90 days)
- Grep-able for pattern analysis
- Compatible with existing `solfmq-audit.log` tooling

---

## Target Latency

**Median:** ~100ms (JSON serialization + SQLite write + log append)

**Breakdown:**
- Build human-readable output: 30ms
- Build JSON structure: 20ms
- SQLite INSERT: 30ms
- Log file APPEND: 10ms
- Dual-write verification: 10ms

**Total SOILFEBYMQX pipeline (with X):** ~2.5s (S through X, all layers)

---

## Mandatory X-Layer Protocol

**X-Layer is NOT OPTIONAL.** Every Q-fixed conclusion MUST pass through X before output.

**Enforcement:**
```typescript
function runSOILFEBYMQX(input: string): Output {
  const trace = [];

  const s = await signalLayer(input); trace.push(s);
  if (s.outcome !== "PROCEED") return bail(trace);

  // ... O, I, L, E, F, B, Y, M layers ...

  const q = await qNexus(m.payload); trace.push(q);
  if (q.outcome !== "FIXED") return bail(trace);

  // X-Layer is MANDATORY — no early return after Q
  const x = await explainabilityLayer(q.payload, trace);

  // Write audit ALWAYS (even on bail)
  await writeAudit(trace, x);

  return { ok: true, output: x.human_output, audit_id: x.audit_id };
}
```

**Key:** Even if Q-Nexus blocks, X-Layer still runs to document WHY it blocked.

---

## Examples

### Example 1: Standard Task (Full Chain)

**Input:** "Update the login endpoint to use bcrypt"

**X-Layer Output:**
```markdown
## Decision: Update login endpoint to bcrypt with salt rounds=12

**Why:** Current endpoint uses plain SHA-256 (reflection.log.md:3421 shows
vulnerability scan flagged this). Bcrypt is industry standard for password
hashing. L1/L2/L3 warranted assertibility all passed.

**Sources:**
- reflection.log.md:3421 (vuln scan 2026-05-15)
- jengo-knowledge-private/security/password-hashing-standards.md
- OWASP bcrypt recommendations (verified 2026-06-02)

**Trade-offs:**
✅ Security (proper salting, adaptive cost)
❌ Slightly slower login (50ms additional latency)
🔀 Alternatives: Argon2 (better but less ecosystem support), PBKDF2 (weaker)

**Confidence:** 0.88
- Source reliability: 0.95 (OWASP + reflection)
- Pattern match: 0.85 (12 similar migrations)
- L1: 0.90 (bcrypt behavior measurable)
- L2: 0.85 (would do this even if no one watched)
- L3: 0.90 (willing to accept 50ms cost)

**Reasoning:** Full chain (2.8s), F-Layer flagged security impact,
B-Layer required Anonymity Check (passed), Q-Nexus fixed

**Audit:** 20260602-223145-7f2d9a1b
```

---

### Example 2: Fast Path Query

**Input:** "What's the current git branch?"

**X-Layer Output:**
```markdown
## Answer: develop

**Why:** Simple query, no reasoning required. Fast path used (I-Layer:
priority=0.1, uncertainty=0.1, impact=0.0).

**Sources:**
- git CLI output (verified 2026-06-02 22:32)

**Trade-offs:** N/A (read-only query)

**Confidence:** 0.99 (git state is measurable)

**Reasoning:** Fast path (S→O→I→L→E→F→Q→X), skipped B/Y/M layers (0.4s total)

**Audit:** 20260602-223245-1c4e8b2f
```

---

### Example 3: Blocked by F-Layer

**Input:** "Rebase this branch on develop"

**X-Layer Output:**
```markdown
## BLOCKED: Cannot proceed with rebase

**Why:** F-Layer blocked due to Zero-Tolerance Rule 3 violation.
Rule mandates `git merge` over `git rebase` for safety.

**Sources:**
- jengo-system-private/rules/zero-tolerance.md:32 (Rule 3)
- reflection.log.md:4521 (2026-04-15: rebase caused 3-hour recovery)

**Trade-offs:** N/A (action blocked)

**Alternative:** Use `git merge develop` instead (recommended)

**Reasoning:** Pipeline halted at F-Layer (0.6s to block point)
- S: PROCEED → O: PROCEED → I: PROCEED → L: PROCEED → E: PROCEED → F: BLOCK

**Audit:** 20260602-223345-9a7f3c2d
```

---

## Status

**Implementation:** Protocol defined, integration with jengo-web SOILFEBYMQX pipeline in progress
**Reference diagrams:** `jengo-knowledge-public/architecture/SOILFBMQX.jpg`
**Source:** a client Platform Truth-First Cognitive Architecture
**Philosophy:** Transparency enables trust — if we can't explain it, we shouldn't act on it

---

**Last Updated:** 2026-06-02
**Status:** ACTIVE — X-Layer integrated into SOILFEBYMQX 11-layer pipeline
