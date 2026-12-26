# Stripe Checkout: settle the pending row on the return URL, not only via webhook (task 804)

**Symptom (SEO God, the owner QA 2026-08-27):** a `Payment` row is inserted as `pending` when the
Checkout Session is created; abandoning the checkout leaves it `pending` forever, so history
showed three identical `pending` rows for 2 cancels + 1 paid. The only existing settle path was
the webhook (`checkout.session.completed` / `checkout.session.expired`), and (a) the expiry event
fires ~24 h later, (b) the webhook was not even registered in prod (task 338).

## Pattern shipped in seo-god PR #736 (reusable for any Stripe Checkout integration)

1. **Server-side, force the session-id placeholder onto BOTH return URLs**:
   `WithSessionIdPlaceholder(url)` appends `?session_id={CHECKOUT_SESSION_ID}` (or `&`) unless
   already present. Never trust the client to include it; the FAQ flow in the same repo already
   did it client-side and the token flow did not.
2. **Cancel-return endpoint** (`POST .../checkout-session/{id}/cancel`, auth + ownership):
   `GetAsync` the session; if `Status == "open"` call `ExpireAsync` (Stripe.net 46:
   `SessionService.ExpireAsync(id, SessionExpireOptions, RequestOptions, CancellationToken)`) so a
   stale tab can't pay it later; mark the row `cancelled` + reason "Checkout cancelled by user".
   **Stripe's state wins over the URL**: if `PaymentStatus == "paid"`, credit instead. If
   `ExpireAsync` throws (session completed between the two calls) re-`GetAsync` before deciding.
   Stripe unreachable -> still mark cancelled; a late `completed` webhook still credits because
   the webhook's idempotency guard is `Status != "completed"`, not `== "pending"`.
3. **Success-return endpoint** (`POST .../checkout-session/{id}/sync`): paid -> credit +
   `completed`; expired -> `cancelled`; open -> leave `pending` and let the success page say
   "received, tokens appear once confirmed" instead of falsely claiming tokens were added.
   Share one `ApplyPaidSessionAsync(payment, session)` with the webhook handler so all settle
   paths write identical bookkeeping (`PaymentMethod`, `ExternalPaymentId`, credit call).
4. **Vocabulary:** `cancelled` = abandoned/expired, nothing charged; `failed` = Stripe declined
   an attempt. The pre-existing `checkout.session.expired` handler wrote `failed` - changed to
   `cancelled`, only when the row is still `pending` (a real `failed` keeps its reason).
5. **Lookup by session id** must check both `StripePaymentIntentId == sessionId` (stored when
   no PaymentIntent existed yet) and `Metadata.Contains(sessionId)` (the create path mirrors
   the id into JSON metadata). Gate the id with `StartsWith("cs_")` before any `Contains`.
6. **Testability without touching Program.cs:** add `SessionService? sessionService = null` as
   the LAST controller ctor parameter; ASP.NET DI honours the default, Moq mocks the virtual
   `GetAsync/ExpireAsync/CreateAsync` (all optional params must be spelled out in `Setup`).

## Coordination note
Task 338's unmerged branch adds a 10-min Hangfire `PaymentReconciliationService` doing the
same Stripe lookup for rows stuck >10 min; it writes `failed` for expired sessions and should
be aligned to `cancelled` when it lands. Both are complementary: return-URL sync is instant but
needs the user to come back; the job catches closed-tab abandons and webhook outages.

Related: [[seo-god-worktree-frontend-browser-verification-without-backend-804]].
