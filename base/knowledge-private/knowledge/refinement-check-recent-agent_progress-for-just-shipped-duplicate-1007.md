---
title: A freshly-typed backlog ticket can duplicate a feature shipped days ago on the same repo — check the repo's own recent AGENT_PROGRESS.md/merged PRs before drafting a spec
date: 2026-08-30
task: JengoWork 1007 (Jengo AGI board / taskmanager repo)
category: refinement
confidence: 0.75
---

## What happened

Task 1007 asked for two things: "delete an inactive board, as admin" and "switch between
showing/hiding inactive boards." Both read as plausible net-new backlog items — no migration
footer, no cited PR, no bulk-import batch markers (pitfall #10's usual triggers), just a short
human-typed sentence.

Phase 2 investigation (reading `TaskManager.Api/Controllers/BoardsController.cs` and
`frontend/src/BoardView.tsx` directly) found the first half — admin-gated `DELETE
/api/boards/{id}` plus a "Delete board" button visible only to admins — fully built, tested
(4 new integration tests), Playwright-verified, and merged via PR #16. `taskmanager/AGENT_PROGRESS.md`
had a dated entry for it: **`## 2026-08-28 — JengoWork task 849`**, two days before task 1007 was
filed (`date_created` corresponds to 2026-08-30). The build-agent's `build-status.json` confirmed
the deployed commit is a descendant of that fix, i.e. it's live in production right now, not just
merged to a branch.

The second half (a sidebar toggle to hide inactive boards) had no such history — genuinely unbuilt.

## Why the existing checks didn't catch this automatically

- The "SHORTCUT — ALREADY-SHIPPED CHECK" in the orchestration prompt only fires on an
  `"Evaluate & merge PR #N"`-style title — task 1007's title was a plain feature request, not that
  shape.
- Pitfall #10 (identical-twin duplicates) is scoped to *bulk-imported* lists with byte-equal
  bodies — this was a one-off, freshly human-typed ticket on a normal (non-bulk) list.
- The migration-footer check and sibling-disposition check both require an explicit
  `Migrated ... original task <id>` footer or a shared creation-batch timestamp — neither applies
  to an organically-typed new ticket.
- None of these were the wrong check to run; the gap is that *none* of them cover "a human filed
  a ticket for something an agent shipped a couple of days ago, without knowing." On a repo where
  Jengo itself is shipping several PRs a day (taskmanager: 43 tests → 50 tests across a handful
  of days), this is a real, recurring possibility, not a one-off fluke.

## The generalizable check

Before drafting a spec for **any** feature-request-shaped backlog ticket (not just ones matching
an existing shortcut trigger), grep the target repo's own `AGENT_PROGRESS.md` (or equivalent
running changelog) for keywords from the ticket body — cheap, and it directly answers "did an
agent already build this, recently, on this exact repo?" If a match is found:

1. Confirm it's actually live, not just merged to a feature branch: `git merge-base --is-ancestor
   <fix-commit> origin/<default-branch>` AND cross-check the repo's build-agent `build-status.json`
   deployed commit is a descendant of the fix commit (merged-to-main alone isn't enough evidence if
   the repo has a separate deploy step).
2. If the ticket is a *pure* duplicate: treat like the existing "Evaluate & merge PR #N" shortcut —
   post the reconciliation comment, skip refinement, move directly to the repo's terminal-verified
   status (`review`/`testing` equivalent), do not draft a spec.
3. If the ticket is *partially* a duplicate (this case): post one comment naming exactly what's
   already shipped and where, then refine normally but narrow Problem/Solution/Done-when to only
   the real remaining gap — same disposition family as the partial-false-premise pattern
   (`refinement-partial-false-premise-vs-total-fabrication-disposition.md`), just the mirror image
   (real feature already exists, vs. a claimed feature that never existed).

## Connections

- [[refinement-partial-false-premise-vs-total-fabrication-disposition]] — same "don't escalate to
  needs-input over a partial issue, narrow the spec instead" disposition, opposite direction
  (false premise vs. already-shipped)
- [[refinement-feature-already-built-narrow-to-connective-tissue-gap]] — same narrowing move for a
  ticket whose Solution over-assumes greenfield work
- [[refinement-migrated-ticket-original-task-id-reveals-stale-existing-prs]] — the existing
  footer-triggered version of "check for a stale/existing PR first," now generalized to tickets
  with no footer at all
