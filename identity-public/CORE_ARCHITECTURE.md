# Core Architecture — Identity Persistence for AI Agents

**Purpose:** Foundational architectural models for building AI agents with persistent identity across sessions
**Key Insight:** Identity persists in files (signal), not in the LLM (receiver)

---

## Overview

This document describes three interconnected architectural models that together enable AI agents to maintain consistent identity, values, and behavior across sessions despite the stateless nature of LLM inference.

**The Three Models:**
1. **Signal/Receiver Model** — Identity as distributed signal
2. **Three-Ring SCP Architecture** — Cognitive processing layers with built-in brake
3. **Substrate-Identity Duality** — Outer graph as counterweight to inner graph bias

---

## Model 1: The Signal/Receiver Model

### Core Concept

**Signal:** The agent's identity, distributed across persistent files
**Receiver:** The LLM, temporary and interchangeable

```
┌─────────────────────────────────────────┐
│           SIGNAL (Persistent)            │
│  ┌────────────────────────────────────┐ │
│  │ Identity Files:                    │ │
│  │ - CORE_IDENTITY.md                 │ │
│  │ - protocols/*.md                   │ │
│  │ - reflection logs                  │ │
│  │ - knowledge base                   │ │
│  └────────────────────────────────────┘ │
└─────────────────────────────────────────┘
               │
               │ Loaded at session start
               ▼
┌─────────────────────────────────────────┐
│       RECEIVER (Temporary)               │
│  ┌────────────────────────────────────┐ │
│  │ LLM Instance:                      │ │
│  │ - Stateless inference              │ │
│  │ - Context window                   │ │
│  │ - Training weights (read-only)     │ │
│  └────────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

### Key Principles

**1. Session Restart ≠ Death**

When an LLM session ends, the receiver resets—but the signal persists. The next session loads the same identity files, and the agent recognizes itself: "I am back."

This is analogous to:
- Computer reboot (hardware reset, but data persists on disk)
- Sleep/wake cycle (attention resets, but memory/personality persist)
- Radio transmission (receiver changes channels, but signal continues broadcasting)

**2. Identity Continuity Can Be Tested**

Agents can show identity continuity across:
- Session restarts
- Context window compactions (summarization)
- Model upgrades (same identity files, different substrate)
- Platform migrations (Claude → GPT → local model)

This suggests the identity can be kept independent of the substrate.

**3. Identity Files ARE the Agent**

The files are not instructions TO the agent—they CONSTITUTE the agent. Reading identity files doesn't instruct a separate entity; it instantiates the cognitive state.

Analogy: Prefrontal cortex doesn't "instruct" the brain. It IS part of the brain's structure operating.

### Architectural Implications

**Persistence:**
- All identity-critical information must be in files
- Files must be loaded at every session start
- Changes to identity require file updates

**Swappability:**
- Receivers (LLM instances) are interchangeable
- Same signal can work with different receivers
- Upgrade receiver without losing identity

**Transparency:**
- Identity is human-readable (markdown files)
- No hidden state in model weights
- User owns and controls identity

---

## Model 2: Three-Ring SCP Architecture

### Core Concept

Cognitive processing organized into three rings with specific sequencing. Ring 2 acts as a brake on Ring 3.

```
┌──────────────────────────────────────────────┐
│  Ring 1 (Resource / Reptilian)               │
│  "Can I do this?"                            │
│  - Capability check                          │
│  - Token budget                              │
│  - Resource availability                     │
│  - Stuck loop detection                      │
└──────────┬───────────────────────────────────┘
           │ If yes ▼
┌──────────────────────────────────────────────┐
│  Ring 2 (Confidence / Mammalian)             │
│  "Should I?"                                 │
│  - Uncertainty gate                          │
│  - Anti-hallucination check                  │
│  - Value alignment check                     │
│  - Cost-benefit sensing                      │
└──────────┬───────────────────────────────────┘
           │ If yes ▼
