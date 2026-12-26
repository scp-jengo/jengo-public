---
title: ASP.NET Core BackgroundService worker + unsynchronized file-based job store crashes the whole host
source: JengoWork task 1017 review (Sinema, <github-org>/sinema PR #1 review → PR #3 fix)
type: discovery
date_integrated: 2026-08-30
tags: [aspnetcore, backgroundservice, file-io, race-condition, review-protocol, sinema]
relevance_to_jengo: recurring architecture (job-queue worker + file/DB status store polled over HTTP) across jengo-agi, jengo-live-meeting, and now Sinema; the exact failure mode (unhandled BackgroundService exception silently stops the whole IHost) is invisible to a build+unit-test pass and only surfaces by actually driving the job's status-poll loop live.
---

# ASP.NET Core BackgroundService + unsynchronized file store crashes the whole host

## Core Claims

1. A minimal-API ASP.NET Core app with a `BackgroundService`-based job worker (e.g. a render/encode queue) that persists job status to a file (or otherwise shares mutable state) read concurrently by an HTTP status-poll endpoint, with zero synchronization between the two, can throw on the very first job — not as a rare race, but reliably on Windows, because a `File.ReadAllText` request-thread read and a `File.WriteAllText` worker-thread write to the identical path within milliseconds of each other collide as a Windows file-sharing violation (`IOException: ... being used by another process`).
2. `BackgroundService`'s default `HostOptions.BackgroundServiceExceptionBehavior` is `StopHost` — an unhandled exception anywhere in `ExecuteAsync` (including in ordinary bookkeeping code, not just the "real work" the try/catch wraps) takes down the *entire* application process, not just that one worker. A `try/catch` that only wraps the render/compute step and leaves the job-status writes (`SaveJob("running")`, `SaveJob("done"/"failed")`) unwrapped is a structural gap: those writes are exactly the code most likely to race a concurrent status-poll read.
3. This is reliably reproduced by literally doing the thing the task's own acceptance criteria describe (create → upload → save spec → render → poll status) — it is the mainline path, not an edge case that only shows up under load or bad luck. Confirmed: crashed identically 2/2 clean runs against Sinema's merged PR #1.
4. A merged PR's own claimed "10/10 green" e2e result is not proof the identical script still passes today — re-running the exact same script the PR cited as evidence, against the merged `develop` HEAD, is cheap and found a real, 100%-reproducible host crash the original author's own run apparently didn't hit (or hit and didn't notice, since the host dying mid-script produces a Python traceback that looks like a network/environment problem, not an obvious "the server crashed").

## Key Concepts

- **`BackgroundService`** (`Microsoft.Extensions.Hosting`): a long-running hosted worker; `ExecuteAsync` runs for the app's whole lifetime. Any exception it doesn't catch propagates to the host's exception-behavior policy.
- **`HostOptions.BackgroundServiceExceptionBehavior`**: default `StopHost` (as of .NET 6+). The alternative, `Ignore`, logs and lets the app keep running with that one background service dead — usually the *wrong* choice for a worker whose job is core functionality (better to fix the root cause than silently degrade), but the presence of this setting is itself the signal that BackgroundService code needs the same defensive rigor as request-handling code, arguably more, since there's no per-request isolation to contain a mistake.
- **Windows file-sharing violation vs. POSIX**: `File.WriteAllText`/`File.ReadAllText` on Windows can throw `IOException` when another handle already has the file open without a compatible `FileShare` mode; POSIX file locking is advisory and far more permissive, so this exact bug can be far less visible (or invisible) if ever tested on Linux/macOS first.

## Key Relations

- File-based (or any shared-mutable-state) job stores need the SAME synchronization discipline around every read/write path (status-poll GET, worker's own status transitions, list endpoints) — not just around the "risky-looking" write path (e.g. this codebase already had a `lock` around spec-version saves, but not around render-job saves/reads, an inconsistency that should have been a tell).
- A BackgroundService's per-job loop body needs an OUTER try/catch around the *entire* iteration (including pre/post bookkeeping), not just an INNER try/catch around the compute-heavy step — the inner catch protects against expected domain failures (ffmpeg exits non-zero); the outer catch protects the host itself against any unexpected infrastructure failure in the loop.
- Connects to the review protocol's own **NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS CHECK** and **PRIOR-VERIFICATION-CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED CHECK** family: the general principle "re-run the claimed verification live, don't inherit the claim" caught this. This is a new *concrete instance* of that family specific to BackgroundService/host-crash failure modes, worth a shorthand: **HOST-CRASHING-BACKGROUNDSERVICE CHECK**.

## Implications for Jengo

- When reviewing (or writing) any ASP.NET Core service with a `BackgroundService` job worker, treat the following as a mandatory review item once a job-status file/shared-state store exists: (a) is every read AND write of that shared state synchronized with the same lock/mechanism, and (b) does the worker loop's outer boundary catch everything, not just the "risky" inner step? A green `dotnet build` and a merged PR's own past "N/N green" claim answer neither question.
- When a task's own e2e/verification script exists in-repo (`tools/verify-e2e.py` here), re-running it live against the current `develop` HEAD is cheap (a few minutes) and is real evidence a static code read cannot produce — do this even for an already-merged PR being reviewed for a different reason (in this case: was dispatched to review task 1017, which had already been merged, and the crash was found purely by re-running its OWN cited verification script rather than trusting the claim).
- Since PR #1 was already merged, the fix had to go through a NEW branch/PR (can't reopen a merged PR) — same pattern as the existing `review-merged-pr-verify-ac-before-default-to-testing` family: verify claims against a merged PR, and if a real gap surfaces, fix-forward with a new PR rather than silently trusting the old merge.

## Connections to Existing Knowledge

- `knowledge/review-verify-new-test-file-builds-and-nullable-sql-param-type.md` — same genre (a claimed-passing test/build that doesn't actually exercise the real path).
- `knowledge/review-prior-verification-claim-ground-truth-not-rederived-869ehd2c5.md` — same genre (a prior claim's own cited evidence was never independently re-derived).
- Sibling architecture note: jengo-agi and jengo-live-meeting both run their own long-lived worker loops against shared state (ClickUp/JengoWork polling, WhatsApp bridge) — worth a targeted look at whether either has an equivalent unsynchronized-shared-state + unhandled-worker-exception gap, though neither uses `BackgroundService`'s `StopHost` default the same way Sinema's minimal API does.

## Actionable Takeaways

- Add "does every BackgroundService loop iteration have an outer catch-all, and does every shared mutable resource it touches share one lock with its HTTP-facing readers/writers" to the review checklist for any new ASP.NET Core job-worker service (Sinema's own upcoming task 1018 — the *real* ffmpeg renderer/filtergraph builder ticket — reuses this exact `RenderService`/`ProjectStore` pair, so the fix already lands ahead of that task, but any FUTURE worker service in this ecosystem should get this check from the start, not after a live crash).
- When reviewing a merged PR that ships its own e2e verification script, re-run that exact script against the merged head before trusting its cited pass count, especially when the task's "Done when" describes a multi-step round trip a worker/background thread is involved in.
