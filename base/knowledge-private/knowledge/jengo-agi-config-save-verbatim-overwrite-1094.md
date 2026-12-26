---
title: Dashboard config-save overwrote configuration.json verbatim, dropping unknown keys
source: JengoWork task 1094 (jengo-agi board), 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [jengo-agi, agent-coordinator, configuration, self-deploy, testing, auth-death]
relevance_to_jengo: jengo-agi is the orchestrator running this very session — a
  config-save bug here can silently take the whole fleet down
---

# Dashboard config-save overwrote configuration.json verbatim, dropping unknown keys

## Core Claims

1. `POST /api/configuration` (Program.cs) wrote the raw HTTP request body straight
   to `configuration.json` (`File.WriteAllTextAsync(configPath, json)`) instead of
   merging it into the existing file. Any key the dashboard UI doesn't post
   (`jengoRoot`, `jengoWorkWorkerEnabled`, `clickUpApiKey`, `githubToken`, ...) was
   silently deleted on every save.
2. On 2026-08-31 this dropped `jengoRoot` and `jengoWorkWorkerEnabled` from a live
   dev-server save. Consequence chain: `AgentCoordinator.GetJengoRoot()` fell back
   to a hardcoded `<jengo-root>` (a laptop-only path, not the dev server's
   `<jengo-root>`) — every subsequent agent spawn failed with
   `Win32Exception 267` — and the JengoWork worker came up disabled on next
   restart (absence = opt-in-disabled by design).
3. **The task's own stated root cause was only half right.** It claimed "the
   dashboard frontend only posts the fields its UI knows." Investigation showed
   the frontend (`wwwroot/index.html`) already round-trips the FULL config object:
   `loadCfg()` does `cfg.value = {...cfg.value, ...c}` (spreads every key the GET
   response has, known or not) and `flushCfg()` posts `JSON.stringify(cfg.value)`
   verbatim. A well-timed save should never lose a key. The real vulnerability is
   staleness/races the frontend structurally cannot fix on its own: a browser tab
   loaded before `jengoRoot` was added to the file, a second save landing between
   another endpoint's own read-modify-write (`/api/configuration/clickup-key`,
   `/github-token`), multiple open tabs. **The fix has to live server-side
   regardless of what the client does** — the server is the only party that can
   see the current on-disk state at write time.
4. Two adjacent endpoints in the SAME FILE (`/api/configuration/clickup-key`,
   `/api/configuration/github-token`) already did the correct
   read-existing-dict → merge-one-field → write-back pattern. The bug was that the
   main config-save endpoint, alone among the three, never followed its own
   neighbors' established convention.
5. `jengo-agi` had **zero test projects** despite `SelfDeployService`'s
   `RunUnitTestsAsync` (task 869eh4k19) already globbing for `*.Tests.csproj`
   under the whole worktree and gating self-deploy on it — it had been passing
   vacuously (0/0) since it shipped. This task added the first real one
   (`tools/JengoAGI.Tests`), so the gate now actually runs something.
6. A related, separately-root-caused incident the same morning (machine
   `CLAUDE_CODE_OAUTH_TOKEN` revoked) exposed a second gap: every agent died
   instantly with `401 "OAuth access token has been revoked"` but the Claude CLI
   still **exited 0**. The existing instant-death/"AUTH_DEATH" detector
   (`DetectInstantDeathSignal`) is only ever checked in the `exitCode != 0`
   branch of `ExecuteClaudeCodeSessionAsync` — so a revoked token was silently
   logged as `Status SUCCESS` and the fleet-wide outage never surfaced.

## Key Concepts

- **Merge-on-write vs. overwrite-verbatim**: any endpoint that persists a partial
  update to a config file shared by multiple writers must read-merge-write, never
  write-the-request-body-directly — regardless of how "complete" the caller
  believes its payload to be.
- **Client-side round-tripping is not a substitute for server-side merge.** A
  perfectly-behaved frontend that echoes back everything it loaded is still
  vulnerable to timing: it can only echo what it loaded, and the file can change
  between load and save from another tab, another endpoint, or a manual edit.
- **A vacuous test gate (0/0) can pass indefinitely without anyone noticing there's
  nothing in it.** Worth an occasional grep for `*.Tests.csproj` in any repo whose
  CI/deploy gate claims to run tests.

## Implications for Jengo

- When diagnosing a "task's stated root cause," verify it against the actual code
  before building the fix around it — the premise here was directionally right
  (a save loses keys) but wrong about the mechanism (frontend omission, not
  frontend-vs-server race/staleness). The fix that's actually robust is the one
  that doesn't depend on the premise being exactly right.
- Any exit-code-gated failure-signal detector in `AgentCoordinator` should be
  audited for whether the failure mode it's meant to catch can also occur on
  exit 0 — Claude Code already does this for rate/spend limits
  (`isRateOrSpendLimitSignal` is checked in both the `exitCode != 0` and
  `exitCode == 0` branches); auth-death detection was the odd one out until this
  fix.

## Connections to Existing Knowledge

- [[jengoagi-ratelimit-autoprobe-jitter-798]] — same file
  (`AgentCoordinator.cs`), same general area (rate-limit/auth-death detection
  plumbing).
- [[jengo-agi-boardconfiguration-projectname-join-key-vs-existing-assignee-lock-1044]]
  — same board, same era of jengo-agi config-handling bugs.

## Actionable Takeaways

- Fixed: `Services/ConfigurationMerger.cs` (new, static `Merge(existingJson,
  postedJson)`), wired into `POST /api/configuration` in `Program.cs` — reads the
  existing file, overwrites only the posted top-level keys, persists the union,
  and downstream runtime config application now reads from the MERGED result
  instead of the raw post.
- Fixed: `AgentCoordinator.GetJengoRoot()`'s fallback corrected from
  `<jengo-root>` to `<jengo-root>`, with a loud `Console.Error` line
  whenever `jengoRoot` is missing from the config (previously silent).
- Fixed: `AgentCoordinator.DetectAuthFailureSignal()` (new) matches "Failed to
  authenticate" / "OAuth access token has been revoked" independent of exit code
  or session duration, folded into the existing `isInstantDeathSignal` — the
  `exitCode == 0` branch of `ExecuteClaudeCodeSessionAsync` now checks it the same
  way the rate-limit signal already was.
- Added: `tools/JengoAGI.Tests` — jengo-agi's first real xunit project, 9 tests,
  covering `ConfigurationMerger` (including a real file-I/O round trip
  reproducing the incident) and the new auth-failure detector. PR #132.
- Worth a follow-up scan of other jengo-agi endpoints for the same
  "reads full config elsewhere in the file correctly, but this one handler
  reinvents it wrong" pattern — none found in this pass beyond the one endpoint,
  but the codebase doesn't have a single shared "read config → merge → write"
  helper used by all four config-writing endpoints yet (`ConfigurationMerger` now
  covers one of the four; `/clickup-key` and `/github-token` still hand-roll
  their own equivalent dictionary merge inline).
