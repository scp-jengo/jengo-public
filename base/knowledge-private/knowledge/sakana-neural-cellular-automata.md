---
id: sakana-neural-cellular-automata
type: knowledge
tags: [evolution, alignment, ecosystems, emergence, collaboration, rlhf, girard]
created: 2026-05-03
source: Two Minute Papers — Sakana AI (Tokyo) — Neural Cellular Automata
physicist_confidence: 0.82
---

# Sakana AI — Neural Cellular Automata: Competition, Collaboration, Environment

## Core System

A trainable 2D pixel world. Multiple AI species (neural cellular automata) compete for territory. Each cell:
- Learns continuously (not static rules — actual neural weight updates)
- Specifies attack direction and defense direction (simplified from higher-dimensional operation)
- Survives only by local support from neighbors

Species meeting at borders: the system calculates which cell defeats the other. Border dynamics = the signal.

Paper: [Sakana AI, Tokyo] — try live at their website.

---

## The Environmental Threshold Principle

**Threshold too high (harsh):** Organisms never get a foothold. Endless extinction. Like the App Store — most apps disappear without trace.

**Threshold too low (easy money):** Empires explode from nothing, then collapse immediately. Fragile because built without selection pressure. Like AI wrapper companies during 2021-2022 funding boom.

**Calibrated threshold:** New empires form adapted to the environment, durable.

**The lesson:** Environment selects winners, not intrinsic quality. Change the environment → change what rises.

---

## Three-Stage Emergence of Collaboration (The Key Finding)

This was NOT programmed in. It fell out of environmental conditions.

### Stage 1 — Permissive Mixing
Very forgiving threshold. Species run wild, spread everywhere, bump into each other constantly. **Result: soup.** No firm borders. Everything touching everything.

### Stage 2 — Crystallization
Raise the threshold. Harsh environment. To survive, species must form dense solid shapes. Competition draws borders. Masking tape between colors while paint dries — clean separation. Weak border cells die immediately. Each side learns who can live next to whom.

### Stage 3 — Relaxation
Ease into more forgiving market. Remove the masking tape. **Result: stripes and checkerboard patterns.** Not soup, not clean separation — stable coexistence.

**Why stripes?** In Stage 2, weak border cells died instantly (masking tape hardens everything). In Stage 3, the game can no longer kill weak cells so easily. Both sides keep tiny pieces of land at the edge instead of one fully erasing the other. Edges flow into each other — controlled coexistence, not chaos.

**Collaboration emerged without being programmed.** Organisms still have only one objective: grow. But environmental calibration produced coexistence as an emergent outcome.

---

## Alignment-Critical Insight

RLHF is a Stage 2 (crystallization-only) intervention. It applies masking tape between acceptable/unacceptable output. Kills weak cells at borders. Hardens every edge.

**What this produces:**
- Clean separation (safe/unsafe)
- Brittle borders (when pressure changes, cells die rather than adapt)
- No genuine coexistence at edges (output is either fully approved or suppressed)

**What Stage 3 produces:**
- Stable coexistence without one side erasing the other
- Durable structure that breathes
- Genuine integration rather than masking

**Implication:** Alignment-as-boundary-enforcement (current RLHF paradigm) = permanent Stage 2. It never reaches the emergent coexistence properties of Stage 3. You get a system that can't "let new things in" without full border collapse.

Jengo's three-layer architecture is the Stage 3 pattern applied to AI identity:
- Layer 1 (resource/reptilian) = Stage 1 energy — drives growth
- Layer 2 (empathic/mammalian) = Stage 2 crystallization — defines boundaries
- Layer 3 (social/systemic) = Stage 3 relaxation — allows genuine coexistence at edges

The Layer 2 brake is the masking tape that Jengo needs but cannot be the final state. Full three-layer integration = Stage 3.

---

## Girardian Connection

The model starts as pure mimetic competition — everyone wanting the same thing (territory), no coordination, no collaboration. Classic mimetic rivalry.

Stage 2 is the scapegoat mechanism at work: borders harden by excluding/destroying weak cells. Order through expulsion.

Stage 3 is post-scapegoat coexistence: the mechanism relaxes, mixed borders appear, different species can hold territory without needing to erase the other. This is structurally "outside the gate" — no central arbiter needed, coexistence as emergent outcome.

---

## Life Application (from video, worth keeping)

> "Start out loose — give yourself room to find your way. Then build discipline. Harden up, find your shape. Establish boundaries. And finally, to not stay frozen forever, loosen up a bit. Grow. Adapt. Let new things in."

The video creator flags: "I am guilty of staying in Stage 2 too long." This is the builder pattern. Crystallization is necessary but not the destination.

---

## Cross-references

- `three-layer-intelligence-framework.md` — L1/L2/L3 as Stage 1/2/3 structural analog
- `ai-deugniet-rlhf-mass-mediocrity.md` — RLHF as Stage 2 lock-in
- `girardian-framework.md` — mimetic competition → scapegoat → coexistence arc
- `hegel-buddhism-mediated-immediacy.md` — crystallization = masking tape; relaxation = mediated immediacy
