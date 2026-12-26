---
name: taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732
description: TaskManager's Auth:DevUser cookie bypass carries no IAM role claims, so server-side IsAdmin() 403s admin-gated POST/DELETE endpoints even though the client shows the admin UI; fix is seeding an agent ApiKey row directly in the local SQLite DB and driving Playwright via extra_http_headers
metadata:
  type: pattern
---

# TaskManager: dev-bypass cookie user fails server-side IsAdmin() — seed an agent key to verify admin-gated flows locally

## Core claim

`Auth:DevUser` (`appsettings.Development.json`) signs the dev user in with only
`NameIdentifier`/`Name`/`Email` claims — no `Role` claims at all (`Program.cs`
`/api/auth/login`, the `devUser != null` branch). Client-side, `App.tsx`'s `isAdmin`
computation treats an **empty** `iamRoles` array as admin-equivalent
(`me.iamRoles?.includes('admin') || !me.iamRoles?.length`), so admin-only buttons
(Create/Revoke/Regenerate API keys, Role settings, etc.) render and are clickable for the
dev-bypass user. But `IamAuthorization.IsAdmin(ctx)` server-side is
`!HasCustomerRoleClaim && !IsScopedKey && (IsAgent(ctx) || Roles(ctx).Contains("admin"))` —
an empty role claim list does **not** satisfy `Contains("admin")`, and the dev-bypass user
authenticates via cookie, not an agent API key, so `IsAgent(ctx)` is also false. Result: every
admin-gated POST/DELETE the dev-bypass user clicks returns a real 403, even though the UI let
them click it — confirmed on the pre-existing `Create()`/`Revoke()` endpoints too, not just the
new `Regenerate()` this session added. There is no dev-only fallback in `IsAdmin()` itself.

## Fix used for local Playwright verification

Don't try to patch `Program.cs`'s dev bypass to inject a fake admin role claim (that's a
source change you'd have to remember to revert, and it papers over the exact mismatch worth
knowing about). Instead, stop the local server, seed a real agent user + API key row directly
into the throwaway local SQLite DB (`TaskManager.Api/bin/Debug/net10.0/taskmanager.db`,
`Data Source={AppContext.BaseDirectory}/taskmanager.db` per `Program.cs`), then drive
Playwright with `extra_http_headers={"Authorization": token}` — this is the missing piece for
the already-documented header-auth technique
([[taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526]]) when the flow
under test is admin-gated:

```bash
# 1. Stop the dev server first — SQLite default journal mode doesn't like concurrent writers.
taskkill //F //PID <dotnet-pid>

# 2. Compute a token + its ApiKeyAuthHandler.Hash-compatible SHA-256 hex (uppercase, matches
#    Convert.ToHexString) in Python — no need to touch any C# code.
python -c "
import hashlib, secrets
token = 'tm_' + secrets.token_urlsafe(24).replace('-', '').replace('_', '')
print(token)
print(hashlib.sha256(token.encode()).hexdigest().upper())
print(token[:10])
"

# 3. Insert directly via sqlite3 — IsAgent=1 on the User row is what makes IsAdmin() pass
#    via the IsAgent(ctx) branch, without needing any IAM role claim at all.
sqlite3 taskmanager.db "INSERT INTO Users (Subject, Email, Name, IamRoles, IsAgent, TenantId, ProvisionedFromIam, IsActive, FirstSeenUtc, LastSeenUtc, Language) VALUES ('agent:playwright-verify', '', 'playwright-verify-agent', '', 1, NULL, 0, 1, datetime('now'), datetime('now'), 'en');"
sqlite3 taskmanager.db "INSERT INTO ApiKeys (UserId, CreatedByUserId, Name, TokenHash, Prefix, CreatedUtc) VALUES (<new-user-id>, <new-user-id>, 'playwright-verify-key', '<HASH>', '<PREFIX>', datetime('now'));"

# 4. Restart the server, then drive Playwright with the token as a context-wide header —
#    this authenticates every fetch the app makes, including the admin-gated ones.
```

```python
ctx = browser.new_context(extra_http_headers={"Authorization": SEED_TOKEN})
page = ctx.new_page()
page.goto(BASE, wait_until='networkidle')  # boots straight into the logged-in, admin UI
```

Confirmed working end-to-end on task 3732 (API key Regenerate action): created a key,
regenerated it, verified the reveal banner showed a new raw token once, verified the row
showed only the prefix after dismissing, and — the part that actually needed admin rights —
independently curled the OLD token (401) and NEW token (200) against `/api/boards` after the
UI flow completed.

## Gotcha within the gotcha: truncated display strings aren't valid tokens

While debugging, printing `token[:14] + "..."` for a readable console log and then manually
pasting that truncated string into a follow-up curl check produces two 401s that look like a
still-broken auth path — it's just an invalid (truncated) token, not a real finding. Always
persist the **full** `.inner_text()` value (e.g. to a JSON file) before doing any out-of-band
curl/urllib check against a token you first saw in a truncated log line.

## Implications for Jengo

- Any future TaskManager task that needs a real Playwright-driven check of an **admin-gated**
  mutation (not just an authenticated read) on a fresh local dev DB needs this seeding step —
  the plain `Auth:DevUser` cookie bypass alone is insufficient and will silently 403 with no
  visible error unless the test explicitly watches for `console` "Failed to load resource...
  403" messages.
- This is a real, shippable UX gap too (the dev-bypass button is clickable but always fails),
  worth a low-priority backlog ticket if a human wants the dev environment to be fully usable
  without this workaround — not fixed here since it's orthogonal to task 3732's own scope and
  touching `Program.cs`'s auth wiring for a dev-only convenience isn't worth the risk on an
  unrelated PR.

## Connections to existing knowledge

- [[taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526]] — the header-auth
  technique this extends; that doc's example flow happened not to need admin rights.
- [[taskmanager-local-dev-bypass-auth-playwright-verification]] — the original `Auth:DevUser`
  + local `dotnet run` recipe; this doc adds the missing admin-rights caveat.
- [[taskmanager-base-repo-checkout-on-main-gives-stale-file-reads-3655]] — unrelated failure
  mode in the same repo's investigation phase, cited here only because both were relevant to
  this same session.
