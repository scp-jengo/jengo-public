---
title: A debug/diagnostic endpoint with zero callers that exposes configuration should be deleted, not gated
type: pattern
tags: [security, refinement, information-disclosure]
---

# Unauthenticated debug endpoints: check for callers, then prefer deletion over gating

## Case

A scanner flagged a diagnostic controller that returned configuration details (whether API keys were set, partial key material, internal filesystem paths) with no authorization. A repo-wide search (backend and frontend) found zero references to it outside its own file.

## Rule

- Missing authorization on a real feature endpoint: add authorization.
- Missing authorization on a purely diagnostic endpoint with no legitimate caller: delete the whole thing. Gating it would still leave key material and server paths reachable by any logged-in user with no business need, a defense-in-depth failure. Deletion is less code and has no regression risk.
- Before choosing, search the whole repo (not only the obvious folder) for any reference to the endpoint name.
- A zero-barrier disclosure deserves higher priority than findings that need an extra precondition to exploit.
