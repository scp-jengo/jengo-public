---
title: Instant-death circuit breaker pattern + jengo-agi local-verification gotchas
source: task 869ec1zwr (jengo-agi), 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [jengo-agi, circuit-breaker, orchestrator, gh-cli, dotnet, verification]
relevance_to_jengo: extends the orchestrator's existing rate-limit handling shape to a
  new failure class that has no fixed recovery time, and records two non-obvious
  environment gotchas hit while verifying the change locally — both will recur for any
  future session doing similar orchestrator work on this repo.
---

# Instant-death circuit breaker pattern + jengo-agi local-verification gotchas

## Core Claims

1. `AgentCoordinator`'s existing rate-limit circuit breaker (`_rateLimitedUntil`,
   `DetectRateLimitSignal`/`OnTaskNeedsRetry`) is a *timer-based* breaker: it always knows
   when to try again, because the rate-limit response usually says so ("resets in X").
2. A failure class with no fixed expiry (a broken CLI login — "Not logged in — please run
   /login") needs a different recovery shape: a **half-open circuit breaker** that blocks
   most attempts but lets exactly one "probe" through on a fixed interval, so recovery is
   detected automatically without a human having to restart the orchestrator.
3. `ClickUp:ApiKey` set to an **empty string** (not missing, not null — literally `""`) in
   local test config throws inside `ClickUpMonitor`'s constructor
   (`HttpHeaders.Add` on an empty Authorization header value throws
   `FormatException: The format of value '' is invalid.`) during DI construction, at
   `Host.StartAsync`. This surfaces as a generic, unhelpful `Web host error` log line with
   no indication of which config value caused it.
4. `gh pr list --repo X --search "..."` and `gh pr list --repo X` (no search term) can give
   **opposite success/failure results for the identical repo in the identical shell state**
   when the active `gh` identity lacks proper access — `--search` uses the REST search
   endpoint and can succeed, while the plain listing (and `gh api repos/X/...`, and
   `gh pr create`) use GraphQL/direct REST and fail with "Could not resolve to a
   Repository" / 404. Don't treat a successful `--search` call as proof the repo is
   reachable for other operations.

## Key Concepts

- **Half-open probe interval**: after `IsAuthBroken` trips (N consecutive instant
  deaths), `SpawnAgentAsync` refuses dispatch UNLESS at least `AuthProbeInterval` has
  elapsed since the last attempt — then it lets exactly one dispatch through. If that
  probe also dies instantly, the breaker stays tripped and the next probe waits another
  interval. If it doesn't, the breaker clears and normal dispatch resumes immediately.
- **Spawn-to-exit duration signal**: text-matching alone can't distinguish "the CLI died
  instantly because it isn't logged in" from "the CLI ran for 20 minutes and then
  printed unrelated text containing similar words" — both the duration (captured via
  `DateTime.UtcNow` immediately before `process.Start()`, compared after exit) AND the
  text match are required together.

## Architecture / Mechanism

In `jengo-agi`'s `AgentCoordinator.cs` (task 869ec1zwr, PR #57):
- `DetectInstantDeathSignal(combinedOutput, sessionDuration)` — static, mirrors
  `DetectRateLimitSignal`. Duration ≤15s AND output contains both "not logged in" and
  "/login" (case-insensitive).
- `OnTaskInstantDeath` delegate — mirrors `OnTaskNeedsRetry` exactly: `OrchestrationService`
  removes the cooldown `RecordTaskProcessed` optimistically set at spawn time and
  decrements the loop-detection counter, so the failure counts toward nothing.
- `IsAuthBroken` (⩾3 consecutive instant deaths) gates `SpawnAgentAsync`, with the
  half-open probe logic described above — this is the part that's structurally NEW
  relative to the rate-limit breaker, which just waits out a known timer.
- Reset happens on ANY dispatch that gets past the login prompt — success, a rate/spend
  limit hit, or a normal (non-instant) failure — since all three are proof the CLI did
  log in.

## Implications for Jengo

Any future "detect a special agent-exit condition" work in `AgentCoordinator` should ask
first: **does this failure class have a fixed, knowable recovery time?** If yes, mirror
the rate-limit breaker (timer + exponential backoff). If no (the fix requires an external
action — a human running `/login`, rotating a credential, restarting a dependency), mirror
this half-open probe shape instead — don't just block forever, and don't guess a timeout.

## Connections to Existing Knowledge

- [[jengoagi-agentcoordinator-exit-signal-reuse-pattern]] — the refinement-stage writeup
  that pointed at this exact reuse point before implementation.
- [[whatsappbridge-github-auth-fully-expired]] — the existing `GH_TOKEN`/`gh auth switch`
  same-shell-invocation fix this session re-confirmed working for `<github-org>/jengo-agi`;
  this doc adds the `--search`-succeeds-but-plain-list-fails asymmetry as a new nuance to
  that same underlying gotcha (don't trust one gh subcommand's success as proof another
  will also work).

## Actionable Takeaways

- When wiring a new "special exit condition" detector in `AgentCoordinator`, classify it
  as timer-recoverable or not before choosing a breaker shape.
- When setting up a local jengo-agi instance for verification with a "safe, disabled"
  config, use a non-empty placeholder value for `ClickUp:ApiKey` (e.g.
  `"fake-test-key-not-real"`) even when `clickUpWorkerEnabled:false` — an empty string
  still crashes the host at startup because `ClickUpMonitor`'s constructor runs
  unconditionally via DI, before the worker-enabled flag is ever checked.
- When a `gh` command against a repo fails with "Could not resolve to a Repository" /
  404 right after `gh auth switch` reported success, re-run `unset GH_TOKEN GITHUB_TOKEN`
  in the SAME command as the failing call before concluding the repo/account pairing is
  actually broken — env state from the shell profile re-applies on every new Bash
  invocation.
