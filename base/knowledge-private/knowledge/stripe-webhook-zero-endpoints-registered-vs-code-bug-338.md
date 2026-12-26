---
title: A "webhook not crediting payments" bug can be zero registered Stripe endpoints, not a code bug — check GET /v1/webhook_endpoints before touching controller code
task: JengoWork 338 (SEO God, board 5)
date: 2026-08-26
---

## The symptom

Live QA reported: a completed Stripe TEST checkout never credited tokens. Payment stayed
`pending` in `/api/payment/history`, balance stayed 0 indefinitely. The webhook route itself
was reachable and answered 400 to an unsigned POST — so on the surface this looked exactly like
a signature-verification bug in `PaymentController.StripeWebhook`.

## The actual root cause

`PaymentController`'s webhook code was already fully correct: it reads `Stripe:WebhookSecret`
from config, calls `Stripe.EventUtility.ConstructEvent`, and idempotently credits tokens via
`CreditCompletedPaymentAsync`. Nothing there was broken.

The real cause: `curl https://api.stripe.com/v1/webhook_endpoints -u "$SECRET_KEY:"` returned
`{"data": []}` — **zero webhook endpoints existed in Stripe for this account/mode at all.**
Whatever value lived in the vault-stored `Stripe:WebhookSecret` credential was orphaned: Stripe
only ever hands out a signing secret at endpoint-creation time, so a secret with no matching
endpoint object can never validate a real delivery, no matter how correct the app's own
verification code is. A 400 on an unsigned/unmatched POST is indistinguishable, from the outside,
between "wrong secret" and "right secret, but Stripe never sent anything because no endpoint was
registered" — you have to ask Stripe directly which one it is.

## Fix (agent-doable, no code change needed for the root cause)

1. `POST https://api.stripe.com/v1/webhook_endpoints` with the target `url` and `enabled_events[]`
   — using the project's own vault-stored Stripe **secret key** (not the webhook secret). Stripe
   returns a brand-new `secret` (`whsec_...`) in the response — this is the ONLY time it's ever
   shown; there is no "retrieve secret for existing endpoint" call.
2. Overwrite the vault credential that field maps to (`PUT /api/projects/{id}/credentials/{credId}`
   with the full existing payload, password field replaced) with the new secret.
3. No redeploy needed from the agent — if the repo's deploy pipeline runs
   `sync-secrets-from-vault.py`-style vault sync into `appsettings.Local.json` on every deploy
   (confirmed true for this repo, see `scripts/server/sync-secrets-from-vault.py` +
   `scripts/server/build-agent.py`), the fix ships automatically on the next natural deploy.

## Verification without waiting for a deploy

You can prove the fix will work without touching the live server or waiting on a deploy: build a
signed payload yourself using Stripe's own algorithm (`HMAC-SHA256("{timestamp}.{payload}",
full_secret_string_including_whsec_prefix)`, header `t={ts},v1={sig}`) and call
`Stripe.EventUtility.ConstructEvent(payload, header, secret)` directly — the exact call the
controller makes. It throws on the old/orphaned secret and succeeds on the new one. Needs a
realistic Event JSON shape (`api_version` matching the installed `Stripe.net` package's expected
version, or it throws a DIFFERENT, unrelated exception about version mismatch that can be
mistaken for a second bug — set `api_version` to whatever the exception message says it expects).

## Structural risk this surfaces for sibling work

This app has TWO separate webhook routes (`/api/payment/webhook` for one-time purchases,
`/api/subscription/webhook/stripe` for subscriptions, task 339/PR #706) that both read the SAME
shared `Stripe:WebhookSecret` config key. Stripe hands out a distinct secret PER endpoint URL. If
both routes ever get their own registered Stripe endpoint, only one config value can be correct
for both at once — this will need either one Stripe endpoint fanning both event sets to one URL
with internal dispatch, or two distinct config keys. Not fixed here (task 338 only registered the
payment-side endpoint) — flag before either route's webhook coverage is assumed complete.

## Reusable principle

When a webhook "isn't firing" and the receiving code reads clean on inspection, don't default to
suspecting the app's signature-verification logic. Ask the provider directly whether an endpoint
is even registered (`GET /v1/webhook_endpoints` for Stripe) before touching controller code — a
config value that *looks* populated (or a vault secret that looks legitimate) can be completely
orphaned from any real, currently-existing delivery target.
