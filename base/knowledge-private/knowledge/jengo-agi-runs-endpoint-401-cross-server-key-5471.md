---
title: A cookie-gated route returns 401 to a machine caller with a valid shared key because the gate never reads the key; prove it with a harmless control probe, fix with an exact-match pre-gate middleware
source: JengoWork task 5471 (Jengo AGI board 1, backlog refinement), 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [jengo-agi, taskmanager, oidc, shared-key, auth-gate, allow-list, refinement]
relevance_to_jengo: any new machine-to-machine caller of a cookie-gated route hits this wall; the control probe separates "bad key" from "route not key-aware" in two calls without spawning an agent
---

# Machine caller gets 401 on a login-gated route

## Core Claims
1. A read route that returns run history is deliberately kept behind the interactive login gate because it exposes
   titles and links. The gate only checks interactive authentication and never looks at the shared machine key, so a
   cross-server caller sending a valid key gets 401 on every call, while a sibling route that checks the key inside
   its own handler works.
2. **Control probe, no side effects:** with the same key, call a harmless read-only route that validates the key
   in-handler. 200 there plus 401 on the gated route proves the key is fine and the route is not key-aware. Never use
   a side-effecting route (one that spawns an agent) as the control.
3. **Fix shape:** an exact-match middleware before the gate that validates the shared key for that one route and
   authenticates only that request. Widening the allow-list by prefix is the wrong fix: prefix matching would expose
   sibling routes under the same prefix.
4. The response contract already lines up: the run summary emits a small outcome vocabulary and the consumer derives
   `running` from it; a harmless difference in one label is fine because the field is a free string.

## Implications for Jengo
- A live test of a loopback-reachable route from the same host proves nothing about cross-server callers: loopback is
  auto-authenticated. Verify through the public path.
- When pulling a key from the vault, extract it with a regex into a file and never print it.
