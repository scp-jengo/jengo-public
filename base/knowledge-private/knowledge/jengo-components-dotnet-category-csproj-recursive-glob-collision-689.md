---
title: jengo-components dotnet/<category> extractions - new subfolder component collides with an existing category-root .csproj's default recursive glob
source: JengoWork task 689 (jengo-components: Extract EnvironmentScanner to dotnet/monitoring)
type: pattern
date_integrated: 2026-09-03
tags: [jengo-components, dotnet, msbuild, csproj, extraction]
relevance_to_jengo: every future dotnet/* extraction task in jengo-components risks a silent build break if the target category folder already has a component
---

# jengo-components dotnet/<category> extractions — new subfolder component collides with an existing category-root .csproj's default recursive glob

## Core Claim

Adding a new subfolder-style component (its own `.csproj` + `Tests/` subfolder) inside a
`jengo-components/dotnet/<category>/` directory that ALREADY has a component living directly at
that category folder's root (its own `JengoComponents.<Category>.csproj` sitting next to `.cs`
files, e.g. `dotnet/monitoring/JengoComponents.Monitoring.csproj` + `BackupService.cs`) breaks
that pre-existing root project's build. SDK-style `.csproj` files glob `**/*.cs` recursively
from the project file's own directory by default, with no automatic exclusion for a sibling
subdirectory just because that subdirectory has its own `.csproj`. The pre-existing project
silently starts compiling the new subfolder's `.cs` files too — including its `Tests/*.cs`,
which fails hard with `CS0246: FactAttribute could not be found` since the root project has no
xunit reference.

## Key Concepts

- **jengo-components repo has two competing conventions for `dotnet/<category>/`:** some
  categories (`dotnet/agents`, `dotnet/notifications`, `dotnet/monitoring`) put ONE shared
  `JengoComponents.<Category>.csproj` at the category-folder root, with multiple `.cs` files
  co-existing as siblings. Others (`dotnet/auth/BasicAuthMiddleware/`) nest each component in
  its OWN subfolder with its own `.csproj`. Nothing in COMPONENTS.md or the repo README states
  which convention a NEW extraction should follow when the target category already has content.
- Prior extractions into empty categories (`dotnet/agents` task 685, `dotnet/notifications` task
  681) never hit this because there was nothing at the category root yet to glob-collide with —
  their own AGENT_PROGRESS.md entries explicitly note "no collision today, folder was empty
  before this PR", already flagging this as a known future risk.
- The fix is the same pattern `dotnet/agents/JengoComponents.Agents.csproj` already uses for its
  own `Tests/` subfolder: `<Compile Remove="Tests\**\*.cs" />`. Applied here to the
  PRE-EXISTING category-root project, excluding the NEW subfolder: `<Compile Remove=
  "EnvironmentScanner\**\*.cs" />` inside `JengoComponents.Monitoring.csproj`.

## Implications for Jengo

Before adding any new component to a `jengo-components/dotnet/<category>/` folder:
1. Check whether that category folder already has a `.csproj` sitting directly at its root
   (not nested in a subfolder). If yes, and the new component is going into a nested subfolder
   of that same category, you MUST add a `<Compile Remove="<NewSubfolder>\**\*.cs" />` line to
   the existing root `.csproj` — otherwise the pre-existing project silently starts compiling
   the new component (and its Tests) and fails to build.
2. After making that exclusion, `dotnet build` EVERY `.csproj` in the repo, not just the new
   one — this is a two-sided collision (the old project needs the fix; the new one is fine on
   its own since a fresh `Compile Remove="Tests\**\*.cs"` in the new project's own file already
   isolates it from ITS OWN Tests subfolder). Confirmed via a full sweep of all 6 `.csproj`
   files in the repo, not just the new EnvironmentScanner one.
3. This has no bearing on whether to use the shared-root-csproj vs. nested-subfolder-csproj
   convention going forward — that's still an open, undocumented choice per category — but
   whichever is picked, the glob-collision check above is mandatory the moment a category folder
   stops being empty.

## Connections to Existing Knowledge

Same underlying MSBuild default-glob behavior as the `Tests/` subfolder exclusion pattern
already used in `dotnet/agents/JengoComponents.Agents.csproj` (task 685) — this is that same
class of bug, just triggered by a SIBLING component subfolder instead of a Tests subfolder.

## Actionable Takeaways

- Grep `find <repo>/dotnet/<category> -name "*.csproj"` before creating a new component in an
  already-populated category — if more than the new project's own `.csproj` and its `Tests`
  variant would exist, check every OTHER `.csproj` there for a missing `<Compile Remove>` line
  covering your new subfolder.
- Always do a whole-repo `dotnet build` sweep (every `.csproj`, not just the new one) as part of
  the VERIFICATION GATE for any jengo-components dotnet/* extraction task — a clean build of the
  new project alone does not prove the rest of the repo is unaffected.
