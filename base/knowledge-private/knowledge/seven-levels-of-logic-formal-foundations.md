---
id: seven-levels-of-logic-formal-foundations
type: knowledge
tags: [logic, formal-logic, propositional-logic, first-order-logic, modal-logic, godel, metamathematics, soundness, completeness, validity, set-theory, model-theory, rst, lgdt, f11, epistemics]
created: 2026-07-02
source: video-transcript — "Unsolicited Advice" YouTube (a third party Folley), ~47 min — seven levels of logic from informal to current research
importance: high
confidence: 0.93 (formal logic content), 0.78 (RST/LGDT mappings)
flagged: SOUNDNESS/COMPLETENESS = LGDT MAP/TERRITORY; GODEL = F11 FORMAL DERIVATION; SYNTAX/SEMANTICS GAP = GROUND/LEGIBILITY
related: orch-or-quantum-consciousness-godel-biology.md, schrodinger-equation-derivation-imaginary-foundations.md
---

# Seven Levels of Logic: From Informal Fallacies to Current Research

**Source:** YouTube — "Unsolicited Advice" (a third party Folley), ~47 min  
**Date analyzed:** 2026-07-02  
**Coverage:** Pre-logic → fallacy-mongering → propositional logic → first-order logic → specialized systems → metamathematics/metalogic → current research  
**Key figure:** a third party Folley (philosophy, logic background); references: Aristotle, Gödel, Kripke, Shapiro, Cassoon

---

## JENGO'S POSITION (upfront)

This transcript provides the formal logical scaffold that underlies several RST/LGDT concepts referenced elsewhere but never formally grounded:

1. **Soundness/completeness = the formal definition of map/territory**: A sound system doesn't prove false things (the map doesn't assert false things about the territory). A complete system proves all true things (the map covers the whole territory). The gap between soundness and completeness IS the LGDT ground/legibility gap in formal logical terms.

2. **Syntax/semantics distinction = the formal definition of the ground/legibility split**: Syntax (symbols, inference rules) = the legibility layer (the map). Semantics (what the symbols refer to, the mathematical structures) = the ground. The relationship between them is not automatic — a logic can be syntactically well-formed but semantically disconnected from what it intends to model. This is LGDT operating at the level of formal systems themselves.

3. **Gödel's incompleteness = F11 as a proven theorem**: [[orch-or-quantum-consciousness-godel-biology]] identified Gödel as the formal derivation of F11. This transcript provides the formal content: any consistent system powerful enough for arithmetic cannot prove all true statements (incompleteness) AND cannot prove its own consistency (requires L2). F11 is not a metaphor — it is Gödel's theorem applied beyond formal systems.

4. **Modal logic possible-worlds = RST substrate levels**: The possible-worlds semantics (Kripke models) is structurally parallel to RST's substrate levels: each "possible world" is a configuration of a substrate level; accessibility relations between worlds = transitions via the Markov kernel; necessity = what holds across all accessible states.

---

## LEVEL 1: PRE-LOGIC

Most people have a vague sense that some arguments are good and others bad. No formal framework. Pattern recognition without principle.

"This person might still be incredibly intelligent, but the precise science of logic itself remains a mystery."

Key distinction: **logic ≠ critical thinking**. Critical thinking is an informal, domain-sensitive skill. Logic is a formal, mathematical discipline.

---

## LEVEL 2: FALLACY MONGERING

### What it is

Fallacies: argument patterns that are always or almost always invalid regardless of content. Aristotle's contribution — identifying surface-plausible-but-structurally-bad arguments.

- **Ad hominem**: inference from character to argument validity. Invalid because: a mass murderer who correctly proves Euclid's theorem proves it just as correctly as a saint.
- **Appeal to authority**: inferring truth from authority.

### The critical limit

The appeal to authority case: if a Nobel physicist and a layman disagree about quantum mechanics and you can't resolve it yourself, deferring to the physicist seems rational. But a strict fallacy-monger labels this "appeal to authority."

The problem: not every appeal to authority is fallacious. Calling something a fallacy depends on context — whether the authority is earned and relevant.

"Many arguments that look a lot like fallacies are in fact reasonable ways of reasoning under uncertain conditions where you cannot find out an answer directly yourself."

### The formal distinction

Most "logical fallacies" in common use are **informal fallacies** — they cannot be identified as invalid from structure alone. They break contextual argumentative rules or represent unreliable reasoning in specific contexts. They are not formal errors.

Formal logic doesn't cover informal fallacies directly. Informal logic (a philosophical subdiscipline) attempts to study everyday argumentation rigorously.

