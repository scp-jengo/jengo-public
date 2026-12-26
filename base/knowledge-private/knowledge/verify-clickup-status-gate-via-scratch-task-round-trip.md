---
title: Verify a ClickUp-status-mutating code change via a throwaway scratch task, not a second orchestrator instance
source: task 869efnkj1 (jengo-agi, 2026-08-08)
type: pattern
date_integrated: 2026-08-08
tags: [verification-gate, clickup-api, orchestration-host, jengo-agi, testing]
relevance_to_jengo: reusable verification technique for any future change to jengo-agi's ClickUp-side orchestration logic (status gates, assignment hooks, comment posting)
---

# Verify a ClickUp-status-mutating code change via a scratch task round-trip

## Core Claims
1. jengo-agi has no test project (`find . -name "*.Tests*"` / `*.csproj` returns only the single `JengoAGI.csproj`) — `dotnet build` clean is the only automated evidence available for most changes in this repo.
2. For a change to orchestrator logic that itself talks to the ClickUp API (a status-transition gate, an auto-assign hook, a comment-posting rule), booting a second live jengo-agi instance to test it is unsafe — the box running the verifying session IS usually the live dispatcher for the very task being worked, and a second instance double-dispatches / double-polls the same ClickUp board (established precedent: AGENT_PROGRESS.md 2026-07-31 entry, task 869ec23dj, used an isolated ASP.NET Core TestServer harness instead, for an HTTP-middleware change).
3. For ClickUp-side logic specifically (not HTTP middleware), an even more direct proof is available: replicate the exact HTTP calls the new code makes, by hand, against a real but disposable ClickUp task — created and deleted within the same verification pass. This proves the actual ClickUp API contract (payload shape, response codes, side effects) rather than a mock or a code-reading argument.

## Key Concepts
- **Scratch task**: a ClickUp task created purely for the verification pass, named with a `[SCRATCH-DELETE-ME]` prefix so it's unambiguous if cleanup somehow fails, created in the same list as the real task (so it inherits the same status set) and deleted via `DELETE /v2/task/<id>` at the end.
- **Byte-for-byte replication**: don't approximate the code's HTTP calls — read the actual C# (`PutAsJsonAsync`/`PostAsJsonAsync` bodies, exact JSON field names) and issue the identical `curl -X PUT`/`-X POST` calls with the identical payload shape and identical comment-text template, so the proof covers the real wire contract, not a paraphrase of it.

## Architecture / Mechanism
Applied on task 869efnkj1 (PR #66, `OrchestrationService.EnforcePostSessionStatusRulesAsync`):
1. `POST /v2/list/<listId>/task` with `{"name":"[SCRATCH-DELETE-ME] ...","status":"todo"}` → scratch task id.
2. `PUT /v2/task/<scratchId>` `{"status":"done"}` — simulates an agent session ending with a forbidden status.
3. `GET /v2/task/<scratchId>` → read `status.status.ToLowerInvariant()`, confirm it's in the code's forbidden set (`{done, archive}`).
4. `PUT /v2/task/<scratchId>` `{"status":"testing"}` — the exact call `SetTaskStatusAsync` makes.
5. `POST /v2/task/<scratchId>/comment` with the exact `[STATUS GATE] ...` template text the code posts — the exact call `PostTaskCommentAsync` makes.
6. `GET /v2/task/<scratchId>/comment` — confirm the posted text round-tripped verbatim.
7. `DELETE /v2/task/<scratchId>` — cleanup; response `{"err":"Task not found, deleted","ECODE":"ITEM_013"}` on a follow-up GET confirms removal.
All 5 API calls succeeded exactly as the code's helpers would produce them, which is stronger evidence than a build-clean + code-read alone (per this repo's VERIFICATION GATE), without touching the live dispatcher.

## Implications for Jengo
- When a task's own "How to test" section describes a live, stateful ClickUp interaction ("set a task to done, verify it reverts..."), and there's no test project to encode that as an automated test, don't default to "unverifiable, route to `feedback`" — check whether the interaction can be safely proven against a scratch ClickUp task instead. This keeps the task at `review` (the correct terminal status for a genuinely verified change) instead of under-claiming with `feedback`.
- Always clean up the scratch task (`DELETE`) before ending the session — don't leave disposable verification debris on a real board.

## Connections to Existing Knowledge
- AGENT_PROGRESS.md (jengo-agi repo, 2026-07-31 entry, task 869ec23dj) — the sibling pattern for HTTP-middleware changes (isolated TestServer harness instead of a second live instance). This doc is the ClickUp-API-side analogue.
- `knowledge/headless-full-stack-curl-crud-round-trip-plus-worktree-port-squat.md` and neighboring headless-verification patterns in CLAUDE.md — same family (prove the real wire contract without a browser/second instance), applied to ClickUp's REST API instead of the app's own API.

## Actionable Takeaways
- For any future jengo-agi change that mutates ClickUp task state as its core logic (not just as a side effect), verify with a scratch task round-trip before routing to `review`.
- Read the C# HTTP call bodies directly (don't assume the payload shape) before writing the replicating `curl` calls — a mismatch there would produce false-positive verification.

## Update 2026-09-01 (task 750, jengo-agi PR #135)

The same technique applies verbatim to **JengoWork** (`tasks.a client project.com`), not just ClickUp — `JengoWorkMonitor` mirrors `ClickUpMonitor`'s method shapes exactly (`GetTaskStatusAsync`/`SetTaskStatusAsync`/`GetTaskCommentTextsAsync`/`PostTaskCommentAsync`), so the same byte-for-byte `curl` replication proves the JengoWork side of a dual-source gate (`EnforceCommentGateAsync`, a sibling to `EnforceMachineEvidenceGateAsync`/`[EVIDENCE GATE]`) without needing a second ClickUp API key.

**New gap found: JengoWork's task-level `DELETE /api/v2/task/<id>` also returns HTTP 405**, not just the comment-level `DELETE` (already documented as a separate 405 gap). Task deletion is simply unsupported on this host, same as comment deletion. Step 7 of the original pattern ("DELETE — cleanup") does NOT work for JengoWork scratch tasks and must be adapted: PUT an agent-settable status (`needs input`, NOT `archive`/`obsolete`/`done` — those 403 with "agents cannot move or create tasks in 'closed' lanes") and post one comment explaining the task is scratch/verification debris safe for a human to delete manually. Confirmed on scratch tasks 1146/1147 (board 3) during task 750's live verification.

Also confirmed: JengoWork enforces its own server-side business rules beyond simple status transitions — moving a task out of `refined` 400s with `{"err":"story points must be set before a task can leave refinement"}` unless `story_points` is set first. A scratch task created for a `refined → todo` round trip needs `story_points` set via a preceding `PUT` before the transition will actually apply live.
