---
title: Agents build parallel webhooks without inheriting the repo's security posture
type: pattern
tags: [code-review, security, webhooks, agent-failure-mode, billing]
---

# Agents build parallel webhooks without inheriting the repo's security posture

## Core claims

1. When an agent adds a new security-sensitive HTTP endpoint to a codebase that already has a properly secured equivalent, the new endpoint is often left completely unauthenticated.
2. This is not a knowledge gap about webhook signing. The existing endpoint in the same repo has the right pattern; the agent generated the new one from the feature description ("Stripe-style webhook"), not from local precedent.
3. Review checkpoint: before approving any new webhook or public state-mutating POST endpoint, search the repo for existing webhooks and compare their auth posture.

## Concrete case

A PR added an admin dashboard for B2B SaaS billing. The core security work (tenant-context chokepoint, per-query tenant filters, isolation tests) was well done. But a new billing webhook that accepts a JSON event naming a tenant and a plan, and mutates that tenant's subscription, had no authentication. A pre-existing payment-provider webhook in the same repo verified the provider's signature header against a shared secret. An unauthenticated billing webhook allows anonymous plan upgrades (paid bypass) and anonymous cancellations (denial of service on customers). Review caught it before merge.

## Pattern summary

| Symptom | New public POST endpoint shares a purpose with an existing one but not its auth posture |
| Class | "Edge of scope" gap: the core feature is secured, the adjacent surface is forgotten |
| Root cause | Generation from the feature spec instead of local repo precedent |
| Cost to detect | One grep plus a 30-second comparison |

## Review checkpoint

For any PR that adds a webhook, a public state-mutating POST, or a new auth/login/token surface, grep the repo for existing signature verification (`Signature`, `WebhookSecret`, `VerifySignature`, `Hmac...`) and for existing webhook/callback routes. If existing endpoints verify signatures and the new one does not, that is a blocker, not a nit.

## Related patterns seen in the same PR

- Deterministic secret fallback: a token service fell back to a guessable value when the signing secret was unset. Secrets must refuse to start outside development without explicit configuration.
- Stored-but-not-enforced settings: an allowed-domains list was saved and returned by the admin UI but never compared against the request origin. Every "allowed list" needs an enforcement test.

## Takeaway

Review by grepping for the precedent the new code should have followed, not only by reading the new code in isolation.
