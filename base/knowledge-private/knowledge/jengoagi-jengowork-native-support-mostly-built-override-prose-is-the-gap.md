# jengo-agi already has native JengoWork support — the "API ROUTING OVERRIDE" prompt block is a leftover hack, not the whole story

## What a request like "make jengo-agi use JengoWork" might sound like it needs

A ground-up integration: a poller, per-board config, source-tagged work items. None of that
needs building — it already exists and is live.

## What actually already exists (confirmed 2026-08-19, `<jengo-root>-agi`, branch `develop`)

- `Services/ProjectConfiguration.cs:20-34` — `MonitoredProject` already has `JengoWorkListId`,
  `TaskSource` (`"clickup"`/`"jengowork"`/`"both"`), and computed `UsesClickUp`/`UsesJengoWork`.
- `Services/JengoWorkMonitor.cs` — a full parallel poller mirroring `ClickUpMonitor.cs`.
  `Api()` (line 38) builds URLs off a configurable `JengoWork:BaseUrl` (default
  `tasks.a client project.com`), not a hardcoded string.
- `Services/OrchestrationService.cs` — polls both monitors and merges results (~line 990
  ClickUp, ~line 1103 JengoWork); wires `AgentCoordinator.JengoWorkBaseUrl` from config at
  line 503.
- `WorkItem.Source` (`SourceClickUp`/`SourceJengoWork` constants, `AgentCoordinator.cs:5799-5800`)
  is set per-item at enqueue time from board config — not a per-task-id special case.

## The actual remaining gap

`Services/AgentCoordinator.cs`'s prompt-builder methods (`BuildTodoTaskPrompt`,
`BuildReviewTaskPrompt`, `BuildBacklogTaskPrompt`, `BuildWatchdogPrompt`) hardcode the literal
string `https://api.clickup.com/api/v2` in ~24 embedded curl-example call sites (e.g. lines
1351, 1455, 2343-2344, 3137-3138, 4761-4762, 5007, 5384-5387, 5440), plus a hardcoded
ClickUp-only vault-key block (lines 590-599) and literal team-id query params.
Because those ~24 sites aren't parameterized off `work.Source`/`JengoWorkBaseUrl`,
`BuildJengoWorkApiNote` (lines 1089-1154, injected at 630-631 and 861-862) prepends a large
hand-written prose block to every JengoWork-sourced dispatch telling the agent to manually
translate each ClickUp API reference — burning prompt tokens and drifting out of sync with the
real embedded examples over time.

## What's genuinely NOT just a URL swap (keep these as a short supplement even after fixing the above)

- JengoWork's agent-reachable status ceiling is `review`/`feedback`, never
  `testing`/`acceptance`/`done`/`closed` — a real server-side gate, not a ClickUp difference.
- The evidence-gate auto-attachment call needs the JengoWork-specific endpoint (tracked separately, `<github-org>/jengo-agi` PR #90).
- Comment/description PUT UTF-8 mojibake on typographic punctuation — real JengoWork
  server-side bugs.

## Reuse

Before assuming any "wire system X to JengoWork" request needs new infrastructure, grep
`ProjectConfiguration.cs`/`*Monitor.cs`/`OrchestrationService.cs` for the target system's name
first — the multi-provider abstraction pattern used here (config table + parallel poller +
source-tagged item + configurable base URL) may already be 90% there, with only prompt-string
parameterization actually missing. Filed as JengoWork task 544 (board 1) rather than edited
live mid-session, because `AgentCoordinator.cs`'s prompt builders drive every live project's
dispatch — a mistake there has a much larger blast radius than a normal single-repo change.
