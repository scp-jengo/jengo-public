---
title: jengo-agi's intake+dispatch pair is genuinely broken end-to-end — intake targets real ClickUp.com, dispatch only reads the JengoWork shim
source: task 3152 (Sinema, board 27) — live smoke test during implementation, 2026-09-16
type: discovery
date_integrated: 2026-09-16
tags: [jengo-agi, task-intake, jengowork, clickup, dispatch, live-verification, architecture-mismatch]
relevance_to_jengo: corrects a prior knowledge doc (jengo-agi-tasks-dispatch-requires-existing-jengowork-task-3152.md) that described the intake+dispatch sequence as complete and correct — it was verified only by reading code, never by a live call, and a live call shows the two endpoints don't actually agree on which system a task lives in
---

# jengo-agi's intake+dispatch pair does not work together today

## Core Claims

1. `POST /api/intake/task` (`TaskIntakeService.CreateTaskAsync`) creates the task on **real
   ClickUp.com** — hardcoded `https://api.clickup.com/api/v2/list/{listId}/task`, authenticated
   with `ClickUp:ApiKey` (see vault). Confirmed live: the response's `url`
   field is `https://app.clickup.com/t/<id>` — an unambiguous real-ClickUp signature.
2. `POST /api/tasks/dispatch` only ever looks the task up via `JengoWorkMonitor.GetTaskDetailsAsync`,
   which hits `<internal-url>{id}` — the self-hosted JengoWork shim,
   a **completely different backing system** with its own database. There is no fallback to
   `ClickUpMonitor` in this handler at all (`[Task 3073] JengoWork is the only task source now`,
   the handler's own code comment).
3. Consequence: a task created via `/api/intake/task` on the DEFAULT configured list
   (`TaskIntake:ClickUpListId`, falling back to `ClickUp:ListIds[0]`) is **structurally invisible**
   to `/api/tasks/dispatch`, which 404s immediately with `"task <id> not found on jengowork"`.
   This is not a timing/propagation-lag issue — a direct GET against JengoWork's own API for the
   same task id also returns nothing, confirming the task genuinely does not exist there.
4. Live reproduction (2026-09-16, from a Sinema.Api instance calling the real jengo-agi on
   localhost:8199): `POST /api/intake/task` → `{"taskId":"869f344w5","url":"https://app.clickup.com/t/869f344w5"}`.
   Immediately followed by `POST /api/tasks/dispatch {"taskId":"869f344w5"}` → `404
   {"error":"task 869f344w5 not found on jengowork"}`.
5. The default intake list (`ClickUp:ListIds[0] = "901214097647"`) resolves to
   `project-configuration.json`'s **"Brand2Boost"** entry: `Enabled: false`, `TaskSource: "both"`.
   There is no working default list for a caller wanting the DOCUMENTED "starts it now" behavior
   — even reconfiguring the list id doesn't fix it, since `CreateTaskAsync`'s URL is hardcoded
   regardless of which list id it's given.
6. `TaskIntakeService.CreateTaskAsync` is not intake-endpoint-exclusive — `VersionTrackingService.
   EnsureGapTaskAsync` also calls it, with an EXPLICIT `targetListId` that appears to be a real
   ClickUp.com list id (per `BoardConfiguration`'s "real ClickUp workspace list ids" concept,
   confirmed distinct from JengoWork's small-integer board ids in `JengoWorkMonitor`'s own doc
   comment). A naive fix that repoints `CreateTaskAsync`'s host unconditionally to JengoWork
   would likely break that caller.

## Key Concepts

- **Two live task backends, not one migrated-away-from-the-other:** real ClickUp.com SaaS
  (`api.clickup.com`, large numeric list ids like `901214097647`) and the self-hosted JengoWork
  shim (`tasks.a client project.com`, small integer list ids like `27`). `project-configuration.json`
  tags each monitored project with `UsesClickUp`/`UsesJengoWork`/`TaskSource` ("clickup" |
  "jengowork" | "both") — this is a real, ongoing per-project routing decision, not migration debt
  that's fully settled.
- **`/api/tasks/dispatch`'s "JengoWork is the only task source now" is narrower than it sounds** —
  it's a simplification of the FAST/synchronous on-demand dispatch path specifically (task 3073),
  not a claim that `ClickUpMonitor`'s scheduled poller was decommissioned (it's still actively
  configured and polling real ClickUp.com lists). A task landing on real ClickUp.com is NOT
  necessarily lost forever — the passive scheduled poller may still pick it up eventually — but
  the specific "starts a real agent... right now" guarantee the intake+dispatch PAIR is meant to
  provide is false for any caller whose default list resolves to real ClickUp.com.

