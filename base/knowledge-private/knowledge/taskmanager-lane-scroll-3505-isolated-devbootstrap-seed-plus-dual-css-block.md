---
title: TaskManager (JengoWork) lane-scroll fix (task 3505) — isolated dev-bootstrap seeding technique + dual-CSS-block review trap
source: task 3505 (JengoWork board 3, TaskManager), PR #115, review session 2026-09-17
type: discovery
date_integrated: 2026-09-17
tags: [taskmanager, headless-verification, playwright, css-review, dev-bootstrap]
relevance_to_jengo: reusable pattern for spinning up a fully isolated TaskManager instance for a live browser check without touching the shared dev DB or any existing API key, plus a CSS-review trap specific to this repo's App.css
---

# Task 3505 review: isolated TaskManager bootstrap + App.css's two-block lane styling

## Core Claims

1. TaskManager.Api's `ApiKeyAuthHandler` looks up `tm_`-prefixed tokens by SHA-256 hash
   against the `ApiKeys` table — an existing production API key (from vault) does NOT
   authenticate against a fresh, isolated local SQLite DB, since that DB has no matching
   row. A review session that wants a genuinely isolated instance (own scratch DB, doesn't
   touch the shared dev/prod data) must seed its OWN `Users` + `ApiKeys` rows directly via
   SQLite before it can call any endpoint.
2. `dotnet run` in this repo (and likely any ASP.NET Core repo with a `launchSettings.json`
   profile) ignores an exported `ASPNETCORE_URLS` env var and binds whatever port the active
   launch profile hardcodes instead — silently colliding with another concurrent session's
   real server on that same port. Running the built DLL directly
   (`dotnet bin/Debug/net10.0/X.Api.dll --urls http://<ip-address>:<port>`) bypasses profile
   selection entirely and reliably respects the requested port.
3. Creating a `WorkItem` directly into a lane whose `LaneKind` is past `backlog`/`needs input`
   (e.g. `todo`, an `Automated: true` lane) via `POST /api/items` requires `value`, `effort`,
   and `intentConfidence` in the same request body — `VerifyGateService.CheckScores` 422s
   otherwise with `{"gate":"scores","missing":[...]}`. This is the SAME gate class documented
   for status-transition PUTs elsewhere; it also applies to item CREATION directly into a
   gated lane, not just moves.
4. `frontend/src/App.css` defines `.lanes`/`.lane`/`.lane-cards`/`.card` TWICE in the same
   file — an original structural block (~line 350, sets `display`/`flex`/`min-height`/
   `max-height`/`overflow`) and a later "CLICKUP-STYLE ADDITIONS" cosmetic reskin block
   (~line 1225, sets `background`/`border`/`box-shadow`/`width`/spacing). These compose via
   CSS's per-property cascade, not full-rule override — the second block never re-declares
   `display`/`flex`/`min-height`/`max-height`/`overflow-y`, so a structural flex-chain fix
   applied only to the first block is NOT silently undone by the second. A reviewer seeing
   two same-selector blocks in one file should check PER-PROPERTY overlap before assuming a
   conflict, not just flag it as duplication.

## Architecture / Mechanism

Full bootstrap sequence used this session (repo: `<github-org>/taskmanager`):

```bash
# 1. Build the DLL once (dotnet build already produces it)
# 2. Run the DLL directly with an isolated connection string + port
export ConnectionStrings__Default="Data Source=C:/temp/<taskid>-review/scratch.db"
export ASPNETCORE_ENVIRONMENT="Production"   # avoids the Development-only OIDC dev-bypass branch
dotnet bin/Debug/net10.0/TaskManager.Api.dll --urls "http://<ip-address>:<free-port>" &

# 3. Seed a User + ApiKey row directly (Python sqlite3), token hash = SHA256(token).ToHexString().upper()
#    (matches ApiKeyAuthHandler.Hash — Convert.ToHexString produces uppercase hex)

# 4. Create a board (POST /api/boards), read its auto-seeded default swimlanes (GET /api/boards/{id}/swimlanes)

# 5. Seed cards via POST /api/items {boardId, swimlaneId, title[, value, effort, intentConfidence for gated lanes]}

# 6. Drive a real Playwright browser with extra_http_headers={"Authorization": token} against
#    the isolated instance — no OIDC login needed, matches the established live-header-auth
#    technique but against a fresh DB instead of the live/shared one.
```

This produced a fully isolated, disposable environment safe to seed arbitrary test data into,
in well under 2 minutes end-to-end, with zero risk to the shared dev DB or any real board.

## Implications for Jengo

- This is a cheaper, more isolated sibling to the existing
  `taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526.md` technique (which
  authenticates against the LIVE/shared server with a real vault API key). Prefer THIS
  isolated-bootstrap variant whenever the verification needs to seed many/adversarial rows
  (15+ cards, deliberately-gated lane content) that would otherwise pollute a real board.
- When reviewing any CSS diff that touches a selector already appearing more than once in the
  same file, resolve the effective computed style per-property (not per-block) before flagging
  a "duplicate/conflicting rule" finding — grep for every occurrence of the selector, diff which
  properties each occurrence sets, and only flag genuine same-property conflicts.
- The `VerifyGateService.CheckScores` gate on `POST /api/items` (not just move/transition
  endpoints) is worth remembering for any future task that needs to seed test data directly
  into a non-intake TaskManager lane via the API.

## Connections to Existing Knowledge

- `taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526.md` — sibling
  live-server-header-auth technique this generalizes with an isolated-DB variant.
- `taskmanager-selfheal-ordering-incident-1434.md` / `taskmanager-testing-failed-report-not-reproducible-pwa-cache-suspect-1550.md`
  — same repo, same family of "run the real backend locally to get ground truth" techniques.
- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — the general
  transient-Playwright-install pattern this session's `python -c "import playwright"` check
  confirmed still holds.

## Actionable Takeaways

- Next TaskManager UI review needing a disposable environment: reuse this bootstrap sequence
  wholesale (isolated SQLite file + direct-DLL launch with `--urls` + seeded User/ApiKey rows)
  rather than re-deriving it.
- Next App.css review: check for a second, later re-declaration block before treating a
  visually-separate "restyle" section as either dead code or a conflict risk.
