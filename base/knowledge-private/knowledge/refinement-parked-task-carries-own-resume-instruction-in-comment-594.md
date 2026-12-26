---
title: A backlog task parked on an open decision can carry its own resume instruction in a comment — check before re-running Phase 2
date: 2026-08-28
task: 594 (TaskManager/JengoWork board 3)
tags: [refinement, needs-input, resume-instruction, comment-thread, hard-predecessor]
---

## What happened

Task 594 ("[F1.2] Bouw de schatting-akkoord-flow") sat at `backlog` (orderindex 0) — a
status that, per the LIVE-STATUS GUARD, normally means "proceed with the full refinement
procedure from scratch." But the description already contained a complete, well-formed
Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes spec, and the comment
thread told the real story:

1. A prior session had already done full Phase 2 investigation, written the spec, discovered
   it was blocked on a HARD PREDECESSOR (task 598's still-open "hosting-keuze" decision — will
   the customer accord-button/status-page live inside TaskManager or a separate customer app
   with its own login?), and posted a comment ending with an explicit resume instruction:
   *"Zodra 598 de hosting-keuze maakt kan dit direct naar refined."*
2. the owner later answered the open decision directly in comments on BOTH 598 and 594: it stays
   inside TaskManager, as a new less-technical "customer mode" within the same app — no
   separate app, no SSO.
3. Task 598 itself was still `needs input` (other open items — execution machine, payment
   provider — remain), but 594's own Technical notes already established those don't block 594
   (its scope stops at reaching "in uitvoering" status, no real execution needed).

## The pattern

A task parked below `refined` because of a genuine open decision doesn't always need Phase 2
re-run from zero on the next dispatch. If a prior session's comment names the EXACT condition
that unblocks it and states what to do once met ("once X, go straight to refined"), check that
condition first:
1. Read the blocking predecessor task's current state — is the SPECIFIC named decision (not
   necessarily the whole predecessor task) now resolved?
2. If yes: update only what the resolved decision changes (rewrite the affected Solution/
   Done-when/Technical-notes lines, drop the now-satisfied HARD PREDECESSOR item), post one
   comment naming the resolution, and move straight to `refined` — no full re-investigation.
3. This is a narrower, comment-driven version of the existing HARD PREDECESSORS convention:
   the earlier session already did the pitfall-#13-style gating correctly (named the specific
   sub-decision, not the whole task, as the blocker) — this session's job was just to check
   whether that specific sub-decision landed.

## Why this saves cycles

Without checking the comment thread's resume instruction first, a session could easily
re-run the entire Phase 2 codebase analysis a second time on a spec that was already
correct and complete except for one paragraph — wasted work, and risk of drifting from the
prior session's already-verified technical claims (POST /api/intake/task, LaneKind.HumanOnly,
VerifyGateService.cs) by re-deriving them independently.

## Reuse

Any JengoWork/ClickUp refinement dispatch on a `backlog`/`needs input` task whose description
is already a complete, well-formed DoR (not a placeholder) should treat that as a signal a
prior session already finished Phase 2 — read the comment thread for a stated resume condition
before re-investigating from scratch. See also `jengowork-board3-f-cluster` conventions and the
existing HARD PREDECESSORS guidance in `skills/clickup-refinement.md`.
