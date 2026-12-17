---
title: Stripe Checkout: settle the pending row on the return URL, not only via webhook
type: lesson
tags: [engineering, review, process]
---

# Stripe Checkout: settle the pending row on the return URL, not only via webhook

A payment row is inserted as `pending` when a Checkout Session is created. Abandoning checkout left it pending forever, because the only settle path was the webhook, and the expiry event arrives about 24 hours later (and the webhook was not even registered in production).

Reusable pattern:
1. Server-side, force the `?session_id={CHECKOUT_SESSION_ID}` placeholder onto both success and cancel return URLs; do not rely on the client.
2. Add an authenticated, ownership-checked cancel-return endpoint: fetch the session; if still `open`, expire it so a stale tab cannot pay it later, and mark the row cancelled.
3. Stripe's state wins over the URL: if the session is already paid, credit instead. If expiring throws because the session completed between the calls, re-fetch and handle as paid.
4. Make crediting idempotent so webhook and return path can both run safely.