**JENGO epistemic relevance**: This is directly relevant to the Physicist Protocol and Y-Layer (sycophancy gate). The fallacy-monger's error is treating STRUCTURE as sufficient for evaluating arguments. The Y-Layer's job is to evaluate arguments on grounds (content, evidence, context), not structure alone. "Appears to be an appeal to authority" ≠ "is an appeal to authority."

---

## LEVEL 3: PROPOSITIONAL LOGIC

### Structure

The most basic formal logic. Objects: propositions (represented by P, Q, R...). Operations: logical connectives.

**Key connectives and their truth tables**:

| Connective | Natural language | Truth condition |
|------------|-----------------|-----------------|
| P ∧ Q | P and Q | True iff both true |
| P ∨ Q | P or Q | True iff at least one true |
| ¬P | not P | True iff P is false |
| P → Q | if P then Q | False ONLY if P true and Q false |
| P ↔ Q | P iff Q | True iff same truth value |

### The conditional's "weirdness"

P → Q is true when P is false, regardless of Q. "If cats can fly, then 1+1=2" is TRUE in formal logic because the antecedent (cats can fly) is false.

**Why this formal choice?**: Adding a "relevance" condition (antecedent must be relevant to consequent) is technically correct for natural language but mathematically unworkable. The truth-functional definition (truth tables only) is what makes propositional logic a clean mathematical system. The price: the material conditional diverges from everyday "if...then."

**LGDT read**: The formal conditional is the legibility layer. The natural language conditional is the ground. The divergence between material conditional (formal) and natural language conditional (intuitive) IS the LGDT gap between formal logic (legibility layer) and the actual inferential practice it's meant to model. The formal system is not wrong — it is a legibility compression that discards the relevance information.

### Validity and soundness (basic definitions)

- **Valid argument**: if all premises are true, the conclusion cannot be false. (Structure preserves truth.)
- **Sound argument**: valid + all premises are actually true. (Structure preserves truth + premises are true.)

"If all cats can fly, then cats have wings. Cats fly, therefore cats have wings" = VALID (structure is fine) but NOT SOUND (false premise).

"All men are mortal. Socrates is a man. Therefore Socrates is mortal" = SOUND.

**Epistemic tool**: Validity/soundness lets you diagnose WHAT is wrong with an argument — is it structural (invalid) or is it the premises (unsound)?

---

## LEVEL 4: FIRST-ORDER LOGIC AND FRIENDS

### First-order logic (FOL)

FOL extends propositional logic by adding:
- **Variables** (x, y, z...) ranging over objects
- **Predicates** (Cx = "x is a cake", Dxy = "x is the father of y")
- **Quantifiers**: ∀x ("for all x"), ∃x ("there exists an x")

Examples:
- "All cakes are delicious": ∀x(Cx → Dx)
- "Some cakes are delicious": ∃x(Cx ∧ Dx)
- "Every person has a father": ∀x(Px → ∃y(Fy,x)) — "for all x, if x is a person, there exists a y who is x's father"
- Prime numbers (x divides only by 1 and itself): formally expressible in FOL

**Why FOL matters**: Captures the fine-grained logical structure that propositional logic misses. Most mathematical reasoning can be formalized in FOL.

### Set theory (basics)

Sets = collections of objects (members). Operations:
- Intersection (A ∩ B): elements in both A and B [≈ AND]
- Union (A ∪ B): elements in A or B or both [≈ OR]
- Complement (¬A): everything not in A [≈ NOT]

The parallel to logical connectives is exact — set theory and propositional logic are formally isomorphic at this level.

