---
title: jengo-agi — raising an interval slider's max must bump BOTH the setter clamp and the config-load clamp
source: task 1149 (JengoWork board 1), 2026-09-02
type: discovery
date_integrated: 2026-09-02
tags: [jengo-agi, code-review, clamp-consistency, config-persistence, autonomous-agent]
relevance_to_jengo: applies to every "raise the max on this AGI slider" task in this repo, and generalizes to any codebase with a persisted numeric setting validated in two places
---

# AutonomousAgentService has two Math.Clamp(interval, 1, N) call sites — the PR only bumped one

## Core Claim

Every one of the periodic-worker services in `<jengo-root>-agi\Services\` (`AutonomousAgentService`,
`SeoVisibilityAgentService`, `CyclingResolverService`, `WhatsAppOutboundRunner`) stores its own
interval in a small JSON config file and re-clamps that value in TWO independent places:

1. The public setter (`SetInterval(int minutes)`), called live from the dashboard slider's
   `@change` handler via the `POST /api/{service}/config` endpoint.
2. The private `LoadConfig()`, called exactly once — from the constructor, i.e. every process
   start (deploy, service recycle, crash restart) — which re-reads the persisted JSON and
   re-clamps whatever value is on disk.

`SaveConfig()` writes the in-memory `_intervalMinutes` verbatim (no clamp at save time), so the
setter's clamp is the only thing keeping an out-of-range value off disk at write time — but
`LoadConfig()`'s OWN separate clamp is what actually governs the value on every subsequent
process start, independent of what was written.

PR #136 (task 1149, "raise the Autonomous AGI frequency slider max to 1440 min / 24h") correctly
bumped `AutonomousAgentService.cs:95` (`SetInterval`'s clamp, 120 → 1440) and the matching
`Program.cs:693` request-validation range, plus the slider `max` attribute in `wwwroot/index.html`
— but missed `AutonomousAgentService.cs:604` (`LoadConfig`'s clamp, still `Math.Clamp(interval, 1,
120)`). Net effect: setting the slider to 1440 works immediately and persists 1440 to disk
correctly, but the NEXT JengoAGI restart silently reverts the live value back to 120 — the exact
persistence the task exists to deliver never survives a redeploy.

## Confirming Evidence — the sibling services already got this right

`CyclingResolverService.cs` (setter line 88, load line 404) and `SeoVisibilityAgentService.cs`
(setter line 85, load line 408) both have their setter-clamp and load-clamp bounds identical
(15–1440 and 30–1440 respectively) — this repo's own established, correct pattern is to always
keep these two sites in lockstep. `AutonomousAgentService` was the one service where they drifted.
`WhatsAppOutboundRunner.cs:50` still clamps 1–120 (setter only, no separate load-path clamp
found) — out of scope for task 1149 (a different agent, not named in the task), left unflagged in
review but worth checking if a future task touches that slider too.

## Review Outcome

Sent CHANGES REQUESTED on PR #136 rather than approve+follow-up, because this isn't a proportional
edge case — it directly defeats the task's own explicit acceptance criterion (a *persistent*
24h-max setting) on the very next ordinary operational event (a redeploy), not a rare corner case.
One-line fix: bump `AutonomousAgentService.cs:604`'s bound to match line 95's.

Also flagged (non-blocking): `Program.cs:665-671`'s `POST /api/autonomous/interval?minutes=`
endpoint — a second, legacy validation site for the same `SetInterval` call, still hard-capped at
120. Confirmed via repo-wide grep it has zero callers anywhere in this repo (not wired to the
dashboard, which calls `/api/autonomous/config` instead) — genuinely dead code today, so noted but
not blocking.

## Actionable Takeaway

When reviewing (or implementing) any "raise this JengoAGI slider's max" task in this repo: grep
the target service's `.cs` file for `Math.Clamp` — if it appears more than once, every occurrence
must move together. Don't stop at the occurrence nearest the setter method; the load-path clamp is
easy to miss because it sits ~500 lines away in a private config-persistence helper, not in the
"obvious" spot a diff-only read naturally focuses on.

## Connections

- Generalizes the existing SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE / duplicate-validation-boundary
  review pattern already in the standard review playbook, with a concrete jengo-agi instance.
- [[jengo-agi-local-verify-server-port-not-aspnetcore-urls]] — same file family
  (AutonomousAgentService config), different gotcha (env var name for local verification runs).
