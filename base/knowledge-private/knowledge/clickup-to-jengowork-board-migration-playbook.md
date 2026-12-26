---
title: ClickUp → JengoWork board migration playbook (SEO God, first real migration)
source: task 869efw1br, 2026-08-09
type: framework
date_integrated: 2026-08-09
tags: [jengowork, taskmanager, clickup, migration, jengo-agi, project-configuration]
relevance_to_jengo: this is the template for every future ClickUp board Jengo cuts over to JengoWork — the procedure, the API shapes, and the one hard gotcha (self-restart risk) all apply unchanged to the next project.
---

# ClickUp → JengoWork board migration playbook

## Core Claims
1. There is no purpose-built migration tool — a ~150-line Python script driving both APIs directly is the right amount of tooling for a one-board migration; building a generic migrator up front would have been premature.
2. `POST /api/boards` on JengoWork seeds a fixed 15-lane pipeline (backlog/needs input/refined/someday/planned/blocked/todo/busy/feedback/review/testing/acceptance/done/obsolete/archive) that already matches ClickUp's own convention 1:1 for any project using the standard Jengo status set — no lane setup step needed for boards following that convention.
3. `jengo-agi`'s `UpdateProjectFull` (the only write path for `MonitoredProject.TaskSource`) silently drops `TaskSource` — the exact bug class already found and fixed for `JengoWorkListId` in task 869efqfd4, never extended to this field. `JengoWorkListId` alone persisting live (via the same buggy-for-TaskSource endpoint) is enough to make `JengoWorkMonitor` start polling a new board immediately, with zero restart — but it can't fully stop ClickUp polling for that project, since `UsesClickUp` stays true while `TaskSource` is stuck at whatever it already was.
4. The live `jengo-agi` orchestrator (`JengoAGI.exe`, found via `netstat`/`tasklist`) is very likely the parent process of the exact autonomous session executing a task it dispatched — restarting it to pick up a config-file change is a live self-termination risk, not just an ordinary "redeploy."

## Key Concepts
- **JengoWork "native" API** (`/api/boards`, `/api/items`, `.../swimlanes`, `.../assignees`) — full CRUD, used for board/lane/item creation.
- **JengoWork "ClickUp-v2 compatibility" API** (`/api/v2/...`) — same surface `ClickUpMonitor`/`JengoWorkMonitor` already speak; used here only for comment creation (`POST /api/v2/task/{itemId}/comment`), since the native API has no comment endpoint of its own.
- **`MonitoredProject.TaskSource`** — `"clickup" | "jengowork" | "both"`, gates `UsesClickUp`/`UsesJengoWork` (computed, get-only properties — editing their serialized JSON value by hand is inert, only `TaskSource` itself matters).
- **Live PUT vs. hand-edited JSON file** — a running `ProjectConfigurationService` holds `_config` as an in-memory singleton loaded once at startup; any `SaveConfiguration()` call (from *any* project's version-tracking check, not just yours) serializes the *whole* in-memory state back to disk, silently clobbering a manual hand-edit of the JSON file that was never loaded into memory. The only durable way to change a field is the live API (if the field's assignment isn't buggy) or a full process restart after a *correct* on-disk write.

## Key Relations
- ClickUp status set == JengoWork's default seeded lane set (by design, per `BoardsController.cs`'s own comment) ⇒ status→lane mapping for a standard-convention project is just a lowercase name match, no per-board configuration required.
- `JengoWorkListId` set + `TaskSource` still `"both"` ⇒ JengoWork polling starts, ClickUp polling does NOT stop (`UsesClickUp` only flips false at `TaskSource=="jengowork"`).
- Migrating a board's *tasks* (data plane) and wiring the *project config* (control plane) are independent — the former can be 100% complete and independently verified while the latter is blocked on an unrelated bug + a permission-gated restart.

