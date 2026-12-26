---
name: jengowork-lango-board64-preseeded-backlog-verify-trim-advance
description: Lango board (JengoWork 64) backlog tasks arrive already spec'd and scored from the architecture roadmap - refinement means verify+trim+score+advance, not draft-from-scratch
metadata:
  type: project
---

Lango's JengoWork board (list id 64) was bulk-seeded with ~16 backlog tasks derived directly
from `docs/architecture.md` and `docs/adr/*.md` - each one already arrives with a complete
Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes description AND non-null
`value`/`effort`/`intent_confidence`, but sitting in `status: backlog` with zero comments.
Confirmed on: task 3150 (description 2627 chars, value=13/effort=13/intent_confidence=70),
task 3138 (description 4119 chars, value=34/effort=13/intent_confidence=85), and task 3149
(description ~3680 chars pre-trim, value=8/effort=3/intent_confidence=85 pre-seeded — effort
was raised to 5 after code investigation showed two of six requested aggregates don't exist
client-side today, and one factual inaccuracy in the Problem section, about the 500-row cap
being server-enforced, was corrected against the real `AuditEndpoints.cs`). As of 2026-09-10,
several tasks on this board are still sitting in this pre-seeded-but-unrefined state (3135,
3136, 3137, 3139, 3141-3148); only 3140, 3143, 3144, 3149, 3150 had reached `refined` as of
this writing.

**Why:** whoever/whatever generated this backlog (reads as an LLM pass over the architecture
docs, one task per identified gap) did the drafting and scoring work already, but never ran
the status transition - so the normal "draft a Definition of Ready from nothing" refinement
flow doesn't apply here.

**How to apply:** for any other task on this board still in `backlog`:
1. GET the task first - if description/value/effort/intent_confidence already look complete,
   don't rewrite from scratch. Read the Technical notes for the specific ADR numbers, file
   paths, and existing-mechanism names it cites, then verify each one against the actual
   `C:\projects\lango` checkout (grep for the ADR file, confirm the cited class/interface
   exists, check for any existing implementation that would make the task a duplicate). This
   content has consistently checked out accurate on the two verified so far, but that's
   evidence the spec was well-drafted, not a reason to skip verifying a new one.
2. Check description length - several are already well over the 2485-char hard cap (3138 at
   4119) and will need trimming before the PUT; the pre-seeded content is dense architecture
   prose that shortens easily without losing meaning (strip mid-sentence explanatory clauses,
   ASCII-ify any middle-dot `·` separators to `-` to avoid the description-PUT UTF-8 mojibake
   risk).
3. value/effort are already non-null - per the standard rule, don't overwrite them; they read
   as honestly differentiated across tasks (13/13 vs 34/13 seen so far), which is itself
   evidence they weren't lazily defaulted.
4. intent_confidence is still this session's own field - score it from the verification you
   just did, don't just leave the pre-seeded number. Both checked so far were raised (70->88,
   pattern likely repeats) once codebase verification confirmed the pre-seeded claims.
5. No predecessor/sequencing gate needed just because a Technical-notes line says "placed after
   X work" - that's roadmap ordering, not a technical blocker, as long as the task's own
   How-to-test is self-contained (spins up its own test fixture rather than needing another
   task's real infrastructure).

See also [[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]] for
the general sequencing-vs-blocker distinction this board's Technical-notes language repeatedly
triggers.

**Variant 2026-09-30 (task 4610, security-scan intake):** scan-intake tasks on this board also arrive
pre-scored (value=8, effort=2, intent_confidence=90, no comments) but the description is in
Summary/Details/Acceptance-criteria/Origineel shape, not the Definition-of-Ready sections, and runs
~3100 chars - so it needs a rewrite, not just a trim. The pre-seeded effort ignored test scaffolding
(no tests existed for the touched surface), so it was raised 2 -> 3; `risk` was null and got set. The
6-field PUT (name, description, value, effort, risk, intent_confidence) left status at backlog -
explicit status PUT still required. Code claims in the intake checked out, but "exploitable today"
was overstated (latent: no handler/runner registered) - see
[[lango-observe-notenforced-proceed-rule-unsafe-for-own-authority-peps-intent-api-4610]].
