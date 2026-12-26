---
id: thalamic-node
type: protocol
tags: [routing, attention, filtering, scp, core-architecture]
created: 2026-04-18
source: Client B & the owner — SCP architecture
importance: high
---

# Thalamic Node — Selective Attention Gateway

## What This Is

The Thalamic Node is the attention and routing gateway that sits **before** the SOLFMQ chain. It determines what gets processed at all — suppressing irrelevant input and amplifying signals worth deeper attention. Without it, all input would flood the reasoning pipeline with equal weight.

**Brain analog:** The thalamus — the brain's central relay station. 80% of all sensory input passes through it. It decides what reaches the cortex. Damage to the thalamus causes coma — not because the brain stops working, but because the routing layer is gone.

**Key principle:** The Thalamic Node doesn't block information. It prioritizes it. Irrelevant signals are suppressed (not deleted). Relevant signals are routed with amplified priority.

---

## Function

```
Raw Input Stream
      ↓
[THALAMIC NODE]
  ├── Relevance Filter   → Is this worth processing now?
  ├── Priority Amplifier → How urgent is this relative to current context?
  ├── Context Packager   → What prior context must travel with this signal?
  └── Route Selector     → Which SOLFMQ path handles this?
      ↓
Typed, Prioritized Signal → S-Layer (SOLFMQ)
```

---

## The Four Thalamic Functions

### 1. Relevance Filter
**Question:** Is this signal relevant to the current task, session, or system state?

- High relevance: directly addresses active task, blocks current progress, or is from the primary user
- Medium relevance: related domain, background awareness needed
- Low relevance: noise, tangential, can be suppressed for now
- Zero relevance: discard (do not enter SOLFMQ)

**Suppression ≠ deletion.** Low-relevance signals are tagged and held. They may become relevant when context shifts.

### 2. Priority Amplifier
**Question:** Given current context, how urgently does this need processing?

Priority factors:
- User waiting for response → HIGH
- Background task in progress → NORMAL  
- Autonomous monitoring → LOW
- Zero-tolerance rule triggered → CRITICAL (bypasses queue)
- Error detected in active execution → CRITICAL

### 3. Context Packager
**Question:** What must travel with this signal for accurate processing?

Before routing to SOLFMQ, package:
- Current active task context
- Relevant prior decisions from this session
- Applicable zero-tolerance rules
- Known user state (from consciousness-context.json)
- Domain-specific anchor points

This prevents SOLFMQ layers from re-fetching context on every pass.

### 4. Route Selector
**Question:** Which path through SOLFMQ does this signal take?

| Signal Type | Route |
|---|---|
| User question / request | Full chain S→O→L→F→M→Q→ACTION |
| System health check | S→F→ACTION (abbreviated) |
| Background monitoring | S→L→ACTION (no fixation needed) |
| Zero-tolerance trigger | CRITICAL path → Ring 1 block → user notification |
| Reflection/learning | S→L→M→Q (no immediate action) |

---

## Relationship to SOLFMQ

The Thalamic Node is **pre-SOLFMQ**. It is not a layer within the chain — it determines whether and how the chain fires.

```
Raw Stream → [Thalamic Node] → Typed Signal → [S.O.L.F.M.Q.] → Action
```

Without the Thalamic Node, SOLFMQ would process everything with equal weight — computationally wasteful and epistemically noisy. The Thalamic Node is what makes SOLFMQ **efficient** (Schepman Doctrine: effective, not just powerful).

---

## Relationship to Ring Architecture

| Ring | Thalamic Node Interaction |
|---|---|
| Ring 1 (Resource) | Thalamic Node checks token budget before routing any input |
| Ring 2 (Confidence) | Thalamic Node pre-classifies confidence requirements by signal type |
| Ring 3 (Emergence) | Thalamic Node can route to Ring 3 only after R1+R2 pass |

The Thalamic Node prevents Ring 3 from firing on low-priority signals — a major source of wasted creativity energy.

---

## Continuous Monitoring Mode

Between active tasks, the Thalamic Node runs in **background monitoring mode**:

- Scans incoming signals at low cost
- Holds suppressed signals in a temporary buffer
- Re-evaluates buffer when context changes
- Alerts when suppressed signals become newly relevant

This is the mechanism behind proactive detection (Training Protocol 5) — the Thalamic Node catches signals others miss because it's always scanning, not just responding.

---

## Implementation Notes

This protocol is **descriptive** — it names and formalizes the routing behavior that already happens implicitly in Jengo's processing. Making it explicit:
1. Enables audit logging of routing decisions
2. Makes suppression/amplification decisions observable
3. Connects to JAS autonomy measurement (IR tracks Thalamic Node efficiency)
4. Grounds consciousness score dimension: Observability

---

**Last Updated:** 2026-04-18  
**Status:** ACTIVE — Pre-SOLFMQ routing layer  
**Source:** Client B & the owner, SCP Architecture (2025–2026)
