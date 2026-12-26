---
name: refinement-deliberate-deferral-comment-resolves-to-someday-not-refined-3110
description: A backlog task whose comment thread already contains an explicit deliberate-deferral decision with a trigger condition should resolve to a "someday"-style status, not refined/needs-input/blocked
metadata:
  type: pattern
---

# Deliberate deferral in comments -> someday, not refined/needs-input

Task 3110 (Sinema board 27, "Agent session sandbox") arrived at refinement already carrying
`value=13 effort=13 intent_confidence=90` from a prior session (set 2026-09-13) but stuck at
`backlog` with zero status-transition comment — the classic auto-advance-blocked-by-extra-score-
field pattern (`implementation_confidence`/`review_confidence` were also non-null, riding along
in that PUT and blocking the backlog->refined auto-advance, per
`jengowork-refined-auto-advance-blocked-by-extra-score-field-3054.md`).

The comment thread (all dated 2026-09-10, days before the score PUT) contained something more
important than a missing status transition: the owner had already explicitly and deliberately
deferred the task, in his own words ("UITGESTELD, bewust... Sinema moet eerst krachtig zijn;
veiligheid komt daarna"), with a concrete, checkable trigger condition ("voor de eerste externe
login op Sinema moet deze taak af zijn... Ook een gedeelde demo-omgeving of een gastaccount telt
als externe login") and an explicit statement that it does NOT block a named list of sibling
tasks (3109/3111-3116/3152-3155).

This is a THIRD state, distinct from the ones the refinement skill's decision-fork already
covers:
- Not `refined` — that would imply "pick this up now," contradicting the owner's own explicit
  "not now" call.
- Not `needs input` — there is no open question; the owner already decided, in writing, with a
  reusable trigger.
- Not `blocked` — nothing external is preventing implementation; it's scheduling, not a
  dependency gate.

JengoWork boards commonly carry a `someday` status between `refined` and `planned` in their
status list precisely for this: refined-in-substance but deliberately not scheduled. Route a
task here whenever a comment already resolves an open fork with an explicit "not now, but
before X" decision — write the trigger condition into Technical notes verbatim (translated to
English per board convention) so a future session re-checking this task doesn't have to
re-derive it from the Dutch comment thread. Also worth reusing this pattern's other signal:
value/effort should reflect the GATED scope, not just the literal task content — 3110 gates an
entire external-client launch, not one feature, so both were revised upward (13->21) during this
same refinement pass.

## Reuse
Before routing a backlog task with an unresolved-looking fork to `needs input`, read the full
comment thread for a decision that already happened — a human decision recorded in a comment is
not the same as an unresolved question, and treating it as one wastes a needs-input round trip
the human already answered.

See also: [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]],
[[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]].
