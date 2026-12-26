# SEO God: real-browser UI verification in a worktree, no backend, no Stripe (task 804)

**Context:** task 804 (SEO God, PR #736) changed three auth-gated React pages
(`/payment/cancelled`, `/payment/success`, `/payment` history) whose behaviour depends on
backend + Stripe responses. The VERIFICATION GATE asks for a real browser check on UI work;
there is no browser MCP in orchestration sessions, but Python `playwright` + a cached chromium
are installed on the host (`python -c "import playwright"` succeeds).

## What works (reusable recipe, ~3 min wall-clock once deps exist)

1. **Deps:** `C:/projects/seo-god/frontend/node_modules` (the base clone) is EMPTY (0 entries)
   as of 2026-08-27 - a junction (`mklink /J`) to it fails with
   `Cannot find package 'vitest' imported from ...node_modules/.vite-temp/...`. Do NOT junction
   to a sibling worktree's `node_modules` either (a concurrent session can delete it, and vite
   writes `.vite-temp` into it). Run `npm ci --no-audit --no-fund` in the worktree's
   `frontend/` - ~1 min, 568 packages. `node_modules`/`dist` are gitignored.
2. **Dev server on a private port:** `npx vite --port 5199 --strictPort --host localhost`
   (config default is 5198 + https via `localhost.pem`; another session may hold it).
   Launch it from the Playwright script with `subprocess.Popen`, record `proc.pid`, poll
   `https://localhost:5199/` with an SSL-unverified `urllib` request until ready, and at the end
   `taskkill /F /T /PID <that pid>` only - never by image name.
3. **Auth without a backend:** `context.add_init_script("localStorage.setItem('accessToken','x')")`
   + `page.route("**/api/**", handler)` where the handler answers `/api/auth/me` with
   `{"id","email","fullName","roles":["User"]}`. `AppContent` then treats the user as
   authenticated and renders the protected layout.
4. **Minimum mock shapes the layout needs** (or it shows the "Connection Error" screen):
   `/api/websites` -> `[]` (`websites.find is not a function` otherwise);
   `/api/tokens/balance` -> `{"isUnlimited":false,"totalTokens":0,"subscriptionTokens":0,
   "purchasedTokens":0}` (`TokenBalance.tsx` calls `.toLocaleString()` on those);
   `/api/payment/packages` -> a list. Everything else can be `{}`.
5. **Assert via `data-testid`/`data-*` attributes** you add to the changed components
   (e.g. `[data-testid="success-sync-status"][data-state="completed"]`) - the same hooks the
   vitest jsdom tests use, so one set of selectors serves both layers.

## Two traps hit this session

- **`page.route` handler path matching:** `request.url.split("://",1)[1].split("/",1)[1]`
  yields `api/...` WITHOUT a leading slash, so `"/api/auth/me" in path` is silently false and
  every route falls through to the default body. Symptom: the page renders but with the wrong
  state (`pending` instead of `completed`; `websites.find is not a function`). Always
  re-prepend `/` (or match on `request.url`). The cancel page "passed" by accident with the
  broken mock because `{}` -> `status !== 'completed'` -> `cancelled` - a passing check is not
  proof the mock matched; log the `calls` list and eyeball it.
- **`wait_until="networkidle"` vs. an auto-redirect:** `PaymentSuccessPage` navigates to
  `/dashboard` 5 s after the outcome is known; the dashboard then loads hundreds of dev-server
  modules, so `networkidle` only resolves AFTER the redirect and the element you wanted is
  already gone. Use `wait_until="domcontentloaded"` and `wait_for_selector` immediately, or
  poll the `data-state` in a short loop.

## Why this matters
Without this, the honest route for UI tasks on seo-god is `feedback` ("implemented but no
browser check"). With it, UI work on auth-gated pages can meet the review gate in-session.

Related: [[headless-orchestration-no-browser-mcp-transient-playwright-install]],
[[stripe-checkout-return-url-sync-cancel-pattern-804]].
