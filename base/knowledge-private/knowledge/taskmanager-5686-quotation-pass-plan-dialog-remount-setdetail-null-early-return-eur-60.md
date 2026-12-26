---
title: TaskManager 5686 - quotation-lane pass (EUR 60) and the real cause of the plan dialog losing its refusal reason
source: JengoWork task 5686 (board 3, TaskManager), TODO-labelled dispatch with transition "refined -> quotation backlog" (automatic fire retry, task 5524), 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, quotation, quoted-cost, dispatch-label, react, remount, task-detail-panel, plan-sprint-dialog]
relevance_to_jengo: the session that builds 5686 (read the cause first); any dispatch whose live status is `quotation backlog`; any React panel that early-returns a loading state while it refetches
---

# 5686 - priced at EUR 60, not built

## Dispatch
Prompt said "TODO ... requires implementation"; the live status was `quotation backlog` and the prompt's Description block was
the LANE text ("An agent prepares the estimate ... sets QuotedCost and moves the task to quotation approval"). Same trap as
[[taskmanager-quotation-lane-pass-how-to-quote-eur-20-per-effort-point-492-passwordmanager-startup-patches-not-ef-migrations]]:
live status beats the label. No worktree, no PR, no code. The two earlier comments on the task were an automation failure notice
(`no_capacity` on the prioritization fire) and the owner's "Skipped Schedule on purpose".

Steps that worked first time: `PUT {"quoted_cost": 60}` alone (effort already 3, so no stale quote; response `quote_status: valid`,
`quote_version: 1`) -> comment led with `**What I need from you:** ...` -> `PUT {"status":"quotation approval"}` (200, no `err`/`gate`)
-> re-GET showed status, 60.0, valid, and the comment. 60 = effort 3 x EUR 20, the same rate every valid quote on board 3 uses.
Duration went into the comment (there is no duration field): about half a working day of agent time, ~1 calendar day to testing.

## The cause, so the build session does not re-derive it (origin/develop)
- `TaskDetailPanel.tsx` load effect (~l.397) runs `setDetail(null)` first on EVERY `detailRefresh` change, then refetches.
- `if (!detail) return <p>loading</p>` (~l.763) then replaces the whole panel body, so everything rendered below it is unmounted.
- `PlanSprintDialog` is rendered below that (~l.1393, under `planOpen`) and `onPlanned` bumps `detailRefresh`. The dialog's own
  `result` state (the server's "blocked" reason) dies with the unmount and the dialog comes back as a fresh form.
- `planOpen` itself lives in the panel, which is not unmounted, so the dialog reopens; only its internal state is lost.
- Fix shape: keep the dialog outside the detail-gated body (JSX may sit above the early return; hooks may not), using the item id plus a
  board id captured when it opened; or lift `result` into panel state. Success path (all planned, no reason) must still close and refresh.
- Default board with the quotation step on: a Refined task is refused with "refined cannot move directly to planned (quote before planning)".
- PR #458 (Plan button restore) is not the cause; the wiring is the same as the original sprint-dialog commit.

## Why effort stays 3
One frontend file plus a test, no server work, but the remount is shared by many refresh paths, so the success-path tests need to
prove the dialog still closes. Not 2 (that test is the real work), not 5 (no new component, no API).
