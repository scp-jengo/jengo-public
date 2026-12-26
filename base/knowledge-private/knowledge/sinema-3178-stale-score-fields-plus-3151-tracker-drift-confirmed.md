---
title: Backlog task had non-refinement-stage score fields already set from an abandoned prior pass; 3151 tracker-drift reconfirmed
task: 3178
date: 2026-09-14
tags: [clickup-refinement, jengowork, sinema, score-fields, stale-state, tracker-status-drift]
---

# Finding 1: implementation_confidence / review_confidence already non-null on a task that never left backlog

Task 3178 (Sinema) arrived at this refinement session still in `backlog`, with exactly one
comment, but `value=8`, `effort=3`, `intent_confidence=8`, `implementation_confidence=3` and
`review_confidence=2` were ALL already non-null — despite `implementation_confidence` and
`review_confidence` being fields that, per the standard stage contract, only get set during the
`todo` (implementation) and `review` stages respectively, neither of which this task had ever
reached (no PR, no comment referencing one).

Reading the one existing comment (id 12799) explained it: a prior session had already done real
refinement-quality analysis and left it as a *comment* ("... ic=3: workflow-integratie") instead
of PUTting it into the task's `description` field, and along the way set score fields using what
looks like the wrong scale for `intent_confidence` (8, which reads as a Fibonacci-shaped value,
not a 0-100 percentage) plus two fields (`implementation_confidence`, `review_confidence`) that
don't belong to the refinement stage at all. The session never completed: description field
untouched, status never moved off `backlog`.

**Pattern**: non-null score fields on a still-backlog task are not proof the task was ever
actually implemented/reviewed — they can be the debris of an abandoned prior refinement attempt
that wrote its conclusions to a comment instead of the task body and set score fields it didn't
own. Before trusting a "pre-seeded" explanation (per the Lango board64 precedent, which only
covers `value`/`effort`/`intent_confidence`), check whether *stage-mismatched* fields
(`implementation_confidence`/`review_confidence` non-null with zero PR/review evidence) are also
set — that's a stronger tell of an abandoned agent session than of a bulk import. Per the
existing rule, this session still only overwrote `intent_confidence` (its own stage's field,
with an honest re-score) and left `implementation_confidence`/`review_confidence` untouched
since they were already non-null and this session had no evidence to justify touching them.

# Finding 2: task 3151's tracker status re-confirmed stale (third documented instance)

Task 3151 ("Paid-generation approval gate...") is a named predecessor in 3178's description.
Its JengoWork tracker status is still `backlog`, but `git log origin/develop` on
`<github-org>/sinema` shows it shipped as PR #44 (`7627bde`), merged before this session started.
This is the same Phase-ticket tracker-status-drift pattern documented in
`sinema-board27-repo-mapping-and-phase-ticket-status-drift.md` (task 1022) and
`sinema-3179-refinement-jengoagi-resume-chat-reuse-plus-desc-cap-check.md` (also 3151, same
day) — third confirmed instance of the same ticket or pattern. Treated as settled going forward:
on this board, `git log origin/develop` is authoritative for "is X built", the tracker status is
not, full stop — no further verification of this specific pattern is needed on this board,
just apply it.

# Reusable takeaway

When a "hard predecessor" task's own tracker status disagrees with `git log origin/<default>`
on Sinema (board 27), trust git. When a backlog task already has score fields set, check which
*stage* each field belongs to before assuming a prior session's numbers are trustworthy —
stage-mismatched fields are a stronger signal of an abandoned session than of intentional
pre-seeding.
