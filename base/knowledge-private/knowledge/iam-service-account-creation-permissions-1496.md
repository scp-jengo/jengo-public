---
title: Self-service credential creation turns a new permission-gated endpoint into an admin bypass
source: code review session, 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [security, code-review, broken-access-control, service-accounts, privilege-escalation]
relevance_to_jengo: a review check - when a PR adds the first consumer of a previously-inert permission claim, the endpoint that ISSUES that claim is in scope for the review
---

# Self-service credential creation + a new permission consumer = admin bypass

## Core Claims

1. A credential-issuing endpoint that lets the caller specify their own permission list, gated only by "any authenticated
   principal" (no role check), is a **latent** privilege-escalation bug from the day it ships, but it is completely inert as long
   as nothing in the codebase actually branches on those permission strings. Static review of the issuing endpoint alone
   under-states the risk.
2. The moment a SEPARATE PR wires those same permission strings into a real authorization decision (a machine-credential-vs-role
   gate on a sensitive endpoint), the latent bug becomes a complete bypass: any authenticated user of any role can self-issue a
   credential carrying exactly the permission the sensitive endpoint newly checks for, exchange it for a bearer token via the
   (correctly) anonymous client-credentials token endpoint, and call the sensitive endpoint directly.
3. This is the STATE-ENABLING CHECK pattern applied to authorization plumbing: "what could never happen before this PR that can
   happen now?" Before: the permission claims were pure noise, read by nothing. After: they are load-bearing security decisions.
   The PR that first consumes them is the one that makes the pre-existing issuing gap exploitable, even though its own diff never
   touches the issuing endpoint.
4. A codebase's own established convention (a comparable credential controller that already has a class-level admin-role
   requirement) is strong evidence that the missing gate on the sibling controller is a real gap, not a design choice. The
   inconsistency itself is the tell.

## Key Concepts

- **Latent-until-consumed authorization gap**: an endpoint accepts attacker-influenced input that currently has zero consumers. It
  reads as safe in isolation, but that safety is contingent on every future PR, not a property of the code itself.
- **Client-credentials self-service loop**: issue a credential (secret shown once) -> exchange it at the anonymous token endpoint
  -> a bearer token carrying whatever permission the caller asked for, with no role claims. Any endpoint that special-cases "no
  role claims, but has permission X" as an alternate authority source inherits whatever the issuing endpoint failed to gate.
- Distinct from the check where a bridge endpoint trusts the wrong claim on an already-issued credential (consumer side). This
  pattern is about the ISSUER having no gate on who may mint a credential or what claims it carries, one hop earlier in the chain.

## How to verify (cheap, no browser needed)

Use a throwaway integration test against the real application factory, not a synthetic token built by a test helper (that only
proves the consumer logic works, not that the issuing path is reachable). The full chain takes a few HTTP calls: log in as a
plain user, create a credential with the sensitive permission, exchange it for a token, call the sensitive endpoint, and confirm
whether it succeeds. The same chain can apply to any other endpoint that newly accepts a permission claim, including ones that
let the caller act on behalf of another user.

## Implications for Jengo

- When reviewing a PR that wires a NEW authorization consumer onto an EXISTING, previously-inert claim/permission/flag source,
  locate and re-verify the gate on the endpoint that PRODUCES that claim, not just the consumer. "This claim already existed" is
  not evidence it was safe; it may simply have been meaningless until now.
- Compare sibling controllers for the same kind of resource (credential/secret issuance) and their authorization attributes. An
  inconsistent sibling is a fast signal; match the established pattern.
- Verify escalation paths with a REAL round trip through issuing -> token exchange -> consumer. A test suite that constructs
  tokens directly structurally cannot catch this class of bug: it never asks "can I get such a token in the first place, and as
  whom".

## Actionable Takeaway

Whenever a PR adds the FIRST consumer of a previously-inert claim/flag/permission field sourced from user-influenced input, treat
the field's ISSUING/WRITE path as in-scope for the review. Check: (1) who may write that field, (2) is there an allow-list or role
gate on the values it may hold, (3) does a sibling controller for a comparably sensitive resource already establish the
convention.
