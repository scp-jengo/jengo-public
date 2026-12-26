---
name: sinema-3153-ffmpeg-stderr-deadlock-plus-playwright-nuget-cached-chromium
description: Building Sinema's record_screen (task 3153) surfaced a real ffmpeg RedirectStandardError deadlock bug in a naive new Ffmpeg helper, a related try/finally cleanup gap, and confirmed Microsoft.Playwright NuGet versions can be picked to match an already-cached chromium revision on this host.
metadata:
  type: project
---

Implementing `ScreenRecorder` (Playwright-driven browser walkthrough -> webm -> mp4 via ffmpeg)
for Sinema task 3153 found two real bugs that only showed up once a real automated test (not a
mock) exercised the full pipeline end to end.

## Bug 1: `RedirectStandardError = true` with no reader deadlocks ffmpeg on real output

A first-pass `Ffmpeg.TranscodeToMp4` helper set `RedirectStandardError = true` and called
`proc.WaitForExit(60_000)` with nothing ever reading `proc.StandardError`. `ExtractFrame`/`Probe`
in the same file do the identical thing and look fine — because their ffmpeg invocations produce
almost no stderr before finishing. A full video transcode writes enough progress-line output to
fill the OS pipe buffer, so ffmpeg blocks on a full stderr pipe, `WaitForExit` times out at 60s,
and the very next line (`proc.ExitCode`) throws `InvalidOperationException: Process must exit
before requested information can be determined` — a confusing failure that looks unrelated to
the real cause. `RenderService.RunAsync` in the same file already has the correct pattern
(`BeginErrorReadLine` + an `ErrorDataReceived` handler draining into a `StringBuilder`) right next
to the naive one — proximity to a correct example didn't prevent writing the naive one from
scratch. **Any new `Process.Start` call with `RedirectStandardError`/`RedirectStandardOutput =
true` in this codebase must call `BeginErrorReadLine`/`BeginOutputReadLine` with a subscribed
(even empty) handler, or use `WaitForExit()` without redirection at all** — never redirect and
then just `WaitForExit(timeout)` with no reader. Fixed by draining both streams and killing the
process (`Kill(entireProcessTree: true)`) on a timeout instead of touching `ExitCode` on a
still-running process.

## Bug 2: transcode/cleanup code placed *after* a try/finally only runs on the success path

The initial `RecordAsync` shape was `try { ...browser walkthrough... } finally { ...close
browser/context... } /* then unconditionally: transcode webm, cleanup videoDir */`. Any exception
thrown inside the `try` propagates straight past the whole method after `finally` runs — the
transcode-and-cleanup code below the try/finally block never executes on a failure path, so a nav
timeout or a missing selector left the `rec-*` temp directory behind forever. A test asserting "no
leftover recording artifacts after a failed run" caught this immediately; nothing about a
type-checked build or a happy-path test would have. Fixed by moving ALL cleanup into a single
outer `try { ... } finally { CleanUp(videoDir); }` wrapping the entire operation (walkthrough +
transcode + probe), with the browser-driving logic factored into its own helper that always closes
the browser/context before propagating any exception (via
`ExceptionDispatchInfo.Capture(ex).Throw()` so the original stack trace survives). **General
lesson for this codebase: when an operation's cleanup lives after a try/finally rather than inside
one wrapping the whole operation, write a test that deliberately fails partway through before
trusting the happy path.**

## Playwright .NET: pin the NuGet version to an already-cached chromium revision

This orchestration host already had Playwright chromium builds cached under
`AppData/Local/ms-playwright` (revisions 1223/1228/1234, `ffmpeg-1011`) from prior Python-Playwright
use (see [[headless-orchestration-no-browser-mcp-transient-playwright-install]]). Each
`Microsoft.Playwright` NuGet version pins one exact chromium revision in its bundled
`browsers.json` (e.g. 1.52.0->1169, 1.55.0->1187, 1.58.0->1208, 1.61.0->1228). Multiple
`Microsoft.Playwright` NuGet versions were ALSO already restored in the global package cache
(`C:\Windows\System32\config\systemprofile\.nuget\packages\microsoft.playwright\`, since `dotnet`
runs as SYSTEM here) — checking each cached version's `browsers.json` for a revision match against
what's already under `ms-playwright` (1.61.0 matched cached chromium-1228 exactly) meant `dotnet
build` + a normal test run never needed to download a browser at all. Before adding
`Microsoft.Playwright` to any other `.NET` project on this host, check
`.nuget/packages/microsoft.playwright/*/. playwright/package/browsers.json` for a revision that's
already present under `ms-playwright` and pin that NuGet version, rather than taking `dotnet add
package Microsoft.Playwright` (latest) and triggering a fresh multi-hundred-MB browser download.

## Connections

- [[sinema-3153-record-screen-refined-hard-predecessors-3109-3111]] (the refinement note that
  scoped this ticket to a standalone service)
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] (why Playwright browsers
  are already cached on this host at all)
