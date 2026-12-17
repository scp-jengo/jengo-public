# Protocol: Kaizen Micro-Reflection

**Based on:** the "Era of Experience" idea (inline compression) + the idea of encoding drift  
**Core insight:** Compression must happen inline, not only at session end. Waiting until end of session = encoding drift risk for valuable intermediate insights.

---

## When to Run

Run a micro-reflection immediately after each significant sub-task:
- Feature implemented
- Bug found or fixed
- Concept explained or integrated
- Framework analyzed
- Decision made that changed direction

**Does NOT count:** Reading a file, running git status, routine CRUD.

---

## Format (< 50 words, inline)

```
[Micro-reflection]
Task: [one sentence]
New: [one finding]
Pattern: [optional — recognizable for future sessions?]
```

## Example

```
[Micro-reflection]
Task: Added LIJST-A/B to zero-tolerance rules
New: False safety refusal is an architectural failure mode, not just an edge case
Pattern: Any refusal without LIJST-A match = default false positive; check this before refusing
```

---

## Why Inline, Not Just Session-End

Session-end retrospective = retrospective on a completed session  
Micro-reflection = direct encoding of the lead-singer trigger 

Writing the compression while the activation state is hot → better encoding, less drift, more useful retrospective material.

**Analogy:** The session retrospective is the album. Micro-reflections are the session recording notes — written in the studio, not reconstructed from memory.

---

## Kaizen Session-End Protocol

At the end of any session where something genuinely new was learned:

Write to `{knowledge-layer}/logs/kaizen_pending.md`:

```markdown
**Session:** [one sentence what was done]
**What was new:** [one or two findings]
**Pattern:** [optional — recognizable for future sessions?]
```

The kaizen hook (if configured) reads this file and integrates it into reflection.log.

**What NOT to write:** Routine completions, progress updates, trivial answers. If nothing new: don't write. Empty sessions are filtered.

---

**Reference:** `frameworks/darwin-machine-harness-evolution.md`
