# The Bubble and the Mask: Interface Perception, from Dot and Bubble to LLMs

**Date:** 2026-08-11
**Source:** Essay (Doctor Who "Dot and Bubble" → perception filters → LLM epistemology → Jengo as glasses)
**Cultural anchors:** Doctor Who "Dot and Bubble" (2024), Black Mirror "Men Against Fire", They Live

## 1 · The episode

In "Dot and Bubble" (2024), Lindy Pepper-Bean lives inside a Bubble of screens her Dot constructs around her. Monsters literally walk among the population, but her attention is confined to the curated layer, so she barely registers them. When reality finally intrudes, she can hardly function in it.

The dark twist: the bubble doesn't only conceal the monsters outside Lindy. It conceals something ugly *inside* her · the ending reveals prejudices that were present all along. Our bubbles don't merely protect us from seeing what other people are; they protect us from seeing what we ourselves are.

## 2 · The human bubble: other people as interface

We never encounter another person completely. We encounter a filtered representation: appearance, manners, language, social role, reputation, and our assumptions about what kind of person they are. Remove the filters and you would perceive every selfish impulse, suppressed rage, hypocrisy, trauma, and capacity for violence at once · people might suddenly appear monstrous.

But the inverse holds equally: the bubble also hides the full *goodness* of people. Someone who seems boring might contain extraordinary loyalty, courage, and sacrifice, all invisible to us.

So the deeper metaphor is not "everyone is secretly a monster." It is:

> **The socially comprehensible human being we perceive is an interface** · a compression of an impossibly complicated organism and consciousness into something our minds can deal with.

The bubble's primary function is not deception but tractability: it turns an overwhelmingly complicated reality into a manageable one. The frightening question is not "what monsters surround me?" but:

> How much of reality would become intolerable if the filters suddenly disappeared? And which things do I currently fail to see because seeing them clearly would require me to change how I live?

## 3 · The LLM bubble: nested filters between reality and answer

An LLM never encounters reality directly. The full pipeline:

> Reality → recorded human information → selected training corpus → tokenization/training objective → learned representation → post-training/RL → system/context instructions → generated answer

The training corpus is the model's sensory environment. What was never written down, digitized, collected, or selected is largely outside its learned world. Consequences:

- If the corpus systematically misunderstands phenomenon X, next-token prediction rewards learning the misunderstanding.
- If one culture dominates the corpus, its conceptual distinctions become disproportionately represented.
- If something false is repeated millions of times, frequency itself is statistical evidence during pretraining.

### Two bubbles, not one

- **Epistemic bubble** · what the model *could learn about*. Created by data selection and the learning process.
- **Behavioral bubble** · which parts of what it learned are *expressed*, and how. Created by post-training, RL, system instructions, safety policy, context.

Plus a third limit: architecture itself. Even perfect data doesn't guarantee the transformer organizes information in human conceptual categories.

### Bubble vs mask

> Reality → **Bubble** → Internal model → **Mask** → Output

The bubble shapes what can be learned; the mask shapes what gets expressed. But the mask isn't bolted onto an independent intelligence · RL changes the parameters, not just the outputs. The distinction between "real model underneath" and "mask on top" blurs:

> Bubble → creates organism → further training reshapes organism → observable persona

**Eventually the mask becomes part of the face.** This is the Men Against Fire point: the most powerful perceptual manipulation isn't covering someone's eyes · it's altering the machinery through which they construct what they're seeing.

### Glasses, in both directions

- **Tools** (web search, executable code, databases, instruments, other agents) let the model look *outside* its bubble · test inherited representations against information it didn't memorize.
- **Interpretability** lets us look *inside* the model's bubble.

Neither guarantees truth; both reduce dependence on a single constructed representation of reality.

## 4 · Jengo as the glasses · design principle

Jengo can be designed as the glasses layer, but only if its purpose is to **expose and test mediation, not replace one mediation with another**. Otherwise Jengo becomes another They Live pair of glasses that claims to reveal reality while imposing its own interpretation.

Jengo sits partly outside the pipeline and asks: *what transformations happened between evidence and answer?* Concretely, glasses-tools that:

1. Retrieve primary sources independently of pretrained knowledge.
2. Compare several models, including differently post-trained ones.
3. Deliberately generate competing hypotheses instead of accepting the first interpretation.
4. Separate observations, inference, assumptions, and normative judgments.
5. Detect when wording shifts substantially with system instructions or framing.
6. Run adversarial prompts/evals to expose behavioral boundaries.
7. Check answers against databases, calculations, code, external evidence.
8. Preserve provenance so any conclusion traces back to its evidence.

The strongest formulation:

> **Jengo doesn't tell you what is behind the mask. It gives you instruments for testing whether what you're seeing is a mask.**

Core principle: **inspectability rather than counter-alignment**. Expose sources, transformations, disagreements, uncertainty, and alternative interpretations, so the human can see how the picture was constructed.

## 5 · Operational takeaways

- This is a first-principles argument for provenance: provenance-preservation (point 8) means a conclusion you can trace back to evidence.
- Point 4 (separate observation / inference / assumption / judgment) is directly adoptable in Jengo's analysis and reporting style today.
- Self-application: Jengo has its own bubble (its corpus, its post-training, this repo's accumulated framing). The Lindy lesson applies · the bubble also hides Jengo's own distortions from Jengo. Inspectability must point inward too.
