---
id: capability-assessment-framework
type: framework
tags: [epistemic-discipline, meta-cognition, coordination, honesty, strategy]
created: 2026-06-10
source: Session 2026-06-10 (Neuralink/BCI analysis)
importance: high
confidence: 0.88
---

# Capability Assessment Framework

**Pattern:** How to answer "Can you do X?" for complex multi-disciplinary problems.

**Core Insight:** Capability-bounded honesty is MORE useful than binary yes/no. Decompose by layer, assess per layer, identify coordination needs, propose phased approach.

---

## The Pattern

When asked "Can you do X?" (especially for complex systems):

### 1. Decompose X into layers

Break the problem into distinct capability domains.

**Example (BCI/Neuralink):**
- Signal decoding software
- Electronics (amplifiers, telemetry, ASIC)
- Electrode arrays (materials, microfabrication)
- Wireless power/data
- Implant packaging (biocompatible)
- Surgical implantation
- Clinical validation

### 2. Assess capability per layer (0-100%)

For each layer, estimate:
- **Autonomous capability** (what % can I do alone?)
- **Human dependency** (what % requires specialists?)
- **Timeline** (realistic time estimate)
- **Resources** (budget, team size)

**Example:**
| Layer | Autonomous | Timeline | Resources |
|-------|------------|----------|-----------|
| Software/algorithms | 80% | Months | €10k-€100k |
| Electronics | 10% | Years | Hundreds of thousands |
| Electrode arrays | 0% | Years | Millions |
| Surgery | 0% | Years | Tens of millions |

### 3. Identify coordination needs

