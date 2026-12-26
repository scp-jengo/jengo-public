---
title: Knowledge 5004 - hiding switched-off spaces from the context registry + refusing invite accept (PR #59): one rule, and the three traps of the live check
source: JengoWork task 5004 implementation (board 31, jengo-knowledge PR #59 on develop), 2026-10-10
type: pattern
date_integrated: 2026-10-10
tags: [jengo-cloud-workspace, jengo-knowledge, entitlements, context-registry, invites, testing, live-smoke]
relevance_to_jengo: The same "swap the access set for access minus switched-off" move is needed wherever Knowledge lists spaces; and the live-smoke recipe (fake cloud plane + throwaway instance) plus its three traps is reusable for the Work and Meet halves of 4977.
---

# 5004: one rule for "which spaces may this caller see"

## What shipped (jengo-knowledge PR #59, task in review, confidence 80)
- `ServiceEntitlementGate.LeftOutForAsync(db, caller)` = switched-off project ids, none for a global admin;
  `EntitledProjectIdsAsync(db, access, caller)` = `access.AccessibleProjectIdsAsync` minus that. ProjectsController list
  and MCP `list_projects` had each kept a private copy of "minus disabled unless admin"; both now use the helper.
- ContextRegistryService / ContextResolver take the gate (new ctor arg; ContextRegistryTests use
  `EntitlementTestSupport.GateOff()`). Resolve, bootstrap, list, get-by-id, discover, routes, audit trail and the
  pending-proposals count leave the row out; update/disable/approve/set-route/remove-route on it answer 404;
  registering a pointer to the space answers 404 project_not_found (same answer as missing / not yours).
- `ContextController` (/api/context/*) needed no change: it only calls the two services, which is why the REST door
  and the MCP door agree by construction. EntitlementMiddleware never sees it (no slug in the path).
- Invite accept (`POST /api/invites/{token}/accept`, also no slug in the path): refuse with 403 service_not_entitled
  AFTER the email-match check (only the rightful invitee learns the state), BEFORE any write, invite left unused,
  admin exempt. GET /api/invites/{token} stays reachable.

## Design points worth reusing
- A registry row stores title + purpose, so "hide the project" is not enough: every path that echoes a row back
  (update/disable/approve return the DTO), plus routes and the audit trail (before/after snapshots), must go too.
  Filter list rows BEFORE `Take(500)` so hidden rows cannot crowd out visible ones.
- ListAsync keeps its stale flag (`accessible=false`) for a REVOKED membership but omits a SWITCHED-OFF space - so it
  needs the left-out set separately from the entitled set; that is why the helper has two methods.
- Test pattern that proved the "writes nothing" claim: a `Rows()` tuple of row counts (resources, routes, audits,
  profiles, projects, memberships, knowledge audits, invites used) compared before / during / after off.

## The three traps of the live check (throwaway instance + fake cloud plane)
1. **A mutation check poisons the dll.** `dotnet test` rebuilds `JengoKnowledge.API/bin/Debug/net10.0/*.dll`. After
   mutating the source to prove the tests bite and then restoring it, the dll in `bin/` was still the MUTATED build;
   the live smoke ran it and every 5004 check failed while the 4977 check (unchanged code) passed. That contrast was
   the tell. Always rebuild (`dotnet build --no-incremental`) after restoring a mutation, before any live run.
2. **appsettings `Urls` beats env `ASPNETCORE_URLS`.** The app's appsettings.json sets a fixed `Urls` binding and
   that port is occupied on this host by another instance, so the env var did not help and Kestrel failed to bind
   (the admin key is printed BEFORE the bind, so a naive "wait for key" looks like success). Pass `--urls
   http://<ip-address>:<free port>` on the command line and poll `/api/health` until it answers.
3. **A host under load fakes a hang.** One run timed out at 30 s on a call that took 0.1 s on the rerun; the API log
   showed Kestrel "heartbeat ... possible thread pool starvation" and a trivial SELECT taking 1.7 s. Check the log for
   starvation warnings and rerun with a long client timeout before suspecting the change.

## Live-smoke recipe (about 150 s, mostly the 2 x 62 s cache wait)
Fake plane: a tiny Python `HTTPServer` on <ip-address> answering `GET /api/service-entitlements/lookup?service=knowledge&scope=<slug>`
with `{"managed":true,"entitled":<bool>}` when the shared-secret header matches. API env: `ConnectionStrings__Default`
(scratch SQLite), `FileStorage__Root`, `CloudPlane__BaseUrl`, `CloudPlane__EntitlementSecret`. Drive: admin key creates two
users, user creates projects through MCP `create_project`, registers them via REST, invites the second user; flip the plane
off, sleep 62 s (Ttl is 60 s), assert, flip on, sleep 62 s, assert. Kill only the PID you started.

## Process note
Moving a JengoWork task from `todo` straight to `review` is a 403 ("transition not allowed for this lane"): go
`busy` -> comment -> `review` (see jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md).

## Connections
- jengo-cloud-workspace-service-entitlements-4977-enforcement-map.md (the map this ticket completes for Knowledge)
- jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md
