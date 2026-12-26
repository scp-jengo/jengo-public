---
title: WiX auto-harvested Component GUIDs are a pure path hash, not harvest-order dependent
source: task 660 (jengo-desktop, MSI-upgrade drops Shell.exe/Host.dll), PR #17
type: discovery
date_integrated: 2026-08-26
tags: [wix, msi, installer, component-guid, major-upgrade, jengo-desktop]
relevance_to_jengo: jengo-desktop ships itself via a WiX 5 MSI that Jengo builds/publishes; any future installer regression on this repo should start from this finding instead of re-guessing the mechanism.
---

# WiX auto-harvested Component GUIDs are a pure path hash, not harvest-order dependent

## Core Claims

1. WiX 5's built-in `<Files Include="glob">` wildcard harvester generates each file's
   `Component`/`File` `Id` (and the `Guid="*"`-derived actual GUID) deterministically from the
   file's **install-relative path only** — not from the surrounding sibling file set, not from
   enumeration order, and not from the file's own byte content.
2. This was empirically proven, not assumed: three throwaway MSIs were built off the *same*
   unpatched `Package.wxs` — (a) the full ~400-file publish output, (b) the same tree with 105
   sibling files deleted, (c) the same tree with the 4 target files' own bytes modified — then
   decompiled with `wix msi decompile` and diffed at the `<Component Guid="...">` level. All
   three produced byte-identical Component Ids/GUIDs for the 4 target files.
3. This DISPROVES the common assumption ("a changed file set shifts harvest order, which
   shifts auto-generated GUIDs") as a general, reliably-reproducible mechanism for this
   harvester. It does NOT disprove that GUID drift can happen — it narrows what can actually
   cause it.
4. The real risk with wildcard-harvested GUIDs is not "routine file churn" but that the
   identity is an **internal, unversioned implementation detail** of the WiX compiler with no
   documented stability contract across WiX toolset versions or a publish-layout change (e.g. a
   TFM/RID output directory convention change moving a file to a different relative path). For
   most files a GUID flip on such an event is a harmless silent reinstall on the next MSI
   upgrade; for load-bearing files (the ones that let the app start) it is fatal — MSI's
   major-upgrade logic treats the new-GUID component as unrelated to the old one and simply
   drops the old one's files.

## Key Concepts

- **`Guid="*"` auto-generation**: WiX computes a deterministic UUID-v5-style GUID from a hash
  input when a `Component`'s `Guid` attribute is `*` (or implicit via the `Files` harvester).
  Confirmed empirically to depend only on relative path for this harvester.
- **MSI major upgrade + component identity**: on an upgrade, MSI compares the new product's
  Component table (keyed by GUID) against the old one. A component whose GUID isn't present in
  the new product is uninstalled; one whose GUID is new is installed as new. There is no
  "same file, same path, please just overwrite" semantic — identity is 100% GUID-based.
- **Pinned/explicit GUIDs**: the correct WiX pattern for any file whose absence breaks the
  product — exclude it from wildcard harvesting, give it its own `<Component Guid="fixed-uuid">`
  that a human writes once and never changes.

## Architecture / Mechanism

`installer/build-msi.ps1` publishes `JengoDesktop.Shell` (self-contained win-x64), which pulls
in `JengoDesktop.Host.dll`/`.exe` via project reference copy, then `wix build` harvests
`$(var.PublishDir)\**` into one `ComponentGroup`. Before the fix, this single wildcard covered
all ~733 files including the two apps' own entry-point exe/dll. After the fix
(`installer/Package.wxs`), those 4 files are explicitly excluded from the wildcard via nested
`<Exclude Files="..." />` elements and re-declared in their own `ComponentGroup` with
hand-assigned, permanent GUIDs.

## Implications for Jengo

- When diagnosing "MSI upgrade silently drops some files" on ANY WiX-based installer (not just
  jengo-desktop), don't assume "the file set changed, therefore harvest order changed, therefore
  GUID changed" is provable by just adding/removing a file and re-testing — it may not
  reproduce, as it didn't here. The decompile-diff technique (`wix msi decompile` on two
  throwaway builds, grep the `<Component Guid=` lines for the affected files) is the fast, cheap
  way to check whether identity actually moved, rather than trusting either theory blind.
- Any file whose absence makes an app unable to start (main exe, main entry DLL, or a licensing/
  auth-critical file) should get a pinned, explicit Component GUID from day one in any new WiX
  installer Jengo authors — don't wait for a real incident to add this.

## Connections to Existing Knowledge

- General principle overlaps with the "stale comment claiming shared content locates missing
  wiring" class of finding: an assumed mechanism in a task's own technical notes ("vermoedelijke
  oorzaak") is a hypothesis to test, not a given — the actual fix (pin the GUIDs) was correct
  regardless, but the causal story needed independent verification before being repeated as fact.

## Actionable Takeaways

- `installer/test-upgrade.ps1` (jengo-desktop) now runs this exact 2-version upgrade scenario
  and should be re-run before every MSI release, not just once at fix time.
- If jengo-desktop's installer ever needs a NEW load-bearing file (a new required native DLL,
  a new required config file the app can't start without), exclude it from the wildcard harvest
  and give it its own pinned GUID in the same `CriticalBinaries` `ComponentGroup` — don't let it
  fall into the general wildcard by default.
