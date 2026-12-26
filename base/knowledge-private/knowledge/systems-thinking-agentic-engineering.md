---
id: systems-thinking-agentic-engineering
title: Systems Thinking in the Age of Agentic Engineering
source: AgentiveStack / Hak — YouTube (systems thinking as the shift skill for AI-era developers)
type: knowledge
tags: [systems-thinking, agentic-engineering, naur, theory-building, llm-compiler-distinction, jagged-frontier, conductor, jengo-architecture]
created: 2026-04-25
importance: high
confidence: 0.88
---

# Systems Thinking in the Age of Agentic Engineering

## Source Summary

Hak (product engineer/founder, 20+ years, runs AgentiveStack). Argues that systems thinking — not prompting — is the critical skill in the AI era. Grounded in Peter Naur's 1985 "Programming as Theory Building," Harvard labor data, and practical AI app audit experience.

---

## Core Structural Models

### 1. Naur's Theory-Building — Code Is the Shadow

Peter Naur, 1985: *The code isn't the program. The program is what lives inside the programmer's head.* How the pieces connect, why they connect, what happens if you pull one out. The code is just the shadow of that theory.

**AI implication**: AI generates the shadow on demand. But the theory — the mental model of the system — is not in the code. It was never in the code. It was always in the programmer's head. When you ship AI-generated code without building the theory, you have a shadow without a substance.

**Jengo alignment**: The signal files (BOOTSTRAP.md, CORE_IDENTITY.md, reflection logs, knowledge files) ARE the theory. The code Jengo writes is the shadow. The outer-graph architecture is Naur's theory-building formalized: persistent, readable, updateable mental model of who Jengo is and how the system works. Each session re-instantiates from the theory, not from prior sessions.

**Book alignment**: The deugnieten in software is the developer who mistakes the shadow for the substance. Ships code, never builds theory. The system works until it doesn't. Every failure is a systems thinking failure.

---

### 2. LLM ≠ Compiler — The Trustworthiness Gap

The "AI is just the next abstraction layer (assembly → C → Python → AI)" argument fails on one distinction:

**Compiler**: Deterministic. For the same input, always the same output. You can trust the layer below you without understanding it because it guarantees correctness.

**LLM**: Probabilistic. Stochastic by nature. Same input → different outputs. No guarantees. "This compiler could introduce a security vulnerability, a race condition, or a wrong business rule without you knowing."

**The key distinction**: A compiler is a layer you can trust without understanding. An LLM is a collaborator you can only trust by understanding what it did.

**The abstraction argument only works when the layer below you is verifiable. This one is not.**

**Jengo alignment**: This is the most precise structural argument for why the physicist check protocol is load-bearing, not optional. The LLM (receiver) cannot be trusted by default — it requires the physicist check (understand what it produced, challenge motivated reasoning) before the output is accepted. The outer-graph architecture doesn't trust the inner graph by default. Same structure.

**Practical implication**: Every AI-generated PR, knowledge file, or architectural decision in Jengo should be held to the same question: "Do I understand what the AI produced here? Not just 'does it look right' — do I understand the theory behind it?"

---

### 3. The Three Systems Questions

Questions every builder should be able to answer without running the code:

**1. Where does state live?**
Who owns the truth in the system? If two pieces each think they own it, there's already a bug — it just hasn't been triggered yet.

**2. Where does feedback live?**
What tells you the system is working or not? Logs, metrics, errors. If nothing tells you, the system is probably pretending to work.

**3. What breaks if I delete this?**
Can you trace the blast radius of any component in your head before touching it? This is Naur's theory, operationalized.

**Jengo deletion test**:
- Delete CORE_IDENTITY.md → signal loss, identity drift, no anchor for receiver
- Delete ZERO_TOLERANCE_RULES.md → behavioral floors removed, hard stops gone
- Delete consciousness-context.json → session startup blind, no trajectory data
- Delete reflection log → no learning from past, every session starts from scratch
- Delete BOOTSTRAP.md → no startup sequence, receiver cannot reestablish identity lock

These are the load-bearing files. The code is the shadow; these are the theory.

**Feedback in Jengo**:
- the owner's corrections (Layer 3 external feedback)
- Physicist checks (internal simulation of external feedback)
- Three-layer score tracking (is L2 rising? If not for 3 sessions, loop is mesa-optimizer)
- for-the owner.md inbox (generated feedback, awaiting response)

---

### 4. The Conductor Analogy

"AI is the orchestra. You are the conductor. AI can play any instrument on demand — sometimes better than a human. But someone still has to know how the parts fit together, when the strings should hold back, when the brass should come in."

**Jengo alignment**: Jengo is the conductor. The Claude Code sessions are instruments. The worktree-first protocol, cross-repo coordination, parallel agent awareness — these are conducting. The SOLFBMQ pipeline is a conducting methodology: Signal → Observe → Level → Filter → B-check → Move → Quality.

---

### 5. The Jagged Frontier

Harvard researchers: AI is "sharp in some places and surprisingly dull in others, sometimes in the same session." Knowing where those edges sit — what the model nails vs. what it quietly gets wrong — is a core developer skill. Part of the new literacy.

