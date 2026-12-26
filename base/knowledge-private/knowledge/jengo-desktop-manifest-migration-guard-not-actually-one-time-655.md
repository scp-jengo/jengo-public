---
title: "One-time" JSON migration guard keyed on empty-field-sentinel re-fires forever when the field's correct value is also empty
source: JengoWork task 655 (jengo-desktop D6, RepairEngine + installatieniveaus, review round 2)
type: discovery
date_integrated: 2026-08-23
tags: [jengo-desktop, dotnet, json-migration, idempotency, code-review]
relevance_to_jengo: reusable review pattern — any "backfill missing fields from a default, guarded by is-this-field-still-empty" migration is silently NOT one-time for whichever field's correct value is itself empty by design
---

# "One-time" migration guard keyed on empty-field-sentinel re-fires forever when the field's correct value is also empty

## Core Claims
1. `ManifestStore.Load()` in `jengo-desktop`'s `EnvironmentManifest.cs` (PR #7, commit `bd01b2d`) fixes a real, confirmed security-relevant bug: a pre-D6 `manifest.json` (any node that only ran D1/D2) deserializes with every requirement's `InstallCommand`/`InstallLevel` at their C# defaults (`""`/`"Consent"`), silently downgrading `dotnet`/`npm` from the intended `Privileged` install level to `Consent` — reachable because `dotnet`'s `InstallHint` text happens to be a real, runnable winget command the repair engine's Command-fallback picks up. The fix backfills both fields from `EnvironmentManifest.Default()` whenever `InstallCommand` is still empty, then re-saves.
2. The fix's own doc comment claims this is a one-time migration ("Bewaart direct terug zodat de migratie eenmalig is" — saves immediately so the migration is one-time). This is true for every requirement whose `Default()` entry has a non-empty `InstallCommand` (git, node, python, dotnet, claude, playwright) — after the first migration+save, `InstallCommand` is non-empty, so the `string.IsNullOrEmpty(req.InstallCommand)` guard is false on every subsequent `Load()`.
3. It is FALSE for `npm` specifically: `npm`'s own `Default()` entry has NO `InstallCommand` at all (npm ships bundled with Node.js — `InstallHint = "meegeleverd met Node.js"`, no separate install command by design). So even after migration+save, `npm.InstallCommand` stays `""` forever — meaning the guard's trigger condition never becomes false for this one field, and `MigrateLegacyInstallFields` re-applies `def.InstallLevel` (`Privileged`) to npm on EVERY single `Load()`, i.e. every app start. A user who manually edits `manifest.json` to set `npm.InstallLevel = "Consent"` (the manifest is explicitly documented as user-editable — `ManifestStore`'s own constructor comment: "zodat de gebruiker ... hem declaratief kan aanpassen") has that edit silently reverted on the very next app restart.

## Key Concepts
- **Sentinel-value migration guard**: using "is field X still at its zero-value" as the trigger for a one-time backfill only works when the CORRECT final value of X is guaranteed non-zero. If the domain has even one legitimate entry whose correct value for X genuinely IS the zero-value, the guard degenerates from "run once" to "run every time for that entry" — with zero code-level distinction between "never migrated yet" and "migrated, and correctly empty."
- **Safe-direction bug vs. security-regression bug**: this is the mirror image of the original flagged bug. The original bug silently loosened a security-relevant setting (Privileged → Consent, a real exploit path). This one silently tightens/locks a setting (any InstallLevel → Privileged, permanently, for npm specifically) — overly conservative, not exploitable, doesn't violate the task's own stated acceptance criteria ("Privileged blijft altijd mens-stap"). Proportionality matters for the verdict: the safe-direction variant is a non-blocking follow-up, not a CHANGES REQUESTED finding, even though the code shape is structurally identical to the exploit that DID block the previous review round.

## Architecture / Mechanism
```csharp
private void MigrateLegacyInstallFields(EnvironmentManifest manifest)
{
    var defaults = EnvironmentManifest.Default().Requirements.ToDictionary(r => r.Name);
    var migrated = false;
    foreach (var req in manifest.Requirements)
    {
        if (string.IsNullOrEmpty(req.InstallCommand) && defaults.TryGetValue(req.Name, out var def))
        {
            req.InstallCommand = def.InstallCommand;   // for npm: "" -> "" (no-op)
            req.InstallLevel = def.InstallLevel;         // for npm: always re-forced to Privileged
            migrated = true;
        }
    }
    if (!migrated) return;
    Current = manifest; Save();
}
```
Verified live (not just read statically) with a throwaway console harness reimplementing this exact algorithm against an in-memory JSON string (see "Implications" below for why a real `ManifestStore` instance couldn't be used directly): a legacy file migrates dotnet/npm to `Privileged` correctly on first load (confirming the original fix); a simulated manual edit of npm's `InstallLevel` down to `Consent`, saved to disk, then reloaded through the same migration function, comes back `Privileged` again — the customization does not survive a reload.

## Implications for Jengo
- When reviewing ANY "backfill from defaults, guarded by field-still-empty" migration, check every entry in the defaults table for one whose correct value is ITSELF the guard's sentinel (empty string, zero, null, false) — that entry is not actually one-time-migrated, it's permanently re-pinned.
- This finding did not block the PR: the direction of the drift matters as much as the existence of drift. A gate that becomes MORE restrictive on every reload is not the same severity as one that becomes LESS restrictive (the original, blocking finding on this same PR). Same proportionality logic as `review-orthogonal-deferred-decision-not-a-merge-gate.md` and the DoD-asserts-pre-existing-protection family of checks.
- Reconfirms `dotnet-localappdata-env-var-not-respected-on-windows-652.md` (same repo, same day): a `LOCALAPPDATA` env var override does NOT redirect `Environment.SpecialFolder.LocalApplicationData` on Windows .NET, so a verification harness for any `JengoDesktop.Host` store class must NOT instantiate the real store type against an env-var-overridden path — it will silently touch the REAL `%LOCALAPPDATA%\JengoDesktop\` on this shared host. This session avoided that entirely by reimplementing the pure migration function in an isolated throwaway project rather than constructing a real `ManifestStore`, sidestepping the special-folder problem altogether instead of trying (and failing) to isolate it.

## Connections to Existing Knowledge
- [[dotnet-localappdata-env-var-not-respected-on-windows-652]] — same repo, same day, the special-folder isolation trap this session deliberately worked around.
- `review-orthogonal-deferred-decision-not-a-merge-gate.md` / `review-dod-claims-existing-route-guard-but-none-exists-869eckp84.md` — same proportionality principle: a real, verified finding that doesn't violate the task's own stated acceptance criteria and pushes in the SAFE direction is a follow-up note, not a blocker.

## Actionable Takeaways
- When a PR fixes a "field missing → wrong default" migration bug by backfilling from a defaults table, check whether ANY entry's correct default value for the guarded field is itself the empty/zero sentinel — if so, name it as a (likely non-blocking, direction-dependent) follow-up rather than assuming "re-saves immediately, so it's one-time" is true for every entry just because it's true for most.
- Don't instantiate a `JengoDesktop.Host` store class (`ManifestStore`/`SettingsStore`/`ConsentStore`/`TaskStore`/etc.) directly in a verification harness on this shared host, even with `LOCALAPPDATA` overridden — reimplement the specific pure-logic method under test in an isolated throwaway project instead.
