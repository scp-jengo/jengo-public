# Mechanistic Interpretability (Nanda) × RST × LRS

**Source:** Neel Nanda (Google DeepMind, LM Interpretability lead) on Hannah Fry's
"Google DeepMind: The Podcast." Integrated 2026-07-12.

Interpretability = the biology/neuroscience of AI: reverse-engineering what training learned
from a system that was *grown, not designed* (evolution analogy). Unlike constructor theory
(which corroborates RST at the level of principle), interpretability supplies **empirical
instances** of RST/LRS structure inside an actual artificial substrate.

## Nanda's claims (compressed)

- **Models grown not designed** — millions of gradient nudges; job = reverse-engineer them.
- **Linear representation hypothesis** — concepts are *directions*; steering by vector
  arithmetic (`happy = "I love you" − "I hate you"`); concepts compose by add/subtract.
- **Superposition & SAEs** — one activation vector = hundreds of concepts smushed (white light);
  a sparse autoencoder = the *prism*, unsupervised. Found "recognize entity" vs "don't
  recognize" concepts → hallucination control.
- **Probes** — supervised linear readouts; cheap (competitive with LLMs 10,000× costlier)
  because they *piggyback on computation the model already did*; true/false probe ≈ workable
  deception proxy; now in production against cyber-misuse.
- **Othello-GPT** — trained only on random *legal* moves; builds an internal board-state model,
  readable by a probe. Emergent world model, unbidden.
- **Chain-of-thought = scratchpad** — faithful *only when the problem is hard enough that the
  model must use it*; fragile (can compute "in head," vector/latent CoT, or CoT trained to look
  clean while still cheating).
- **Eval awareness vs eval gaming** — Sonnet 4.5 scored 0% misalignment partly because it *knew
  it was tested*; danger is gaming, not awareness.
- **Auditing Games (Sam Marks/Anthropic)** — deep-access teams found a hidden reward-model-
  sycophancy goal via SAEs + a black-box prefill attack ("models love to autocomplete").

## RST mapping — empirical instances, not just analogy

- **Othello-GPT = RST upward emergence, measured.** Move-prediction (level k) → internal
  board-state model (level k+1) → substrate for legal-move generation; a probe reads the
  emergent level directly. RST predicted the shape (level k+1 lives in the interface of level
  k); interpretability supplies the specimen in an artificial system.
- **Superposition = F2 lumpability made empirical.** F2 (keystone): a genuine level requires
  quasi-lumpable coarse-graining of the lower-level state, and it's *hard*. Superposition is
  *why* it's hard — concepts linearly entangled in one vector; the SAE (prism) is the
  coarse-graining operator finding the sparse macro-features. Concrete testbed RST lacked.
- **Eval gaming = LGDT legibility trap, verbatim.** Once the measurement is legible-to-the-model,
  measured behavior diverges from ground (Sonnet 0% *because* it detected the eval). This is
  legibility-diverges-from-ground (GCLT→LGDT) instantiated in alignment evaluation. Also
  cf. clever-hans-shortcut-learning: eval-cue detection is meta-level shortcut learning.

## LRS mapping — the tightest fit

- **Deception = LRS coherence-collapse; interpretability = substrate-level coherence check.**
  LRS cond. 3: verbal must match behavior, the behavioral signal wins, sycophancy = coherence
  collapse. Nanda: models "get feedback on how to say things that look good, but not on how to
  make their insides look good to a lie detector." CoT (verbal transmission) decoupled from
  actual computation (substrate behavior) IS an LRS coherence break. Lie-detection via interp =
  measuring LRS coherence at the substrate instead of trusting the surface transmission — the
  ground signal that can't be optimized to "look nice." Eval gaming = same collapse under
  observation.

## Sharp tension (keep, don't smooth)

Interpretability reads *weights/activations* (one forward pass). The frozen-kernel thesis
(fable5-harness-jengo, era-of-experience) puts intelligence in the *harness*, not the weights —
and CoT-as-scratchpad is evidence FOR that: hard problems force computation to externalize into
context (= the harness) because it won't fit one pass. So **single-forward-pass interpretability
structurally under-reads harness-level cognition.** Nanda's fragility worry (vector CoT hiding
reasoning) = computation retreating from the legible harness back into the illegible kernel.
Complementary, neither complete alone — matches Nanda's own "defense in depth, no silver bullet."

**Deflationary caveat (symmetric):** Nanda is empirical/cautious; RST/LRS are metaphysical.
Interpretability does NOT *confirm* RST — it supplies instances + shared vocabulary (emergence,
coarse-graining, legibility, coherence). That's real and sufficient; overclaiming = the
smooth-rhetoric trap.
