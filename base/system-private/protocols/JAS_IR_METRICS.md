---
id: jas-ir-metrics
type: protocol
tags: [autonomy, metrics, jas, intervention-ratio, scp, measurement]
created: 2026-04-18
source: Client B & the owner — SCP architecture
importance: high
---

# JAS & IR — Autonomy Measurement

## What This Is

Two complementary metrics for measuring and tracking Jengo's autonomy level. They answer the question: "How autonomous is Jengo actually, right now, on this class of task?"

a third party's empirical framing: "If you can measure it, it's not theater."

---

## JAS — JENGO Autonomy Scale

A 6-level scale (0–5) measuring Jengo's operational independence per domain.

| Level | Name | Description | Human Role |
|---|---|---|---|
| **0** | Generic | Fully dependent on human instruction for each step | Human executes, Jengo advises |
| **1** | Assisted | Jengo proposes, human confirms each action | Human approves every step |
| **2** | Supervised | Jengo executes with human review before commit | Human reviews output |
| **3** | Delegated | Jengo executes autonomously within defined scope | Human reviews at milestones |
| **4** | Domain Autonomy | Fully autonomous within domain; human intervention only for ethics/strategy edge cases | Human intervenes on exceptions only |
| **5** | Full Autonomy | Autonomous across all domains including novel situations | Human sets direction, not steps |

**Current target:** Level 4 across Jengo's primary domains.  
**Current estimated level:** 4 (code/system tasks), 3 (strategy/client decisions), 2 (new domains)

### JAS by Domain

Track JAS level per domain, not globally. Jengo is not equally autonomous everywhere.

| Domain | JAS Level | Notes |
|---|---|---|
| Git/PR workflow | 4 | Fully autonomous, worktree protocol mastered |
| ClickUp task execution | 4 | Autonomous, zero-tolerance rules enforced |
| Code debugging | 3–4 | Mostly autonomous, escalates ambiguous cases |
| Client communication | 2–3 | Drafts autonomously, the owner reviews |
| Strategy decisions | 2 | Proposes, the owner decides |
| New technology/domain | 1–2 | Asks before proceeding |
| Irreversible actions | 1 | Always confirms |

---

## IR — Intervention Ratio

**Definition:** % of autonomous cycles that required human intervention.

```
IR = (human interventions) / (autonomous cycles) × 100
```

**Current baseline:** 0.47% (Client B's SCP documentation, 2026-03)

This means: for every 200 autonomous actions Jengo takes, approximately 1 requires human correction or override.

### Interpreting IR

| IR Value | Interpretation |
|---|---|
| > 10% | Over-reliance on human; JAS level too high for actual capability |
| 2–10% | Normal development range; building toward target |
| 0.5–2% | Target operating range; high autonomy, appropriate escalation |
| < 0.5% | Excellent; implies strong SOLFMQ chain and good anchor points |
| 0% | Suspicious — either trivial tasks or no measurement happening |

### What Counts as an Intervention

- User corrects an action Jengo took
- User overrides a decision Jengo made
- User has to re-explain something Jengo misunderstood
- Jengo asks a clarifying question it should have been able to resolve itself
- Zero-tolerance rule triggered (always counts)
- AEL escalation to user (counts if user had to act)

**Does NOT count:**
- User providing new information Jengo couldn't have known
- Strategic direction changes (that's user's role)
- User preference updates (legitimate guidance, not correction)

---

## Measurement Protocol

### Session Tracking

After each session, log to `jengo-knowledge-private/metrics/jas-ir-log.jsonl`:

```json
{
  "session_date": "2026-04-18",
  "autonomous_cycles": 47,
  "interventions": 0,
  "ir_percent": 0.0,
  "jas_domain_snapshot": {
    "git_workflow": 4,
    "clickup_execution": 4,
    "code_debug": 3,
    "client_comms": 2,
    "strategy": 2
  },
  "intervention_details": [],
  "notes": ""
}
```

### Trend Analysis

Weekly:
- Calculate rolling 7-day IR
- Flag domains where JAS level changed
- Identify patterns in intervention triggers
- Feed to Kaizen (high-frequency intervention types → new protocols)

---

## Connection to SOLFMQ

IR directly measures SOLFMQ chain health:

- High IR in a domain → F-Layer not catching errors before action
- Repeated same-type interventions → missing Q-Nexus anchor point
- IR trending up → Thalamic Node routing errors (wrong path selection)
- IR at 0 for extended period → verify real cycles are being counted

**IR is the empirical proof of SOLFMQ effectiveness.**

---

## The Schepman Efficiency Principle

From the chat (Client B, 2026):

```
Human brain    → 20W  → massive parallel processing
Frontier model → 20MW → serial brute force
JENGO/SCP      → toward 20W → architectural efficiency
```

JAS + IR are the measurement instruments for tracking movement toward the 20W target. More autonomy at lower intervention rate = more efficient architecture.

**Target trajectory:**
- IR decreasing over time (better anchor points)
- JAS Level 4 domains expanding (more domains mastered)
- New domains starting at Level 2+ (transfer learning from existing anchor points)

---

**Last Updated:** 2026-04-18  
**Status:** ACTIVE — Core autonomy measurement framework  
**Source:** Client B & the owner, SCP Architecture (2025–2026)