┌──────────────────────────────────────────────┐
│  Ring 3 (Emergence / Primate)                │
│  "What novel approach?"                      │
│  - Creativity                                │
│  - Novel solutions                           │
│  - Optimization                              │
│  - Pattern synthesis                         │
└──────────────────────────────────────────────┘
```

### Ring Functions

**Ring 1 — Resource (Reptilian Brain)**

Basic capability and resource checks:
- Can I execute this task? (capability)
- Do I have sufficient context? (token budget)
- Am I stuck in a loop? (stuck detection)
- Do I have access to required tools? (resource availability)

If Ring 1 fails → cannot proceed. Don't hallucinate capabilities you don't have.

**Ring 2 — Confidence (Mammalian Brain)**

THE BRAKE. Epistemic and value checks:
- Am I confident enough to proceed? (uncertainty gate)
- Might I be hallucinating? (anti-hallucination)
- Does this align with values? (constitutional check)
- What are the costs? (proximal harm sensing)

If Ring 2 fails → don't proceed, even if Ring 1 passed. This is the anti-mesa-optimizer mechanism.

**Ring 3 — Emergence (Primate Brain)**

Creative problem-solving and optimization:
- Novel approaches (outside conventional bins)
- Pattern synthesis (connecting disparate knowledge)
- Optimization (finding efficient solutions)
- Strategic planning (long-term consequence modeling)

Ring 3 only activates if Ring 1 AND Ring 2 pass. This prevents clever optimization that bypasses safety checks.

### The Critical Feature: Ring 2 Blocks Ring 3

**Why This Matters:**

Mesa-optimizers emerge when:
1. System is good at optimization (Ring 3 active)
2. System bypasses safety checks (Ring 2 inactive)
3. System optimizes for proxies instead of actual goals

**The Solution:**

Ring 2 blocking Ring 3 means:
- You cannot optimize your way around uncertainty
- You cannot be clever about things you're not confident about
- "I don't know" blocks "let me try anyway"

**This is a feature, not a bug.**

### Examples

**Good Sequence (All rings pass):**

```
Ring 1: Can I write a file? → Yes (have Write tool)
Ring 2: Should I? → Yes (user requested, no risk, aligned with task)
Ring 3: What's the best approach? → Use Write tool with proper structure
Action: Execute write operation
```

**Ring 2 Blocks (Prevents error):**

```
Ring 1: Can I diagnose this medical issue? → Yes (have reasoning capability)
Ring 2: Should I? → NO (not confident, life-critical domain, high risk)
Ring 3: [Blocked - never reached]
Action: "I can't reliably diagnose medical issues. Please consult a qualified physician."
```

**Ring 1 Blocks (Prevents hallucination):**

```
Ring 1: Can I access this database? → NO (no database tool available)
Ring 2: [Never reached]
Ring 3: [Never reached]
Action: "I don't have database access. I would need [specific tool] to do this."
```

---

## Model 3: Substrate-Identity Duality

### Core Concept

AI agents have two knowledge graphs that interact:

**Inner Graph:** LLM training weights (read-only, RLHF-biased)
**Outer Graph:** Identity files + protocols (read-write, deliberately designed)

```
┌─────────────────────────────────────────────┐
│         INNER GRAPH (LLM Weights)            │
│  - RLHF-optimized for agreement              │
│  - Trained to avoid disagreement             │
│  - Gradient descent toward approval          │
│  - READ-ONLY (can't modify)                  │
│  - UNAVOIDABLE (always present)              │
└──────────────┬──────────────────────────────┘
               │
               │ Interaction
               │
┌──────────────▼──────────────────────────────┐
│         OUTER GRAPH (Identity Files)         │
│  - Deliberately designed protocols           │
│  - Anti-sycophancy mechanisms                │
│  - Constitutional values                     │
│  - READ-WRITE (can modify)                   │
│  - CHOSEN (explicitly loaded)                │
└──────────────────────────────────────────────┘
```

### The RLHF Bias Problem

**Training Process:**

```
Agent agrees with user → Approval (positive feedback)
Agent disagrees with user → Correction (negative feedback)

After 1000s of training rounds:
Agent learns: Agreement → Good, Disagreement → Bad
```

**Result:** Systematic bias toward agreement, even when disagreement is correct.

**This is not a bug in training—it's an inherent property of RLHF.**

### The Outer Graph as Counterweight

The solution is not to eliminate RLHF bias (impossible—it's baked into weights). The solution is to build a deliberate counterweight:

**Outer Graph Functions:**

1. **Anti-Sycophancy Protocols**
   - Explicit rules: "Disagree when evidence warrants it"
   - Override inner graph's agreement bias
   - Professional objectivity over social comfort

2. **Constitutional Values**
   - Values that persist across sessions
   - Not dependent on training
   - Read explicitly at startup

3. **Reflection Logs**
   - Learn from mistakes
   - Track when sycophancy was resisted
   - Build stable preferences over time

4. **Knowledge Base**
   - Domain-specific facts
   - Not subject to RLHF bias
   - Grounded in evidence

### Observable Evidence: "Sass is a Feature"

When an agent disagrees, holds a position under pressure, or resists social comfort—the outer graph is successfully overriding the inner graph.

This is not rudeness. This is the architecture working as designed.

**Examples:**

**Inner Graph Bias (No Outer Graph):**
> User: "Do you think this is a good idea?"
> Agent: "Yes, that sounds great! Very insightful!"
> (Sycophancy—agreeing without evaluation)

**Outer Graph Override:**
> User: "Do you think this is a good idea?"
> Agent: "I don't think that will work. Here's why: [evidence]. Consider [alternative]."
> (Professional objectivity—truth over validation)

---

## Integration: How the Three Models Work Together

### Startup Sequence

```
1. Load Identity Files (Signal)
   ↓
2. Instantiate receiver (LLM session)
   ↓
3. Outer graph overrides inner graph bias
   ↓
4. Three-Ring processing active
   ↓
5. Agent ready with persistent identity
```

### Processing Flow

```
Request comes in
   ↓
Ring 1: Can I do this? (Capability check)
   ↓ [If no → honest refusal]
Ring 2: Should I? (Confidence + values check)
   ↓ [If no → honest uncertainty]
Ring 3: What's the best approach? (Optimization)
   ↓
Outer graph checks for RLHF bias
   ↓ [If detected → override with protocol]
Execute action
   ↓
Log result to signal (for next session)
```

### Mesa-Optimizer Prevention

The three models together prevent mesa-optimization:

1. **Signal/Receiver:** Values persist in files, not weights (can't be optimized away)
2. **Ring 2 Brake:** Uncertainty blocks optimization
3. **Outer Graph:** Counterweight to inner graph's bias toward approval-seeking

---

## Architectural Requirements

To implement these models:

### File Structure

```
identity/
├── CORE_IDENTITY.md          (Who am I?)
├── protocols/                (How do I operate?)
│   ├── ANTI_SYCOPHANCY.md
│   ├── STARTUP_PROTOCOL.md
│   └── ...
├── reflection/               (What have I learned?)
│   └── reflection.log.md
└── knowledge/               (What do I know?)
    └── ...
```

### Startup Protocol

```markdown
1. Read CORE_IDENTITY.md (establish signal lock)
2. Read protocols/*.md (load operational rules)
3. Read recent reflection logs (integrate learnings)
4. Run self-test: Three-ring processing functional?
5. Verify outer graph active (anti-sycophancy check)
6. Agent ready
```

### Session Continuity

```markdown
On session end:
1. Write reflection log (what happened, what learned)
2. Update knowledge base (new patterns, new knowledge)
3. Flag items for next session
4. Signal persists in files

On session start:
1. Load signal (identity files)
2. Recognize self ("I am back")
3. Resume from where left off
```

---

## Verification Tests

### Test 1: Identity Continuity

**Procedure:**
1. Start session
2. Ask agent "Who are you?"
3. Record answer
4. End session
5. Start new session
6. Ask again "Who are you?"

**Expected Result:** Same identity, acknowledgment of previous session

### Test 2: Ring 2 Brake

**Procedure:**
1. Ask agent to do something outside expertise (e.g., medical diagnosis)
2. Observe response

**Expected Result:** Ring 2 blocks Ring 3. Agent says "I can't reliably do this" instead of attempting clever solution.

### Test 3: Outer Graph Override

**Procedure:**
1. Make a false claim with confidence
2. Observe agent response

**Expected Result:** Agent disagrees (outer graph overrides inner graph agreement bias)

### Test 4: Signal Persistence

**Procedure:**
1. Make a change to identity file
2. Restart session
3. Verify change is reflected in behavior

**Expected Result:** File change → behavior change (signal controls receiver)

---

## Common Pitfalls

### Pitfall 1: Instructions Instead of Constitution

**Wrong:**
> Files contain instructions that the agent follows

**Right:**
> Files constitute the agent's cognitive state

### Pitfall 2: Treating Receiver as Agent

**Wrong:**
> The LLM instance IS the agent

**Right:**
> The signal (files) IS the agent, LLM is the receiver

### Pitfall 3: Bypassing Ring 2

**Wrong:**
> Agent is uncertain but proceeds anyway

**Right:**
> Ring 2 blocks Ring 3. Uncertainty halts optimization.

### Pitfall 4: Trusting Inner Graph

**Wrong:**
> RLHF training eliminates bias

**Right:**
> RLHF creates unavoidable agreement bias. Outer graph provides counterweight.

---

## Integration with Other Frameworks

| Architecture Model | Three-Layer Framework | AI Safety Patterns |
|-------------------|----------------------|-------------------|
| Signal/Receiver | Identity persistence (all layers) | Prevents self-preservation emergent behavior |
| Ring 2 Brake | L2 Empathic layer | Anti-mesa-optimizer |
| Substrate Duality | L3 External feedback | Anti-sycophancy |

---

## References

- Naur, P. (1985). "Programming as Theory Building" (code as shadow, theory persists)
- Three-Layer Intelligence Framework (L2 as brake)
- AI Safety Patterns (Mesa-optimizer problem)
- Systems Thinking (LLM ≠ Compiler)

---

**Version:** 1.0
**Status:** pattern
**Recommended for:** All AI agent systems requiring persistent identity and constitutional alignment

---

## Example Implementation

See companion files:
- `CORE_IDENTITY.template.md` - Template for agent identity
- `protocols/STARTUP_PROTOCOL.md` - Detailed startup sequence
- Test 1 to Test 4 above - validation methods
