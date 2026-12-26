---
title: Event-log system is live — SCHEMA.md + 3 wired role emitters (task 1116)
source: JengoWork task 1116 implementation session, 2026-09-01
type: discovery
date_integrated: 2026-09-01
tags: [jengo-agi, event-log, agentcoordinator, dispatch-prompts, jsonl, clickup-refinement]
relevance_to_jengo: first structured, machine-queryable record of Jengo's own history — foundation for tasks 1117-1119
---

# Event-log system is live: SCHEMA.md + 3 wired role emitters

## Core Claims

1. `jengo-knowledge-private/events/SCHEMA.md` now exists — the shared JSON shape (`ts`,
   `role`, `event`, `task_id`, `refs`, `payload`, `outcome`) for append-only, per-role JSONL
   streams (`events/<role>.jsonl`, one file per role so parallel agents never contend on the
   same file).
2. ~12 event types are documented across the 6 roles named in task 1116: `session`,
   `clickhub-coder`, `reviewer`, `refiner`, `deploy`, `guardian`. Only the first 3 are wired
   to actually emit yet.
3. `jengo-agi`'s `AgentCoordinator.cs` (PR #134, `<github-org>/jengo-agi`) now instructs every
   dispatched session to append events at specific points:
   - `BuildSelfImprovementStep` (the shared wrap-up text interpolated into all 4 dispatch
     types) appends one `session.completed` line as new **Step I**, after Step H.
   - `BuildTodoTaskPrompt` appends `clickhub-coder.started`/`pr_opened` right after the
     draft PR exists, and `clickhub-coder.completed`/`pr_merged` right after the
     MANDATORY VERIFY-BEFORE-REPORT re-fetch confirms the status change landed.
   - `BuildReviewTaskPrompt` appends `reviewer.verdict` right after posting the verdict
     comment, before the final `Execute now for task` line.
4. The task's own "Design:" citation (`jengo-knowledge-private/proposals/2026-08-event-log-
   knowledge-graph/DESIGN.md`) does not exist — already flagged by a prior refinement
   session (see Connections below); this implementation is grounded in 1116's own
   Done-when/Technical-notes list instead.

## Key Concepts

- **Why per-role files, not one shared log:** the task's own rationale — "so parallel
  agents never contend on the same file." Any future consumer (the nightly knowledge-graph
  job in #1118) reads across all `events/*.jsonl` files, not one.
- **`outcome` field semantics:** `"n/a"` for events with no pass/fail result yet (e.g.
  `*.started`, `*.pr_opened`); `"success"`/`"partial"`/`"failure"` once a result exists.
  `reviewer.verdict` treats `changes_requested` as `"partial"` (the PR isn't dead), not
  `"failure"`.
- **This is dogfooding, not just spec-following:** the wrap-up instructions this very task
  edited are the SAME instructions this implementation session itself was run under —
  `BuildSelfImprovementStep` is literally the text that told this session to run
  jengo-integration and check the session counter.

## Implications for Jengo

- Tasks #1117 (rule/skill change gating), #1118 (nightly knowledge-graph projection reading
  `events/<role>.jsonl`), and #1119 (per-identity experience digests) can now build against a
  REAL schema and 3 REAL data sources instead of a hypothetical one. #1118 in particular
  should read `events/SCHEMA.md` directly rather than re-deriving field names.
- `refiner` (BACKLOG dispatch), `deploy`, and `guardian` (WATCHDOG dispatch) roles are
  documented in SCHEMA.md with their event types but NOT wired — a future task wiring one of
  those should add the emitter instructions to `BuildBacklogTaskPrompt`/`BuildWatchdogPrompt`
  (or a deploy-specific script) following the exact same pattern used for the 3 wired roles,
  not invent a new shape.
- No query tool exists yet — reading a role's file back is a plain `python -c "import json;
  ..."` over JSONL until #1118 ships.

## Connections to Existing Knowledge

- [[event-log-knowledge-graph-cluster-design-doc-missing-1116-1118]] — the missing DESIGN.md
  citation this task (and its siblings) shared; this doc records that 1116 itself is now
  implemented and unblocks 1118's HARD PREDECESSOR.

## Actionable Takeaways

- A future session picking up #1117/#1118/#1119 should read `events/SCHEMA.md` first, not
  search for the missing DESIGN.md (confirmed absent twice now, by two independent sessions).
- Full proof that these emitters actually fire during unattended real dispatches needs a real
  jengo-agi redeploy (PR #134 was verified via `dotnet build`/`dotnet test` + hand-appended
  sample lines, not a live dispatch) — say so explicitly in any follow-up rather than assuming
  it works end-to-end untested.