## Architecture / Mechanism
End-to-end procedure used (repeatable for the next board):
1. Pull the ClickUp list's status set (`GET /list/{id}`) to confirm it matches the standard set before assuming lane names line up.
2. Page through `GET /list/{id}/task` with `statuses[]=...` for every non-terminal status, paced ~0.65s/req (ClickUp's 100/min limit bites fast on tight loops — confirmed `Rate limit reached` twice in the first few calls of this session before adding pacing).
3. Fetch full comment threads per task (`GET /task/{id}/comment`) — same pacing.
4. `POST /api/boards` (name + description noting the source list id + migration task), read back `GET /api/boards/{id}/swimlanes` to get the lane-name→id map.
5. For each ClickUp task (sorted oldest-created-first so JengoWork item ids roughly preserve chronology): `POST /api/items` with the matched `SwimlaneId`, original `Title`/`Description` (append a footer with the original ClickUp task id/url + any assignee with no JengoWork account), `Priority` passed straight through (`urgent`/`high`/`normal`/`low` — both systems already use the same four-value vocabulary).
6. Assign only names that resolve to a real JengoWork user (`GET /api/users`) — do not invent accounts; note unmapped assignees in the description footer instead of silently dropping them.
7. Replay comments oldest→newest via the *v2* comment endpoint, prefixing each with `[ClickUp comment by {author}, {date}]` since the native comment model has no custom-author/custom-date override — the calling API-key's user (the migration agent) is always the visible commenter, so provenance has to live in the text.
8. Read the whole board back (`GET /api/boards/{id}/items`) and diff swimlane distribution + assignee counts + comment counts against the source data before declaring done — don't just trust the migration script's own "created N" tally, since a script bug and a verified-correct migration produce an identical-looking success log.
9. Wire the project config via the LIVE PUT endpoint (immediate effect, no restart) for whichever fields aren't buggy; hand-editing the on-disk JSON directly is not durable while the process keeps running (see Key Relations) and is actively misleading to leave in place if left un-verified.

## Implications for Jengo
- Any *other* Jengo project's ClickUp→JengoWork migration should reuse this exact script shape (comments-fetch stage → board-create stage → items-stage, each independently resumable via a manifest file keyed by ClickUp task id) rather than re-deriving it.
- Before touching `jengo-agi`'s own live process (config file, service restart, redeploy) from *within* a session that process itself may have dispatched: always check `netstat`/`tasklist` for the actual listening PID first, and default to the *least* invasive durable option (a live API call) over anything requiring a restart. When only a restart would finish the job, stop, document the exact remaining step, and hand it to the human — do not gamble the session's own ability to report back.
- `UpdateProjectFull`'s missing-field bug pattern (this is the *second* field found broken the same way, after `JengoWorkListId`) suggests a structural fix is more valuable than another one-line patch: consider changing that method to reflection-copy every settable property, or add a unit/integration test asserting round-trip equality for `MonitoredProject`, so a third field added later doesn't repeat this exact bug a third time.

## Connections to Existing Knowledge
- `jengo-knowledge-private/knowledge/review-put-endpoint-echoes-request-not-persisted-entity-869efqfd4.md` — the sibling bug (`JengoWorkListId`) this same PUT endpoint had already been caught dropping once; this session found the second occurrence (`TaskSource`) in the same method.
- Worktree pool entry for `jengo-agi` task 869efqfd4 (`JengoWorkMonitor` introduction) — establishes JengoWork as a second task source jengo-agi can already poll; this task is the first project actually cut over to it operationally.

## Actionable Takeaways
- Next board migration: copy this script pattern, adjust only the ClickUp list id / status set / JengoWork board name.
- File a follow-up task (or fold into the next `UpdateProjectFull`-touching PR) to reflection-copy or test-cover `MonitoredProject` round-tripping so a third silently-dropped field doesn't recur.
- Treat "is the running `jengo-agi` process this very session's parent" as a standing pre-check before ANY jengo-agi service-restart action, not just this task — the risk is generic to every future task that needs a jengo-agi config change to take live effect.