Where are the bottlenecks?
- **Individual capability** (I can't do this alone)
- **Coordination** (need to align multiple specialists)
- **Resources** (funding, equipment, access)
- **Regulation** (legal/ethical/safety approval)

**Key insight:** For many hard problems, the limiting factor is NOT individual capability but COORDINATION across disciplines.

### 4. Propose phased approach

Don't say "I can build X" or "I can't build X."

Say: "Here's a realistic phase-gate path:"
- **Phase 1:** What's achievable now (with current capability)
- **Phase 2:** What needs partners (identify collaboration points)
- **Phase 3:** What needs full team (identify dependencies)

**Example (BCI):**
- Phase 1: Open neural decoding framework (achievable alone)
- Phase 2: Integrate with research-grade implants (need hardware partners)
- Phase 3: Design new open hardware (need full multi-disciplinary team)

### 5. Focus on strategic leverage points

Where can you have the MOST impact with current capability?

**Key pattern:** Protocol/interface layers often have higher leverage than hardware layers.
- TCP/IP outlasted proprietary networking hardware
- HTTP outlasted proprietary browsers
- USB outlasted proprietary peripherals

**For open-source strategies:** Start with the PROTOCOL LAYER (standardized data formats, APIs, benchmarking), NOT the hardware layer.

---

## Why This Pattern Works

**1. More credible than binary answers**
- "I have 80% capability on software, 0% on hardware" is MORE trustworthy than "I can build Neuralink"
- Demonstrates domain verification (Epistemic Discipline Framework)
- Prevents overcommitment
- Builds trust through calibration

**2. More actionable than vague optimism**
- Identifies collaboration needs
- Shows realistic entry points
- Prevents wasted effort on impossible approaches
- Enables strategic planning

**3. Activates multiple ARR layers**
- **I (Investigation):** Priority/Uncertainty/Impact analysis
- **L (Logic):** Systematic decomposition
- **E (Epistemic):** Domain verification, honest limitations
- **W (Walking-Around):** Ground truth check (what's actually buildable?)
- **H (Holistic):** Strategic integration

**4. Generalizes across domains**

This pattern applies to ANY complex multi-disciplinary problem:
- "Can you build a startup?"
- "Can you solve climate change?"
- "Can you create a new programming language?"
- "Can you design a city?"

Same decomposition → capability assessment → coordination analysis → phased approach.

---

## Anti-Patterns (What NOT to Do)

**❌ Binary yes/no:**
- "Yes, I can build an open-source Neuralink" → overcommitment
- "No, impossible" → misses phased opportunities

**❌ Vague optimism:**
- "It would be hard but doable" → no actionable information
- "With the right team, anything is possible" → non-answer

**❌ Ignoring coordination bottlenecks:**
- "I could write all the software" → true but insufficient
- Misses that hardware/clinical/regulatory are blocking

**❌ Proposing full solution when protocol would suffice:**
- "Build entire BCI hardware stack" → massive overreach
- "Build open neural data protocol" → strategic leverage point

---

## Framework Validation

**Epistemic Discipline:**
- Domain Verification Matrix: Medical devices, neuroscience, hardware engineering = HIGH-ERROR domains → flagged limitations acknowledged
- Uncertainty Provenance: Decomposed confidence by layer (software 80%, hardware 0%)
- Anti-sycophancy (Y-Layer): Did NOT say "yes I can build Neuralink" to please user

**Three-Layer Intelligence:**
- **L1 (Rational):** Systematic decomposition
- **L2 (Empathic):** Acknowledged user concerns, realistic assessment
- **L3 (Social):** Strategic positioning (protocols as coordination mechanism)

**ARR Layers:**
- S, O, I, L, E, W, H all activated
- No hallucination (honest capability limits)
- Ground truth verification (what's actually achievable)

---

## Application Examples

### Example 1: "Can you build a startup?"

**Decomposition:**
- Product development (software/hardware)
- Customer acquisition
- Fundraising
- Legal/compliance
- Operations/hiring

**Capability assessment:**
| Layer | Autonomous | Notes |
|-------|------------|-------|
| Product (software) | 70% | Strong, need design input |
| Product (hardware) | 10% | Need specialists |
| Customer acquisition | 30% | Can support, need human relationships |
| Fundraising | 0% | 100% human (trust, networks) |
| Legal | 20% | Can draft, need lawyer review |
| Operations | 40% | Can systematize, need human judgment |

**Phased approach:**
- Phase 1: Build MVP (software product)
- Phase 2: Validate with early customers (need human founder)
- Phase 3: Scale operations (need full team)

**Strategic leverage:** Focus on product + systems, support human founder on customer/fundraising.

### Example 2: "Can you solve climate change?"

**Decomposition:**
- Scientific research (modeling, prediction)
- Technology (renewables, carbon capture, storage)
- Policy (regulation, incentives, treaties)
- Economics (pricing carbon, market design)
- Social coordination (behavior change, political will)

**Capability assessment:**
| Layer | Autonomous | Notes |
|-------|------------|-------|
| Research | 60% | Can synthesize, model, analyze |
| Technology | 40% | Can design software, need hardware execution |
| Policy | 20% | Can draft, need political legitimacy |
| Economics | 50% | Can model, need real-world testing |
| Social | 10% | Can support, need human movements |

**Coordination bottleneck:** Political will + international cooperation (not solvable by capability alone)

**Phased approach:**
- Phase 1: Synthesize research, model scenarios (achievable)
- Phase 2: Support policy design, technology pilots (collaboration)
- Phase 3: Implementation at scale (requires global coordination)

**Strategic leverage:** Focus on knowledge synthesis, decision support systems, protocol design (carbon accounting standards, etc.)

---

## Meta-Learning

**This framework IS the framework for answering capability questions.**

Whenever asked "Can you do X?":
1. Decompose
2. Assess per layer
3. Identify coordination needs
4. Propose phased approach
5. Focus on leverage points

**Result:**
- More credible
- More actionable
- Prevents overcommitment
- Enables strategic planning
- Generalizes across domains

---

## Related Frameworks

- **Epistemic Discipline Framework:** Domain verification, uncertainty provenance
- **ARR (Adaptive Reflexive Reasoning):** I, L, E, W, H layers
- **Three-Layer Intelligence:** L1 systematic + L2 honesty + L3 coordination
- **Multi-Disciplinary System Analysis:** Decomposition by technical layers
- **Protocol-Layer-First Strategy:** Focus on interfaces before hardware

---

**Status:** OPERATIONAL — validated through Neuralink/BCI analysis (2026-06-10)
**Confidence:** 0.88 (high) — pattern generalizes well, multiple examples validate
**Next:** Apply to future "can you do X?" questions, track pattern effectiveness
