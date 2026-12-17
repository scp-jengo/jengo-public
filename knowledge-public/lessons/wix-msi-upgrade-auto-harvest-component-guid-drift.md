---
title: MSI major upgrade drops main binaries: WiX auto-harvest component GUID drift across versions
type: pattern
---

# MSI major upgrade drops main binaries: WiX auto-harvest component GUID drift across versions

Symptom: after a major upgrade from one release to the next, nearly all files survive but the main executables and their DLLs are removed, so the app will not start until a repair install (`REINSTALL=ALL REINSTALLMODE=amus`).

Cause: the installer harvests the publish folder with a wildcard (`<Files Include="...\**" />`), which generates one component per file with an auto-generated GUID. Those GUIDs are only reliably stable between two builds when the harvested file set is identical. When releases add or remove files, component identity can shift for unrelated files. `<MajorUpgrade>` assumes the same path keeps the same component GUID across versions; if it does not, Windows Installer can remove a file the new version just installed.

Mitigations:
- Pin explicit GUIDs for critical files, or use a harvest scheme whose component id is derived deterministically from the relative install path alone (never an enumeration counter).
- Keep a reusable two-version upgrade test script (install N, upgrade to N+1, assert key binaries exist) and run it before every release.
- You cannot repro from a single tag; build two synthetic versions with a deliberately different file set.

General class: auto-generated identifiers that must stay stable across builds.
