---
title: CORS "two policies defined, wrong one applied" needs a default-policy swap, not a rewrite
type: pattern
tags: [security, cors, aspnetcore, refinement]
---

# CORS findings: check which policy is actually applied, not just which exist

## Core claims

1. A common CORS finding: a restrictive, config-driven policy and a fully open policy are both defined, but the pipeline-wide `UseCors` call names the open one. The fix is a policy-name swap, not a new feature.
2. Endpoints that already opt into the restrictive policy per endpoint (`RequireCors`, `[EnableCors]`) are unaffected; only the pipeline default changes. Check for per-endpoint overrides first.
3. If the restrictive policy's config keys are already populated in every environment, no new config plumbing is needed. Swap the name and delete the now-dead permissive policy so it cannot be re-enabled by accident.
4. Deploy-template risk: if a templated origin variable is left unsubstituted in production, the specific-origin policy matches no real `Origin` header and blocks every legitimate cross-origin call. It is loud rather than silent, but real. Add a pre-merge check that substitution happens.

## Checklist

Grep all `AddPolicy`, `UseCors`, `RequireCors` and `[EnableCors]` sites. Confirm (a) a restrictive config-driven policy exists, (b) which endpoints override, (c) the config values are populated for production.
