---
title: jengo-agi live spare-port UI test is safe from real dispatch — JengoWork worker defaults off
source: task 2993 (Jengo AGI, "Collapse project cards by default on Projects tab")
type: pattern
date_integrated: 2026-09-14
tags: [jengo-agi, testing, playwright, orchestration-service, verification-gate]
relevance_to_jengo: confirms and narrows an existing testing pattern for jengo-agi's own UI, resolving an unstated risk in prior guidance
---

# jengo-agi live spare-port UI test is safe from real dispatch — JengoWork worker defaults off

## Core Claim

Booting the FULL jengo-agi app (not an isolated Kestrel harness) on a spare port via
`Server__Port=<port> dotnet run` — the pattern already used successfully in task 1149's
`AGENT_PROGRESS.md` entry — does **not** risk triggering a real, live agent dispatch against
real JengoWork boards, as long as the built `bin/Debug/.../configuration.json` in that
worktree has never had `jengoWorkWorkerEnabled: true` written to it.

`OrchestrationService._jengoWorkWorkerEnabled` (`Services/OrchestrationService.cs:20`)
defaults to `false` in the field initializer and is only ever flipped true by reading
`config.TryGetProperty("jengoWorkWorkerEnabled", ...)` off `configuration.json`
(`OrchestrationService.cs:875`) — a file that does not exist at all in a fresh
`bin/Debug/net9.0-windows/` output directory for a newly allocated worktree. The main
dispatch loop (`PollForWorkAsync`/`ProcessWorkQueueAsync`, `OrchestrationService.cs:1012-1026`)
gates on `!_isPaused && !_isShuttingDown && _jengoWorkWorkerEnabled` — with the worker flag
false, that loop iterates every ~60s doing nothing dispatch-related, confirmed empirically
by an ~9-minute live test run producing zero dispatch-related log lines (only harmless
metrics-broadcast and loop-detector startup lines).

## Why This Matters to Jengo

CLAUDE.md's own "jengo-agi itself is a special case" bullet (under Active Debugging Mode /
browser-testing patterns) already warns that booting a second full copy of jengo-agi for
verification "risks duplicate dispatch, not just wasted effort" and recommends building an
isolated Kestrel harness instead. That warning is correct in general, but it does not
distinguish the two real risk conditions:

1. **The worktree's own build output already has a `configuration.json` with
   `jengoWorkWorkerEnabled: true`** (e.g. copied/inherited from a prior session's test run,
   or the worktree is old enough to have a stale build artifact) — real risk, isolated
   harness is the right call.
2. **A genuinely fresh worktree/build with no `configuration.json` in `bin/Debug/...` yet**
   — the worker defaults off, so a live spare-port boot for pure UI/markup verification
   (Playwright against real Vue markup + real API endpoints) is safe and much cheaper than
   building a harness that reimplements the relevant `Program.cs` endpoints by hand.

## Implications for Jengo

For a task that is a pure `wwwroot/index.html` Vue-markup change (no `.cs` logic touched),
prefer the live spare-port boot over the isolated-harness pattern — it's faster to set up
and exercises the exact real endpoints unmodified. Before trusting it as safe on any given
worktree, do a cheap one-line check right after boot:
`grep -i "jengoWorkWorkerEnabled" bin/Debug/net9.0-windows/configuration.json` (or confirm
the file doesn't exist) — don't just assume it's off. If the file DOES exist with the flag
true, fall back to the isolated-harness pattern instead, or explicitly pause the worker via
the dashboard/API before testing.

Kill the live app by its real listening PID (`netstat -ano | grep <port>`), not `$!` — this
host's `dotnet run` forks a child process, so `$!` from a backgrounded Bash `&` job is
frequently the wrong PID (already documented elsewhere, e.g. task 869eh4k39's isolated-harness
note; reconfirmed here).

## Connections to Existing Knowledge

- CLAUDE.md → "Debugging & Testing" → "jengo-agi itself is a special case" bullet (isolated
  Kestrel harness pattern, task 869eh4k39) — this note narrows when that heavier pattern is
  actually necessary vs. when the lighter live-boot pattern (task 1149) is sufficient.
- `AGENT_PROGRESS.md` task 1149 entry (2026-09-01) — first use of the `Server__Port` spare-port
  live-run pattern; did not address the dispatch-safety question this note resolves.

## Actionable Takeaways

- For jengo-agi pure-frontend (`wwwroot/index.html`) tasks: live spare-port boot +
  Playwright is the default, not the isolated-harness pattern — cheaper and more faithful.
- Always grep the worktree's own `bin/Debug/.../configuration.json` for
  `jengoWorkWorkerEnabled` right after boot, before relying on "it defaults off."
- Kill the test server by its real listening PID, never `$!`.

## Update 2026-09-14 (task 3398, PR #200) — the pattern is not actually frontend-only

Confirmed the live spare-port pattern is safe and useful for a jengo-agi task that touches
BOTH backend `.cs` files and `wwwroot/index.html` in the same PR (task 3398 changed 5 `.cs`
files — `OrchestrationService.cs`, `ProjectConfiguration.cs`, `ProjectConfigurationService.cs`,
`TaskBoardModel.cs`, `Program.cs` — plus a new UI field). The safety condition this note
documents (`_jengoWorkWorkerEnabled` defaults false in a fresh worktree build with no prior
`configuration.json`) is about RUNTIME STATE at boot time, not about which source files the
diff touches — a backend change doesn't make the worker any more likely to be enabled than a
frontend-only one. This note's own "Implications" section above over-narrows by framing the
safe case as "pure `wwwroot/index.html` Vue-markup change (no `.cs` logic touched)" — read that
as one sufficient condition, not the only one. The dashboard's own UI even surfaces "Orchestrator
is PAUSED" / "JENGOWORK WORKER: PAUSED" directly on load, an extra visible confirmation beyond
the file grep. Generalized rule: the live spare-port + Playwright pattern is safe for ANY
jengo-agi change, backend or frontend, as long as the worktree's own build output has never had
`jengoWorkWorkerEnabled: true` written to it — verify that specific fact before AND after the
run (not the shape of the diff) every time. Full write-up:
`jengo-knowledge-private/knowledge/jengo-agi-priority-weighted-dispatch-implemented-3398.md`.
