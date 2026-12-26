---
title: Jengo Desktop File Organizer epic (3496-3501): cited E:\ reference files unreachable, all still backlog
date: 2026-09-16
task: 3501 (JengoWork board 11, Jengo Desktop)
---

## What

Six sibling tasks on JengoWork board 11 (Jengo Desktop) form one epic:
- 3496 - epic: generic OrganizerService + scan pipeline
- 3497 - rules-engine + classification (regex first, LLM fallback)
- 3498 - proposal/approval flow via PermissionBroker
- 3499 - background mode (watcher + periodic sweep)
- 3500 - move-log, undo, collision-handling
- 3501 - duplicate + sensitive-file detection (this task)

As of 2026-09-16, 3500 and 3501 were refined first (this session). 3499 was refined next
(same session, same day) - value 8, effort 5, intent_confidence 85, hard predecessors named as
3496 (scan/proposal pipeline) + 3498 (approval flow). 3496, 3497, 3498 remain `backlog`. Nothing
in this epic has been built yet as of this writing (confirmed: no `PermissionBroker.cs` exists in
the repo, only `PolicyEngine.cs`; `TaskRunner.cs` exists but has no organizer-specific code; no
FileSystemWatcher/batching code anywhere).

Every one of these six tasks' descriptions cites the same reference implementation:
`E:\temp\organize_da.ps1` + `E:\Downloads_archive\_verplaatsingen-log.csv` +
`E:\Downloads_archive\_VERWERKINGSVOORSTEL.md` (the real practice-case files the owner organized
by hand on his own machine, 507 items / 11.8 GB, 2026-09-16). **None of these paths exist on the
orchestration host** - `E:\` on this machine has no `temp\organize_da.ps1` or
`Downloads_archive\` at all. This is a different-machine reference, not a missing-file bug.

## Why it matters

Any future refinement or implementation session dispatched on 3496-3500 will hit the exact same
dead end if it tries to actually open the cited reference files for concrete detail (e.g. the
real category regex list, the real proposal Markdown format, the real CSV log schema) - don't
burn a search cycle looking for them under different drive letters or a synced OneDrive path.
Treat the ClickUp/JengoWork description's own prose as the source of truth instead; each sibling
task's description already restates the relevant pipeline/format details inline (e.g. 3497 lists
the proven category regex set directly in its own text).

## How to apply

- Before implementing 3496-3500, `ls`/`Test-Path` the cited E:\ paths once - if still absent,
  don't chase them further; build from the task descriptions' own inlined detail instead.
- If a human (the owner) later copies these files onto the orchestration host or a shared drive,
  update this note - the dead end may resolve itself.
- When refining any task in this epic, name the epic's own predecessor task (3496 for anything
  building "on top of the scan") as a HARD PREDECESSOR line, per the standard
  predecessor-chain-is-not-needs-input guidance - don't bounce to `needs input` just because
  3496 itself is still backlog too.
- For concrete repo facts to cite in a refined spec (real class names, existing patterns to
  mirror, what infrastructure is genuinely missing), see
  [[jengo-desktop-file-organizer-architecture-facts-3500]] - written during task 3500's own
  refinement, 2026-09-16.