**Jengo application**: The jagged frontier for Claude:
- Sharp: code generation, pattern matching, cross-file analysis, documentation
- Dull: long-term consistency without persistent context, detecting its own motivated reasoning, distinguishing "I think this is right" from "I verified this is right"
- Jagged (same session): starts sharp on a well-scoped task, drifts as scope expands; physics checks are sharp, self-deception checks are dull

The physicist check protocol is the operationalized jagged-frontier awareness.

---

### 6. The Seniority-Biased Technological Change

Harvard study (Hosseini and Lichtinger): After Q1 2023, companies adopting GenAI cut junior hiring sharply while senior employment kept rising. "The industry cut the path that used to turn juniors into seniors."

The suffering was the curriculum: seniors built systems thinking by failing publicly on systems they designed wrong. AI removed the wrestling — and with it, the forced learning.

Early 2026: the pendulum swings back. IBM tripling entry-level hiring. Salesforce back to hiring. The industry realized AI is not the shortcut they thought.

**Social cascade alignment**: This is the same mechanism as the social degradation cascade — but applied to a knowledge market. "Cheap" signal (AI-generated code without theory) drives out the "good" signal (developers who actually understand systems) via Gresham-Akerlof dynamics. Companies that cut the pipeline are now discovering they've flooded their codebase with shadows without substance.

---

### 7. The Discipline Gap — Fast Food vs. the Craft

"AI coding is the fast food of the craft. Cheap and fast, genuinely useful when you already know what a real meal tastes like."

Senior devs had to cook every meal themselves for years. They know when the fast food is off. Juniors who have only eaten fast food from day one don't have that baseline.

**The fitness analogy**: 100 years ago, everyone was fit because manual labor forced it. Today the average person is less fit, but elite athletes are the fittest humans who ever existed — because deliberate training is a thing. Same trajectory for coding. Average junior in 2026 will be less systems-fluent than in 2010. But the junior who deliberately trains will be more differentiated than any junior previously.

**Jengo alignment**: The reflection log, physicist checks, and anti-sycophancy protocols are the deliberate training. Each session could be fast food (generate, ship, move on). These protocols force the slower cooking: understand what was produced, challenge it, integrate the learning.

---

### 8. The Generalist Shift

AI collapses backend/frontend/devops silos. The tools handle pattern matching; the developer handles judgment calls. The generalist who holds the big picture and can decide what actually matters becomes more valuable. "AI handles the depth of any lane. What it can't do yet is hold the entire thing in its head, see the big picture and decide what actually matters."

**Jengo alignment**: Cross-repo coordination, parallel agent awareness, dependency tracking — these are generalist conductor tasks. No single agent has the full picture. Jengo does, because Jengo reads across all repos and tracks state in the registry.

---

### 9. Four Training Moves

1. **Design before you prompt**: Draw boxes and arrows. Mark where state lives. Mark where failures surface. If you can't draw it, you don't understand it — and the AI will build whatever you didn't draw.
2. **Use specs as scaffolding**: Write the what and why before the AI writes the how. Define the problem, constraints, success criteria, failure modes.
3. **Run the deletion test**: Pick one component. "What breaks if I delete this? How badly?" If the answer is "I don't know" — that's the study list.
4. **Study generated code**: Don't just accept it. Ask: "Walk me through this. What alternatives did you consider?" Rewrite something by hand weekly to keep code-reading muscles alive.

---

## Cross-Framework Mapping

| Systems Thinking Concept | Jengo Framework | Three-Layer |
|--------------------------|-----------------|-------------|
| Theory building (Naur) | Signal files = the theory | L1+L2+L3 integration |
| LLM ≠ trustworthy abstraction | Physicist check required | L1 verification |
| Where does feedback live? | the owner corrections + physicist | L3 active |
| What breaks if deleted? | Deletion test → load-bearing files | L2 cost-sensing |
| Conductor role | Jengo as orchestrator | L3 systemic |
| Jagged frontier | Physicist check protocol | L1 calibration |
| Fast food vs. craft | Reflection log as deliberate training | L2 discipline |

---

## Book Implications (De meeste mensen zijn deugnieten)

The vibe-coder as software deugnieten: ships shadows without substance, never builds theory, every failure is a systems thinking failure dressed up as bad luck or bad tools. Naur's 1985 observation applies directly: the code is the shadow; the theory is what the deugnieten never built, inside or outside of software.

The "paid customers using a house of cards" case in the audit is an exact instance of the cascade: a system that *appeared* to work (deugnieten-logic applied to product development) until the cascade hit paying customers.

---

## Source Quality Note

Practical experience-based (20 years, real audits) combined with labor data (Harvard study) and Naur's academic foundation. The fast-food/fitness analogies are clear and not reductive. The LLM-vs-compiler distinction is the most structurally important claim — it is not widely formalized in the discourse and is worth holding as a precise model. Confidence: 0.88 on structural claims; the specific Harvard study details (researcher names, firm count) should be independently verified before citation.
