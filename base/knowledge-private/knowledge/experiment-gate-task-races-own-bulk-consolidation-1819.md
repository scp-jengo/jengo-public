---
title: Auto-generated experiment-gate TODO task races its own bulk-consolidation task
source: JengoWork task 1819 (jengo-agi TODO dispatch), 2026-09-06
type: pattern
date_integrated: 2026-09-06
tags: [experiment-gate, jengowork, race-condition, consolidation, status-routing]
relevance_to_jengo: the daily experiment-gate scanner (task 1117) auto-files one JengoWork task per unproposed harness commit — a burst of commits produces a burst of tiny todo tasks, all fair game for individual TODO dispatch even after a human/agent has already rolled them into one collection task.
---

# Auto-generated experiment-gate TODO task races its own bulk-consolidation task

## Core Claims

1. The experiment-gate scanner (`ExperimentGateService`) files ONE auto-generated `[experiment-gate]`
   task per harness commit missing a `session.experiment_proposed` event — a single busy day in
   `jengo-system-private` can produce 30+ of these, each landing straight in `todo` with no
   value/effort/confidence scores (a violation of the "agent-created tasks belong in refined"
   convention).
2. A later cleanup pass (human-directed, "dedupe + enforce lane/score rules") can consolidate all
   of them into one CONSOLIDATED collection task in `refined`, intending to mark the 35 originals
   `obsolete` and point them at the collection task.
3. `obsolete` on JengoWork resolves to the same human-only `LaneKind` as `done`/`closed` — an agent
   cannot actually set it (`PUT status=obsolete` 200s with an `err` body, status unchanged). The
   consolidation pass can therefore post its "obsolete, see task N" comment successfully while the
   status PUT silently fails, leaving the original task still sitting in `todo`.
4. Because it's still `todo`, the orchestrator's normal TODO dispatch can pick the same original
   task up independently, in parallel with (or slightly after) the consolidation pass — a real
   race, confirmed by comment timestamps 16 seconds apart on task 1819.
5. The dispatched session's own Step 0 (0-comment fetch) can genuinely see 0 comments if it fetches
   before the consolidation comment lands — the race isn't hypothetical, it's the normal execution
   order for a same-second dispatch.

## Key Concepts

- **Consolidation without a successful status change**: a comment saying "this is obsolete, see
  task N" is not proof the status changed — same class of gap as an un-actuated watchdog
  recommendation elsewhere in this codebase (`clickup-left-for-human-handoff-never-actuated`-style).
- **Atomic work still counts even when the task is superseded**: the specific commit
  (`ed545bb4`) this task named was one line item in the collection task's own checklist. Doing the
  narrow fix (append the missing `experiment_proposed` event) was not wasted — it directly closed
  that checklist item, regardless of which task ID gets credit.

## Implications for Jengo

- When the MANDATORY VERIFY-BEFORE-REPORT re-fetch (already required by the TODO-dispatch prompt)
  turns up a comment you didn't expect, don't just log it and move on — read it in full. Here it
  named a specific collection task (2538) with an explicit claim ("obsolete, replaced by...").
  That's actionable: fetch the named task and reconcile, don't just note the surprise.
- The JengoWork-specific guidance ("use `testing`, not `obsolete`, for a duplicate whose
  underlying work is verified/merged elsewhere") applies here even though the "duplicate" framing
  usually implies a competing PR — a consolidated-into-a-checklist-item task is the same shape:
  the work is real, small, and already shipped; `testing` is the correct terminal status, not a
  second attempt at `obsolete`.
- Cross-reference back to the collection task: post one comment there naming which checklist item
  is done and how, so whoever eventually works the collection task doesn't redo it. This is cheap
  (one comment) and prevents the exact kind of duplicate-effort loop this whole gate exists to stop.

## Connections to Existing Knowledge

- `jengowork-testing-status-server-blocked-review-is-ceiling.md` — the `testing`-not-`obsolete`
  routing rule this pattern reuses.
- `watchdog-auto-block-marker-mismatch.md` / `clickup-left-for-human-handoff-never-actuated-as-assignee.md`
  — same underlying failure mode (a recommended status change that never actually landed) in a
  different guise.
- `fresh-concurrent-dispatch-race-at-closing-comment.md` — the general PRE-POST RACE RE-CHECK
  pattern; this is a specific instance where the race artifact was a bulk-consolidation comment,
  not a sibling session's own completion comment.

## Actionable Takeaways

- If `ExperimentGateService`/the daily scanner is ever revisited: consider batching multiple
  same-day harness commits into fewer auto-filed tasks (or filing them directly into a
  scored/refined lane) to reduce the surface area for this exact TODO-vs-consolidation race.
- No harness change needed right now — this is a one-off race, correctly resolved by completing
  the atomic fix and cross-linking, not a systemic bug worth a new rule.

## Update 2026-09-06 (task 1818, sibling of 1819, same collection task 2538)

A second sibling task in the same 35-task consolidation batch (`1818`, commit `a3379928`) showed a
variant this doc's original claim #3 doesn't fully cover: a fresh `GET /task/1818` at TODO-dispatch
time returned `status.status: "obsolete"` — the consolidation's status PUT had NOT silently failed
this time, it had actually landed. The TODO dispatch fired anyway. This means the race isn't only
"the obsolete PUT no-ops so the task is still visibly `todo`" (claim #3) — the orchestrator's TODO
queue can dispatch a task that is ALREADY sitting in a terminal `obsolete` status, i.e. the dispatch
decision is made from a stale snapshot/queue entry taken before (or independent of) the live status.
Don't assume "status already reads obsolete" means no real work remains, either: task 2538's own
checklist still named commit `a3379928` as an open item, so the atomic fix (append the missing
`session.experiment_proposed` event) was done exactly as in the original case — cross-linked on both
1818 and 2538, no status PUT attempted on 1818 itself (already correctly terminal, nothing to fix).
