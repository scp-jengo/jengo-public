---
title: Jengo Desktop "linked" is local state only - AGI answered every heartbeat with 401 because nodes.json was gone; the IIS log is the evidence source
source: JengoWork task 5719 refinement (Desktop shows connected, AGI Nodes tab empty), 2026-10-17
type: discovery
date_integrated: 2026-10-17
tags: [jengo-desktop, jengo-agi, node-registry, heartbeat, iis-logs, diagnosis, nodes-json]
relevance_to_jengo: any "Desktop says connected but AGI shows nothing" report can be settled in minutes from three cheap facts; the Desktop UI cannot tell you which side is wrong
---

# "Linked" on the Desktop proves nothing about the AGI side

## Core Claims

1. `NodeAgentService.State().Enrolled` (jengo-desktop) is `AgiNodeToken != "" && AgiServerUrl != ""` in the local
   settings. It is never re-checked against the server. The settings card ("Linked to <url>") keeps showing after
   the server forgets the node; a failed heartbeat only appears as small text `(heartbeat HTTP 401)`, and
   `LastHeartbeat` is only set on success.
2. The heartbeat loop is a `PeriodicTimer` with no initial tick, so a freshly started Desktop sends its first
   heartbeat one interval (2 min) after start. Right after launch the card can look linked while AGI has not heard
   from the node at all.
3. AGI's `/api/nodes` list is the whole registry (`nodes.json` in `AppContext.BaseDirectory`, loaded at startup,
   written only on enroll/heartbeat). A node whose token hash is not in the registry gets 401 on every heartbeat,
   and AGI logs nothing about it. The Nodes tab then simply shows no node (offline nodes are still listed, so an
   empty tab means "registry has no such node").
4. Live finding on 2026-10-17: `C:\deployed\jengo-agi\nodes.json` does not exist. IIS W3SVC4 log (path
   `/jengo-agi/api/node-agent/...`, one admin client): enroll 200 on 2026-08-23, heartbeats 200 through at
   least 2026-09-02, 401 on every heartbeat from 2026-09-16 onward (also 50 HTTP 500s on 2026-09-16 12:06-13:44Z).
   Cause of the file loss not found: `scripts/self-deploy-helper.ps1` copies additively (`/E`, no `/MIR`) and
   nodes.json is not in the repo, so a normal self-deploy does not delete it.

## Actionable Takeaways

- Diagnose in this order: (a) `ls <deploy>\nodes.json`; (b) unauthenticated probe
  `POST /api/node-agent/enroll` with no key: 401 = enrollment operational, 503 = no EnrollmentKey configured;
  (c) `grep "api/node-agent" C:\inetpub\logs\LogFiles\W3SVC4\u_exYYMMDD.log` (use grep, not PowerShell
  Select-String on the 15 MB files - it exceeded the 120 s tool timeout) and read status per day per client.
- The enrollment key is deliberately never stored on the Desktop, so a lost registry cannot self-heal: the
  Desktop needs a loud "re-link" state, not silent re-enroll.
- Wire-level evidence (client IP, status, cadence) settled in minutes what the Desktop UI could not.

## Connections

- [[jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045]] - the transport this note diagnoses.
- [[jengo-desktop-claude-code-status-detection-1041]] - same heartbeat payload.
- Task 5143 (WebSocket link endpoint, blocked) is a separate latency feature and does not fix this.
