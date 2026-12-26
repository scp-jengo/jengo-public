---
name: refinement-prior-comment-satisfies-niet-autonoom-gate-1648
description: A task's own "requires explicit the owner go-ahead" production-change gate can already be satisfied by a comment posted before this dispatch fired - check comments before treating the gate as an open decision
metadata:
  type: knowledge
---

# Prior "just do it" comment satisfies a task's own human-go-ahead gate

## Context

Task 1648 ("[a client project] HSTS aanzetten op de Cloudflare-zone, 6 mnd, zonder
includeSubDomains") is a `backlog` refinement dispatch. The task description itself
contains an explicit gate: **"LET OP - NIET autonoom: dit raakt productie ... Vereist
expliciete go van the owner."** This is exactly the shape of decision the refinement
procedure's "Move task to refined UNLESS Technical notes name an open decision" rule
is built for - a live-prod change an agent shouldn't authorize alone.

Phase 1 comment read turned up a single prior comment, posted by the owner himself
before this dispatch fired: `"just do it"` (2026-09-06 16:42 UTC, ~5.5 hours before
this session). Nothing in the task metadata marks this connection automatically - the
comment doesn't reference the gate text, doesn't use special formatting, and the task's
`status` was still plain `backlog` (no field anywhere records "gate satisfied").

## Principle

A task's own internal "requires human confirmation before X" gate is answered by
**any comment that plausibly responds to that exact ask**, not just by a status change
or a structured decision-proposal reply. Reading the comment thread in Phase 1 (already
mandatory) is sufficient to catch this - no special detection step needed, just don't
skip straight from "the description says NIET autonoom" to "this needs a Decision
proposal and `needs input`" without first checking whether the human already answered
inline.

This is functionally similar to the DECISION PROPOSAL pattern the refinement dispatch
prompt already documents (tasks 1513/1514-1516: don't bounce to `needs input` empty-
handed) - but it is the mirror case: here the human-in-the-loop step is not needed at
all going forward, because it already happened. Refine normally, cite the existing
approval in Technical notes so a later TODO-class dispatch doesn't re-block on the same
question, and move straight to `refined`.

## Failure mode this avoids

Treating "LET OP - NIET autonoom" as an unconditional trigger for `needs input` +
Decision proposal, regardless of comment history, would have produced an unnecessary
extra round-trip: the owner would see a Decision proposal asking permission he already
gave five hours earlier, on the same task, in plain language.

## How to apply

Before drafting a Decision proposal or routing to `needs input` for a task whose
description names an explicit "needs the owner's go" gate: read the full comment thread
first (already Phase 1 mandatory) and check whether any comment plausibly answers that
exact gate. If yes, treat it as resolved, note the approval (who, what they said, when)
in the Technical notes section of the refined spec, and proceed to `refined` as normal.

## Cross-reference

Sibling of [[refinement-decision-proposal-not-bare-diagnosis-1573]] (write a proposal
before `needs input`, never a bare diagnosis) - this note covers the opposite direction:
recognizing when the human-decision step the gate calls for has already occurred.
