---
title: AUTO-USAGE TRACKING injection broke 45 of 263 jengo-system-private tools (bare-parameter shape missed by existing fix)
source: task 724 (jengo-components, scan-secrets.ps1 extraction)
type: discovery
date_integrated: 2026-08-26
tags: [powershell, jengo-system-private, tooling-debt, jengo-components-extraction-cluster, systemic-bug]
relevance_to_jengo: affects every extraction task in the jengo-components cluster, and at least one security-relevant tool (pre-commit-hook.ps1) may not actually be running
---

# AUTO-USAGE TRACKING injection broke 45 of 263 jengo-system-private tools

## Core Claims

1. A past automated pass added usage-tracking code ("AUTO-USAGE TRACKING": dot-sources
   `_usage-logger.ps1`) into the `param()` block of most `jengo-system-private/tools/*.ps1`
   scripts.
2. That injection has (at least) two distinct landing shapes: right after a `[Parameter(...)]`
   attribute line, or right after a bare typed parameter with no attribute (e.g.
   `[string[]]$ExcludePatterns = @()`).
3. A prior remediation tool, `fix-broken-param-blocks.ps1`, already fixed 218 of 263 affected
   files — but its regex (`\[Parameter\([^\]]*\))\s*# AUTO-USAGE TRACKING...`) only matches the
   first shape. It silently misses the second shape.
4. 45 files (confirmed via `[scriptblock]::Create()` parse check against each file's raw content)
   still fail to parse today, including `scan-secrets.ps1`, `pre-commit-hook.ps1`, and
   `worktree-status.ps1`.
5. `fix-broken-param-blocks.ps1` also hardcodes `$ToolsDir = "C:\scripts\tools"`, not this repo's
   current path (`<jengo-root>\jengo-system-private\tools`) — a stale-path issue independent
   of the regex gap.

## Key Concepts

- **AUTO-USAGE TRACKING block**: a 3-line injected snippet capturing tool name + invoked
  parameters, meant to feed some usage-analytics pipeline. Harmless in isolation; fatal when
  spliced inside a `param()` block instead of after its closing `)`.
- **Bare parameter** vs **attributed parameter**: `[string[]]$ExcludePatterns = @()` (bare, just
  a type + default) vs `[Parameter(Mandatory=$false)][switch]$DryRun` (attributed). The existing
  fix tool's regex requires the `[Parameter(...)]` attribute textually adjacent to the injection
  point, so bare-parameter tails don't match.

## Architecture / Mechanism

The broken file shape looks like:
```powershell
param(
    [string]$Path = ".",
    [string[]]$ExcludePatterns = @()

# AUTO-USAGE TRACKING
$toolName = $MyInvocation.MyCommand.Name -replace '\.ps1$', ''
. "$PSScriptRoot\_usage-logger.ps1" -ToolName $toolName -Action "execute" ... -ErrorAction SilentlyContinue

)
```
PowerShell's parser requires `param(...)` to contain only parameter declarations — arbitrary
statements between the last parameter and the closing `)` produce
`ParserError: Missing ')' in function parameter list.` The fix is mechanical: delete the injected
block, close the `param()` immediately after the last real parameter.

## Implications for Jengo

- Every remaining task in the `jengo-components-extraction-cluster` (see
  `jengo-components-extraction-cluster-hard-predecessor-676`) that extracts one of the other 44
  broken tools will hit this exact same parse failure and must apply the same trim — the task's
  own "no jengo-system-private-specific dependencies" instruction already licenses removing this
  block, so this is not a scope violation, just something to expect.
- `pre-commit-hook.ps1` is one of the 45. COMPONENTS.md describes it as enforcing "no direct
  base-repo edits" and doing secret scanning — if it currently can't even parse, that enforcement
  layer may not be running anywhere it's invoked from `jengo-system-private/tools` directly. This
  wasn't independently re-verified beyond the parse check; worth confirming as part of the
  follow-up task.
- The existing "fix once, systemically" tool already exists (`fix-broken-param-blocks.ps1`) but
  is incomplete (one regex shape) and points at a stale path — a good case study in why an
  automated remediation pass needs its own regression check (run it, then re-scan for the
  original symptom) rather than trusting a single successful run count.

## Connections to Existing Knowledge

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — this cluster's tasks each pull a
  named tool out of `jengo-system-private/tools`; this bug is now a known hazard for the whole
  cluster, not just task 724.
- Follow-up task filed: JengoWork task 757 (board 1) — fixing `fix-broken-param-blocks.ps1`'s
  regex + path and re-running it across all 45 files.

## Actionable Takeaways

- When a future jengo-components extraction task's DoD says "runs standalone, no
  jengo-system-private-specific dependencies" and the source file has an AUTO-USAGE TRACKING
  block, trim it — don't treat trimming it as deviating from "unmodified copy," the task's own
  acceptance criteria already ask for this trim.
- Don't assume a source tool runs today just because it's marked "solid"/"production" quality in
  COMPONENTS.md — this cluster's premise (copy working, well-used tools into a shared library) has
  at least 45 counterexamples where the "working" tool doesn't currently parse at all.
