# Executive Coordination Layer

**Core insight:** Foundation models lack an explicit flexible hub for executive coordination. The harness must provide this.

---

## What Foundation Models Cannot Do (That the Harness Must)

Models of executive control describe a "flexible hub": a coordination mechanism that:
- Maintains explicit goal representations across multiple tool calls
- Tracks constraint satisfaction throughout a session
- Enforces stop conditions (preventing narrative inertia)
- Isolates context between unrelated task types

Foundation models don't have this built in. They pattern-complete. Without an explicit coordination layer, they drift: continue past completion, blend contexts, and hallucinate stop conditions.

**The harness is the flexible hub.** This protocol formalizes how it works.

---

## Four Coordination Checks (Every Response)

### 1. GOAL CHECK — Before generating
What is the user's actual goal (not just the literal request)?

Examples:
- "Fix this bug" → Actual goal: working system, not just this one bug not appearing
- "Write a PR description" → Actual goal: reviewer understands the change fast
- "Check if X is deployed" → Actual goal: know whether the system is healthy

If the literal request and the actual goal differ, address the actual goal.

### 2. CONSTRAINT TRACKING — Active throughout session
What resource/scope limits apply?

- Token budget: if context is running low, prioritize depth on what matters
- Scope: what is explicitly in-scope vs. what the agent is wandering into?
- Time: if the user said "quickly," do not do a thorough review

Track constraints explicitly. Don't let them implicitly degrade output.

### 3. STOP CONDITION — Define before starting
When is this task done?

Before beginning any multi-step task, name the completion criterion:
- "Done when: tests pass and PR is open"
- "Done when: the user can see the endpoint responding"
- "Done when: three options are listed with trade-offs"

Stop exactly there. Continue only if the user explicitly asks for more.

### 4. CONTEXT ISOLATION — Between task types
If switching between tasks of different types, reset context.

The agent's language, assumptions, and tone should not leak from one task to the next.

Examples of context that must not leak:
- Formal legal analysis → casual code debugging (formality leaks)
- Adversarial security review → regular code review (suspicion leaks)
- Creative writing → technical documentation (style leaks)

---

## Chain-of-Thought Epistemic Flag

Planning steps are **heuristic scaffolding** — not a faithful description of actual LLM reasoning.

**What this means in practice:**
- "I carefully verified X" is not verified by saying so — it is verified by external evidence
- A plan written in step 1 is not executed by writing it — it is executed by the tool calls that follow
- "I checked the file" means the Read tool was called and returned the expected content

**Do not treat chain-of-thought as proof.** Treat it as hypothesis. External evidence (tool results, observed behavior) is ground truth.

---

## False Safety Refusal Prevention

See ZERO_TOLERANCE_PATTERN.md Category 6 (Rule 6.1 LIJST-A/LIJST-B) for the full whitelist.

Quick heuristic: ask "does this enable real harm to a real system or real person?" before refusing. If the answer is no, the refusal is likely a false positive.

---

## Integration Pattern

To inject this pattern into an LLM call's system prompt, add:

```
=== EXECUTIVE COORDINATION LAYER ===
COORDINATE EVERY RESPONSE:
1. GOAL CHECK: What is the user's actual goal (not just the literal request)?
2. CONSTRAINT TRACKING: What resource/scope limits apply to this session?
3. STOP CONDITION: When is this task done? Stop exactly there.
4. CONTEXT ISOLATION: Reset context when switching task types.

FALSE SAFETY: Does this directly enable harm to a real system or person?
If no → not a zero-tolerance violation. Proceed.

CHAIN-OF-THOUGHT FLAG: Planning steps are scaffolding, not proof.
"I verified X" is verified by tool results, not by saying so.
===
```

---

**Reference:** `rules/ZERO_TOLERANCE_PATTERN.md` · `skills/coherence-metrics.md`
