---
title: A webhook not crediting payments can mean zero registered Stripe endpoints, not a code bug
type: lesson
tags: [engineering, review, process]
---

# A webhook not crediting payments can mean zero registered Stripe endpoints, not a code bug

QA reported that a completed test-mode checkout never credited tokens and stayed pending. The webhook route was reachable and answered 400 to an unsigned POST, which looked like a signature-verification bug. The controller was correct (it read the signing secret, verified with `ConstructEvent`, credited idempotently).

The real cause: `GET https://api.stripe.com/v1/webhook_endpoints` returned an empty list. No endpoint existed for that account and mode, so the stored signing secret was orphaned: Stripe only issues a signing secret when an endpoint is created. From outside, a 400 is indistinguishable between "wrong secret" and "Stripe never sent anything".

Before touching webhook code, ask Stripe directly which endpoints exist. Fix by creating the endpoint with the right URL and event types and storing the returned secret.
