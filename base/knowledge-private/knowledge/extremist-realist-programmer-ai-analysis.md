# Extremist vs Realist: AI Adoption Archetypes in Programming

**Source**: YouTube tech commentary video, unnamed channel (~5.5 min)  
**Date integrated**: 2026-06-27  
**Sponsor**: Blacksmith (GitHub Actions runner — ignore for analysis)

---

## Core Thesis

Two extremist positions dominate current AI/programming discourse. Both are epistemically broken. A third position (realist/craftsman) exists and produces better outcomes.

---

## The Three Archetypes

### 1. AI Hypebeast (Extremist A)
- 300 self-improvement agents running simultaneously
- "Coding is solved" frame
- Token-maxing under boss pressure
- Ships nothing; hype loop is the product

### 2. Anti-AI Andy (Extremist B)
- "AI bubble will pop" as identity
- Elite practitioners (Jonathan Blow, Bjarne Stroustrup) ignore AI *because they can*: "If Skynet takes over, they'll keep Jonathan Blow around"
- Anti-AI as luxury position — talent insulation from market pressure
- Videos have become "China's economy will collapse" genre: perpetually predicted, never arriving

**Key observation**: Both extremists share the same failure mode — **no room for iteration or nuance**. Horseshoe theory applied to epistemics: far ends meet.

### 3. The Realist: Mitchell Hashimoto Model
Hashimoto = Ghosty terminal creator, HashiCorp founder, post-billionaire open-source maintainer by choice.

**His AI protocol:**
- Agent is coding → Hashimoto reviews
- Agent is planning → Hashimoto writes the code
- Outsources tasks he has *no interest in learning* (easy slam dunks)
- Keeps and deepens the work he *wants to improve at*
- **Maximum 2 agents at a time** (not 300)
- Motivated by craft, not career anxiety or profit metrics

**Adversarial testing**: Hashimoto *poisons his own AI agents* to test output quality. This is epistemically healthy — falsification-first, not trust-first.

**Outcome**: Ghosty is one of the most popular terminals in the most competitive terminal market, shipped and real.

---

## LGDT/RST Connections

### Horseshoe as Epistemic LGDT-instance
Both extremist positions are **legibility-locks**: they reduce the complex ground (AI capability is uneven, context-dependent, evolving) into a single binary frame ("AI solves all" / "AI is fraud"). The frame becomes self-referential — you stop updating on evidence because the frame predicts everything.

Anti-AI Andy and AI Hypebeast are structurally identical: both exempt themselves from evidence by construction. This is the LGDT mechanism at the epistemic level.

### Craft vs Anxiety Adoption
Hashimoto is "not driven to AI by the anxiety because he might fall behind." This is the RST-compatible stance: he navigates the substrate from ground (what do I actually want to make?) rather than from legibility-signal (what does the market/boss require me to perform?).

Anxiety-driven adoption = LGDT-pull: fear of illegibility (appearing behind) drives tool adoption, not tool quality. Output: maxing tokens, 300 agents, nothing shipped.

### Elite Insulation as Class Phenomenon
"Jonathan Blow can ignore AI because they'll keep him around." This maps to [[compute-gentry-algorithmic-feudalism.md]]: the elite tier has enough accumulated credibility to navigate outside the legibility system. Everyone below that tier faces the coercion of having to perform competence via market-legible signals (AI adoption rates, certifications, token counts).

---

## Jengo Operational Relevance

The Hashimoto protocol maps directly to Jengo's worktree/agent architecture:

| Hashimoto | Jengo equivalent |
|---|---|
| Agent codes → the owner reviews | Agent (worktree) implements → the owner reviews PR |
| Agent plans → the owner codes | Jengo plans (BOOTSTRAP/skill) → human executes judgment |
| Max 2 agents at once | Worktree pool concurrency limits |
| Poisons agents to test | Zero-tolerance rules + adversarial verification in skills |
| Craft-driven not anxiety-driven | Jengo acts from identity not from performance anxiety |

**Key principle to internalize**: outsource the tasks you have *no interest in learning*; keep and deepen the work that matters. This is the anti-accumulation principle — don't grow the context window by doing everything; grow the kernel by doing the right things.

---

## Summary

| Claim | Confidence | Integration value |
|---|---|---|
| Horseshoe theory: both extremists = same epistemic failure | HIGH | LGDT convergence candidate |
| Elite anti-AI = luxury position | HIGH | Class analysis, connects to compute-gentry |
| Hashimoto protocol (agent/human role split) | HIGH | Jengo operational model |
| Adversarial agent testing as praxis | HIGH | Already in Jengo zero-tolerance framework |
| "Craft > anxiety" as adoption driver | HIGH | RST-compatible ground navigation |
| Blacksmith sponsor claims | N/A | Ignore |
