---
title: Upstream-dependency blocker — orchestrator queues TODO whose ClickUp dependencies are unmet
source: task 869d7xu19 — Step 5 GSC ingestion, pSEO Velocity series, 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [orchestration, jengo-agi, dependencies, anti-pattern, multi-step-series]
relevance_to_jengo: Multi-step planned work (pSEO Velocity 1-18, future umbrella tasks) needs upstream-aware queueing. Otherwise agents either waste cycles diagnosing or create speculative PRs that conflict with the upstream's intended diff.
---

# Upstream-dependency blocker pattern

## Core Claims

1. ClickUp's `dependencies` array on a task encodes hard prerequisites: entries with
   `type: 1`, `task_id == THIS task`, `depends_on: <UPSTREAM_ID>` mean THIS task is
   blocked-by UPSTREAM.
2. The orchestrator's TODO poll does NOT inspect dependencies — it queues any task whose
   own status is `todo`, regardless of upstream status.
3. For multi-step planned series (pSEO Velocity 1-18, with Step N+x depending on Step N's
   migrations or services), this surfaces as: agent picks up Step 5 while Step 3 is still
   `todo`. Step 5's Definition of Done literally cannot be checked off until Step 3 lands
   the migrations.
4. Two failure modes if not short-circuited:
   - Agent diagnoses the blocker mid-implementation (waste of cycles).
   - Agent decides to "include the upstream's work too", creating a PR with duplicated
     domain models / EF migrations / services that will merge-conflict with whichever
     upstream PR lands second.

## Detection — concrete steps

```
curl -sH "Authorization: API_KEY" \
  "https://api.clickup.com/api/v2/task/<TASK_ID>?team_id=<TEAM>"
```

Inspect `dependencies[]`. For each entry where `task_id == TASK_ID` AND `type == 1`:

```
curl -sH "Authorization: API_KEY" \
  "https://api.clickup.com/api/v2/task/<depends_on>?team_id=<TEAM>"
```

If the upstream's `status.status` is NOT in `{review, testing, done, closed}`, this task
is structurally blocked. Move to `blocked` (terminal), post a comment listing each unmet
upstream + the DoD line(s) tied to it.

## Why `blocked` (not `needs input`)

`needs input` signals "human must clarify." The upstream-task case doesn't need human
clarification — the orchestration itself just has to wait for the upstream to land.
`blocked` matches the semantics and stays terminal so the orchestrator's auto-blocker
logic respects it (won't re-queue).

## Architectural fix — short-circuit added 2026-05-10

`jengo-agi/Services/AgentCoordinator.cs` → `BuildTodoTaskPrompt` now contains an
UPSTREAM-DEPENDENCY SHORT-CIRCUIT block (after the REVIEW-STATUS MISFIRE check). It
instructs the agent to:
1. Inspect dependencies up front.
2. If any upstream is non-terminal-success, post one comment + move to `blocked`.
3. Do NOT speculate the upstream's tables/services in this PR.

## Connections to existing knowledge

- `orchestrator-review-status-reque-loop.md` — sister pattern: orchestrator polling
  ignores status semantics. Same root cause class (poll layer doesn't read enough
  ClickUp metadata before dispatching).
- `refinement-orchestration-context-vs-task-body-vs-repo.md` — agent-facing prompts
  must encode the metadata orchestrator polling skips.

## Observed instance

Task 869d7xu19 (Step 5 — Wire GSC ingestion). `dependencies[]` showed
`type=1, task_id=869d7xu19, depends_on=869d7xu14`. Step 3 (869d7xu14) status: `todo`.
Step 5's DoD explicitly says "Step 3 migrations merged (this is blocked-by)." Required
domain models (`Sprint`, `GscMetric`, `WebsiteGscConnection`) confirmed absent in
`backend/` via grep. Action: comment + move to `blocked`. No PR created.

## Refinement 2026-05-28 — prose-only dependencies (no API `dependencies` entry)

Task 869dfmwq7 ([MVP-2.2] Verify FAQ display) had `dependencies: []` in the API
response but the description body contained `## Depends on\nMVP-2.1 (faq_enabled
flag fix)`. The orchestrator's API-only check would have green-lit implementation.

Detection gap: the SHORT-CIRCUIT block as-written in `AgentCoordinator.cs` reads
the `dependencies` array but does not scan the description prose. The agent must
ALSO:
1. Grep the task description for `Depends on`, `Blocked by`, `Requires`, `After X
   (lands|ships|fix)`. The MVP-numbered series writes prose dependencies between
   sub-tasks even when the ClickUp UI link is omitted.
2. When a prose dependency names another task by NAME (not by ID), resolve it via
   `GET /list/<LIST_ID>/task?...` and substring-match `name`. The MVP-2.2 task said
   "MVP-2.1" — the lookup found `869dfmwpy [MVP-2.1] Push faq_enabled flag…`.
3. Apply the same terminal-status check on the resolved upstream. If non-terminal,
   `blocked` + consolidating comment, same as the API-dependency path.

Why prose dependencies exist: when a human breaks a single problem into a numbered
sub-task series (MVP-2.1/2.2, Step N/N+1), the linkage is semantic. ClickUp's UI
linkage is a separate manual action people skip. The text is authoritative; the
API `dependencies[]` is incidental.

## Actionable takeaway

Before any TODO-flow agent does worktree allocation, it should verify upstream deps
via BOTH the API array AND a prose scan of the description for the patterns above.
Cheap (~1-2 curl calls), prevents both wasted cycles AND cross-PR conflicts.
