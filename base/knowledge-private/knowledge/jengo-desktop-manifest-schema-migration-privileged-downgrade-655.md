---
title: jengo-desktop local manifest.json predates new InstallLevel field, silently downgrades Privileged to Consent
task: 655 (D6: Deterministic repair + installatieniveaus Silent/Consent/Privileged)
pr: <github-org>/jengo-desktop#7
date: 2026-08-23
pattern: FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS (local on-disk state file variant)
---

## What happened

PR #7 added `InstallCommand`/`InstallLevel` fields to `EnvironmentRequirement`
(`EnvironmentManifest.cs`), used by the new `RepairEngine` to decide whether an
install action may run automatically (Silent), needs a UI click (Consent), or
must always stay a human/elevation step (Privileged). `dotnet`/`npm` are
`Privileged` in the new `EnvironmentManifest.Default()`.

`ManifestStore`'s constructor does `Current = Load() ?? EnvironmentManifest.Default();`
and only calls `Save()` if the file doesn't exist yet. On any node that already
ran D1/D2 (task 649/650, merged before this PR), `%LOCALAPPDATA%\JengoDesktop\manifest.json`
already exists — written by the OLD `Default()`, which had no `InstallCommand`/
`InstallLevel` keys at all. `System.Text.Json` deserialization leaves missing
JSON properties at their C# default, so `InstallLevel` silently comes back
`"Consent"` (its default initializer) for every requirement, including `dotnet`
and `npm` — regardless of what the new `Default()` says they should be.

Confirmed live, not just read from the diff: this dev machine already had
exactly such a stale `manifest.json` (from an earlier D1/D2 session). Loading it
through the real `ManifestStore` in a throwaway harness returned
`InstallLevel=Consent` for every requirement. Worse, the OLD `dotnet` entry's
`InstallHint` text was still the bare command `"winget install
Microsoft.DotNet.SDK.10"` (the PR only appended `" (administrator)"` to the
*new* default's hint) — and `RepairPlanItem.Command` falls back to `InstallHint`
whenever `InstallCommand` is empty. So on an already-running node, one
"Repareer" click on a missing/outdated .NET SDK would have actually shelled out
to the real SDK installer under nothing but a Consent-level gate — bypassing
the Privileged elevation+explicit-approval tier that is this task's own named
acceptance criterion.

## Why this is easy to miss

The diff itself is clean and the implementer's own "6/6 checks, live geverifieerd"
verification almost certainly ran against a manifest.json this same session had
just (re)written with the new code — so `Load()` returned the new, correct
defaults every time. The bug only exists for a manifest.json written by an
*older* build, which is the realistic state of every node this feature is meant
to run on, not an edge case.

## Generalization

This is the same shape as the existing `FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS`
review check, but the "existing record" here is a **local on-disk JSON state
file written by an earlier build of the same app**, not a shared server-side
config/DB row. Any Jengo desktop-node feature that adds a new gating field to a
JSON shape persisted in `%LOCALAPPDATA%` (or similar local state) needs the same
scrutiny: a missing-field default that's *more permissive* than the field's
intended meaning for pre-existing local files is a live security-relevant gap
the moment the new build ships to a machine that already has state on disk.

## Fix (applied in a later review round)

`ManifestStore.Load()` needs an explicit migration step: for each loaded
requirement whose `Name` matches a `Default()` entry and whose `InstallCommand`
is still empty (the tell that this requirement predates the new fields),
backfill `InstallCommand`/`InstallLevel` from `Default()` and re-`Save()` —
don't let an old file's absence of a field silently relax a safety tier.

## See also

[[review-fail-open-default-reopens-same-day-safety-fix-869edvxrr]]
[[review-curated-allowlist-defaults-to-enabled-on-absence]]
