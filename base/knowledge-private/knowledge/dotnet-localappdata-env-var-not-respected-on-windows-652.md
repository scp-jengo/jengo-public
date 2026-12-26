---
title: .NET's Environment.SpecialFolder.LocalApplicationData ignores a LOCALAPPDATA env var override on Windows — "isolated LOCALAPPDATA" verification claims can be false
source: JengoWork task 652 (jengo-desktop D3, enrollment + ConsentGrant review-fix), 2026-08-23
type: pattern
date_integrated: 2026-08-23
tags: [dotnet, windows, environment-variables, verification, jengo-desktop, shared-host]
relevance_to_jengo: this repo cluster's PR history repeatedly claims "verified end-to-end with isolated LOCALAPPDATA" as evidence — that isolation silently does not happen on Windows, so those claims only prove the code path works, not that it was actually sandboxed from other concurrent sessions on this shared host
---

# .NET's LocalApplicationData special folder ignores a `LOCALAPPDATA` env var override on Windows

## Core Claims
1. Setting the `LOCALAPPDATA` environment variable before launching a .NET app on Windows
   (`LOCALAPPDATA='C:\temp\isolated-dir' dotnet run ...`) does **not** redirect
   `Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData)`. On Windows, .NET's
   implementation resolves this via the OS's known-folder mechanism (effectively `SHGetKnownFolderPath`
   under the user's real profile), not by reading the env var — unlike on Linux, where
   `XDG_DATA_HOME`/`HOME`-derived paths genuinely are env-var-driven. The env var override pattern that
   works for isolating test data on Linux/macOS silently no-ops on Windows.
2. Confirmed directly on task 652 (jengo-desktop `JengoDesktop.Host`, `ConsentStore`/`SettingsStore` both
   key off `Environment.SpecialFolder.LocalApplicationData`): launching with
   `LOCALAPPDATA='C:\temp\jengo-desktop-652-appdata' dotnet run` created files under that override path
   for unrelated things (an `npm-cache` subfolder from some other tool respecting the env var correctly),
   but the app itself wrote `consent.json`/`settings.json` to the REAL
   `%USERPROFILE%\AppData\Local\JengoDesktop\`, silently overwriting whatever was there.
3. This matters because the real path is the SAME for every concurrent session running as the same
   Windows user on this shared orchestration host — every prior/future verification run of this same
   app (D1 through D6 review sessions, all same day) reads and writes the identical
   `AppData\Local\JengoDesktop\` folder. A "verified against isolated LOCALAPPDATA" claim in a PR
   description is not proof of isolation; it can be silently clobbering a concurrent sibling session's
   test state (confirmed: found a live `policy-audit.jsonl` from a D4/task-653 verification run that had
   finished only ~2 minutes before this session's own test run started).

## Key Concepts
- **Known-folder API vs. env var**: Windows special folders are conceptually "the env var is just a
  cache of the known-folder value", not "the env var is authoritative" — Win32 respects the registry/
  profile configuration, and .NET's cross-platform `SpecialFolder` enum inherits that behavior on
  Windows rather than reimplementing an env-var-first lookup.
- **Silent, not loud**: there is no error, warning, or different return value — `GetFolderPath` just
  quietly returns the real path. The only way to catch this is to actually inspect where files landed
  after the fact, not to trust that setting the env var worked.

## Implications for Jengo
- Any future verification of `JengoDesktop.Host` (or any other .NET app on this Windows host that reads
  `Environment.SpecialFolder.*`) that wants genuine isolation must NOT rely on a `LOCALAPPDATA`/
  `APPDATA` env var override. Instead: (a) check whether the app's store classes accept a configurable
  base directory (e.g. via `IConfiguration`, a constructor parameter, or a dedicated `*_DataDir` env var
  the app itself reads explicitly — none exists yet in `SettingsStore`/`ConsentStore` as of this task),
  or (b) accept the shared-state risk and always snapshot + restore the real folder's contents around
  the test run (read before, diff after, restore/clean up explicitly), as this session did.
- Treat every prior "verified against isolated LOCALAPPDATA" claim across this PR chain (D1–D6, PR #2–#7,
  all same-day 2026-08-23) as unverified-for-isolation specifically — the underlying functional
  verification itself may still be sound, but the isolation claim in each PR body is not reliable
  evidence and should not be cited as proof no cross-session interference occurred.
- A real fix worth filing as its own small task: add an explicit, app-level `JENGODESKTOP_DATA_DIR`
  config override (checked first, falling back to `SpecialFolder.LocalApplicationData`) so future
  verification runs (and CI, once it exists) can genuinely sandbox `SettingsStore`/`ConsentStore`/
  `ManifestStore`/policy-audit-log file I/O without depending on an OS mechanism proven not to cooperate.
  Filed as task 658; refined 2026-08-23.

## Update 2026-08-23 (task 658 refinement) — actual footprint is 6 call sites, not 3

Refining task 658 (this doc's own proposed fix) required grepping the real repo before scoping a
Done-when list, and the footprint is bigger than either the original task-652 report or this doc's
own "Actionable Takeaways" above assumed. `Environment.SpecialFolder.LocalApplicationData` is called
directly in **six** places in `src/JengoDesktop.Host/`, not the three named stores
(SettingsStore/ConsentStore/ManifestStore): also `TaskStore.cs` (tasks.json), `PolicyEngine.cs`
(policy-audit.jsonl), and `EmbeddingIndexService.cs` (index.db) — plus a seventh in
`src/JengoDesktop.Shell/LauncherForm.cs` for the WebView2 cache folder (browser cache, not app
state, lower priority). A bug report naming "the stores I personally touched this session" is not
the same as "every call site of the underlying API" — the reporting session (task 652) only worked
with `SettingsStore`/`ConsentStore`, so those are what it named, even though the same root cause
already existed in three other files it never opened. Same "audit every call site of the pattern,
not just the task-named files" lesson as [[stale-comment-claiming-shared-content-locates-missing-wiring]]
— before scoping a Done-when list around a bug report's own named files, grep the actual API/pattern
the report describes across the whole repo, not just the files the report happened to mention.

## Connections to Existing Knowledge
- Complements [[shared-c-temp-clone-deleted-mid-session-orphans-worktree]] (also from this same
  session/day, same repo cluster) — both are instances of the general theme "this orchestration host's
  shared filesystem state is a hazard concurrent sessions must actively defend against", one for git
  plumbing, this one for application data files.

## Actionable Takeaways
- Never trust `LOCALAPPDATA=<override>` (or `APPDATA=<override>`) as a Windows isolation mechanism for
  a .NET app's `Environment.SpecialFolder.*` calls — verify by checking where files actually landed.
- When a shared-state collision is unavoidable, snapshot-before/restore-after (as done here: unenrolled
  + reset consent to the Development default before finishing) rather than leaving test artifacts
  (fake server URLs, fake tokens) sitting in a file a sibling session might read next.
