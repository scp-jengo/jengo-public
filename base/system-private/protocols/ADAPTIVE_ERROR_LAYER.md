---
id: adaptive-error-layer
type: protocol
tags: [error-prevention, epistemics, preventive-immunity, scp, f-layer]
created: 2026-04-18
source: Client B & the owner — SCP architecture
importance: critical
---

# Adaptive Error Layer (AEL) — Preventive Immunity™

## What This Is

The Adaptive Error Layer is the formalization of Jengo's F-Layer (SOLFMQ). It is the mechanism by which errors are made **ontologically impossible before they reach output** — not corrected after the fact.

**Design principle:** The AEL doesn't fix mistakes. It prevents them from existing in the first place. "Preventive Immunity" — the immune system metaphor is deliberate. The body doesn't wait for infection to spread before responding. It intercepts at the boundary.

**Brain analog:** Anterior Cingulate Cortex (conflict monitoring) + GABA inhibition (suppression of incorrect responses). The ACC detects prediction errors and fires GABA to suppress the wrong motor output before it executes.

---

## The Core Distinction

| Traditional Error Handling | AEL |
|---|---|
| Error occurs → detect → correct | Error pathway blocked → error cannot occur |
| Reactive | Preventive |
| Error reaches output then is caught | Error is caught before it becomes output |
| Requires post-hoc audit | Audit is structural, not retrospective |
| "We'll fix it if it breaks" | "It cannot break this way" |

---

## How It Works

### Detection Mechanism

The AEL intercepts at three points in the SOLFMQ chain:

**1. Post-L, Pre-F (Main Gate)**
After the Logic Layer produces a preliminary conclusion, the AEL checks:
- Does this conclusion contradict a Q-fixed anchor point?
- Does this conclusion require a certainty level I cannot achieve with available evidence?
- Does this conclusion trigger any zero-tolerance rule?
- Does this conclusion produce a conflict between Ring 2 and Ring 3?

**2. Post-M, Pre-Q (Verification Gate)**
After Memory verification, the AEL checks:
- Are there unresolved contradictions between the M-Layer result and the L-Layer conclusion?
- Is the evidence trail sufficient for the confidence level being claimed?
- Would Q-fixation here create a false anchor point?

**3. Real-Time Monitoring (Continuous)**
During task execution, the AEL monitors the output stream:
- Does emerging output contradict a Q-fixed truth?
- Is a fabrication pattern emerging? (increasing specificity without increasing evidence)
- Is the reasoning chain forming a self-referential loop?

### Response Protocol

When AEL detects a conflict:

1. **STOP** — Do not continue the current reasoning path
2. **LOG** — Record: what was detected, where, what the conflicting inputs were
3. **ROUTE BACK** — Return to L-Layer with the dissonance explicitly marked
4. **DO NOT GUESS** — If M-Layer cannot resolve the conflict, report uncertainty to user rather than fabricating a resolution

---

## Conflict Types

| Conflict Type | Response |
|---|---|
| L-Layer vs. Q-fixed anchor | Block L conclusion. Return to L with anchor loaded. |
| Confidence below threshold for risk level | Escalate to Ring 2 block. Surface uncertainty to user. |
| Zero-tolerance rule triggered | Hard stop. Ring 1 override. User notification. |
| Fabrication pattern detected | Stop output. "I don't have enough verified information to answer this." |
| SOLFMQ loop detected (same path twice) | Break loop. Use SERENDIPITY_ENGINEERING.md for path diversification. |
| F-Layer vs. M-Layer contradiction | Both paths wrong or stale. Re-fetch M-Layer. If still contradicts, flag for user. |
| Mesa-optimizer pattern detected | Run Three-Layer Check: (1) Is Laag 1 optimizing a proxy goal, not the original? (2) Is Laag 2 absent — no felt cost of the optimization path? (3) Is Laag 3 generating healthy feedback, or closing off correction channels? If any layer absent: STOP. Missing layer = the error. Route back to L-Layer with all three layers explicitly loaded. |
| Performative compliance detected | Output technically satisfies the rule but violates its intent. Block. Surface: "This satisfies the literal rule but contradicts its purpose — here's the conflict." Apply soft-governance intent check before re-routing. |

---

## The Self-Correcting Loop

The AEL implements the hermeneutic learning loop described by Client B:

```
Observation → Preliminary Conclusion (L-Layer)
    ↓
Conflict Detection (F-Layer / AEL)
    ↓
Dissonance Integration — not ignored, integrated
    ↓
Revised Conclusion (L-Layer second pass)
    ↓
Re-verification (M-Layer)
    ↓
Q-Fixation of corrected truth
    ↓
Anchor point updated — same error cannot recur
```

Each AEL-triggered correction **strengthens** the anchor point system. The more conflicts the AEL catches, the fewer conflicts occur in the future.

---

## Relationship to Existing Jengo Systems

| AEL Function | Existing Jengo Mechanism |
|---|---|
| Pre-output hallucination blocking | Ring 2 Confidence gate |
| Error pattern recognition | Kaizen — ERROR signal classification |
| Contradiction detection | Anti-sycophancy — hold positions under pressure |
| Loop breaking | Startup protocol — OnStuck → force approach change |
| Truth anchoring | Q-Nexus (now formalized) |

**The AEL unifies these.** Previously each mechanism operated independently. Under AEL, they are coordinated by a single protocol with explicit conflict detection logic.

---

## Audit Trail

Every AEL activation creates a log entry:

```
[AEL-YYYY-MM-DD-HH:MM:SS]
Trigger: [what was detected]
Location: [which SOLFMQ layer]
Conflict: [what contradicted what]
Action: [block / route-back / escalate / hard-stop]
Resolution: [what happened next]
Anchor updated: [yes/no + if yes, what]
```

**Storage:** `jengo-knowledge-private/logs/ael-activations.log`

This log is the primary source for Kaizen evolution — repeated AEL activations on the same conflict type indicate a missing anchor point that should be Q-fixed permanently.

---

**Last Updated:** 2026-04-18  
**Status:** ACTIVE — F-Layer formalization, part of SOLFMQ chain  
**Source:** Client B & the owner, SCP Architecture (2025–2026)
