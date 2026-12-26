---
title: Review check — partial file-store locking crashes the whole host on concurrent access
source: task 1018 (JengoWork board 27, Sinema), PR #1 review, 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [code-review, verification, concurrency, file-io, aspnet-core, background-service]
relevance_to_jengo: Recurring review-protocol check class — a new numbered CHECK in the same family already accumulated in the ClickUp/JengoWork review-task prompt (SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG, STATE-ENABLING CHECK, etc). Found only by actually running the merged code end-to-end, not by reading it.
---

# Review check — partial file-store locking crashes the whole host on concurrent access

## Core Claims

1. A file-based persistence class (a `ProjectStore`/`FileStore`/`JsonStore`-shaped service backing a small app with no real DB) frequently protects SOME of its read/write methods with a lock object and leaves OTHERS unprotected, because the lock was added later, reactively, only where a race was actually hit during development (typically the "write a versioned document" path — specs/config — since that one has an obvious read-modify-write hazard: bump a version counter, then write).
2. Methods that look like simple independent read/write of one file per entity (a job status file, a per-asset metadata file) look safe in isolation and get skipped — but they are exactly the ones hit by concurrent access in normal operation: a background worker writing a job's status transitions (`queued` → `running` → `done`) while an HTTP handler polls that same job's status file every N seconds, which is the single most common realistic usage pattern for any async job API.
3. On Windows, `File.WriteAllText`/`File.Create` open with an exclusive share by default; a concurrent `File.ReadAllText` (or another concurrent write) against the same path throws `IOException: The process cannot access the file '...' because it is being used by another process.` This is not a corruption risk on its own — it's a availability/crash risk, because of point 4.
4. In ASP.NET Core's Generic Host, an unhandled exception escaping a `BackgroundService.ExecuteAsync` is fatal to the ENTIRE host process by default (`HostOptions.BackgroundServiceExceptionBehavior = StopHost`). A single job's status-file write racing a single status-poll read does not just fail that one job — it takes the whole API server down, mid-request, for every other client/project/job.

## Key Concepts

- **Partial locking illusion**: a class with `private readonly object _lock` used in 2 of 6 file-touching methods looks "concurrency-aware" at a glance (there IS a lock, it IS used somewhere) — this is a false signal. Grep for the lock's usage count and compare it against every method that touches disk, not just skim for its presence.
- **BackgroundService fatality**: unlike a caught exception inside a controller action (which just 500s one request), an exception escaping a hosted `BackgroundService.ExecuteAsync` stops the Generic Host itself unless `BackgroundServiceExceptionBehavior` is explicitly set to `Ignore` (rare) or the exception is caught inside the service's own loop.

## Architecture / Mechanism

Confirmed live on task 1018 (Sinema, `backend/Sinema.Api/Services/ProjectStore.cs`):
- `SaveSpec`/`SaveProject` (version bump + write) are wrapped in `lock (_lock) { ... }`.
- `SaveJob`/`GetJob` (render-job status file) and asset-meta read/write are NOT — plain `File.WriteAllText`/`File.ReadAllText`, no lock, no `FileShare` override.
- `RenderService.ExecuteAsync` (the `BackgroundService` that actually runs ffmpeg) calls `_store.SaveJob(job)` at 3 points (enqueue, status→running, status→done) OUTSIDE any try/catch.
- Running the merged code end-to-end (start the real API, POST a render job, poll `GET /renders/{jobId}` on a 2s interval exactly like the task's own verify script does) reproduced the crash on the FIRST run, no special timing needed: the poll's `GetJob` (`File.ReadAllText`) collided with the worker's `SaveJob` (`File.WriteAllText`) mid-render, threw `IOException`, escaped `ExecuteAsync` uncaught, and `HostOptions.BackgroundServiceExceptionBehavior=StopHost` took the whole process down — confirmed via the actual `Microsoft.Extensions.Hosting.Internal.Host[10]` critical log line.

## Implications for Jengo

This was invisible to every check a diff-only review, a green build, or the PR's own claimed E2E verification would surface:
- `dotnet build` was clean (no compile-time signal — this is a runtime race).
- The PR's own comment claimed "Verified with generated testsrc2/sine clips: render succeeded, ffprobe reports 11.00s / 1280x720" — this was presumably true on some run, but the race is timing-dependent, not deterministic; a lucky run (poll interval landing outside the write window) reports success while the underlying hazard remains.
- Reading `FfmpegCommandBuilder.cs` (the actual novel/interesting code in this PR) gives zero signal — the bug is entirely in the boring, unglamorous `ProjectStore.cs` file next to it, in methods nobody was thinking hard about because they "just" persist a status object.

**Actionable takeaway for future reviews:** whenever a diff introduces (or the review touches) a file-based/JSON-backed store class with more than one file-touching method, and ANY method uses a `lock`/mutex, grep the SAME class for every OTHER method that reads or writes a file and confirm each is either (a) also under the lock, (b) provably single-writer/no-concurrent-reader by construction, or (c) opened with an explicit `FileShare` that tolerates the real concurrent access pattern. Then — the higher-value step — actually run the merged code with the realistic concurrent access pattern the app's own UI/API would produce (a poll loop against a background worker is the single most common shape), not just a single linear request/response smoke test. A clean single-shot E2E run proves the code CAN succeed, not that it reliably does.

## Connections to Existing Knowledge

This is the same family as the numbered review-CHECK catalog already accumulated for ClickUp/JengoWork review-task dispatch prompts (e.g. `IDEMPOTENCY-GATE-KEYED-TO-RECORD-NOT-ACTION-SUCCESS`, `ROLLBACK-ASYMMETRIC-EXCLUSION-LIST`, `STATE-ENABLING CHECK`) — all of these share the shape "a diff/PR is textually and even test-suite correct, but a structural property of the surrounding, unglamorous file (locking discipline, an existing gate's scope, a state machine's reachable states) makes it wrong under the real concurrent/production access pattern, and only running the real thing catches it." See also the general headless-live-verification pattern library referenced from `jengo-system-private/CLAUDE.md` ("Debugging & Testing" section) — this is a fresh instance of "don't trust a single successful run of an async job+poll API; the interesting bugs live in the race, not the happy path."

## Actionable Takeaways

- When reviewing ANY new file-based or lightweight-DB-free persistence layer backing a job queue / async task API, explicitly check locking coverage across the WHOLE class, not just the method the PR's description highlights.
- When verifying an async job API live, don't stop at one successful poll-until-done loop — the realistic concurrent access pattern (worker writes status while client polls) is exactly what surfaces this class of bug, and it can reproduce on the very first attempt.
- A `BackgroundService` in ASP.NET Core is fail-fast by host default — any code path inside `ExecuteAsync` that can throw from ordinary I/O contention needs either try/catch or `BackgroundServiceExceptionBehavior=Ignore` (with monitoring), or a transient IOException anywhere in that loop takes the entire host down, not just the one background job.
