---
title: File organizer execution engine (task 3500, PR #35) — single-drive cross-volume testability seam, quarantine-vs-Recycle-Bin decision, path-canonicalization bug
source: JengoWork task 3500 (board 11, Jengo Desktop), implementation session, 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [jengo-desktop, testing, file-io, path-handling, sqlite, architecture-decision]
relevance_to_jengo: reusable pattern for any future task that must move/copy/delete real files and prove correctness in an automated test, on a host that may not have the physical topology (multiple drives) the real feature targets
---

# File organizer execution engine — three reusable findings from building it standalone

## Core Claim

Building [[jengo-desktop-file-organizer-architecture-facts-3500]]'s move/delete/undo engine
(task 3500, PR #35, `FileOrganizerExecutionService`) surfaced three things worth generalizing
beyond this one task: (1) a clean pattern for unit-testing "cross-volume" file logic on a host
that only has one physical drive, (2) a concrete case where "Recycle Bin or quarantine folder"
were offered as interchangeable Done-when options and the less obvious one (quarantine) was the
right engineering call for testability reasons, and (3) a real bug where a file-path LIKE-prefix
filter silently matched nothing because stored paths and filter input used different slash
directions — caught only by live end-to-end testing, not by the unit tests that used consistent
paths throughout.

## Key Concepts

- **`forceCrossVolume` testability seam**: `Transfer(source, dest, bool? forceCrossVolume =
  null)` is `internal` (via `[assembly: InternalsVisibleTo("JengoDesktop.Host.Tests")]`) and
  accepts an optional override of same-/cross-volume auto-detection (`Path.GetPathRoot`
  comparison). Production callers never pass it (auto-detect from real paths). Tests pass
  `forceCrossVolume: true` to run the REAL copy+SHA256-verify+delete-source code path even when
  both `source`/`dest` live on the same physical drive (`wmic logicaldisk get name` on this
  orchestration host shows only `C:` — no second drive exists to test against literally).
  This is the same idea `JengoDesktop:DataDir` already uses elsewhere in this repo (an override
  hook that exists purely so tests can force a real, otherwise-hard-to-reach code path) — worth
  reaching for by default whenever a feature's branching depends on host topology (drive
  letters, network reachability, OS version) that a test runner can't control directly.
- **Quarantine-folder delete over native Windows Recycle Bin**: the task's Done-when explicitly
  allowed either ("Delete = Recycle Bin or 30-day quarantine; never hard delete"), and its own
  Technical notes even named the Recycle Bin API (`FileSystem.DeleteFile` +
  `RecycleOption.SendToRecycleBin`). Went with quarantine instead: restoring a specific file from
  the real Windows Recycle Bin programmatically needs Shell COM interop (`Shell.Application`,
  enumerate items, match by the `System.Recycle.DeletedFrom` property, invoke a "restore" verb)
  that typically needs an STA thread and is fragile/slow to get right in an automated test —
  exactly the kind of dependency the round-trip-undo Done-when item ("organize -> undo ->
  byte-identical") would make nearly impossible to verify headlessly. Quarantine (move into
  `<DataDir>/organizer-quarantine/<batchId>/`, TTL tracked on the log entry, swept by a
  `BackgroundService`) reuses the exact same same-/cross-volume transfer primitive as a normal
  move, so undo-of-a-delete is just "transfer it back" — same code path, same test coverage, no
  new dependency surface.
- **Path-separator canonicalization for prefix filters**: `FileOrganizerLogStore`'s
  source-folder query originally did `folder.TrimEnd('\\','/') + "\\"` and matched stored
  `Source` values with SQL `LIKE`. Live testing (not the unit tests — they always built the
  filter folder from the same `Path.Combine` call used to build the stored path, so they never
  exercised a mismatch) sent a forward-slash path as the filter (`C:/temp/.../source`) while the
  same file had been stored with backslashes (a real Windows path from `File.Move`/`File.Copy`
  results). The `LIKE 'C:/temp/...\%'` pattern silently matched zero rows — no exception, no
  error, just an empty CSV export that looked like "nothing logged yet" instead of "your filter
  syntax didn't match". Fixed by canonicalizing BOTH sides through `Path.GetFullPath` (at
  `ExecuteMove`/`ExecuteDelete` write time for `Source`, and inside `NormalizeFolder` at query
  time) — `Path.GetFullPath` on Windows always normalizes to backslash separators regardless of
  what was passed in.

