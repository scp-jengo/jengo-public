---
title: Agents Build Parallel Webhooks Without Inheriting Security Posture
source: code review of an agent-generated admin dashboard PR
type: pattern
date_integrated: 2026-04-30
tags: [code-review, security, webhooks, agent-failure-mode, billing]
relevance_to_jengo: catches a recurring class of bug in agent-generated B2B SaaS scaffolding before merge
---

# Agents Build Parallel Webhooks Without Inheriting Security Posture

## Core Claims

1. When an agent adds a new security-sensitive HTTP endpoint to a codebase that already has a properly-secured equivalent, the new endpoint is often left **completely unauthenticated**.
2. This is not "the agent didn't know about webhook signing" — the existing endpoint in the same repo has the correct pattern. The agent is generating a new endpoint by analogy to the *feature description* (Stripe-style webhook), not by analogy to *existing code in this repo*.
3. The defensive review checkpoint is: **before approving any new webhook / public POST endpoint, grep the repo for existing webhooks and compare auth posture**.

## Concrete Case

A PR added an admin dashboard for B2B SaaS billing. It included:

- A NEW billing webhook that accepts a JSON event naming a tenant and a plan and mutates that tenant's subscription state. It had no authentication.
- A PRE-EXISTING payment-provider webhook in the same repo that verifies the provider's signature header against a shared secret and rejects mismatches. Correct pattern.

Same repo, same author tier. An unauthenticated billing webhook would allow anonymous plan upgrades (paid bypass) and anonymous cancellations (DoS on customers).

The dashboard's *core* security work (a tenant-context chokepoint, per-query tenant filters, isolation tests) was well executed. The webhook was the edge of the work, and got skipped. The review caught it before merge.

## Generalised Pattern

| Symptom | Agent built a new public POST endpoint that shares a **purpose** with an existing one but doesn't share its **auth posture**. |
| Class | "Edge of scope" security gap — the core feature is well-secured, the adjacent surface is forgotten. |
| Root cause | Agent generates from feature spec ("Stripe-style billing webhook") instead of from local repo precedent. |
| Cost if missed | Production billing/auth/data-mutation endpoint deployed unauthenticated. |
| Cost to detect | One grep + a 30-second comparison during review. |

## Review Checkpoint

When reviewing any PR that adds:
- A new webhook endpoint
- A new public-POST endpoint that mutates state
- A new auth/login/token surface

**Run this check before approving:**

```bash
# In the repo root
rg -n 'Stripe-Signature|WebhookSecret|VerifySignature|HmacSha256.*[Ss]ignature' --type cs
rg -n 'MapPost.*webhook|MapPost.*[Cc]allback' --type cs
```

If existing endpoints verify signatures and the new one doesn't — that's a blocker, not a nit. The codebase has already established the bar; the new endpoint is below it.

## Related Patterns

- **Deterministic secret fallback** - the same PR let a token service fall back to a guessable value derived from a fixed prefix plus the machine name when the signing secret was unset. Pattern: secrets used for security must refuse to start in non-development environments without explicit configuration.
- **Stored-but-not-enforced settings** - an allowed-domains list was written by the admin UI and returned to clients but never compared against the request origin. Pattern: every "allowed list" stored on a config must have an enforcement test.

## Implications for Jengo

- Add this check to the standard PR review walk for any task that involves billing, webhooks, multi-tenant auth, or payment flows.
- When the **review** task fires on a SaaS/billing PR, run the rg pair above as a hard gate before any other review work.
- This is a Level 1 pattern (review-time check, no behavior change). If it recurs across more PRs, consider promoting to a Level 2 protocol.

## Connections to Existing Knowledge

- `knowledge/azure-deployment-pipeline-review-checklist.md` — same shape: agent-generated infrastructure has predictable silent-fail edge cases. Both checklists are "things you have to grep for; you can't catch them by reading the new code in isolation."
- The integration pattern: **review by grepping for the precedent the new code should have followed, not just by reading the new code itself.**