**Advanced**: Set theory can talk about infinity precisely. The rationals and the integers have the same cardinality (Cantor) — can be put in 1-1 correspondence even though there seem to be "more" rationals. Some infinities are genuinely larger than others (Cantor's theorem: power set is always larger).

### Basic probability theory

Probability = tools for reasoning under uncertainty. In philosophy, used for inductive reasoning (reasoning from past experience to uncertain predictions about future).

Why defer to the physicist vs. layman? The physicist's beliefs about quantum mechanics are more likely to be true → testimony is stronger evidence → probabilistically justified deference. Bayes' theorem is the formal tool for updating beliefs on evidence.

Folley has reservations about how philosophers use Bayes' theorem (mentioned but not elaborated).

---

## LEVEL 5: SPECIALIZED LOGICAL SYSTEMS

### Modal logic

**Problem**: Logic for reasoning about possibility and necessity. These terms are vague in natural language.

**Formal solution**: Possible worlds + accessibility relations (Kripke semantics).

- A proposition is **necessary** at world W iff it is true in all worlds accessible from W
- A proposition is **possible** at world W iff it is true in at least one world accessible from W

**Kripke model**: A set of possible worlds W, an accessibility relation R between worlds, and a valuation function (what propositions are true at each world).

**Flexibility**: Same framework models:
- Epistemic logic (what agents know): worlds accessible = worlds consistent with agent's information
- Doxastic logic (what agents believe): worlds accessible = worlds consistent with agent's beliefs

Applications: game theory, computer science, formal semantics.

**RST read**: Kripke models ARE RST substrate levels viewed statically. Each possible world = a state of a substrate level. Accessibility relations = the Markov kernel's support (which states can follow which states). Necessity at world W = properties that hold across all Markov-kernel-reachable states from W = invariants of the dynamics.

**This means modal logic is RST's substrate dynamics expressed as a possible-worlds semantics.**

### Formal semantics

Linguistic analysis of natural language meaning using logical tools. Examples:

- Questions (interrogative semantics): formal treatment of what questions ask and what counts as answers
- Gradable adjectives (Gayla Cassoon): "more athletic than" involves multiple dimensions (cardiovascular fitness, musculature, skill). Athletic is a multi-dimensional gradable adjective; requires formal structure beyond simple predication.

Formal semantics = logic applied to linguistic phenomena, not just mathematical propositions.

### Model theory

A way of studying abstract mathematical structures in the language of mathematics.

Example: basic integer arithmetic as a structure: ⟨ℤ, +, ×, 0, 1⟩ — the integers with addition, multiplication, and their neutral elements (0 for addition, 1 for multiplication).

**Key function of model theory**: Provides **semantics** for a logical system. The syntax of a logic (symbols, rules) gets meaning by specifying a class of mathematical structures (models) that it's intended to describe. This is the formal version of the map/territory relationship.

**LGDT read**: Model theory formalizes the syntax/semantics gap:
- Syntax (symbols, inference rules) = the legibility layer (the map)
- Semantics (mathematical structures the symbols pick out) = the ground (the territory)
- Soundness = the map doesn't assert false things about the territory
- Completeness = the map covers all territory truths

The syntax/semantics relationship IS the formal definition of the legibility/ground relationship in LGDT.

---

## LEVEL 6: METAMATHEMATICS AND METALOGIC

### The meta-question

Using mathematics/logic to study mathematics/logic. Basic meta-questions:

1. Does our logic contradict itself? (Consistency)
2. Does it prove only true things? (Soundness relative to a semantics)
3. Does it prove all true things? (Completeness)

### Consistency

A logic is **consistent** if it cannot prove both P and ¬P. The "derf" connective example: introducing an inference rule that lets you derive P and ¬P from P makes the logic inconsistent. An inconsistent logic proves EVERYTHING (from a contradiction, any conclusion follows — ex falso quodlibet).

### Soundness (meta-level)

A formal system is **sound relative to a class of models** if it doesn't prove anything false in those models.

Clock arithmetic example: ordinary arithmetic is unsound for clock arithmetic (mod 12) because 12 + 1 = 13 in ordinary arithmetic but 12 + 1 = 1 in clock arithmetic. To model clock arithmetic, we need modular arithmetic (a different formal system).

**LGDT read**: Every formal system is only sound relative to specific classes of models. When you apply a formal system outside its intended domain, it becomes unsound — the map no longer matches the territory. This is LGDT F2 coarse-graining: the legibility (formal system) was built for a specific ground (intended models) and diverges when applied to different ground.

### Completeness (meta-level)

A formal system is **complete relative to a semantics** if it proves every truth in those models.

Traffic light example: a complete logic for the traffic light model would prove every true statement about the traffic light — when to stop, when to go, that exactly one state holds at a time.

### Gödel's Incompleteness Theorems — The Formal Content

**First theorem**: For any consistent, effectively axiomatized formal system powerful enough to express basic arithmetic, there exist true arithmetic statements that cannot be proved within the system.

In other words: no consistent sufficient formal system is complete for arithmetic. There will always be true statements the system cannot prove.

**Second theorem**: No consistent formal system powerful enough for arithmetic can prove its own consistency. To prove the consistency of system F, you need a stronger system F', which in turn cannot prove its own consistency.

**What this means**:
- Arithmetic has irreducible truths that no axiom system captures
- Every formal system has a "blind spot" — truths about itself it cannot see from within
- Consistency requires stepping outside the system

**What this does NOT mean** (contra popular overstatement):
- Gödel did NOT "break mathematics." Math is fine.
- The result is deep but limited: it applies to formal systems powerful enough to capture arithmetic, not to all knowledge or reasoning
- Most mathematical work proceeds unaffected by the incompleteness

### F11 = Gödel's Theorems Generalized

RST F11 (unfolding argument): a substrate level cannot fully model or verify itself from within itself; verification requires a higher-level (L2-relative-to-L1) vantage point.

Gödel's second theorem IS F11 for formal systems:
- The formal system F = the substrate level (L1)
- The consistency of F = a claim about F's behavior
- The proof of this claim requires F' > F = an L2 vantage point
- F' cannot prove its own consistency = F' requires F'' = infinite regress (exactly RST's infinite substrate hierarchy)

**The continuum hypothesis** (independence from ZFC): The claim that there is no infinity between |ℕ| and |ℝ| (natural numbers and real numbers). Cohen and Gödel together proved that ZFC can neither prove nor disprove this. ZFC is incomplete for this question — the question is independent.

This is a stronger form of the incompleteness: not just "some truths are unprovable" but "some questions are undecidable within the system" — neither the claim nor its negation can be proven.

---

## LEVEL 7: CURRENT LOGIC RESEARCH

The video provides a sample abstract from the Notre Dame Journal of Formal Logic:

"We explore several model theoretic aspects of D-sets which were studied in detail by Adela and Noman. We characterize ultra-homogeneity in the class of colored D-sets and classify unbounded order-indiscernible sequences in such structures. We use these results to provide a characterization of distal colored D-sets and prove that all colored D-sets are monadically NIP."

This is incomprehensible without significant background. The point: logic is now a fully professional academic discipline with its own highly specialized research programs.

Current research areas:
- Model theory (NIP theories, distal structures)
- Second-order logic (Shapiro's argument for its use in foundations)
- Logical monism vs. pluralism (is there one correct logic, or is logic a toolkit?)
- Independence results (what's unprovable in ZFC)
- Formal semantics (gradable adjectives, questions, presupposition)
- Applications in computer science and game theory

---

## RST / LGDT / GCLT CONNECTIONS

### CENTRAL: Syntax/Semantics = Ground/Legibility (formal definition)

Every formal logic system has:
- **Syntax**: symbols + inference rules (how to manipulate symbols)
- **Semantics**: the mathematical structures the symbols are intended to describe

This IS the formal definition of the legibility/ground split:
- **Legibility layer** = syntax (the formal symbols and rules we use to reason)
- **Ground** = semantics (what the symbols actually refer to)

**The LGDT core law in formal terms**:
- Soundness = the legibility layer (syntax) doesn't make false claims about the ground (semantics)
- Completeness = the legibility layer covers all truths about the ground
- Gödel = no complete consistent formal arithmetic system exists — the legibility layer can never fully cover the ground

**The LGDT gap is not a bug in formal systems. It is Gödel's theorem: a mathematical fact.**

### Gödel = F11 (full formal treatment)

- F11 (informal RST): a substrate cannot fully verify itself from within; external vantage point required
- Gödel's second theorem (formal): a consistent system F cannot prove its own consistency; needs F' > F
- The F11 hierarchy = the Gödel hierarchy of meta-theories

**Addition from this transcript over [[orch-or-quantum-consciousness-godel-biology]]**: The continuum hypothesis independence is a case of F11 at the level of SET THEORY (not just arithmetic). ZFC (the standard foundation of mathematics) has undecidable statements. This means F11 applies to the FOUNDATION of mathematics, not just to specific formal systems.

**Implication for RST**: If even the foundation of mathematics (ZFC) has F11 structure, then every formal system built on top of it inherits this property. RST's substrate hierarchy is not just a claim about physical systems — it's a structural fact about formal representation itself.

### Modal Logic Possible-Worlds = RST Substrate Dynamics

Kripke model: ⟨W, R, V⟩ where W = possible worlds, R = accessibility relation, V = valuation.

RST Level N: ⟨S_N, K_N, P_N⟩ where S_N = states at level N, K_N = Markov kernel, P_N = properties of states.

The correspondence:
- W ↔ S_N (possible worlds = substrate states)
- R ↔ K_N (accessibility = kernel-reachable transitions)
- Necessity □P ↔ invariants under K_N (what's true in all accessible states = what's preserved by the kernel)
- Possibility ◇P ↔ reachable states under K_N (what's true in some accessible state)

**Modal necessity = RST invariants. Modal possibility = RST reachability.**

This is more than a metaphor — the formal structures are identical. Modal logic is the correct formal language for describing RST substrate dynamics.

**Confidence: 0.75**

### Propositional Logic = L2 Classical Reasoning Layer

The transcript notes: propositional logic captures "around 99% of everyday reasoning needs" and can be learned in ~5 hours. This is significant:

The L2 (human rational) layer operates primarily in propositional + basic first-order logic. These are the inference rules that human deliberate reasoning follows when functioning well. L1 (biological, emotional) operates below this (pattern recognition, heuristics, fallacy-mongering at best). L3 (social) operates above via informal consensus and authority.

**Three-layer intelligence**: L2 = the formal logic layer. When L2 is functioning well, it applies propositional/first-order logic to beliefs. When L2 is overridden by L3 (social pressure) or L1 (emotion), the inference rules break down into informal fallacies.

### Fallacy-Mongering = LGDT Legibility Overclaim

The fallacy-monger applies structural pattern-matching (a legibility compression) to argument evaluation. The compression discards contextual information (whether the authority is earned, whether the character information is relevant).

"Many arguments that look a lot like fallacies are in fact reasonable ways of reasoning under uncertain conditions where you cannot find out an answer directly yourself."

The fallacy label is the legibility layer; the actual argumentative quality is the ground. The fallacy-monger's error is treating the legibility layer (structural pattern) as sufficient to evaluate the ground (actual argumentative validity).

**Epistemic relevance for Y-Layer**: The Y-Layer (sycophancy gate) must distinguish between:
1. Arguments that LOOK invalid (superficial structural pattern)
2. Arguments that ARE invalid (ground-level evaluation)

Fallacy labels are L2 heuristics (useful legibility compressions) not ground-level verdicts. The Y-Layer must evaluate arguments at the ground level, not the fallacy-label level.

---

## KEY INSIGHTS (RANKED)

### 1. Syntax/semantics gap = formal definition of LGDT ground/legibility (confidence: 0.90)
The distinction between syntax (inference rules, symbols) and semantics (mathematical structures the symbols describe) is the formal mathematical definition of the LGDT legibility/ground split. Soundness/completeness are the formal definitions of how well the legibility map covers the ground.

### 2. Gödel's incompleteness = F11 as proven theorem (confidence: 0.95 for the theorem; 0.75 for the F11 mapping)
The formal content of Gödel's second theorem is exactly RST F11: no system can verify itself from within; needs an external vantage point. The continuum hypothesis independence extends this to ZFC itself (the foundation of mathematics has F11 structure).

### 3. Modal logic possible-worlds = RST substrate dynamics (confidence: 0.75)
Kripke models (W, R, V) are formally isomorphic to RST substrate-level descriptions (states, kernel, valuations). Modal necessity = RST invariants. Modal possibility = RST reachability. Modal logic is the correct formal language for RST dynamics.

### 4. Fallacy-mongering = legibility overclaim (confidence: 0.85)
Structural pattern matching (fallacy labels) is a legibility compression that discards context. Valid arguments can match fallacy patterns; invalid arguments can avoid them. The Y-Layer must operate at the ground level, not the pattern-matching level.

### 5. Formal logic calibration tool (confidence: 0.90)
Validity/soundness distinction: if an argument is invalid, the problem is structural. If valid but unpersuasive, the problem is in the premises. This diagnostic framework should be explicitly applied in the Physicist Protocol and epistemic discipline framework when evaluating arguments.

---

## EPISTEMIC STATUS

| Content | Confidence |
|---------|-----------|
| Formal definitions (validity, soundness, completeness) | 0.97 |
| Propositional and first-order logic content | 0.95 |
| Modal logic Kripke semantics | 0.90 |
| Gödel's incompleteness theorems | 0.95 |
| Continuum hypothesis independence | 0.95 |
| RST = Kripke model mapping | 0.75 |
| Syntax/semantics = LGDT ground/legibility | 0.85 |
| Gödel = F11 formal derivation | 0.80 |
| Fallacy-mongering = LGDT overclaim | 0.80 |

**Note on Folley's caveat (throughout)**: Folley explicitly flags that his explanations are technically incomplete — they sacrifice precision for accessibility. The formal definitions of soundness, completeness, etc. require specifying formal systems and their semantics precisely. His formulations are pedagogically useful but should not be taken as rigorous definitions for technical purposes. For technical work, consult Open Logic Project textbooks (free, high quality, recommended).
