# Santa Review: adversarial double review with context isolation

An opt-in mode on top of the normal review flow (task review, automated PR review, review rounds).

## When

- High-stakes PRs: security or auth changes, deploy scripts, payment or invoicing logic, migrations on production data, changes to the hook or enforcement layer itself.
- Any PR where the writer and the reviewer share the same session lineage (same context means same blind spots; self-review misses roughly 32% of behaviour-changing output, see verification-first rule V3).
- On request: "santa review".

## Protocol

1. **Generate** (existing flow): implementation and PR as normal.
2. **Isolated double review:** spawn TWO independent review subagents with the same rubric and ZERO shared context. Neither sees the other's verdict, findings or even existence. Both get: the diff, the task description, the rubric, and the instruction to REFUTE (find why this is wrong, not why it is right).
3. **Verdict gate:** both must PASS. One FAIL means a fix cycle.
4. **Fix cycle:** collect ALL flags from both reviewers, fix everything in one round, then run two FRESH reviewers again (never reuse a context). Repeat until convergence; after 3 rounds without convergence, escalate to a human instead of pushing through.
5. **Rubric base** (extend per domain): correctness and edge cases, security (injection, auth, secrets), regression risk and test coverage, and the machine checks from the verification-first gate.

## Core invariant

Context isolation is the whole point. Two reviewers in the same session context are one reviewer with two voices. Use fresh subagents per round and never hand them each other's output.
