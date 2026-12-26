---
name: jengowork-score-fields-preset-without-refinement-3072
description: A JengoWork task can have value/effort/intent_confidence already non-null while still sitting in backlog with the raw, un-refined description and zero comments -- don't infer refinement completeness from score presence alone.
metadata:
  type: project
---

Task 3072 (jengo-agi board) arrived for BACKLOG refinement with `value=34`, `effort=8`,
`intent_confidence=85` already set on the GET response, despite: status still literally
`backlog` (not just a low orderindex from a status-collapse race), the description still
byte-identical to the raw dispatch text (no Problem/Solution/Done-when structure), and zero
comments of any kind. The usual explanation for pre-set scores -- a prior session did the
refinement work and got interrupted before the final status PUT -- doesn't fit either, because
that would normally leave at least a rewritten description or a comment behind, and here there
was neither.

**Why:** The REFINEMENT AUTO-ADVANCE mechanism (`PUT description+value+effort` on a backlog task
can silently move it to `refined` with no status field) and the SCORE-GATE 422 handling
convention both implicitly assume null score fields correlate with "not yet refined" -- e.g. the
422-repair rule says "the fields are null server-side, so you cannot clobber anyone's value."
That assumption breaks here: the fields were non-null on a task that had unambiguously not been
refined by any observable measure. Root cause wasn't confirmed (could be a numeric default some
other code path applies, or an artifact of how the task was created) -- but the practical
takeaway holds regardless of cause.

**How to apply:** When refining, don't treat non-null value/effort/intent_confidence as evidence
the task was already worked on, and don't skip re-evaluating them just because they're already
set. Refinement's own three score fields are yours to overwrite with this session's honest
judgment on ANY backlog/needs-input task, regardless of what values are already sitting there --
the "don't clobber a value someone else set" caution in SCORE-GATE 422 HANDLING is about
*other* stages' score fields (implementation_confidence, review_confidence, etc.), not about the
refinement stage second-guessing its own fields. Judge refinement completeness from status +
description content + comment trail, never from score-field nullness.
