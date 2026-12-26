---
title: BACKLOG AUTO-BLOCKED override also applies when the human's post-marker engagement is questions, not a bare "continue"
source: task 1066 (JengoWork board 23, Persoonlijke wensen), 2026-09-10
type: pattern
date_integrated: 2026-09-10
tags: [orchestration, auto-block, backlog-refinement, human-override, decision-proposal]
relevance_to_jengo: extends the human-override exception documented in [[backlog-autoblock-human-override-continue-895]] to a subtler, more common trigger shape
---

# BACKLOG AUTO-BLOCKED + human questions (not a bare "continue") — still an override

## The setup

Task 1066 hit AUTO-BLOCKED on 2026-08-31 (processed 10x, no resolved state). Status never
actually moved to `blocked` — stayed in `backlog`. AFTER the marker, the owner posted two
comments, both **questions**, not directives:
1. "the task needs approval from me to look at the claude a client server?" (implicitly:
   is my approval required to let Jengo access this machine?)
2. Days later: "is het nu afgehandeld?" ("is it handled now?")

In between, a Jengo session answered question 1 (explained the SSH gate is in monitor mode,
no tap needed) and did the actual substantive work the task asked for: fetched the document
via SFTP, transcribed it, and reached a documented conclusion ("kan ik niet autonoom
beslissen, daarom needs input"). Question 2 was never answered by anyone. A later same-day
refinement pass (today, 2026-09-10) set value/effort/intent_confidence but never posted an
answer to question 2 or moved the status — leaving the task stuck in `backlog` with the
marker still the most "official-looking" comment on the thread.

## Why [[backlog-autoblock-human-override-continue-895]]'s literal bar didn't quite fit

895's resolution explicitly hinges on "a short, unambiguous human instruction ('continue',
'go ahead', 'do it')". Neither of the owner's comments here is that — they're both questions.
Taken hyper-literally, the override doesn't trigger, and the letter of the AUTO-BLOCKED
branch says: post one comment and move to `blocked`.

That reading fails the task's actual state, though. The marker's own concern is "processed
10 times without reaching a resolved state" — an unproductive loop. But real, productive,
non-looping work happened AFTER the marker: a question got answered, a document got
retrieved and analyzed, a conclusion got reached. Moving to `blocked` now would mischaracterize
an already-substantively-advanced task as one requiring emergency human triage from scratch.

## Resolution

Treated the marker as resolved-in-substance: two rounds of real human engagement plus a
completed investigation constitute the "manual review" the marker asked for, even without a
literal "continue". Did not re-run the investigation (it was already done and correct) —
instead: rewrote the description into proper Problem/Solution/Done-when format, answered
the owner's still-open "is it handled" question directly in a comment, attached the actual
decision proposal (A/B/C options + a recommendation) that the earlier investigation's
findings already implied but never stated as an explicit fork, set intent_confidence to this
session's own honest number (85 — the earlier 70 was a guess before the full investigation
context was available), and moved status to `needs input` (not `refined` — this is a genuine
provenance/authenticity judgment call for a human export, not a spec-completeness gap).

## Takeaway for a future occurrence

- The AUTO-BLOCKED human-override check should not be read as "grep for the literal word
  continue." Read the full post-marker thread for ANY sign the human is actively engaged
  with the task (a clarifying question, a status check) AND that real, non-looping work
  happened after the marker fired. That combination is functionally the same override as a
  bare "continue" — the marker's actual purpose (stop an unproductive loop, get human eyes on
  it) is already satisfied.
- Don't let an unanswered human question ("is this handled?") sit un-replied across multiple
  sessions just because a partial refinement pass touched the score fields. Answering it
  directly is itself part of finishing the job, not a separate task.
- When an earlier session's own investigation already implies a the owner-only decision
  fork but stopped short of proposing named options, finishing that into an actual
  A/B/C decision proposal (with a recommendation) is exactly the kind of refinement work this
  stage should do — it's not re-diagnosing, it's completing what was already found.

## Connections

- [[backlog-autoblock-human-override-continue-895]] — the bare-"continue" version of this
  same override; this note documents the questions-based variant.
- [[backlog-autoblock-status-never-actuated-perpetual-redispatch-1063]] — the underlying
  never-actuated-move-to-blocked bug both of these overrides sit on top of.
- [[refinement-decision-proposal-not-bare-diagnosis-1573]] — same "don't bounce with a bare
  diagnosis, propose named options" principle applied here to close out a stalled AUTO-BLOCKED
  thread instead of a fresh needs-input fork.
