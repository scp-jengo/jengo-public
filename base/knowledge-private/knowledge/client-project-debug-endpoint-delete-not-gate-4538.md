---
title: A zero-caller debug/diagnostic endpoint that exposes configuration should be deleted, not just gated behind authorization
source: Security-scan refinement batch (client project)
type: discovery
date_integrated: 2026-09-30
tags: [security, refinement, aspnetcore, information-disclosure]
relevance_to_jengo: One of several distinct refinement shapes for automated security-scan findings: check for real callers first, then prefer deletion over gating.
---

# Unauthenticated debug endpoints that expose configuration: check for callers, then prefer deletion over gating

## Core Claims

1. A scanner flagged a diagnostic controller that returned configuration details (whether API keys are set, partial key material, internal filesystem paths) with no authorization at all.
2. Unlike a missing-authorization finding on a real feature endpoint (which legitimate users need), this controller had no legitimate caller: a repo-wide search (backend and frontend) found zero references outside the file itself.
3. With no legitimate caller, the correct fix is deletion of the whole controller, not adding an authorization attribute. Gating it would still leave key material and server paths reachable by any logged-in user with no business need to see them: a defense-in-depth failure even after "unauthenticated" is fixed. Deleting removes the disclosure risk entirely, is less code, and carries no regression risk.
4. The scanner labelled this critical, rightly: it is a directly exploitable disclosure with no login barrier, unlike the other fix shapes in the same batch, which need a further precondition (a future misconfiguration, an existing way to run credentialed script, and so on).

## Key Concepts

- Several distinct fix shapes exist within one scan batch: add authorization on a real endpoint; remove an insecure default and fail fast at startup; swap which already-defined policy is applied; delete a diagnostic endpoint with no callers. Do not default to "add authorization" just because that fixed a different finding in the same batch.
- Decision rule: before choosing between "add auth" and "delete", search the WHOLE repo (backend and frontend, not only the obvious folder) for any reference to the endpoint or controller name. Zero real callers plus a purely diagnostic purpose makes deletion safer and cheaper than gating.

## Actionable Takeaways

- On any finding describing an unauthenticated debug, diagnostic or introspection endpoint: search for real callers before drafting the fix. Zero callers means spec the deletion (smallest, safest option).
- Weight value higher for a currently reachable, zero-barrier disclosure than for findings that need an additional precondition to be exploited; the scanner's severity label is a reasonable first signal for ordering.
