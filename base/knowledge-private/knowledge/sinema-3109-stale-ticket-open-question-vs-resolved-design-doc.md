---
name: sinema-3109-stale-ticket-open-question-vs-resolved-design-doc
description: Sinema board 27 tickets split from docs/agent-sessions.md can still pose a question in their own body that the design doc itself has since marked resolved (strikethrough in its own "Open questions" section) - check the doc's own resolution state before treating a ticket's prose as current, and before routing to needs-input.
metadata:
  type: project
---

Task 3109 ("Agent production sessions: session runtime, workspace and resumable transcript")
still framed, in its own description, an architecture fork as unresolved: "does the session
execute inside Sinema's backend, or is it dispatched to Jengo AGI ... that decision blocks the
sandbox task." Taken at face value this reads like exactly the kind of judgment-call fork the
refinement procedure says to route to `needs input` with a Decision proposal.

It was already answered. A task comment (id 10179, dated 2026-09-10) recorded the owner's
decision verbatim, and the design doc the ticket itself cites — `docs/agent-sessions.md`
(PR <github-org>/sinema#43, merged) — has its own "Open questions" section with the fork struck
through: `~~Sinema backend or dispatched to Jengo AGI?~~ **Decided 2026-09-10: dispatched to
Jengo AGI, Sinema holds the session record.**`, plus a full new "Where the session runs"
section spelling out the consequences (Sinema calls `POST /api/tasks/dispatch`, the sandbox
problem moves to jengo-agi, etc.).

**The gap:** the *ticket's own body text* was never updated after the doc/decision landed, even
though the ticket exists only because it was split off that same doc. Reading only the task
description (not the comment thread, and not the doc it names) makes a settled architecture
question look open.

**Fix, generalized for this board:** whenever a Sinema/board-27 ticket poses a question that
sounds like it should be answered in `docs/agent-sessions.md`, read that doc's own "Open
questions" section first (it is kept current — resolved items are struck through with a
"Decided <date>: ..." line, not deleted) before deciding whether this is a live decision to
escalate or stale ticket prose to correct. This is a stronger and cheaper check than searching
the comment thread alone, since a design-doc author may resolve a question in the doc without
also commenting on every sibling ticket it affects.

**What this session did:** treated the doc's resolution as authoritative, rewrote 3109's
description to drop the dead question, and narrowed scope to what 3109 alone actually owns
(session record, workspace bookkeeping, resumable transcript) versus its four siblings already
covering the rest (3110 sandbox, 3111 tool surface, 3152 dispatch bridge, 3179 approval-resume)
— moved straight to `refined`, no `needs input` round-trip.

## Connections

- [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]] — same root
  cause (one doc, many split tickets) as this note's board-wide guidance to consult the doc,
  not just sibling titles/descriptions.
- [[sinema-3179-refinement-jengoagi-resume-chat-reuse-plus-desc-cap-check]] — already relied on
  the same doc's "Decided 2026-09-10" line as an established fact; this note makes explicit
  *why* that line is trustworthy (the doc's own open-questions section, not just a comment) and
  generalizes it to "check the doc first" as a board-wide habit.
- [[sinema-3178-stale-score-fields-plus-3151-tracker-drift-confirmed]] — same task also had
  stage-mismatched score fields left by an abandoned prior refinement pass; 3109 had a milder
  version (value/effort/intent_confidence all present but the description and status untouched),
  reinforcing that non-null scores plus a `backlog` status is a real, recurring debris pattern
  on this board, not a one-off.
