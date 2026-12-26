---
title: Review pattern — task's closed component enumeration misses sibling call sites to the same underlying API
source: JengoWork task 658 (board 11, jengo-desktop), PR #16, 2026-08-25
type: pattern
date_integrated: 2026-08-25
tags: [code-review, architecture-gap, jengo-desktop, data-directory, review-verification]
relevance_to_jengo: confirms a new named review-pattern check — distinct from the already-documented "spec names a required gate component" (task 656) and "sibling save-path shares unfixed bug" (task 869eed1d8) patterns — for tasks whose scope is a closed, explicit list of files/components derived from a Problem statement's own itemization
---

# Review pattern: task's closed component enumeration misses sibling call sites to the same underlying API

## Core Claims

1. When a task's Problem statement itemizes a fixed list of state ("settings, consent,
   manifest, task list, audit log, search index") and the Done-when/Technical-notes sections
   translate that into a matching closed list of named files/classes, the enumeration was
   very likely derived by someone auditing the codebase for THAT specific vocabulary — not by
   grepping for the actual underlying mechanism the task exists to eliminate direct calls to.
   The list can be internally consistent (Problem statement N items == Done-when N items ==
   Technical-notes N files) and still be incomplete, because a sibling component using
   different vocabulary (a "repair" subsystem instead of "settings/consent/manifest") calls
   the identical underlying API for the identical reason.
2. The definitive check is a single repo-wide grep for the underlying API/mechanism the task
   is built around — here `Environment.SpecialFolder.LocalApplicationData` — not a re-read of
   the task's own file list. A hit in a file the task never named, whose write happens for the
   same reason (shared per-machine state that collides across "isolated" sessions), is a live,
   in-scope finding, not a hypothetical follow-up.
3. Severity depends on whether the missed call site is EAGERLY exercised (every process
   startup) or only on-demand. Here `RepairEngine`'s constructor unconditionally creates a
   directory and sets an audit-log path under the real `%LOCALAPPDATA%\JengoDesktop`, and
   `RepairEngine` is a constructor dependency of `HealthSupervisor`, registered via
   `AddHostedService` (always-on, not request-gated) — so the gap fires on literally every
   single Host start, override or not, not just when the repair feature is manually exercised.
   `AiRepairService` has the identical pattern but is only lazily constructed on first
   `/api/ai-repair/*` call, a slightly lower-severity variant of the same bug.
4. This is provable live in one extra run: start the app with the override active, confirm the
   override-covered files land in the throwaway folder (as the PR's own claim would predict),
   then check the REAL shared folder for the missed component's output directory/file — its
   mtime will match this exact test run despite the override being set.

## Key Concepts

- **Closed-enumeration blind spot**: a task's own explicit scope list is not proof of
  completeness just because it's internally consistent across Problem/Done-when/Technical-notes
  — it reflects the author's own audit method (search by feature-vocabulary), which structurally
  cannot find components describing themselves with different vocabulary (here: "repair
  backups"/"repair audit" rather than "settings"/"consent"/"manifest").
- **Eager-vs-lazy DI severity split**: in ASP.NET Core, `AddSingleton<T>()` alone is lazy
  (constructed on first resolution); a class becomes eager the moment ANYTHING with an
  `AddHostedService` registration takes it as a constructor dependency (directly, or
  transitively through another singleton). Grep hosted-service constructors specifically when
  assessing whether a missed call site is "always fires" vs "only on manual trigger."

## Architecture / Mechanism

PR #16 correctly added a shared `DataDirectory.Resolve(IConfiguration)` helper and wired all 6
components the task's own Done-when explicitly named (SettingsStore, ConsentStore,
ManifestStore, TaskStore, PolicyEngine, EmbeddingIndexService) — each constructor extended with
`IConfiguration config`, each `AddSingleton<T>()` in `Program.cs` with no manual factory so DI
auto-wired the new parameter. Live-verified: ran the Host with no override (real `%LOCALAPPDATA%`
byte-identical to a pre-test hash backup afterward), then with `JengoDesktop__DataDir` pointed at
a throwaway folder — `POST /api/settings`, `POST /api/consent/category`, `ManifestStore`, and
`EmbeddingIndexService` all wrote only into the throwaway folder.

`grep -rn "SpecialFolder.LocalApplicationData" --include=*.cs .` (repo root) surfaced 2 more hits
beyond the 6 fixed + the new `DataDirectory.cs` itself + the already-explicitly-out-of-scope
`LauncherForm.cs` (Shell project, WebView2 cache — correctly excluded per the task's own
Technical notes): `RepairEngine.cs:48-58` (`_backupDir` = `repair-backups/`, `_auditPath` =
`repair-audit.jsonl`) and `AiRepairService.cs:68-82` (`_backupDir` = same `repair-backups/`,
`_auditPath` = `ai-repair-audit.jsonl`, `_repairAuditPath` = same `repair-audit.jsonl`).

Live reproduction: deleted `repair-backups/` from the real AppData folder, started the Host with
the override active (throwaway folder), confirmed `repair-backups/` reappeared in the REAL
AppData folder (mtime matching the test run) while the throwaway folder only got
`index.db`/`manifest.json`. Traced why it's unconditional: `HealthSupervisor.cs:58` takes
`RepairEngine repair` as a constructor parameter, and `Program.cs:46-47` registers
`HealthSupervisor` via `builder.Services.AddHostedService(sp =>
sp.GetRequiredService<HealthSupervisor>())` — the generic host starts every `IHostedService` at
app startup, which forces `HealthSupervisor`'s (and transitively `RepairEngine`'s) construction
unconditionally, regardless of whether any repair action is ever taken.

