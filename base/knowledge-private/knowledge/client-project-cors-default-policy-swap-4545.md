---
title: CORS "two policies defined, wrong one applied" findings need a default-policy swap, not a rewrite - one fix shape in a security-scan batch
source: JengoWork refinement of a security-scan intake finding
type: discovery
date_integrated: 2026-09-30
tags: [security, cors, aspnetcore, refinement]
relevance_to_jengo: One of three distinct refinement shapes for a batch of security-scan findings, alongside missing-[Authorize] and insecure-hardcoded-default.
---

# CORS-misconfiguration findings: check which policy is actually applied, not just which ones exist

## Core Claims

1. A CORS finding can be of the shape "two policies are defined, a restrictive config-driven one and a fully-open one, but the pipeline-wide `UseCors` call names the open one". The restrictive policy already existed and was already correctly built from configuration; the bug is purely "wrong policy name passed to `UseCors`", not a missing feature.
2. A SignalR hub (or any endpoint) that already opts into the restrictive policy per-endpoint via `RequireCors` is unaffected; only the pipeline-wide DEFAULT policy (everything without its own override) changes. Always check for existing per-endpoint overrides before assuming a default-policy fix changes everything.
3. When the config keys the restrictive policy reads are already populated for every environment (example file for dev, deploy-templated value for prod), no new config plumbing is needed: swap which policy name gets applied and remove the now-dead permissive policy definition so it cannot be silently re-enabled later.
4. Same deploy-template-substitution risk as an insecure-default fail-fast fix: if a templated origin variable is ever left unsubstituted in production, the specific-origin policy matches zero real browser `Origin` headers and blocks every legitimate cross-origin call. This is a loud full-app breakage rather than a silent one, but just as real a risk: flag it as a pre-merge Done-when item.

## Key Concepts

- **Three distinct fix shapes for a security-scan batch family:**
  - *Missing `[Authorize]`*: add the auth attribute (and check for a project-id concept before choosing plain `[Authorize]` vs a project-scoped attribute).
  - *Insecure hardcoded default/fallback*: remove the default, fail fast at startup.
  - *Wrong CORS policy applied* (this note): neither "add a policy" nor "remove a fallback", but "apply the policy that was already correctly defined but never wired to the pipeline", plus delete the dangerous unused one as cleanup.
- Before speccing a CORS fix, check (a) whether a restrictive policy already exists and is fully config-driven, (b) whether any endpoint has its own `RequireCors`/`[EnableCors]` override, and (c) whether the config values it needs are already populated for every real environment. When all three hold, this is a small refinement despite touching production network-access behaviour.

## Actionable Takeaways

- On a CORS finding, grep for ALL `AddPolicy`/`UseCors`/`RequireCors`/`[EnableCors]` call sites before drafting a fix: the fix is very likely a policy-name swap (small effort) when a correct restrictive policy already exists, not a from-scratch CORS redesign.
- Check whether the restrictive policy's config values are populated for production (grep deploy folders for the exact key) before treating the fix as risk-free; if the value is deploy-time-templated, add a pre-merge substitution-check Done-when item.
