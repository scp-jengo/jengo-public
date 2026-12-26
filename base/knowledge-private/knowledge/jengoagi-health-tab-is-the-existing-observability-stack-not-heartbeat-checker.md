---
title: "The existing observability stack" = JengoAGI's Health tab (MonitoredProject.HealthCheckUrl), not heartbeat-checker.ps1
source: JengoWork task 421 (coachingplatform, "Monitoring: uptime-heartbeat en LLM-foutmeldingen"), 2026-08-16
type: discovery
date_integrated: 2026-08-16
tags: [jengo-agi, observability, monitoring, heartbeat, health-check, ntfy, coachingplatform]
relevance_to_jengo: two structurally different "observability" mechanisms exist in the ecosystem with overlapping vocabulary; picking the wrong one wastes a full implementation pass
---

# "The existing observability stack" = JengoAGI's Health tab, not heartbeat-checker.ps1

## Core Claims

1. **Two unrelated mechanisms in the Jengo ecosystem both plausibly answer to "observability
   stack" / "heartbeat" and are easy to conflate — they solve opposite problems:**
   - **JengoAGI's Health tab** (`<jengo-root>-agi\Services\ProjectConfiguration.cs`
     and the dashboard page): an ACTIVE POLLER. Each `MonitoredProject`
     entry has a `HealthCheckUrl`; the dashboard's Health tab client-side-polls
     the health-check endpoint every 2 minutes, which server-side `GetAsync`s every registered
     URL and reports `{name, url, ok, status, latencyMs}`. This is what "heartbeat-check op
     `/some/api/status` vanuit de bestaande observability-stack" describes literally — a
     third party hitting your endpoint on a schedule.
   - **`jengo-system-private/tools/heartbeat/`** (`Send-Heartbeat.ps1`/`send_heartbeat.py` +
     `C:\tools\heartbeat-checker.ps1` on this host): a PASSIVE dead-man's-switch for
     *scheduled tasks*, not web apps. A cron/scheduled script POSTs "I ran" as its last line;
     silence (not an active check) is what triggers an alert via ntfy.sh. There is no
     mechanism here for polling an HTTP endpoint on an interval — `heartbeat-checker.ps1`
     only watches local file-marker staleness (`<jengo-root>-web-deploy\.last-heartbeat`
     is its only configured watch as of 2026-08-16).
2. **A task naming a specific `/xxx/api/status` URL to be "heartbeat-checked from the
   existing observability stack" should be checked against JengoAGI's `MonitoredProject` list
   FIRST** — the orchestrator's projects listing shows every registered project + its
   `healthCheckUrl`, and its health-check endpoint shows live poll results.
   On task 421, the project ("Coach OS", not "Coaching Platform" — different display name
   than the JengoWork board) was **already registered with exactly the URL the task named**
   and was already reporting `ok:true` — the entire heartbeat half of the task was already done, zero code/config
   needed. Skipping this check would have led to extending `heartbeat-checker.ps1` with a
   new HTTP-check type that duplicated existing, already-working infrastructure.
3. The orchestrator's live port came from its `appsettings.json`, not from the port quoted in
   `CLAUDE.md` (that one was not listening) - check the live config first. Registering a
   NEW project's `HealthCheckUrl` goes through the projects API (a live data
   write to `project-configuration.json`, not a code change) — did not need to be exercised
   this session since the entry already existed, but this is the low-risk path if a future
   task genuinely needs to add one: no jengo-agi rebuild/redeploy required, since it's the
   same write path the Admin dashboard's own "Frontend URL" field uses.
4. **jengo-agi has no automated alert-on-failure wiring today** — `/api/health` surfaces
   `rateLimiter`/`authBreaker` state as plain JSON fields for the dashboard to *display*, and
   `WhatsAppService.SendAsync("the owner", ...)` exists as the one working outbound channel, but
   nothing in `AgentCoordinator.cs` calls it automatically on a health signal. "Notified to
   the owner" for a downstream app's own errors (as opposed to jengo-agi's own health) is
   better built inside that app itself (ntfy.sh, the same channel `heartbeat-checker.ps1`
   already uses, is already configured system-wide — see the coachingplatform `LlmFout`/`Notificaties:NtfyTopic` implementation
   this task shipped) rather than threading a new alert path through jengo-agi.

## Connections to Existing Knowledge

- `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` — same board/repo,
  unrelated naming trap on this exact project — "Coach OS" in jengo-agi's project list is a
  *fourth* display name for the same product).
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — same
  "jengo-agi is both the codebase and the live orchestrator this session runs under" caution;
  this task only ever did read-only `GET`s against the live instance, never touched its code
  or redeployed it.

## Actionable Takeaways

- Before implementing ANY "uptime/heartbeat/monitoring/observability" task for a project,
  query the orchestrator's projects listing (or ask whoever has jengo-agi admin access)
  and grep for the project name/URL before assuming nothing exists yet.
- Don't reach for `heartbeat-checker.ps1`/`C:\tools\heartbeat-config.json` for "poll this web
  endpoint" asks — that tool family is for scheduled-task dead-man's-switches, a different
  shape of problem, even though both eventually alert via the same ntfy.sh topic.
- A JengoWork/ClickUp board display name, a repo name, and a jengo-agi `MonitoredProject`
  display name can all legitimately differ for the same product — don't assume a `grep` for
  the board name will find the project in jengo-agi's registry.