## Implications for Jengo

- When reviewing a "route all writers of X through a new override/config value" task, don't stop
  at verifying the task's own named list — grep the whole repo for the underlying OS/framework
  call the task exists to eliminate (`Environment.SpecialFolder.*`, a hardcoded connection
  string, a hardcoded URL) and diff that grep's hit count against the named list's file count.
  A mismatch is a real, in-scope CHANGES REQUESTED finding when the missed site shares the exact
  same purpose/harm as the ones already fixed (same real-shared-folder collision risk here), not
  a separate feature to defer.
- When assessing severity of a missed call site in a DI-based .NET app, check whether it's reached
  through an `AddHostedService` constructor chain — that's the difference between "fires on every
  single process start" (high severity, blocks approval) and "only on manual feature use" (still
  in-scope, but a smaller blast radius).

## Connections to Existing Knowledge

- `review-spec-names-required-gate-component-adhoc-substitute-656.md` — same repo (jengo-desktop),
  same reviewer technique (a targeted grep beats a deep read), different shape of gap: that
  pattern is a substitute component silently replacing a named required gate; this pattern is a
  sibling component sharing the identical unfixed bug that the task's own enumeration never named.
- `gh-token-env-var-overrides-gh-auth-switch-per-bash-call.md` addendum 14 — same task chain
  (jengo-desktop, `<ci-account>` account), confirms the keyring-dead / local-clone-embedded-token
  recovery still holds a second time on the same repo (no new addendum needed, just re-confirmed).
- Sibling giant-checklist patterns already in the review dispatch prompt: SIBLING-SAVE-PATH-
  SHARES-UNFIXED-BUG CHECK and TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX CHECK are the closest existing
  entries — both are about the same bug surviving in an un-named sibling; this occurrence adds
  the "grep the underlying mechanism, not the task's own file list" refinement specifically for
  tasks whose scope was derived from a Problem statement's closed itemization.

## Actionable Takeaways

- For any "add a config override so component X stops calling hardcoded resource Y directly"
  task: after confirming the named components are fixed, grep the WHOLE repo for the literal
  API call being eliminated. Treat any extra hit sharing the same purpose as in-scope, not a
  follow-up — especially if it's reachable via an `AddHostedService` chain (eager, every startup).
- Verify live, not just by reading code: run the app a second time with the override active and
  check the REAL (non-override) folder for the missed component's output — this is one extra
  `dotnet run` + `ls`, cheap, and turns "the grep found something" into a proven reproduction.