## Key Relations

- This generalizes [[jengo-desktop-file-organizer-architecture-facts-3500]]'s "no
  move/hash/Recycle-Bin code exists" finding — that doc said WHAT was missing; this one records
  the actual design decisions made when building it, in case a future sibling task (3499's
  background loop, 3528's folder-level scanner) needs to make a similar call.
- Connects to the general "shared orchestration host has real constraints (single drive, no
  desktop session, no admin)" theme already scattered across other knowledge docs (e.g.
  `dev-server-no-gpu-blocks-unreal-unity-3d-rendering.md`) — this is the file-I/O-specific
  instance of "check the host's actual physical/permission topology before assuming a feature's
  full production surface is testable as-is".

## Evidence (task 3500, 2026-09-17)

- `wmic logicaldisk get name` on this host returns only `C:` — confirmed no second drive exists
  to test real cross-volume behavior against.
- 24/24 xunit tests pass, including `RoundTrip_OrganizeThenUndo_ByteIdenticalStartState_
  IncludingCrossVolume` (uses `forceCrossVolume: true` both directions) and
  `Query_And_Export_MatchSourceFolder_RegardlessOfSlashDirection` (regression test for the
  path-separator bug, added after finding it live).
- Live Playwright pass caught the CSV-export bug (`ExportCsv` returned only the header row for a
  forward-slash-styled `sourceFolder` query param) that no unit test had caught, because every
  unit test's filter and stored path shared the same code path (`Path.Combine`) end to end.

## Implications for Jengo

- When a Done-when item requires proving something works "end to end" or "byte-identical" and
  the mechanism genuinely depends on host topology the test runner doesn't control, add an
  explicit, documented, `internal`-scoped override parameter rather than skipping that part of
  the test coverage or writing a flaky/slow integration test against real hardware that may not
  exist on this host.
- When a task's own Technical notes name a specific API/mechanism as a hint (not a hard
  requirement — check the Done-when wording), it's fine to deviate if a documented, defensible
  reason exists (testability, reliability, existing code reuse) — state the reasoning plainly in
  the PR/AGENT_PROGRESS entry rather than silently picking the harder option to look more
  "correct" to the letter of the notes.
- Any file-path field used for prefix/LIKE matching (or any string comparison implying a
  hierarchical path relationship) needs canonicalization at BOTH write and read time, not just
  one side — mismatched separators are a silent, exception-free failure mode that a same-code-
  path unit test structurally cannot catch.

## Connections to Existing Knowledge

- [[jengo-desktop-file-organizer-architecture-facts-3500]] — the architecture/predecessor-chain
  facts this task's own refinement session recorded; this doc is the "what was actually built"
  follow-up.
- [[jengo-desktop-file-organizer-epic-3496-3501-reference-files-unreachable]] — the epic-level
  framing (don't chase unreachable `E:\` reference files).

## Actionable Takeaways

- Reach for a documented, narrowly-scoped `internal` override parameter (with
  `InternalsVisibleTo`) the moment a feature's correctness depends on host topology (drive
  count, OS capability, network reachability) that a test runner can't literally reproduce —
  don't leave that logic path untested or write a test that only passes by accident of the host
  it happens to run on.
- Before shipping any folder-prefix / path-hierarchy filter, write a regression test that
  deliberately mixes separator styles between the write side and the query side — a unit test
  built entirely from one `Path.Combine` call will never catch this class of bug.
- "X or Y" in a Done-when list is a real choice, not a suggestion to implement both — pick based
  on which option the task's OTHER hard requirements (here: a headless, deterministic round-trip
  undo test) actually make achievable, and say why in the PR.
