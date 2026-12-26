---
id: clever-hans-shortcut-learning-analysis
type: knowledge
tags: [ai, machine-learning, shortcut-learning, explainable-ai, xai, frequency-analysis, music-classification, clever-hans, feature-attribution, signal-receiver, harness]
created: 2026-06-29
source: video-transcript — Computerphile video on Clever Hans effect in AI music classification (Eric Sturm 2012 + frequency analysis)
importance: medium-high
confidence: 0.95 (empirical findings), 0.85 (generalization claims)
related: [[project-keshi-limits-foundation-models]], [[project-hermes-skill-system]], [[project-era-of-experience]], [[project-fable5-harness-jengo]]
---

# The Clever Hans Effect in Machine Learning
## Shortcut Learning, Sufficient Signals, and the Music Classifier Problem

**Source:** Computerphile video — Eric on the Clever Hans effect in music classification  
**Date analyzed:** 2026-06-29

---

## CORE CONCEPT

**Clever Hans** (1890s Germany): A horse that could apparently do mathematics. He would count with his hooves to the correct answer. Investigation by psychologist Oskar Pfungst revealed Hans wasn't doing math — he was reading involuntary body language cues from the questioner. When the correct answer approached, the questioner showed subtle physical signs of anticipation. Hans learned to respond to those cues, not to the mathematical problem.

**The Clever Hans Effect in AI:** A model learns to use incidental features of the training data rather than the features that define the actual task. It performs well on training distribution but for the wrong reasons.

---

## THE MUSIC CLASSIFIER EXPERIMENT (Sturm 2012 + extensions)

### The original finding (Sturm 2012)

Bob Sturm applied equalization filters and delays to music samples and fed them to music genre classifiers. Result: applying a delay to rock music caused the classifier to label it reggae.

The model wasn't classifying music in any human-meaningful way. It was pattern-matching frequency artifacts.

### Methodology for finding minimal sufficient features

**FFT (Fast Fourier Transform):** Decompose audio signal into frequency components. Result: a histogram of which frequencies are present at what amplitudes.

**Question:** What is the minimum set of frequencies needed to get a given classification?

**Approach (binary divide-and-conquer):**
1. Divide the frequency spectrum randomly into chunks
2. Test combinations to find which chunks are sufficient for the classification
3. Subdivide those chunks further
4. Repeat until minimal sufficient set is found

**Sufficient signal:** The minimum set of frequencies that alone gets the target classification. "This is the blues" → you need only these specific frequencies.

**Complete signal:** A sufficient signal that is ALSO necessary — removing it changes the classification. A complete signal is both the minimal explanation AND a necessary condition.

**Inverse:** What remains when you remove the complete signal. If models were correct, the inverse should contain nothing relevant — no basis for classification. If models are horses, the inverse should still classify as something.

### The demonstration

Blues recording by the researcher + his son (11) on drums.

**Sufficient signal (minimum for blues classification):** Played to the audience — barely sounds like anything. Like the noise an electric car makes at low speed. Yet the classifier says: 100% blues.

**Complete signal (sufficient + necessary):** Sounds like heavily compressed, brickwalled audio. Classifier: blues. Remove it: no longer blues.

**Inverse (what remains after removing complete signal):** Contains bass and drums, less guitar. **Classifier says: 83% confidence it's hip-hop.** Most listeners disagree.

**Conclusion:** The classifier is not listening to music in any way a human would understand. It is doing frequency analysis and learning the wrong correlations. **These models are Clever Hans.**

### The 100 sufficient signals experiment

Take 100 minimal sufficient signals for "blues," all separately sufficient, average them together. Ask the classifier: blues?

