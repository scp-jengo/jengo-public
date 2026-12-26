---
title: jengo-components scaffold endpoint (task 675) — project-new.ps1 is broken and targets the wrong file; 675/686 are sibling delivery channels, not sequential
date: 2026-08-26
category: clickup-refinement
status: active
---

## What happened

Refining JengoWork task 675 ("Add POST /api/projects/scaffold endpoint to Jengo AGI"), which
asked to wire a new HTTP endpoint that "calls scaffold.ps1 from jengo-components repo ... chains
to project-new.ps1, registers in PROJECT_MASTER_MAP and project-configuration.json." The stated
technical approach turned out to be partly wrong — same class of error as task 721's fictional
WhatsApp Cloud API premise and task 722's wrong-tech-stack citation, just for a script chain
instead of a source repo.

## `jengo-system-private/tools/project-new.ps1` is currently broken and writes the wrong file

It calls `Resolve-JengoPath` twice (to locate `_machine/clickup-config.json` and
`_machine/PROJECT_MASTER_MAP.md`), but that function is defined ONLY inside the script's own
comment-based help block (`<# ... #>`, lines 2-39) — a `function` statement written inside a
help comment is never executable PowerShell, it's just text. Calling `project-new.ps1` today
throws "the term 'Resolve-JengoPath' is not recognized" before it ever reaches the
PROJECT_MASTER_MAP/config-file write.

Even if that were fixed, it targets the wrong config file for this task's purpose: it writes
`_machine/clickup-config.json` (a `projects{name: {...}}` / `repo_mapping{name: {...}}` shaped
file, `Resolve-JengoPath`-relative, presumably an older per-machine location), not
`jengo-agi`'s `project-configuration.json` (a flat `Projects[]` array keyed by `ListId`, the
schema `ProjectConfigurationService`/`MonitoredProject` actually read at runtime — see
[[jengo-agi-listid-is-source-agnostic-primary-key]]). It also defaults `-BasePath` to
`E:\projects`, the same stale-drive-letter default `scaffold.ps1` has (this machine has no `E:`
drive at all — see the cluster hub doc's "stale drive letter" note).

**The correct registration path** is `jengo-agi`'s own existing `POST /api/projects` handler
(`Program.cs` ~line 2363), which already does exactly this: deserializes a `MonitoredProject`,
optionally auto-creates a ClickUp/JengoWork board, and calls
`ProjectConfigurationService.AddProject(project)`. A new scaffold endpoint should call into the
same service rather than shelling out to a second, broken PowerShell tool. `PROJECT_MASTER_MAP.md`
itself (`jengo-registry-machine/projects/PROJECT_MASTER_MAP.md`, plain prose, git-tracked on this
same machine) has no code-based writer anywhere in `jengo-agi` today — appending to it directly
(File.AppendAllText) is simpler and more reliable than reviving `project-new.ps1`.

## `jengo-components/scaffold.ps1`'s own `-Register` switch is a no-op

`scaffold.ps1` declares `[switch]$Register` as a parameter but never references `$Register`
anywhere in its body — it always just prints "Register in PROJECT_MASTER_MAP.md" / "Register in
project-configuration.json (jengo-agi)" as manual next-step suggestions, regardless of whether
`-Register` was passed. Any future caller (this endpoint, task 686's Desktop heartbeat handler,
a human running it directly) should not assume passing `-Register` does anything.

## Task 675 and task 686 are sibling delivery channels, not sequential

Both cite the identical `scaffold.ps1`, which reads as if one might be a predecessor for the
other. They aren't: 675 is a synchronous HTTP endpoint on `jengo-agi` itself (any agent calls it
directly, scaffold happens on the AGI host); 686 is `jengo-agi`'s existing async node-command
queue (`/api/nodes/{id}/command`) extended with a new `scaffold` command type, consumed by an
enrolled Jengo Desktop client on its own heartbeat loop, running `scaffold.ps1` locally on the
Desktop's machine instead. Same script, two independent invocation paths for two different
target machines — refine/implement each on its own merits, no HARD PREDECESSOR either direction.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — cluster hub doc; the
  `jengo-components` repo now exists and task 676 (already `refined`) registers it as a
  monitored project under a synthetic `ListId`, which this task's `RepoCheckoutService` call
  should reuse to locate a local checkout.
- [[jengo-agi-listid-is-source-agnostic-primary-key]] — why `project-configuration.json`'s
  `Projects[]` schema is the one jengo-agi actually reads, not `clickup-config.json`.
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same investigative shape:
  a script's own printed "next step" text (here, scaffold.ps1's console output naming manual
  registration steps) is itself the tell that the automated wiring doesn't exist yet.
