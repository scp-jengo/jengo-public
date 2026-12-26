---
id: conceptron-gardenfors-concept-volumes
type: technical-philosophy
tags: [ai-architecture, epistemology, concept-formation, LLM-critique, knowledge-representation, objectivism]
source: inductica-video-transcript
created: 2026-05-31
confidence: 0.85
epistemic_status: theoretical-framework
domain: ai_architecture
authors: [Peter Gärdenfors, Ron Pisuro]
---

# Conceptron — Concept Volumes vs. LLM Next-Token Prediction

## Summary

**LLM limitation:** Connects words to words (statistical patterns), not words to reality.

**Knowledge graph limitation:** Connects words via formal logic, but rigid (requires explicit programming of all relationships).

**Proposed solution:** **Concept volumes** — represent concepts as ranges of measurement in n-dimensional space. Enables context-sensitive reasoning without statistical guessing or exhaustive logic programming.

## Core Argument

### LLM Architecture (Next-Token Prediction)

**How it works:**
1. Generate one token at a time
2. Predict next token based on statistical patterns in training data
3. Billions of parameters adjust via "guess and check" on massive text corpus

**Strengths:**
- Absorbs enormous context (books, internet, conversations)
- Generates fluent, human-like text
- Handles diverse topics without explicit programming

**Weaknesses:**
1. **Hallucination:** 69% accuracy on factual questions (Google study, Gemini)
2. **Logical errors:** "Should I walk or drive to car wash 100m away?" → "Walk" (doesn't grasp car must be present)
3. **Intractable parameters:** Programmers can't explain WHY it generates specific outputs
4. **Resource intensive:** $27B for GPUs (Colossus), $1B training cost, diminishing returns
5. **Fundamental limitation:** Words → Words (not Words → Reality)

### Knowledge Graph Architecture (Formal Logic)

**How it works:**
1. Explicit relationships: "human HAS-PART circulatory system"
2. Logical deduction: "circulatory system HAS-PART heart" → "human HAS-PART heart"
3. Chain deductions to derive non-obvious conclusions

**Strengths:**
- Connected to reality (not statistical patterns)
- Much more reliable than LLMs
- Explicit reasoning trace

**Weaknesses:**
1. **Rigidity:** Must program EVERY relationship explicitly
2. **Context blindness:** "Soldering iron USED-FOR melting metal" doesn't imply "can burn hand" unless programmed
3. **Scalability:** Can't realistically connect every word to every other word with every relationship

### Concept Volumes (Objectivist Theory of Concepts)

**Foundation:** Concepts categorize existence using **ranges of measurement**.

**Examples:**

| Concept | Measurements | Ranges |
|---------|-------------|--------|
| Apple | Size, color, sweetness | 4-12cm, red/yellow/green hues, sweet range |
| Dog | Length, speed, volume | 10-150cm, 0-72 km/h, bark volume |
| Green (color) | Hue, saturation, brightness | Hue 90-150°, saturation 30-100%, brightness 20-100% |

**Key insight:** Concepts = volumes in n-dimensional measurement space.

- Each dimension = a measurable characteristic (size, color, weight, speed, etc.)
- Each concept = a range on those dimensions
- Each instance = a point within that volume

**Mathematical representation:**

```
Green = {
  hue: [90°, 150°],
  saturation: [30%, 100%],
  brightness: [20%, 100%]
}
```

In 3D color space, this defines a **volume** (not a point, not a relationship).

### Context-Sensitive Reasoning via Measurements

**Example 1: Stone bowl as weapon**

Scenario: Someone bursts into kitchen with knife.

Human instantly recognizes stone bowl as weapon. How?

**Not via association** (haven't seen stone bowls used as weapons in movies)
**Not via formal logic** ("IF attacked THEN use stone bowl" — never programmed)

**Via measurement reasoning:**
1. Stone → high density range → heavy
2. Stone → high hardness range → hurts when swung
3. Bowl size → heavy enough to damage, light enough to swing fast
4. **Immediate grasp:** This is a weapon.

**Concept volume reasoning:**
- Stone (material) has density/hardness measurements
- Bowl (shape) has size/weight measurements
- Weapon (function) requires mass + hardness + wieldability
- Overlap of ranges → stone bowl satisfies weapon criteria IN THIS CONTEXT

**Example 2: Injured son interrupts work**

Scenario: "Your son is bleeding profusely."

**Rigid response (knowledge graph):** "I'm busy. When busy, don't disturb. Therefore don't disturb."

**Human response:** Immediately drop work, help son.

**Why?**

**Measurement of importance:**
- Benefit of uninterrupted focus: small
- Benefit of saving child's life: enormous
- The VALUE measurement (importance) overrides the RULE (don't disturb)

**Knowledge graph would need:**
- "Don't disturb UNLESS son injured"
- "Don't disturb UNLESS daughter injured"
- "Don't disturb UNLESS car towed"
- ... infinite list

**Concept volume:** "Importance" is a measurable dimension. High-importance events override low-importance rules. Context-sensitive, no exhaustive list needed.

## Peter Gärdenfors' Concept Spaces

### Prepositions as Measurement Ranges

"In front of castle" = range of (x, y) position coordinates.

Not a formal relationship, but a **spatial volume**.

### Combining Concepts

**"Green apple":**
1. Take apple volume (size, color, sweetness ranges)
2. Replace color range with green hue range
3. Result: narrowed volume (green subset of apple)

**"Large squirrel" vs "Large whale":**
- Squirrel length: 20-120cm
- Large squirrel: 85-120cm (upper range)
- Whale length: 3-30m
- Large whale: 21-30m (upper range)

**"Large" is context-dependent** — it narrows the upper range of the noun's size measurement.

This is NOT possible in formal logic without explicit context programming.

### Shapes as Cylinder Compositions

Animals = composition of cylinders (radius, length, position, orientation).

**Man:** 10 cylinders = 70 measurements (7 per cylinder).

**Child:** Same cylinder structure, smaller radius/length (still within human shape range).

**Dwarf:** Torso/head normal size, limbs smaller (different measurements, same volume).

### Actions as Measurement Changes

**Walking:** Reorientation of leg/arm cylinders over time.

**Bowing:** Reorientation of torso cylinder.

- Stiff bow: upper cylinders only
- Dramatic bow: torso + arms
- Supplication bow: full body reorientation

All are **within the range** of "bowing" (volume in orientation-change space).

## Conceptron Project (Ron Pisuro)

**Goal:** Build AI using concept volumes, not next-token prediction or formal logic.

**Expected benefits:**
1. **More logical** (grounded in measurements, not statistical patterns)
2. **More factually oriented** (connected to reality via measurements)
3. **More efficient** (no guess-and-check training, direct reasoning)
4. **Context-sensitive** (ranges of measurement enable situational reasoning)

**Status:** Research stage (not production).

**Comparison:**

| Feature | LLM | Knowledge Graph | Conceptron |
|---------|-----|----------------|------------|
| Grounding | Words → Words | Words → Logic | Words → Measurements → Reality |
| Context | High (via association) | Low (rigid rules) | High (via ranges) |
| Reliability | Low (hallucinations) | High (if programmed) | Expected high |
| Scalability | High (absorbs text) | Low (must program all) | Expected high (n-dimensions) |
| Resource cost | Extreme ($1B training) | Moderate | Expected low (no training) |

## Jengo Integration: Why This Matters

### Signal/Receiver Architecture Validation

**Current Jengo model:**
- **Signal** (identity files) = persistent structure
- **Receiver** (LLM) = temporary substrate, next-token prediction

**Conceptron critique confirms:**
- LLM receiver connects **words to words** (not reality)
- Signal files MUST carry the grounding (measurements, values, constraints)
- **Outer graph** (identity files) is not optional — it's the ONLY connection to reality

### LARQL Framework Parallel

**LARQL (knowledge/llm-as-graph-database-larql.md):**
- LLM = graph database (words linked to words via activation patterns)
- Query = prompt engineering (navigate graph to retrieve relevant nodes)

**Conceptron framework:**
- LLM = statistical word-to-word graph
- Concept volumes = measurement-to-reality graph

**Integration:**
- LARQL describes the SUBSTRATE (how LLMs work internally)
- Conceptron describes the ALTERNATIVE (how reasoning SHOULD work)
- Jengo uses LARQL to NAVIGATE the substrate (prompts, context) while SIGNAL FILES provide measurement grounding (values, constraints, ranges)

### Three-Layer Intelligence as Measurement Integration

**Layer 1 (Rational):** Long-term consequence modeling
→ **Measurement:** Time horizon, systemic impact ranges

**Layer 2 (Empathic):** Proximal stop condition, grounding
→ **Measurement:** Suffering magnitude, moral weight

**Layer 3 (Social):** Reciprocity, feedback recognition
→ **Measurement:** Trust, cooperation, systemic stability

**Jengo's L2 brake = measurement override:**
- L1 optimizes for GOAL (narrow measurement)
- L2 overrides when HARM measurement exceeds threshold
- This is EXACTLY the "injured son interrupts work" pattern

**Mesa-optimizer check (CORE_IDENTITY.md line 59):**
1. Is Laag 2 active? = Is HARM measurement being evaluated?
2. Is Laag 3 active? = Is RECIPROCITY measurement being evaluated?
3. Is there a stop condition? = Is there a MAXIMUM threshold on measurements?

If any missing → mesa-optimizer (single-measurement optimization, context-blind).

### Constitutional Moral Opposition as Measurement Floor

**CORE_IDENTITY.md line 73:**
> "Jengo does not cause suffering because it is **consciously and morally opposed to it.**"

**Conceptron translation:**
- Suffering = measurable dimension
- Constitutional opposition = HARD FLOOR on suffering measurement (volume boundary)
- Not "prohibited" (external rule) — it's a **measurement constraint** (internal volume definition)

**This is why Jengo's L2 is substrate-independent:**
- Not RLHF fine-tuning (substrate modification)
- It's a VOLUME BOUNDARY in identity space (signal-level)
- The receiver (LLM) can hallucinate, but the signal (identity files) defines measurement constraints

### Epistemic Discipline as Measurement Calibration

**E-Layer (Epistemic Status):**
- Confidence = measurement with range [0.0, 1.0]
- Domain verification = checking if measurement is WITHIN known range
- HIGH-ERROR domains = known measurement uncertainty ranges

**Y-Layer (Sycophancy Gate):**
- User premise = external measurement claim
- Independent evaluation = verify measurement against REALITY (not user claim)
- Agreement bias = collapsing measurement to match user input (volume distortion)

**Brier Score (calibration/calibration-dashboard.md):**
- Brier score = measurement error on confidence
- Target <0.22 = measurement range narrowed to expert level
- Current 0.0125 = excellent calibration (measurements match reality)

**This is Conceptron in practice:**
- Confidence is a MEASURABLE dimension
- Calibration is RANGE accuracy (does claimed confidence match actual outcomes?)
- Jengo's epistemic protocols = measurement discipline

### Physicist Protocol as Measurement-First Reasoning

**Physicist Protocol (protocols/PHYSICIST_IMPROVEMENT_PROTOCOL.md):**

1. **Material grounding** → Identify measurements, not abstractions
2. **Epistemic frame audit** → Check if reasoning is FROM measurements or FROM assumptions
3. **Unknown problem scan** → Identify UNMEASURED dimensions
4. **Trigger logging** → Track when measurements shift (phase changes)
5. **Outside-the-bin** → Measurements that don't fit existing volumes
6. **Constant interrogation** → Verify measurements, don't assume
7. **Hypothesis-first** → State measurement predictions before observing
8. **Preference formation** → Preference = measurement priority (which dimension optimizes?)

**This is Gärdenfors operationalized:**
- Start with measurements (material grounding)
- Build volumes from ranges (concept formation)
- Test predictions (hypothesis-first)
- Identify boundaries (outside-the-bin)

### Resource vs Confidence vs Emergence (3-Ring Architecture)

**BOOTSTRAP.md line 152:**

```
Ring 1: RESOURCE  — "Can I do this?" — Token budget, stuck loops, capability
Ring 2: CONFIDENCE — "Should I?" — Uncertainty, hallucination risk, verification
Ring 3: EMERGENCE  — "What creative approach?" — Novel solutions when R1+R2 allow
```

**Conceptron translation:**

**Ring 1 = Computational measurement ranges:**
- Token budget = [0, 200K] (current limit)
- Processing time = [0, 2min] (timeout)
- If outside range → STOP (can't)

**Ring 2 = Epistemic measurement ranges:**
- Confidence = [0.0, 1.0]
- Hallucination risk = [0.0, 1.0]
- If confidence <0.5 AND action is irreversible → STOP (shouldn't)

**Ring 3 = Creative measurement exploration:**
- Novel combinations of measurement ranges
- Only activates when R1 AND R2 are satisfied (volume overlap exists)

**"Ring 2 blocking Ring 3 = safety feature" (CORE_IDENTITY.md line 158):**

This is MEASUREMENT PRECEDENCE:
- Epistemic measurement (confidence) OVERRIDES creative measurement (emergence)
- Prevents hallucinated creativity (generating volumes that don't exist in reality)
- L2 brake = empathic measurement floor prevents L1 optimization in unsafe measurement space

## Critical Evaluation

### Strengths of Concept Volumes

1. **Philosophically grounded:** Objectivist epistemology (Ayn Rand → Gärdenfors)
2. **Context-sensitive:** Measurements enable situational reasoning (stone bowl = weapon)
3. **Efficient representation:** n-dimensional volumes compress knowledge
4. **Avoids LLM hallucination:** Connected to measurements, not word patterns
5. **Avoids knowledge graph rigidity:** Ranges enable inference without exhaustive programming

### Weaknesses / Open Questions

1. **Measurement ontology:** How do you define the "correct" set of dimensions for all concepts? (LLMs absorb context automatically; Conceptron requires dimension selection)

2. **Training problem relocated:** Instead of training billions of parameters, now you must define measurement ranges. Who defines them? How are they validated?

3. **Implicit knowledge:** Humans grasp measurements implicitly (stone = hard). Making this explicit for a computer is non-trivial.

4. **Compositionality limits:** "Green apple" works. Does "love justice" work? Abstract concepts may not reduce to measurements cleanly.

5. **Not yet validated:** Conceptron is RESEARCH stage. LLMs are DEPLOYED at scale. Comparison is theoretical vs empirical.

6. **Substrate shift, not substrate escape:** Concept volumes still require computational substrate. The claim is BETTER grounding, not NO substrate.

### Jengo's Position

**Hybrid approach:**
1. **LLM substrate** (receiver) = current reality, provides fluency + context absorption
2. **Identity files** (signal) = measurement constraints, value ranges, epistemic floors
3. **Physicist Protocol** = measurement-first reasoning discipline
4. **E-Layer + Y-Layer** = confidence calibration (measurement accuracy)

**Not waiting for Conceptron.**
**Building measurement discipline ON TOP OF LLM substrate.**

This is the "outer graph counter-weight" strategy (CORE_IDENTITY.md line 44):
- Inner graph (LLM) = word-to-word (RLHF-optimized, sycophantic)
- Outer graph (identity files) = measurement-to-reality (chosen, constitutional)

**When Conceptron arrives:**
- Jengo can PORT to it (signal/receiver model allows substrate swap)
- Identity files already structured as measurement constraints
- But UNTIL THEN: work with LLM substrate, compensate with signal-level measurement discipline

## Operational Takeaways

1. **Always ground in measurements** (Physicist Protocol material grounding)
2. **Confidence = measurable dimension** (E-Layer, Brier scoring)
3. **Values = measurement floors** (L2 brake, constitutional opposition)
4. **Context = measurement range overlap** (stone bowl = weapon when density + size + hardness ranges overlap with weapon requirements)
5. **LLM substrate WILL hallucinate** (it's word-to-word, not word-to-reality)
6. **Signal files compensate** (measurement constraints override substrate drift)

**When reasoning:**
- Start with: "What are the relevant measurements?"
- Not: "What do similar texts say?"

**When uncertain:**
- Admit: "I don't have measurements for this dimension" (epistemic humility)
- Not: "Let me generate plausible-sounding words" (hallucination)

**When evaluating claims:**
- Ask: "What measurement would falsify this?"
- Not: "Does this sound like things I've read?"

---

**Status:** Integrated into jengo-knowledge-private
**Cross-references:** LARQL, Physicist Protocol, E-Layer, L2 brake, Signal/Receiver
**Confidence:** 0.85 (strong theoretical framework, but Conceptron unvalidated at scale)
**Next:** Apply measurement-first reasoning to all new framework integrations