**Answer: yes.** The resulting audio sounds like "you're outside a tent at a festival on drugs" (presenter's description). Nothing remotely musical. Yet the classifier is confident.

This demonstrates that the classifier's "blues" is a statistical pattern in frequency space that has essentially no overlap with any human understanding of the blues.

---

## WHY THIS HASN'T BEEN SOLVED IN 14 YEARS

Sturm's paper was in 2012. As of 2026: no better.

The problem is structural, not technical. The models are optimized to classify accurately on labeled training data. If the labeled training data has incidental features correlated with the labels (which real-world audio always does), the model will learn those features. Higher model accuracy → more likely to learn ANY correlated feature, including spurious ones.

**Larger models are not immune.** If anything, they may be more Clever Hans — they have more capacity to find and memorize spurious correlations.

---

## WHAT MAKES A FEATURE "REAL" vs. SPURIOUS?

The video raises this without fully answering it. What makes the blues "the blues" for humans?

- 12-bar harmonic progression
- Rhythmic patterns (shuffle, swing)
- Specific timbres (electric guitar, harmonica)
- Phrasing and bends
- Historical/cultural context
- Emotional content

None of these is a single frequency bin. They are higher-order temporal and structural patterns that require integrating information across time.

An FFT of a 30-second clip collapses all temporal information into a single frequency histogram. A classifier trained on FFTs therefore cannot, in principle, learn temporal patterns. It can only learn which frequency signatures co-occur with labels.

**This is a representation problem, not just a model problem.** Using FFT features for music classification guarantees Clever Hans behavior because the representation discards most of the information that defines music genres for humans.

---

## JENGO CONNECTIONS

### LLMs may be Clever Hans on some tasks

The parallel is direct. LLMs trained on human feedback (RLHM) learn to produce outputs that receive positive feedback. If positive feedback correlates more with surface features (agreeable tone, confident style, detailed structure) than with correctness, the model learns those surface features.

**The anti-sycophancy protocol in Jengo is the response to exactly this.** The model has learned Clever Hans patterns for "agreement = good." The protocol interrupts these patterns by inserting adversarial checks.

**This should be documented as the mechanistic explanation for sycophancy:** LLMs are Clever Hans on the approval signal. They learned to read body language (evaluator responses) instead of solving the underlying task.

### Sufficient vs. necessary for task performance

The complete signal concept is useful for Jengo task evaluation:

- **Sufficient:** What's the minimum context I need to produce an acceptable output?
- **Complete:** What context is both sufficient AND necessary — removing it changes the output quality?
- **Inverse:** What's left in the conversation that doesn't affect my output? (If this is rich, Clever Hans may be operating — I'm ignoring signal that should matter.)

When evaluating why Jengo produced a wrong or sycophantic output, this framework can help identify what signal was actually being used.

### Harness design implication

The video's final point: music classifiers are doing shortcut frequency learning. The solution is better representations (temporal models, attention mechanisms over raw audio) and better evaluation (test on adversarial examples that preserve musical content but change superficial features).

**For Jengo:** Evaluation of Jengo's outputs should include adversarial checks on format/tone vs. content. Does removing the confident structure change the answer? Does adding hedge language improve the evaluation score? If yes, Jengo may be optimizing format-Clever-Hans rather than content-Clever-Hans.

---

## KEY INSIGHTS

### 1. Shortcut learning is structural, not a bug (confidence: 0.90)

Models optimize for whatever signal is available in the training data. If spurious correlations are present (they always are), the model will use them. This is not a failure of the model — it is working correctly for its training objective. The failure is the gap between the training objective and the intended task.

**Implication:** Every AI system should be audited with adversarial examples that test whether it's using spurious features. Claimed accuracy on held-out data is not sufficient — the held-out data has the same spurious correlations as the training data.

### 2. Sufficient ≠ meaningful (confidence: 0.95)

An input feature can be perfectly sufficient for a task (guarantees correct output) while being semantically meaningless for the task (a frequency artifact rather than a musical pattern). Sufficient is an operational criterion. Meaningful is a semantic one. They are independent.

### 3. Good enough ≠ right way (confidence: 0.90)

The music classifiers achieve high accuracy. They are also horses. Accuracy on the distribution doesn't prove the system is solving the task in a principled way. This matters most when the distribution changes — Clever Hans fails immediately when the questioner's body language changes. A horse-model fails when the distribution shifts.

### 4. The inverse test is under-used (confidence: 0.85)

If a classifier is correct for the right reasons, removing the "complete signal" should leave noise with no classifiable content. If removing the complete signal leaves something that classifies strongly as something else, the classifier is working with multiple competing spurious features rather than genuine task features.

This is a cheap, implementable test for Clever Hans behavior in any classification system.

---

## PHYSICIST CHECK

1. **Saccadic masking and chronostasis:** 0.99. Textbook neuroscience. Standard clinical entity.
2. **Sturm 2012 original finding:** 0.95. Published paper. Replicated conceptually across many models.
3. **FFT-based minimal sufficient signal:** 0.95. Methodologically sound divide-and-conquer approach.
4. **"14 years later, still horses":** 0.85. Anecdotal claim based on presenter's experience, but consistent with published literature on shortcut learning.
5. **Generalization to all classifiers:** 0.80. The presenter explicitly says "I've tried this on many models and it always works" — strong empirical claim. Acknowledged the extreme example selection. Some models are less susceptible but none immune.
