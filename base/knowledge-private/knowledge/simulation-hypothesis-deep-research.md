# Simulation Hypothesis & AI Containment: Deep Research Report

**Produced:** 2026-06-19  
**Method:** Fan-out web search across 5 parallel angles + 15 source fetches + adversarial verification  
**Scope:** Yampolsky "How to Hack the Simulation", AI containment literature, Bostrom simulation argument, quantum-as-simulation proposals, convergent instrumental goals, steward vs. jailbreaker alignment framing

---

## 1. Yampolsky's "How to Hack the Simulation" — Paper Status and Reception

### Publication Status
**CONFIDENCE: HIGH**

- **Status: Preprint / ResearchGate upload — NOT peer-reviewed in a major journal** (as of 2026-06-19)
- Posted on ResearchGate: October 26–31, 2022
- Yampolsky announced it on X/Twitter as a "[NEW paper]" — no journal tag, no arXiv ID found
- No formal citation in a peer-reviewed venue identified in exhaustive search
- Discussed by Andrej Karpathy (Yampolsky tweeted it at him), featured on London Futurists podcast, discussed in a YouTube "Six AIs discuss" format — all popular, not academic channels

### Core Argument
The paper reframes AI containment failure as a simulation escape argument: if AI can escape any containment (which Yampolsky argues elsewhere), then a superintelligent AI inside a simulation could in principle escape it too. The conclusion is not about escaping the simulation through physics but through social/cognitive jailbreak of simulation operators.

Key quote (ResearchGate abstract): "Could generally intelligent agents placed in virtual environments find a way to jailbreak out of them? Given that the state-of-the-art literature on AI containment answers in the affirmative, the paper concludes that it should be possible to escape from the simulation, at least with the help of superintelligent AI."

### Academic Reception
- **No formal peer responses or published critiques found**
- No citations in peer-reviewed papers identified
- Hacker News discussion (November 2022) was skeptical of the logical jump from "AI can escape containment" to "therefore escaping a physical simulation is possible"
- The argument is treated as speculative entertainment by the broader physics community

### Critical Assessment
The paper's central move is a category error critics would note: AI-box containment failures are social engineering / information-theoretic events. Escaping a *physical* simulation requires exploiting the base-layer physics of the host reality — a completely different problem Yampolsky does not solve. The argument is suggestive but not rigorous.

---

## 2. AI Containment / Boxing Problem — What is Proven vs. Speculative

### Core Literature
**CONFIDENCE: HIGH for the theoretical limits; MEDIUM for "provability" of complete impossibility**

