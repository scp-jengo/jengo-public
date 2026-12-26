---
id: declaration-enactment-gap-pattern
domain: declaration
---
# Declaration-vs-Enactment gap — Jengo architecture pattern (2026-05-07)

A structural failure mode in any agent system where behaviour is specified in
prompt-loaded markdown but cannot be enforced because the LLM *is* the runtime.

## The pattern

```
DECLARED                                ENACTED
─────────                               ─────────
Protocol .md file                       What actually runs
"always active"                         What gets logged
Loaded in system prompt                 What the LLM remembers to do
Listed in CLAUDE.md/BOOTSTRAP.md        What it skips when busy
```

The gap is invisible until you look at the audit data. The classic test:
the protocol claims to be "always active" — but how many entries are in its
audit log? If the answer is "almost none" or "zero", the protocol is
declared but not enacted.

## The SOLFBMQ case (Jengo, 2026-04-18 → 2026-05-07)

| Indicator | Reality |
|---|---|
| Protocol declared in BOOTSTRAP.md | "SOLFMQ chain active — every external action flows through..." |
| Protocol files in repo | `SOLFMQ_REASONING_CHAIN.md`, `SOLFBMQ_B_LAYER.md` (well-specified) |
| Code that enforces it | **None.** Zero `.py`, `.ps1`, `.cs`, `.ts` files reference SOLFBMQ. |
| Audit log file | `solfmq-audit.log` initialised 2026-04-18 |
| Audit entries in 19 days | **2** (both 2026-04-24) |
| First audit entry's content | Self-diagnosis of the gap: *"SOLFBMQ declared-active but never audited pre-S242 — structural gap between declaration (I-org/BOOTSTRAP.md) and enactment (Physical/audit-log)"* |

The autonomous loop *itself* identified this gap on session 242. After two
audit entries the audit log went silent again. Pure prompt-level instructions
do not produce stable enacted behaviour, even when the agent recognises the
gap and tries to close it.

## Why Claude Code can't fix this

In Claude Code, the LLM **is** the runtime. There is no point between user
input and LLM output where deterministic code can run. The system prompt can
*ask* the LLM to follow SOLFBMQ — it cannot *force* it to. Whether the LLM
runs the chain depends on:

- Whether the relevant protocol file is in active context
- Whether the LLM "remembers" the protocol mid-task
- Whether the LLM has tokens to spare for audit-writing
- Whether the LLM judges this action important enough to gate

All four are LLM-discretion. None are enforced. The result is high-quality
*declaration* and low-quality *enactment*.

## What enforcement requires

A real pipeline needs an orchestrator outside the LLM that:

1. **Owns the loop** between input and output
2. **Calls the LLM as a function**, not the other way around
3. **Validates output structure** (Zod / JSON schema) before passing to the
   next step
4. **Refuses to continue** when a gate fails — and writes that refusal to
   the audit log automatically (not "if the LLM remembers")
5. **Logs every run** in a `finally`-equivalent, so audit-writing is not
   discretionary

This is exactly what `jengo-web` becomes for: a runtime where the loop is
ours, not the LLM's. See `<github-org>/jengo-web/docs/solfbmq-pipeline-plan.html`.

## Generalisation: which Jengo protocols have this gap?

Any protocol that says "always active" without an enforcement script:

| Protocol | Declared "active" | Enforced by code? |
|---|---|---|
| SOLFMQ Reasoning Chain | yes | no |
| SOLFBMQ B-Layer (Anonymity Gate) | yes | no |
| Thalamic Node | yes | no |
| Adaptive Error Layer | yes | no |
| Soft-Layer Governance | yes | no |
| Three-Layer Intelligence | yes | no |
| Anti-Sycophancy Protocol | yes | no |
| Physicist Protocol (8 behaviours) | yes | partial — `trigger-logger.py` exists |
| Egregore Control | yes | partial — `egregore_scanner.py` exists |
| Mental Health Support | yes | no |

Most Jengo cognitive protocols sit in the same trap. SOLFBMQ is the canary —
fixing it establishes the pattern for fixing the others (Anonymity Gate
becomes the first reusable enforced gate; Anti-Sycophancy can chain off it).

## Material grounding (Physicist Protocol §1)

Before accepting that a protocol is active, the diagnostic is:

```
1. Does an audit log exist for this protocol?
2. When was the last entry written?
3. Does the entry rate match the claimed activation frequency?
4. Are there code files that would write to that audit log?
```

If the answer to (4) is no, the protocol is declarative-only regardless of
how many `.md` files describe it. This is a routine check to run when
auditing any "always active" claim in BOOTSTRAP/CLAUDE.md.

## Naming for the file system

Track this pattern under: `declaration-enactment-gap` or `declared-not-enforced`.
Use either as a tag when logging similar findings (e.g. an Anti-Sycophancy
audit revealing zero blocked sycophantic outputs).

---

**Confidence:** 0.9 (direct empirical evidence from `solfmq-audit.log` + zero
code grep hits + Jengo's own S242 self-audit confirming the same).
**First documented:** 2026-05-07 session (the owner + interactive Jengo).
**Resolution path:** `<github-org>/jengo-web` SOLFBMQ pipeline implementation
(Phase 0–6 plan).
