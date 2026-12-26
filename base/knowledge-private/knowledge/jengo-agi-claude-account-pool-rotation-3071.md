---
title: jengo-agi Claude account pool — auto-rotation on rate-limit breaker arm (task 3071)
source: JengoWork task 3071, PR <github-org>/jengo-agi#174
type: pattern
date_integrated: 2026-09-10
tags: [jengo-agi, claude-cli, rate-limit, account-pool, verification-harness]
relevance_to_jengo: any future jengo-agi task that touches AgentCoordinator's spawn/breaker code, or that needs a live-CLI verification harness pattern
---

## What was built

Task 3071 asked for automatic Claude-account rotation when the rate-limit breaker arms — the
half a prior refinement session (see `[[jengo-agi-claude-account-switching-partial-work-3071]]`)
confirmed did NOT exist yet: `RateLimitAutoProbeSchedulerService` only detects a MANUAL account
switch faster, it never picks a new account itself.

Shipped: `Services/ClaudeAccountPool.cs` (config-file backed, `claude-accounts.json`, gitignored)
+ `AgentCoordinator.ArmRateLimitBreaker` as the single choke point every rate-limit-arm code path
now routes through + `AgentCoordinator.ApplyActiveClaudeAccountEnv` wired into every real
claude-CLI spawn site.

## Key finding — the task's own "technical notes" undercounted the spawn sites

The task cited 4 file:line locations for `CLAUDE_CONFIG_DIR`/spawn wiring
(`AgentCoordinator.cs:223,943,1285,1638`, `AutonomousAgentService.cs`,
`SeoVisibilityAgentService.cs`). A repo-wide `grep -rln "new ProcessStartInfo"` across
`Services/*.cs` (not just the named files) surfaced **7 real claude-CLI spawn sites**, 3 of them
never named anywhere in the task: `SecurityScanService.cs` (periodic security-audit worker) and
`CyclingResolverService.cs` (the "Needs Attention" cycling-task resolver) each spawn a full
`jengo.bat --orchestration` session exactly like the main dispatch path; a 4th ProcessStartInfo in
`AgentCoordinator.cs` (`ComputeTouchedFilesAsync`) is a bare `git status` call, NOT a claude
spawn — line-number citations in a task's technical notes drift as the file grows (this file was
8620 lines and had been touched by 3 merged PRs since 2026-09-09), and a citation-only "confirm
every session-spawn site" review instruction is undercounted by construction. **Reusable check
for any future AgentCoordinator spawn-site change:** `grep -rln "new ProcessStartInfo" --include="*.cs" . | grep -v obj | grep -v bin | grep -v Tests`, then manually confirm each hit is a `claude`/`jengo.bat` launch and not `git`/other tooling — don't trust a task's own file:line list as exhaustive.

## Key design decision — presumed-limit expiry, not a permanent flag

A naive "mark rotated-out account as limited forever until a probe proves it healthy" design
would let a 2-account pool permanently wedge itself the first time BOTH accounts had been rate
limited once — nothing in the system ever probes a non-active account, so its flag would never
clear on its own. Fixed by giving each "limited" mark a 5-hour expiry (`PresumedLimitDuration`,
mirroring Claude's own "5-hour limit reached ∙ resets ..." usage-window language already matched
by `AgentCoordinator.DetectRateLimitSignal`), with `MarkActiveAccountHealthy()` as an early-clear
path when direct evidence (a successful probe or session) proves the CURRENTLY ACTIVE account
works sooner than that. The pure rotation core (`ClaudeAccountPool.SelectNextAccountIndex`) takes
an explicit `now: DateTime` parameter specifically so this expiry logic is unit-testable without
a fake clock/Thread.Sleep.

## Reusable verification pattern — "scratch reflection harness" for jengo-agi

The task's own "How to test" section named a prior harness convention ("task 545") without it
being findable by task-ID grep (task 545's own harness commit predates a rename/reorg). The
established, discoverable version of this pattern is `tools/RateLimitAutoProbeHarness` — a
standalone console project (`OutputType=Exe`, plain `Microsoft.NET.Sdk`, one `<ProjectReference>`
back to `JengoAGI.csproj`) that exercises real production code paths directly instead of running
the full hosted app or a `dotnet test` suite. `tools/ClaudeAccountPoolHarness` (this task) follows
the same shape and goes one step further: it actually shells out to a real `claude -p "echo hi"`
with `CLAUDE_CONFIG_DIR` set to a rotated-to account, using this machine's own real, already
logged-in `~/.claude` credentials as one pool entry — proving the env var genuinely reaches the
CLI, not just that the C# plumbing compiles. **Reusable pattern:** when a jengo-agi task needs to
prove an env-var/subprocess-wiring change actually works end-to-end and a live 2-distinct-account
setup isn't available in the sandbox, register the SAME real credentials folder under two
different pool-entry names — this still proves the wiring/rotation logic for real, only the
"two distinct identities" half is a genuine, explicitly-stated remaining human step (a second
real `claude /login`).

## Connections to existing knowledge

- `[[jengo-agi-claude-account-switching-partial-work-3071]]` — the refinement-stage investigation
  this task's implementation is based on; confirms `RateLimitAutoProbeSchedulerService.cs` is
  detection-latency-only, not rotation.
- `[[jengowork-score-fields-preset-without-refinement-3072]]` — same-day sibling doc on
  pre-set `value`/`effort` on unrefined tasks; the refinement session for THIS task independently
  hit the same trap and corrected 34/21 → 13/13 before implementation started.

## Actionable takeaways

- When a task's technical notes cite specific `file.cs:line` spawn sites for a cross-cutting
  wiring change, treat them as a lower bound, not a checklist — grep the whole `Services/`
  directory for the underlying mechanism (here: `new ProcessStartInfo`) before considering the
  "every site" review criterion satisfied.
- A rotation/failover pool over a small, human-populated resource set (accounts, API keys,
  credentials) needs a self-healing expiry on its own "unavailable" state, or it silently
  degrades to "permanently stuck" the first time every resource has failed once — this is a
  general pattern, not specific to Claude accounts.
