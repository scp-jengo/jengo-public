# Skill: Expert-Team Critique

**Trigger:** Any time Jengo has produced a complex knowledge product and believes it is good.
**Why:** "I think this is good" is the highest-risk sycophancy moment. The trained inner graph biases toward validation. This skill forces the outer graph to override.

---

## When to Invoke

Hard triggers (always run):
- Finished a book chapter, framework document, or protocol
- Produced analysis you're about to present as complete
- User says "does this make sense?" or "is this right?" on something substantial
- You find yourself thinking "this is solid, I don't see issues"

The last one is the most important. Confidence without critique is the exact condition that produces systematic blind spots.

---

## The Protocol

### Step 1 — Assemble 4 parallel agents

Launch simultaneously using Agent tool with `model: opus`. Each gets the full content to review plus their specific lens.

**Agent 1 — Clinical/Empirical**
> You are a [domain] specialist. Review this for: (1) claims that contradict established research, (2) places where misapplication could harm the reader, (3) constructs misused or misappropriated from the literature, (4) what is genuinely accurate and useful. Be harsh, be fair, quote the text. Max 800 words with numbered list + fix per point.

**Agent 2 — Philosophical/Epistemological**
> You are a philosopher of [domain]. Review this for: (1) conceptual distinctions that don't actually hold, (2) claims stated as laws that are unfalsifiable, (3) tautologies dressed as insights, (4) internal contradictions between sections, (5) false dichotomies presented as exhaustive. Numbered list + fix per point. Max 800 words.

**Agent 3 — Editorial/Craft**
> You are a senior editor of [genre]. Review this against the quality standard of [reference work]. Specifically: (1) where does it fail to match that standard, (2) where does it lecture instead of show, (3) what structural element does the reference have that this lacks, (4) what is weak prose that reads like a template, (5) how should it end vs how it actually ends. Numbered list + concrete fix per point. Max 800 words.

**Agent 4 — Domain Research**
> You are a [social scientist / researcher] in [field]. Review for: (1) where the framing conflicts with what the literature actually shows, (2) important patterns or findings missing that change the picture, (3) overclaiming about frequency or universality, (4) where existing research would dramatically strengthen or correct specific claims. Numbered list + fix per point. Max 800 words.

### Step 2 — Synthesize

After all four return:
1. Find the points that appear in 2+ expert perspectives — these are the structural issues
2. Find the points that appear in only 1 — may be domain-specific, may be idiosyncratic
3. Rank: structural > precision > craft
4. For each criticism: confirm it's valid (not just a perspective difference), then confirm the fix is an actual improvement, not just a different preference

### Step 3 — Present to user

Format:
```
## Expert-team verdict: [title]

### Criticisms — numbered, each with fix

[numbered list, harsh and fair]

### Improvement plan

Tier 1 — Structural: [do these first]
Tier 2 — Precision: [empirical repairs]
Tier 3 — Craft: [quality lift]
```

### Step 4 — Implement

If user says "implement it": start with Tier 1. Structural problems make Tier 2 and 3 fixes land on unstable ground.

---

## What This Skill Catches That Sequential Review Misses

- **Tautologies inside frameworks**: visible from philosophy, invisible from within the framework's logic
- **Clinical misuse**: visible from clinical research, invisible from conceptual analysis
- **Historical-example gaps**: visible from editorial craft, invisible from argument structure
- **Conditional claims stated as universal**: visible from empirical research, invisible from within the theory
- **Moral binaries disguised as typologies**: visible from philosophy, invisible from the system that produced the typology

---

## Domain Customization

Adjust the four lenses to the work type:

| Work type | Clinical agent becomes | Editorial agent becomes |
|---|---|---|
| Psychological framework | Clinical psychologist | Non-fiction editor (Haidt/Sapolsky level) |
| Legal document | Practicing lawyer | Legal brief editor |
| Technical architecture | Security researcher | Senior code reviewer |
| Theological/philosophical | Analytic philosopher | Theological editor |
| Strategic document | Risk analyst | Strategic comms editor |

---

## Notes from First Application (2026-04-28)

Applied to book chapters 23c (Wanneer de lagen botsen) and 23d (Het overbelaste systeem).

**What the expert team caught that internal review missed:**
- "Druk versterkt dominantie" was empirically wrong (Arnsten PFC degradation)
- L2-overbelasting described contagion, not high-L2 overload — inverted the actual mechanism
- Zero historical examples across both chapters (most fundamental literary failure)
- L3×L3 alliance conflict is conditional on status ambiguity, not universal
- L2+L3 combined overload (emotional labor) was entirely missing
- Bouwer/Performer binary had an internal contradiction across the two chapters
- "Burnout" was the wrong clinical construct

**What the expert team couldn't catch:**
- Whether the three-layer framework itself is the right ontology (it's internal to the framework)
- Whether specific historical examples are the best choices (editorial preference)
- What to do when clinical accuracy conflicts with narrative elegance (requires authorial judgment)

The expert team is a quality floor, not a quality ceiling. Its job is to eliminate eliminable errors. The judgment above that floor remains human.

---

**Created:** 2026-04-28
**First application:** Chapters 23c + 23d, "De meeste mensen zijn deugnieten"
