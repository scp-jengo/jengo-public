---
title: ClickUp attachment storage exhausted (GBUSED_005) — and how a blocking gate must handle it
source: task 869e373da (2026-07-11, discovery) + task 869efw36x (2026-08-17, reconfirmed + structural lesson)
type: discovery
date_integrated: 2026-08-17
tags: [clickup, api, attachments, storage-quota, blocking-gate, fail-open-vs-fail-closed, orchestration]
relevance_to_jengo: Jengo's ClickUp integration (agent-side uploads AND the new orchestrator-level
  machine-verification gate) both depend on POST /task/{id}/attachment working. It doesn't, and
  hasn't since at least 2026-07-11.
---

## The constraint

ClickUp workspace `team_id 9012956001` has fully exhausted its attachment storage quota.
`POST /task/{id}/attachment` fails for **any** file, **any** size, with:

```json
{"err":"Over allocated storage","ECODE":"GBUSED_005"}
```

Confirmed workspace-wide (not per-file-size, per-task, or per-project) on three separate
occasions a month apart:
- 2026-07-11, task 869e373da: a 5-byte plain-text file failed identically to a real screenshot PNG.
- 2026-08-17, task 869efw36x: a real terminal-log-shaped `.log` file failed identically against
  a disposable scratch task on a completely different board (Jengo AGI, not a client Insights).

This is an **account-level billing/storage limit**, not something fixable from the agent side.
It will keep failing identically until the owner clears old attachments or upgrades the ClickUp
plan — do not retry an upload after seeing this error.

## Agent-side workaround (individual task evidence)

When a task's acceptance criteria call for an attached screenshot/file and you hit this error:
route the evidence into the PR body / ClickUp comment as text instead (computed-style tables,
measurable values, prose description), and flag the quota issue explicitly in the comment so
it surfaces for a human to fix. See `jengo-system-private/protocols/CLICKUP_API_INTEGRATION.md`.

## The structural lesson (2026-08-17, task 869efw36x)

Task 869efw36x asked for an **orchestrator-level** gate: after every agent session, if a task
was left at `review`/`testing`, auto-attach the session's real output log as evidence, and — if
no evidence can be attached — **block** the transition by reverting the status to `todo`.

A naive implementation ("upload failed → block") would have been catastrophic here: because
GBUSED_005 makes *every single upload attempt* fail, a naive gate would revert *every task in
the entire pipeline* back to `todo` the moment it shipped, for as long as the storage cap
stays exhausted (which has already been a month-plus). The bug wouldn't show up in a build or
a narrow unit test — it only shows up against the real, currently-degraded external service.

**The fix:** any blocking gate built on top of an external API call must distinguish two
failure classes before deciding whether to block:
1. **Content/task-quality failure** — the thing the gate is actually checking for is genuinely
   absent (no evidence was produced). Block.
2. **External infrastructure failure** — the dependency itself can't serve the request right
   now, for a reason unrelated to the task being checked (a quota, an outage, a rate limit).
   Fail OPEN — log it loudly, inform a human, but do not multiply a single external outage into
   a block on every task that happens to pass through the gate while it's degraded.

Implementation: `UploadTaskAttachmentAsync` returns a 3-way `AttachmentUploadResult`
(`Success` / `StorageExhausted` / `Failed`) instead of a bare bool, by pattern-matching the
response body for `GBUSED_005`/`"Over allocated storage"`. The gate only reverts status on
`Failed`; `StorageExhausted` posts an informational comment and leaves the task alone. See
`jengo-agi` PR #87 (`Services/OrchestrationService.cs::EnforceMachineEvidenceGateAsync`,
`Services/ClickUpMonitor.cs::UploadTaskAttachmentAsync`).

**General pattern to reuse:** before adding a hard block/revert/deny path anywhere in Jengo's
orchestration that depends on a live call to an external service, ask "if this external
service returns a *systemic, currently-known-degraded* error, does my block condition fire on
every caller, or only on the one that's actually deficient?" If the former, split the error
space explicitly (as above) rather than treating "the call didn't succeed" as one bucket.

## Related tooling gotcha (same investigation)

While live-testing the multipart upload from this Bash/MSYS shell: this host's `curl` is a
**native Windows build** (`curl 8.19.0 (x86_64-w64-mingw32)`), not a WSL/Cygwin build. Its own
file-open call for `-F "field=@path"` and `-o path` does **not** understand MSYS-style
`/c/temp/...` paths — it fails with `curl: (26) Failed to open/read local data from
file/application`, even though the same `/c/temp/...` path resolves fine as a URL argument or
via other tools (Read, Bash `ls`). `MSYS_NO_PATHCONV=1` does not fix this (it controls MSYS's
own argv rewriting, not curl's internal file-open). Fix: always use a Windows-style path
(`C:/temp/...` or `C:\temp\...`) for any curl argument that curl itself opens as a local file
(`-F @path`, `-o path`, `-d @path`, `--data-binary @path`) on this host — POSIX-style `/c/...`
only works for arguments curl treats as opaque strings (the URL). This is a distinct case from
the broader `msys-env-var-path-conversion-and-shared-host-file-lock-workarounds.md` doc, which
covers env-var/argv path rewriting, not curl's own native file I/O.

## Fail-open works, but doesn't substitute for a real review pass (2026-08-27/28, task 869eqp1y1)

Confirmed the `Failed`/`StorageExhausted` split from PR #87 is still working exactly as designed,
9+ months into the standing outage: task 869eqp1y1 (a client Insights, PR #1201) collected **5**
near-identical `[EVIDENCE GATE] ... GBUSED_005 ... Status was left as-is` comments over a ~9-hour
window (2026-08-27 13:04–22:08 UTC) and its status genuinely never reverted — the fail-open path
held every single time, no false `todo` bounce.

But fail-open is a *non-block*, not *progress*. Across that same 9-hour window nothing else about
the task changed: the PR itself had silently drifted `MERGEABLE` → `DIRTY` (14 commits behind
`develop`, `ahead_by 2 / behind_by 14`) at some point in that window, and no dispatch during those
5 gate-only cycles ever attempted an actual review pass that would have caught it. The gate only
runs *after* a session leaves a task at `review`/`testing` — it has no mechanism of its own to
retry the underlying review/merge work, so a string of gate-only dispatches (each one just
re-attempting the evidence upload, failing on the same account-level quota, and stopping) can look
identical in the comment thread to genuine stall, even though the actual blocker (a conflicted PR)
sits one review dispatch away from resolving. The eventual unblock here was an ordinary REVIEW-flow
dispatch merging `develop` into the PR branch and completing the merge — the evidence-gate cycles
contributed nothing to that, positively or negatively.

**Takeaway:** when a task shows a run of duplicate `[EVIDENCE GATE]`/`GBUSED_005` comments with no
status change in between, do not read the absence of a `todo` bounce as "nothing is wrong" — it
only proves the gate isn't false-blocking. Still run the full REVIEW protocol from scratch
(`gh pr view ... mergeable`, `compare/<base>...<head>`) rather than assuming a merely-quiet PR is
still in the same state it was left in; PR merge state can drift silently while these gate-only
cycles repeat.