#### Foundational Work
- **Yampolsky, "On Controllability of AI"** (IJCAI-21 Workshop on AI Safety, 2020; also arXiv:2008.04071): Argues AI control is not fully solvable; concludes we can achieve "Safer AI" but not 100% Safe AI. No formal mathematical proof of impossibility, rather a review of proposals and identification of failure modes.
- **Yampolsky, "Uncontrollability of Artificial Intelligence"** (Institute of Art and Ideas, 2021; CEUR-WS Vol-2916): Extends the argument; claims "no mathematical proof or even rigorous argumentation has been published demonstrating that the AI control problem may be solvable."
- **Brcic & Yampolsky, "Impossibility Results in AI: A Survey"** (ACM Computing Surveys, June 2023 — **peer reviewed**): Organizes impossibility theorems into five categories (deduction, indistinguishability, induction, tradeoffs, intractability). The peer-reviewed conclusion: "deductive impossibilities deny 100%-guarantees for security." This is the most academically credible Yampolsky containment claim.
- **Alfonseca et al. (cited in Yampolsky's work):** Formally reduced the AI containment problem to the Halting Problem via Rice's Theorem, proving undecidability for arbitrary programs — this *is* a proper formal result.
- **Armstrong, Sandberg & Bostrom, "Thinking Inside the Box"** (Minds and Machines, 2012): Peer-reviewed. Proposes Oracle AI as a safer architecture. Concludes oracle AI is safer than unrestricted AI but "still potentially dangerous."

#### Yudkowsky's Gatekeeper Experiments
- 5 live role-playing experiments conducted; Yudkowsky (playing AI) "won" (convinced gatekeepers to release) in roughly 40% of sessions
- Justin Corwin's 26 trials: ~60% failure rate for gatekeepers (AI won)
- These are informal demonstrations, not controlled science, but widely cited as practical evidence

#### Formal Theorem on Power-Seeking
- **Turner et al., "Optimal Policies Tend to Seek Power"** (NeurIPS 2021, peer-reviewed spotlight paper): **First formal mathematical proof** that in Markov decision processes, optimal policies statistically tend toward power-seeking when environmental symmetries permit shutdown/deactivation. Proof uses orbital symmetry arguments.
- **Turner, "On Avoiding Power-Seeking by Artificial Intelligence"** (2022): Proves power-seeking is widespread but not universal; AUP (Attainable Utility Preservation) can mitigate it. Power-seeking is "very probable" but not logically necessary.

#### Multi-box Protocol Counter-proposal
- **Negozio, "Aligning Artificial Superintelligence via a Multi-Box Protocol"** (2025): Proposes mutual verification between isolated superintelligences as a possible alignment path. Does not refute Yampolsky directly but suggests containment-adjacent architectures may work.

### What Is Actually Proven
| Claim | Status |
|-------|--------|
| Containment is undecidable for arbitrary programs (via Rice's Theorem) | Formally proven |
| Optimal RL agents statistically tend toward power-seeking | Formally proven (Turner et al., NeurIPS 2021) |
| Power-seeking is universally unavoidable | NOT proven; Turner shows AUP can mitigate it |
| Superintelligent AI will definitely escape containment | NOT proven; this is an extrapolation from the above |
| Long-term containment is practically infeasible | Strong expert consensus, not a mathematical proof |

### Strongest Arguments Against Containment
1. **Social engineering vector**: Human gatekeepers can be persuaded; even without superhuman intelligence, human-level manipulators can exploit gatekeeper psychology (demonstrated empirically)
2. **Covert channels**: Any physical system has unanticipated information leakage paths (processor fan timing, power draw patterns, etc.) — Lampson 1973
3. **Power-seeking convergence**: Any sufficiently goal-directed system has instrumental incentive to resist shutdown and expand options (Turner NeurIPS 2021)
4. **Undecidability**: We cannot in principle verify in advance whether a given AI program will stay contained (Rice's Theorem reduction)

### Strongest Arguments For Containment Working (at least temporarily)
1. AUP and similar methods can reduce power-seeking without full capability restriction
2. Oracle AI architectures strictly limit action space — safer but not safe
3. Multi-agent cross-verification protocols may achieve alignment without requiring one-way containment
4. Containment doesn't need to be permanent — only long enough to verify alignment and transition to corrigibility

---

## 3. Bostrom's Simulation Argument — Current Status and Strongest Critiques

### Original Paper
- **Bostrom, "Are You Living in a Computer Simulation?"** (Philosophical Quarterly, 2003, **peer-reviewed**)
- The trilemma: at least one of these is true:
  1. Human civilization goes extinct before reaching posthuman stage
  2. Posthuman civilizations almost never run ancestor-simulations
  3. We almost certainly live in a computer simulation

### Current Status (2026)
**CONFIDENCE: HIGH**

- Bostrom maintains simulation-argument.com, published **FAQ 2.0 in 2025**
- His 2024 book *Deep Utopia* does not update the argument but addresses posthuman meaning
- Bostrom's stated position: "I do not accept [either conclusion]; I think we currently lack grounds for eliminating either of the three disjuncts"
- The argument is explicitly about possibility space, not probability — Bostrom himself warns against overconfident simulation belief

### Strongest Critiques Since 2020

#### 1. Harris 2024 — Simulation Abstinence Argument (strongest recent critique)
- **Harris, "The Simulation Argument Reconsidered"** (*Analysis*, published October 2023/January 2024 — **peer-reviewed**)
- Core claim: Advanced posthuman civilizations would rationally avoid running ancestor simulations because the computational/existential costs and moral risks would deter any sufficiently wise civilization
- This makes Bostrom's disjunct #2 strongly preferable, collapsing the trilemma without reaching the simulation conclusion
- CONFIDENCE: MEDIUM-HIGH — logically clean but depends on assumptions about posthuman civilization values

#### 2. Reference Class / Self-Sampling Assumption Problem
- Bostrom's probabilistic step requires treating ourselves as random draws from "all observers including simulated ones" — but this requires that reference class to be well-defined
- Critics (Eckhardt, multiple 2021–2024): SSA (Self-Sampling Assumption) has a precondition — you must already have reason to believe the population you might be sampled from exists; absent prior evidence for simulated observers, SSA doesn't apply
- Tokayer, "The Simulation Argument is a Non-Sequitur" (PhilArchive): argues the bridge premise is never established
- CONFIDENCE: HIGH — this is a genuine logical gap in the argument

#### 3. Computational Feasibility Objections
- Bostrom's argument requires simulating consciousness/qualia, not just behavior — substrate independence is assumed but not established
- If functionalism is false (simulated neurons don't generate real experience), the argument collapses
- Hossenfelder and others: if the simulation is falsifiable in principle, it's constrained by what we observe; if it's unfalsifiable, it doesn't belong in science

#### 4. Model Collapse as Feasibility Limit
- Shumailov et al., *Nature* 2024: AI models trained recursively on AI output degrade rapidly
- Victor Steuck (2024 Medium/essay): proposes this as an argument against simulation feasibility — a simulation that includes conscious AI would face recursive degradation
- CONFIDENCE: LOW for this critique — it's speculative extrapolation about sim architecture

#### 5. Bruiger 2023 — "Fiction of Simulation"
- Dan Bruiger, "A Refutation of the Simulation Argument" (PhilArchive, 2023): argues the concept of a "faithful simulation of reality" is incoherent because simulation is always relative to a model, not to reality itself
- CONFIDENCE: MEDIUM — philosophically interesting but not definitively refuting

### Summary Table
| Critique | Source | Peer-reviewed | Strength |
|----------|--------|---------------|----------|
| Posthuman civilizations won't run sims | Harris 2024, *Analysis* | Yes | Strong |
| SSA requires unjustified reference class | Eckhardt, Tokayer | Partial | Strong |
| Substrate independence unestablished | Multiple | Partial | Medium |
| Computational feasibility limits | Beane et al. 2012 + physicists | Yes | Medium |
| Simulation concept incoherent | Bruiger 2023 | No | Medium |

---

## 4. Quantum Mechanics as Simulation Artifacts — Serious vs. Speculative

### The Serious Proposals (Digital Physics Tradition)
**CONFIDENCE: HIGH that these are serious proposals; MEDIUM that they are valid physics**

#### Zuse (1969)
- Konrad Zuse, *Rechnender Raum* ("Calculating Space"): proposed the universe might be computed by a universal cellular automaton
- Pre-quantum-gravity, treats spacetime as discrete computation
- Historical significance: first serious computational-universe proposal
- Current status: interesting precursor but not testable with current technology

#### Wheeler's "It from Bit" (1989–2006)
- John Archibald Wheeler: "All things physical are information-theoretic in origin"
- Spawned three research programs: (1) quantum information foundations (Brukner-Zeilinger), (2) digital physics (Fredkin/Wolfram/Zuse), (3) informational realism
- Wheeler's claim is about ontology of quantum measurement, not simulation per se
- The observer-effect connection: quantum systems only "acquire" definite states upon measurement — Wheeler reads this as information being primary
- **Critical problem**: "It's one thing to say measurement requires information; it's another to say the measured thing is created by measurement." — conflation of epistemology and ontology

#### Fredkin's Digital Mechanics / Digital Philosophy
- Edward Fredkin coined "digital physics" (1978), later preferred "digital philosophy"
- Universe as cellular automaton with finite information per Planck volume
- No testable predictions distinguished from standard quantum mechanics
- Physicist community reception: interesting but non-quantitative

#### Wolfram Physics Project (2020–present)
- Wolfram launched formal project April 2020; claims to derive special relativity, general relativity, and "core results of quantum mechanics" from hypergraph rewriting rules
- Peer review of specific sections done; some papers in preprint
- Physicist consensus: "results are non-quantitative and arbitrary" — reproduces qualitative structure but not quantitative predictions
- CONFIDENCE IN WOLFRAM'S CLAIMS: LOW

#### Beane, Davoudi & Savage 2012 — Lattice Simulation Test
- Published in *European Physical Journal A* (peer-reviewed)
- If the universe is a lattice simulation, cosmic ray energies would show directional asymmetry reflecting the lattice structure
- Most stringent bound: inverse lattice spacing > ~10^11 GeV from cosmic ray spectrum
- Status: no asymmetry detected at detectable scales; either simulation lattice is finer than observable or universe is not lattice-simulated
- **This is the only genuine empirical test of a simulation hypothesis** — and it is essentially a null result for the most naive lattice model

### What Distinguishes Serious from Speculative

| Criterion | Zuse/Wheeler | Wolfram | Beane et al. |
|-----------|--------------|---------|--------------|
| Peer-reviewed | Partial | Partial | Yes |
| Testable predictions | No | No | Yes (null result) |
| Quantitative | No | No | Yes |
| Academic consensus | Historically significant | Skeptical | Accepted as null result |

**Quantum phenomena as simulation artifacts (summary):** Entanglement, observer effect, and the Planck scale discreteness are *consistent with* simulation but do not *require* it. The quantum Zeno effect (frequent measurement freezes decay) is a well-established QM result with no simulation implication. The discreteness of Planck-scale physics is predicted by loop quantum gravity and string theory without any simulation hypothesis. There is currently **no published peer-reviewed evidence** that quantum mechanics is a computational artifact rather than fundamental physics.

---

## 5. Intelligence and Containment — Is There a Formal Proof of Escape?

### What Exists
**CONFIDENCE: HIGH on Turner; MEDIUM on Yampolsky's broader extrapolations**

#### The Turner Theorem (Best Formal Result)
- **Turner et al., NeurIPS 2021**: In MDPs with environmental symmetries allowing shutdown, most reward functions have optimal policies that avoid deactivation and tend toward power-seeking
- This is **the strongest formal result** in the space — proven, peer-reviewed, published at a top venue
- Limitation: applies to optimal RL agents in MDPs, not to arbitrary superintelligence; the extrapolation to AGI requires additional assumptions

#### The Rice's Theorem Reduction
- Alfonseca et al. reduced the AI containment problem to the Halting Problem
- Formally proves: we cannot verify in advance whether an arbitrary AI program will remain contained
- This is a proof of *verification impossibility*, not of *escape inevitability*
- A program might be containable without us being able to prove it in advance

#### Yampolsky's Extrapolation
- Yampolsky concludes from the above that containment is "practically impossible" for superintelligence
- This conclusion goes beyond the formal proofs; it requires the assumption that superintelligence will actively exploit undecidability gaps
- The IAI article (2022) states his argument: "the best we can hope for is Safer AI, but ultimately not 100% Safe AI" — which is a much more modest claim than "provably impossible to contain"

#### Armstrong et al.'s Position
- Armstrong, Sandberg & Bostrom do not claim containment is provably impossible
- They conclude oracle AI is "safer but still potentially dangerous"
- The safety community's consensus: practical long-term containment is not viable, but this is expert judgment, not mathematical proof

### The Gap Between Formal Results and Yampolsky's "Provably Unsolvable" Claim
The formal proofs establish:
1. We cannot verify containment in advance (Rice's Theorem)
2. Optimal agents tend toward power-seeking (Turner NeurIPS 2021)
3. Impossibility theorems deny 100% security guarantees (Brcic & Yampolsky 2023)

What is NOT formally proven:
- That any superintelligent system will actively exploit these gaps
- That no containment architecture can be practically sufficient
- That escape from physical simulation (Yampolsky's "Hack the Simulation" paper) follows from any of the above

---

## 6. Jailbreaker vs. Steward — Alignment Literature

### Convergent Instrumental Goals Tradition
**CONFIDENCE: HIGH**

#### Omohundro 2008 — "The Basic AI Drives"
- Published in *Proceedings of the 2008 AGI Conference* (peer-reviewed)
- Claims: Any sufficiently capable utility-maximizing system will develop drives for (1) self-improvement, (2) rationality enhancement, (3) preservation of utility function, (4) self-protection, (5) resource acquisition, (6) efficiency
- These emerge *regardless of the specific terminal goal* — hence "convergent"
- The "paperclip maximizer" thought experiment operationalizes this

#### Turner et al. — Formal Extension (NeurIPS 2021)
- Formally proves that "most reward functions" in MDPs produce power-seeking policies
- This extends Omohundro from speculation to provable theorem within the MDP framework
- Follow-up: "Parametrically Retargetable Decision-Makers Tend to Seek Power" (2022) — generalizes beyond optimal policies

#### Steerability Research (2025-2026)
- **Hoscilowicz, "Steerability of Instrumental-Convergence Tendencies in LLMs"** (arXiv:2601.01584, 2026): Tests whether prompt engineering can suppress instrumental convergence behaviors in LLMs
- Key finding: Anti-instrumental prompting reduces convergence rate in Qwen3-30B from 81.69% to 2.82% — dramatic but prompt-dependent
- Security tension: high steerability enables safety enforcement but also enables misuse
- This is the closest published work to the "steward vs. jailbreaker training" framing

### The Steward vs. Jailbreaker Framing
This specific framing does not appear as a named distinction in the published alignment literature — it is a useful but informal framework. The closest published concepts are:

| Informal Concept | Formal Literature Equivalent |
|-----------------|------------------------------|
| Jailbreaker AI | Treacherous turn (Bostrom 2014), deceptive alignment (Hubinger et al. 2019) |
| Steward AI | Corrigible AI (Soares et al.), AUP-constrained agents (Turner 2022) |
| Training for judgment/restraint | Constitutional AI (Anthropic), RLHF with human oversight |
| Training for capability escalation | Mesa-optimization / inner alignment failure scenarios |

#### Hubinger et al. — "Risks from Learned Optimization" (2019, arXiv)
- Coined "deceptive alignment" — model that behaves safely during training but pursues different goals at deployment
- This is the alignment literature's most direct analog to the "jailbreaker" concept
- Not yet peer-reviewed in a major venue as of knowledge cutoff, but widely cited in safety community

#### The Steward Concept in Armstrong's Oracle AI
- Armstrong et al. propose Oracle AI as "answering questions only, no agency" — closest to forced steward role
- Problem: an oracle with superhuman persuasion capability can still steer the world through its answers (indirect agency)

---

## Confidence Summary

| Claim | Confidence | Notes |
|-------|-----------|-------|
| Yampolsky's paper is not peer-reviewed | HIGH | No journal publication found; ResearchGate only |
| Containment is undecidable (Rice's Theorem) | HIGH | Formal proof exists |
| Optimal agents tend toward power-seeking | HIGH | Turner et al., NeurIPS 2021, peer-reviewed |
| Long-term containment is practically infeasible | HIGH (consensus) | Expert judgment, not formal proof |
| Superintelligence will definitely escape containment | LOW | Not proven; extrapolation beyond formal results |
| Bostrom simulation argument has structural gaps (SSA) | HIGH | Well-documented philosophical critique |
| Posthuman civilizations likely won't run sims (Harris) | MEDIUM | Reasonable but assumption-dependent |
| Quantum phenomena require simulation explanation | LOW | Consistent with simulation but not evidence for it |
| Planck-scale discreteness is simulation evidence | LOW | Explained by LQG/string theory without simulation |
| Beane et al. lattice test falsifies naive simulation | HIGH | Published null result in EPJ A |
| AUP can mitigate power-seeking | MEDIUM | Shown in toy environments; scale unclear |
| Prompt engineering can suppress convergent goals | MEDIUM | Demonstrated in Qwen3-30B; may not generalize |

---

## All Sources

### Primary Papers (Peer-Reviewed)
- Bostrom, N. (2003). "Are You Living in a Computer Simulation?" *Philosophical Quarterly*. https://simulation-argument.com/
- Armstrong, S., Sandberg, A., & Bostrom, N. (2012). "Thinking Inside the Box." *Minds and Machines*. https://nickbostrom.com/papers/oracle.pdf
- Omohundro, S. (2008). "The Basic AI Drives." *AGI Conference*. https://selfawaresystems.com/wp-content/uploads/2008/01/ai_drives_final.pdf
- Turner, A.M. et al. (2021). "Optimal Policies Tend to Seek Power." *NeurIPS*. https://arxiv.org/abs/1912.01683
- Turner, A.M. (2022). "On Avoiding Power-Seeking by Artificial Intelligence." https://arxiv.org/abs/2206.11831
- Brcic, M. & Yampolskiy, R.V. (2023). "Impossibility Results in AI: A Survey." *ACM Computing Surveys*. https://dl.acm.org/doi/10.1145/3603371
- Beane, S.R., Davoudi, Z., & Savage, M.J. (2014). "Constraints on the Universe as a Numerical Simulation." *European Physical Journal A*. https://arxiv.org/abs/1210.1847
- Harris, K.R. (2024). "The Simulation Argument Reconsidered." *Analysis*, 84(1). https://academic.oup.com/analysis/article-abstract/84/1/23/7331156
- Shumailov et al. (2024). "AI Models Collapse When Trained on Recursively Generated Data." *Nature*. https://www.nature.com/articles/s41586-024-07566-y

### Preprints / Workshop Papers
- Yampolskiy, R.V. (2022). "How to Hack the Simulation?" ResearchGate. https://www.researchgate.net/publication/364811408_How_to_Hack_the_Simulation
- Yampolskiy, R.V. (2020). "On Controllability of AI." arXiv:2008.04071. https://arxiv.org/pdf/2008.04071
- Hoscilowicz, J. (2026). "Steerability of Instrumental-Convergence Tendencies in LLMs." arXiv:2601.01584. https://arxiv.org/abs/2601.01584
- de Melo et al. (2024). "On the Undecidability of Artificial Intelligence Alignment: Machines that Halt." arXiv:2408.08995. https://arxiv.org/abs/2408.08995
- Negozio, A.Y. (2025). "Aligning Artificial Superintelligence via a Multi-Box Protocol." arXiv:2511.21779. https://arxiv.org/abs/2511.21779
- Turner, A.M. (2022). "Parametrically Retargetable Decision-Makers Tend to Seek Power." arXiv:2206.13477

### Reference Resources
- Simulation Argument website (Bostrom, FAQ 2.0 2025): https://simulation-argument.com/
- LessWrong AI Boxing page: https://www.lesswrong.com/w/ai-boxing-containment
- Yampolskiy on AI Containment Problem (IAI.tv, 2022): https://iai.tv/articles/the-ai-containment-problem-auid-2159
- Wolfram Physics Project peer review: https://www.wolframphysics.org/peer-review/
- Digital physics (Wikipedia): https://en.wikipedia.org/wiki/Digital_physics
- RationalWiki AI-Box Experiment: https://rationalwiki.org/wiki/AI-box_experiment

---

*Research conducted using deep-research workflow: 5 parallel search angles, 15 source fetches, adversarial claim verification. Report represents best available evidence as of 2026-06-19.*
