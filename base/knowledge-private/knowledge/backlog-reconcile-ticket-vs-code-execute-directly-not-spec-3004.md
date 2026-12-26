# Backlog "reconcile ticket text with code" tasks: execute directly, don't spec them

Task 3004 (a client Insights) asked to reconcile ticket 869etqyp2 (task 1625, "Restyle
outline buttons") with the actual `.is-secondary` paired-secondary behaviour: the written
ticket said "no gold accent, white text" for all outline buttons; the live code (and a
verbal a third party/the owner decision chain) carves out an exception for the paired secondary
("Ask the AI" next to "Search the register") that keeps gold text - and a later
testing-failed round with the owner went further and made the border match the gold text
too, overriding the earlier "tone the border down" call.

**The shape of the task:** a BACKLOG-workflow dispatch whose entire real scope, once
investigated, turned out to require zero code - only a documentation update to a
*different* task's description so the tracker text matches already-shipped, already
human-reviewed code (PR #1332, per `a client-insights-outline-button-1625-pr1332-dual-button-system.md`).

**What was done instead of writing a spec:** verified the current decision directly in
`wordpress/theme/assets/css/brand-home.css` (the `.is-secondary` rule carries its own
inline comment recording the full 01-09-call-then-testing-failed-override history - this
IS a durable record, just not indexed/visible from the ticket), cross-checked it against
`AGENT_PROGRESS.md`'s two entries for 869etqyp2, then:
1. PUT an appended "Known exception" section onto task 1625's own description (never
   destructively rewrote the existing spec - appended, preserving everything).
2. Posted a short comment on 1625 linking back to 3004.
3. Rewrote 3004's own description as an incident/resolution record (not a
   Problem/Solution spec for a future implementer, since there is no future implementation
   step), set value/effort/intent_confidence, and moved 3004 straight to `testing` -
   no PR, no worktree, no code diff.

**Why this beats writing a Definition-of-Ready spec:** the investigation that resolves
"which of the two conflicting texts is right" already produces the exact text needed to
fix the wrong one. Writing a spec instead ("Problem: ticket says X, code says Y, Done
when: they agree") would hand a future TODO-dispatch agent the SAME investigation to
redo, for a change that has zero implementation risk (a description PUT, not code) and
was already fully resolved by this session's own reading of the code and its git history.

**How to apply:** when a BACKLOG task's Problem/Solution is entirely "ticket text A
disagrees with ticket/code B, pick a winner and record it" (not "implement a new
behaviour"), and the investigation cleanly resolves which side is correct (i.e. it is
not a live judgment call for the owner - see the Decision Proposal shortcut for that case),
resolve it directly in the same refinement session: update the stale ticket, comment on
both, and close the reconciliation task out at `testing` rather than `refined`. Reserve
`refined` + a spec for cases that actually need a future code change.

**Related:** `a client-insights-outline-button-1625-pr1332-dual-button-system.md` (the
underlying button-system history this ticket text was out of sync with).
