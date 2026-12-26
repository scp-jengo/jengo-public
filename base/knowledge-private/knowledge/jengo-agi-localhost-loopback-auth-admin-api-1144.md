---
title: jengo-agi's own admin API can be called headlessly via localhost loopback auth bypass
source: task 1144 (JengoWork board 1, testing-failed follow-up)
type: discovery
date_integrated: 2026-09-03
tags: [jengo-agi, orchestration-host, auth, headless-verification, project-configuration]
relevance_to_jengo: names a working, zero-setup way to call jengo-agi's own OIDC-gated dashboard API from this same host without a browser session — needed any time a task requires editing live Projects-tab data (or any other cookie-gated admin route) outside the UI
---

# jengo-agi localhost loopback auth bypass for its own admin API

## Core Claims

1. `GET/PUT /api/projects` and most other dashboard routes in jengo-agi's `Program.cs` sit behind
   `RequireAuthorization()` (cookie/OIDC login) — calling them over the public URL
   (`http://<dev-server-ip>:8199/...`) from this same orchestration host returns 401 with no session.
2. `Program.cs` has a deliberate loopback bypass (right after the forwarded-headers capture
   middleware, before the auth-gate middleware): if the request's remote IP is loopback
   (`IPAddress.IsLoopback`) AND it did NOT come in via the reverse proxy (no `ViaProxyItemKey` flag
   set), the request is auto-authenticated with a `ClaimTypes.Name = "localhost"` identity — no
   cookie, no token, no login flow.
3. Hitting the exact same routes via `http://localhost:8199/...` or `http://<ip-address>:8199/...`
   (instead of the public IP) from a shell on this host satisfies both conditions and returns 200
   for routes that 401 over the public URL. Confirmed live: `GET /api/projects` (full 49-project
   config dump) and `PUT /api/projects/{listId}` (persists via the real
   `ProjectConfigurationService.UpdateProjectFull` save path, not a mock) both work this way.

## Key Concepts

- **viaProxy flag**: set earlier in the pipeline only when the request arrives through the IIS/
  nginx reverse proxy (`X-Forwarded-Proto` etc.). A direct loopback curl to the Kestrel port never
  sets it, which is what makes the loopback branch reachable at all — going through the public IP
  or through the proxy both fail this check even from the same machine.

## Implications for Jengo

- Any task needing to read or edit jengo-agi's own live admin state (Projects tab fields,
  presumably other admin-only GET/PUT/POST routes not on the `unprotectedPaths` allow-list) from
  an orchestration session running ON this host does not need Playwright, a stored OIDC session,
  or a service-account credential — just call `localhost:8199` instead of the public URL.
- **Danger this unlocks, not just convenience**: `ProjectConfigurationService.UpdateProjectFull`
  (see `jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md`) is a whitelist-copy, not a
  merge — a PUT body missing a field (e.g. `enabled`, `gitHubRepoUrl`) silently blanks it on save.
  Never build a partial PUT body by hand; always `GET /api/projects`, mutate only the target
  field(s) on the matching object, and PUT that whole object back. Confirmed safe pattern used to
  populate `definitionOfReady`/`definitionOfDone` on 20 live projects in one session with zero
  collateral field changes (verified via before/after diff of every other field).
- This bypass is specific to loopback + non-proxied requests — it does NOT weaken the public-facing
  auth gate; a request arriving via the public IP or the reverse-proxied hostname still needs a
  real session. Do not treat this as a general auth bypass usable from anywhere.

## Connections to Existing Knowledge

- Sibling of `jengo-agi-updateprojectfull-whitelist-drops-new-fields-1144.md` (same task, same PR
  #137) — that doc covers the save-path whitelist bug; this one covers how to actually reach the
  save path headlessly to exercise it (or populate real data) without a browser.
- Sibling pattern to `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` (task
  869eh4k39) for verifying jengo-agi changes without risking duplicate dispatch — that pattern
  copies code into a throwaway harness; this one calls the REAL live process directly, which is
  preferable when the goal is actually mutating live state (like this task's DoR/DoD population)
  rather than just testing new code in isolation.

## Actionable Takeaways

- Default to `localhost:8199` (or `<ip-address>:8199`) over the public IP for any headless jengo-agi
  admin-API call from a session running on the orchestration host itself.
- Before any PUT to `/api/projects/{listId}`, always round-trip the full object from a fresh GET —
  never construct a partial body.
