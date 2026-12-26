---
title: Jengo Desktop MSI upgrade drops main binaries — WiX auto-harvest GUID drift across versions
source: JengoWork task 660 (backlog refinement), 2026-08-23
type: discovery
date_integrated: 2026-08-23
tags: [wix, msi, installer, jengo-desktop, component-guid, majorupgrade]
relevance_to_jengo: jengo-desktop is Jengo's own product; a broken upgrade path breaks Jengo's own distribution to end users, not a client's.
---

# Jengo Desktop MSI upgrade drops main binaries

## Core Claims
1. `installer/Package.wxs` (WiX 5) uses `<Files Include="$(var.PublishDir)\**" />` to auto-harvest every file under the self-contained publish output into its own auto-generated Component/GUID — no explicit Component/GUID list is maintained by hand.
2. Auto-harvested Component GUIDs are only reliably stable across two builds when the harvested file SET is identical. `jengo-desktop` releases add/remove files between versions routinely (v0.7.0 added policy engine, credential vault, repair engine, AI-repair on top of v0.6.1 — PRs #2-#13), which can shift the harvester's Component-Id de-duplication/assignment for unrelated files.
3. Observed symptom (v0.6.1 → v0.7.0 upgrade via `msiexec /i ... /passive`): 729/733 files survived the upgrade, but exactly the 4 main binaries (`JengoDesktop.Shell.exe/.dll`, `JengoDesktop.Host.exe/.dll`) were removed — app unstartable until a repair-install (`REINSTALL=ALL REINSTALLMODE=amus`).
4. This is a known class of MSI/WiX failure: `<MajorUpgrade>`'s default `RemoveExistingProducts` scheduling assumes stable Component identity across versions for the same install path; if the new version's component for a given path has a different GUID than the old version's, Windows Installer can end up removing a file the new version just installed (or never installing it in the first place under the GUID the old version's uninstall now targets).

## Key Concepts
- **WiX `<Files Include>` harvesting**: convenience wildcard that generates one `<Component>`/`<File>` per matched file with an auto GUID, instead of hand-authored components.
- **Component GUID stability**: the MSI upgrade contract requires the SAME component (by GUID) to represent the SAME resource across versions. Harvest tools are only safe for `MajorUpgrade` if they guarantee that stability; simple wildcard harvesting during a fresh `wix build` per version does not.
- **RemoveExistingProducts scheduling**: WiX's `<MajorUpgrade />` default schedules old-product removal in a way that's supposed to be safe (new files staged before old product removed), but that safety depends on the old and new component tables agreeing on identity for shared paths.

## Architecture / Mechanism
Build pipeline: `installer/build-msi.ps1 -Version X.Y.Z` runs `dotnet publish` (self-contained win-x64) then `wix build Package.wxs -d PublishDir=... -d Version=...`. Every version's MSI is built fresh from a fresh harvest — nothing pins Component/File identity between version N and N+1 builds.

## Implications for Jengo
- Any WiX-harvested installer for a fast-moving product (frequent new files between releases) needs either (a) pinned/explicit GUIDs for critical files, or (b) a harvest approach with a genuinely deterministic Component-Id scheme independent of which other files exist in the same build (e.g. hash purely the relative install path, never an enumeration-order-based counter).
- No `v0.6.1` git tag remains on `origin` (only `v0.7.0`) — a literal historical 2-version repro isn't possible; verification must build two synthetic versions with a deliberately different file set to reproduce the drift condition.
- `wix` CLI is not installed as a global dotnet tool on this devserver (`dotnet tool install --global wix` needed before a local build/test of this fix).

## Connections to Existing Knowledge
- General "auto-generated identifiers become unstable across builds" failure class — same shape as component-GUID/hash-based dedup drift issues seen elsewhere in the org's build tooling, but this is the first WiX/MSI instance recorded.

## Actionable Takeaways
- When refining or implementing any future jengo-desktop installer/release task, check this doc first instead of re-deriving the build pipeline (`installer/build-msi.ps1`, `installer/Package.wxs`, no wix CLI preinstalled, no old version tags to repro against).
- The eventual fix should leave behind a reusable 2-version upgrade test script (e.g. `installer/test-upgrade.ps1`) so every future release can self-check before shipping, not just this one bug.
