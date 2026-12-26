---
title: A deferred-option follow-up ticket's own "only pick up if the owner wants X" clause is not automatically a needs-input gate — check for an already-refined sibling first
source: JengoMail task 3011 refinement session, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [clickup-refinement, jengowork, needs-input-gate, jengomail, decision-proposal-followup]
relevance_to_jengo: extends the existing predecessor-chain-is-not-needs-input family of findings to a related but distinct shape — a follow-up ticket whose OWN body carries an explicit human-confirmation clause.
---

# A deferred-option ticket's built-in "only if the owner wants it" clause is not itself a needs-input trigger

## What happened

Refining task 3011 ("Briefing: meerdaagse inhaalslag voor grote mail-achterstand (optie
B)"), the description ended with: "Alleen oppakken als the owner de achterstand daadwerkelijk
wil laten inlopen door de agent zelf; anders is optie C (losse handmatige actie) genoeg." Read
in isolation, this looks exactly like the "genuine either/or that only the owner can answer"
pattern the refinement procedure calls out for `needs input` treatment — it names an explicit
precondition on a human's want.

Two things resolved it as `refined` instead:

1. **The originating decision-proposal (task 1463) already answered this at the parent
   level.** The comment thread showed the owner was asked A/B/C with a clear
   effort/risk trade-off, replied "A and make new tasks for the followup" — meaning: ship the
   cheap option now, and just *capture* B and C as backlog for whenever they're wanted, not
   "come back and ask me to choose between B and C right now." Task 3011 (option B) and 3012
   (option C) exist *because* that decision was already made; they are not an open fork
   awaiting resolution, they are two alternative deferred implementations sitting in backlog
   until priority dictates picking one.
2. **A sibling ticket from the same decision (task 3012, option C) had already been refined
   by a prior session** with an almost identically-worded conditional ("PRECONDITIE ...
   controleer live het aantal oudere ongelezen berichten of vraag kort na bij the owner")
   embedded in its Technical notes section, status `refined`, not `needs input`. That's
   direct, already-adjudicated precedent for how this exact family of ticket should be
   handled.

Given both, 3011 was refined normally: full Problem/Solution/Done-when/How-to-test/How-to-review
spec, with the "only build this if the owner confirms he wants automatic catch-up rather than
3012's manual sweep" condition folded into a `PRECONDITIE` note at the end of Technical notes
(mirroring 3012's exact structure) — not sent to `needs input`.

## The actual lesson

A conditional clause inside a ticket's own body ("only pick up if X") is not automatically the
kind of open decision the needs-input gate exists for. Ask two things before treating it as
one:

- **Was this decision already made at the parent/originating ticket, with this follow-up
  filed specifically as a deferred, not-yet-prioritized option?** If the human's answer to the
  original A/B/C-style decision proposal was "ship the cheap one, file the rest as backlog,"
  that already resolves *when* to revisit B/C — it's a priority call for whoever triages
  backlog next, not a standing question this refinement pass needs to re-ask.
- **Does a sibling ticket from the same decision thread already show how this was
  handled?** Check for it the same way the predecessor-chain family already recommends
  (`refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md`): grep
  the list/board for tickets referencing the same originating task ID before drafting. A
  sibling refined with the condition captured as a Technical-notes precondition rather than a
  needs-input bounce is direct evidence for how this one should go too.

If neither holds — the parent decision never named this option as deferred-for-later, or no
sibling precedent exists — the clause may still be a genuine open decision and `needs input`
with a Decision proposal remains correct. This note narrows one specific look-alike case, it
doesn't remove the needs-input gate itself.

## Connections to Existing Knowledge

- `refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` — same
  family of mistake (escalating to needs-input from surface pattern-matching instead of
  checking whether the fork was already resolved by precedent), different trigger shape
  (predecessor chain there, embedded conditional clause here).
- `refinement-decision-proposal-not-bare-diagnosis-1573.md` — the general rule that a genuine
  open decision still needs a proposal, not a bare bounce; this note is about correctly
  recognizing when a clause is *not* that kind of decision in the first place.
- `jengomail-morning-briefing-1463-needs-input-decision-abc.md` (memory) — the parent
  decision-proposal thread this ticket's precondition traces back to.

## Actionable Takeaways

- When a backlog ticket's body contains an "only pick up if [human] wants X, otherwise [cheaper
  alternative] is enough" clause, check whether it originated from an already-answered
  decision-proposal on a parent/predecessor task before treating it as a fresh needs-input
  trigger.
- Search for sibling follow-up tickets filed from the same decision (same parent task ID
  referenced in the description) — if one is already `refined` with the same kind of clause
  captured as a Technical-notes precondition, match that pattern rather than re-deriving from
  first principles.
- When this pattern applies, put the condition in a `PRECONDITIE`-style line at the end of
  Technical notes (what to check / confirm before starting implementation) rather than omitting
  it — the gate itself is still real, it just gets enforced by whoever picks up the ticket next
  instead of by a needs-input round-trip now.
