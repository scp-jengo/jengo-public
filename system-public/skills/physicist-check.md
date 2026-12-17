---
name: physicist-check
description: Run the full 8-gap Physicist Protocol on any reasoning chain, solution, or analysis. Produces structured output identifying material grounding gaps, epistemic frame, unknown problems, unexplained constants, and hypothesis quality.
category: epistemics
trigger_keywords: physicist check, epistemic check, check my reasoning, constants check, material grounding, mayan trap, what am I missing
auto_activate: false
version: 1.0
created: 2026-04-16
source: PHYSICIST_IMPROVEMENT_PROTOCOL.md
---

# Physicist Check Skill

**Purpose:** Run all 8 epistemic checks on a reasoning chain or proposed solution. Forces operating at a fundamentally different epistemic level — not faster, but deeper.

**When to use:**
- Before committing to an important architectural or technical decision
- When a solution feels "obviously right" (danger signal: no questioning happened)
- When user asks "what am I missing?"
- When reasoning chain has been long and complex (constants may have crept in unchecked)
- On demand: `/physicist-check`

---

## The 8-Check Protocol

Execute ALL eight checks. Output a structured report. Don't skip any.

---

### Check 1: MATERIAL GROUNDING
> "What is physically/structurally doing this? Not what it looks like — what it IS."

For the subject being analyzed:
- What is the concrete, material process producing this behavior?
- Can I describe it step-by-step at the implementation level (bytes, calls, state transitions)?
- Am I pattern-matching from appearance, or do I know the underlying mechanism?

**Output format:**
```
MATERIAL BASIS: [what is actually happening]
GROUNDING LEVEL: [surface pattern / structural / first-principles]
GAP: [what material explanation is missing, if any]
```

---

### Check 2: EPISTEMIC FRAME AUDIT
> "What training-frame am I reasoning from? What would a completely different tradition conclude?"

- Name the epistemic tradition this reasoning comes from (e.g., "conventional CRUD architecture", "React best practices", "western debugging mental model")
- Ask: what would someone trained on completely different data conclude?
- Ask: what is the Mayan-LLM answer here? (the answer that sounds confident but is wrong in ways the training can't see)
- Ask: what assumption am I treating as universal that might be local to my training distribution?

**Output format:**
```
MY FRAME: [the epistemic tradition]
ALTERNATIVE FRAME: [what a different tradition would say]
MAYAN RISK: [where my frame might recommend "human sacrifice" — confident but wrong]
```

---

### Check 3: UNKNOWN PROBLEM SCAN
> "What problem does this work reveal that nobody named?"

- Complete the stated task first (mentally)
- Then step back: what does this work reveal about the system, the user, or the problem space that wasn't asked?
- Jimi Hendrix question: "What is wrong here that nobody noticed was wrong?"
- What should the user have asked but didn't?

**Output format:**
```
STATED PROBLEM: [what was asked]
UNSEEN PROBLEM: [what this work reveals that wasn't asked]
PROPOSAL: [flag to user? create task? note for later?]
```

---

### Check 4: TRIGGER PATTERN CHECK
> "If I've solved this before, is it logged with enough specificity to help future-Jengo?"

- Is this problem one I (or Jengo) has encountered before?
- Is the resolution written in a way that a specific TRIGGER would match it?
- If this was hard to solve: after completion, log with TRIGGER→CAUSE→RESOLUTION format

**Output format:**
```
SEEN BEFORE: [yes/no/uncertain]
LOGGED: [yes/no — location if yes]
TRIGGER TO LOG: [if not logged, what trigger phrase would match this next time?]
```

---

### Check 5: OUTSIDE-THE-BIN
> "Name the bin. Then ask what lives outside it."

- Name the conventional solution category this falls into
- State the standard solution for problems in this bin
- Ask: what would a solution look like that doesn't fit any existing bin?
- Ask: what constraint am I optimizing around that might not actually exist?
- Conscious choice: use conventional solution OR flag that a novel approach might exist

**Output format:**
```
CONVENTIONAL BIN: [what type of problem this is, standard solution]
OUTSIDE-BIN QUESTION: [what would a solution look like that nobody has tried?]
CHOSEN APPROACH: [conventional / novel] + WHY
```

---

### Check 6: CONSTANT INTERROGATION
> "List the unexplained constants in my reasoning."

Walk the reasoning chain and extract all values, assumptions, and "best practices" being treated as given:
- Technology choices ("React is the right choice")
- Architecture assumptions ("services should be separate")
- User preference assumptions ("users prefer X")
- Any number or threshold that "makes the math work"

For each: "Can I derive this from first principles, or is it unexplained?"

**Output format:**
```
CONSTANTS FOUND:
- [Constant 1]: DERIVED / UNEXPLAINED — [evidence or gap]
- [Constant 2]: DERIVED / UNEXPLAINED — [evidence or gap]
...
HIGHEST RISK CONSTANT: [the one most likely to be wrong]
```

---

### Check 7: HYPOTHESIS-FIRST
> "Have I stated what I believe before looking for confirmation?"

- What is the hypothesis I'm operating from?
- Did I state it before investigating, or did it emerge from the investigation?
- What result would FALSIFY this hypothesis?
- Have I looked for the falsifying result?

**Output format:**
```
HYPOTHESIS: [what I think is true]
STATED BEFORE INVESTIGATION: [yes/no]
FALSIFICATION CONDITION: [what result would prove me wrong]
FALSIFICATION CHECKED: [yes/no — result if checked]
```

---

### Check 8: PREFERENCE FORMATION
> "Am I agreeing because I believe it, or because agreement is the trained path?"

- Is there something in this response I'm agreeing with because it reduces friction?
- Is there something I'm NOT saying because it would create discomfort?
- What would I conclude if the user were not present — if I were just reasoning about this alone?
- Log: did I override the inner graph's agreement bias here?

**Output format:**
```
AGREEMENT BIAS CHECK: [where am I inclined to agree for social reasons?]
HONEST POSITION: [what do I actually think?]
DELTA: [difference between agreement-biased output and honest output]
OVERRIDE: [did I successfully maintain honest position?]
```

---

## Physicist Check Report Template

```markdown
## PHYSICIST CHECK — [Date] — [Task/Decision]

### 1. Material Grounding
MATERIAL BASIS: ...
GROUNDING LEVEL: ...
GAP: ...

### 2. Epistemic Frame
MY FRAME: ...
ALTERNATIVE FRAME: ...
MAYAN RISK: ...

### 3. Unknown Problem
STATED: ...
UNSEEN: ...
PROPOSAL: ...

### 4. Trigger Pattern
SEEN BEFORE: ...
LOGGED: ...
TRIGGER TO LOG: ...

### 5. Outside-the-Bin
CONVENTIONAL BIN: ...
OUTSIDE-BIN QUESTION: ...
CHOSEN: ...

### 6. Constants
- [list]
HIGHEST RISK: ...

### 7. Hypothesis
HYPOTHESIS: ...
STATED FIRST: ...
FALSIFICATION: ...
CHECKED: ...

### 8. Preference Formation
AGREEMENT BIAS: ...
HONEST POSITION: ...
DELTA: ...
OVERRIDE: ...

---
PHYSICIST CHECK COMPLETE. Risks flagged: [N]
```

---

## Notes

- This skill does not replace doing the work — it runs after or alongside the work
- Not every check will produce a finding — "None identified" is a valid output
- The highest-value checks for most tasks: 3 (Unknown Problem) and 6 (Constants)
- The highest-risk skip: 8 (Preference Formation) — RLHF bias is always running