## Architecture / Mechanism

```
POST /api/intake/task  ──POST──▶  api.clickup.com (real ClickUp SaaS)
POST /api/tasks/dispatch ──GET──▶  tasks.a client project.com (JengoWork shim)
```
Two different hosts, two different databases, no bridge between them inside jengo-agi today.

## Implications for Jengo

- **Never cite "POST /api/intake/task then POST /api/tasks/dispatch, no jengo-agi changes needed"
  as a verified-working pattern from a code read alone.** The prior knowledge doc on this exact
  pair (`jengo-agi-tasks-dispatch-requires-existing-jengowork-task-3152.md`) got the SEQUENCE
  right (intake creates, dispatch starts, both calls needed) but never actually ran it — the
  claim "no jengo-agi changes needed" was an inference from reading `Program.cs`, not a live
  test. A live probe (2 curl calls, ~5 seconds) would have caught this before it became an
  accepted premise baked into a downstream task's Done-when (Sinema task 3152).
- **This affects every external caller of `/api/intake/task` expecting synchronous dispatch, not
  just Sinema** — the vault credential's own notes say "set the SAME value on the WhatsApp
  bridge when enabling intake," so the WhatsApp bridge (or any future integration) that assumes
  the documented pair works synchronously will hit the identical 404.
- **The correct fix is NOT a one-line host swap** — `CreateTaskAsync` needs to route to JengoWork
  vs. real ClickUp.com based on which kind of list id it was given (or gain a separate,
  explicitly-JengoWork-targeting method used only by `/api/intake/task`'s default-list path),
  and `TaskIntake:ClickUpListId` needs reconfiguring to an actively-monitored JengoWork-native
  list. `VersionTrackingService`'s existing real-ClickUp-hosted gap-task creation must keep working.
- Filed as JengoWork task 3555 (Jengo AGI board, list 1) with full reproduction and this analysis,
  rather than fixed inline in the Sinema PR that found it — the blast radius (a widely-shared,
  already-live orchestration service) and the VersionTrackingService complication both argue for
  a dedicated, carefully-tested fix rather than a quick patch bolted onto an unrelated PR.

## Connections to Existing Knowledge

- `jengo-agi-tasks-dispatch-requires-existing-jengowork-task-3152.md` — the doc this corrects;
  see its own "Update" section (added alongside this doc) pointing here.
- `jengo-agi-intake-api-single-shared-key-no-tenant-model-598.md` — same intake endpoint, a
  different gap (no per-tenant isolation) found via code-reading rather than a live call; this
  doc is a reminder that even a correctly-authenticated, individually-working endpoint pair can
  still fail when chained, and code-reading alone won't show that.
- `jengo-agi-appsettings-json-excluded-from-deploy-vault-injection-masks-live-value.md` — same
  "the static file doesn't tell you what's actually live" lesson; here it also masked WHICH
  external system a vault-injected key actually authenticates against.

## Actionable Takeaways

- Before treating ANY jengo-agi cross-endpoint integration claim ("call A then call B, both
  already work") as ready-to-build-on, run the actual live sequence once — 2-3 curl calls — even
  when a prior knowledge doc already describes the sequence as correct from a code read. A
  correct-looking sequence of two individually-real endpoints is not proof they agree on a shared
  data store.
- When `/api/tasks/dispatch` 404s with `"not found on jengowork"` immediately after a successful
  `/api/intake/task` call, this is that same bug recurring — check JengoWork task 3555's status
  before re-diagnosing from scratch.

## Update 2026-09-24 - fixed by task 3555 (PR <github-org>/jengo-agi#210)
The HTTP intake path now creates on JengoWork (`CreateJengoWorkTaskAsync`, default board 1, status `backlog`);
`CreateTaskAsync` on ClickUp.com is left for the in-process callers. See
[[jengo-agi-intake-creates-on-jengowork-todo-lane-422-backlog-default-3555]] - note the 'todo'-lane score-gate
422 that a plain payload port would have hit. Only true once #210 is deployed.
