---
title: React Context setter bypassed by a direct localStorage write — preference correct in storage, stale in the rendered UI
source: JengoWork task 406 (coachingplatform i18n), PR #9 (<github-org>/coachingplatform)
type: pattern
date_integrated: 2026-08-16
tags: [review-protocol, react, i18n, state-management, localStorage, live-verification]
relevance_to_jengo: new review CHECK (forty-seventh) added to AgentCoordinator.cs's BuildReviewTaskPrompt
---

# Context setter bypassed by a direct localStorage write

## Core claim

`coachingplatform`'s i18n feature (task 406) wires a per-user language preference through
`BrandingContext`'s `kiesTaal(taal)` function, which atomically (1) updates React state
(`taalKeuze`), (2) writes `localStorage`, and (3) POSTs the preference to the server. The login
handler (`Login.tsx`) receives the deelnemer's own saved `taal` in its login response and needs
to apply it — but instead of calling `kiesTaal(resultaat.taal)`, it does
`localStorage.setItem('yys-taal', resultaat.taal)` directly. This is correct at the storage layer
(a page reload picks it up, since `BrandingContext`'s initial state is
`useState(() => localStorage.getItem(TAAL_SLEUTEL))`) but leaves the Context's own in-memory React
state stale — every `t()` call bound to that Context keeps rendering in the OLD language for the
rest of the SPA session, since `useNavigate()`-driven client-side routing never remounts the
Context provider.

## Why this is easy to miss

- A data-layer verification (curl the save endpoint, query the DB, GET the account back) shows
  the preference persisted correctly — because it did.
- Reading the diff, the login handler's own new line (`if (resultaat.taal) localStorage.setItem(...)`)
  reads as a complete, self-contained fix for "apply the saved preference on login." Nothing about
  it looks wrong in isolation.
- The bug only manifests as "works after reload, not immediately" — a symptom that never shows up
  unless you specifically compare the DOM immediately after a client-side login navigation against
  the DOM after a manual reload.

## Detection method

1. Grep the Context/provider for its setter function name (`kiesTaal`, `setLanguage`, etc.).
2. Grep every consumer OUTSIDE the Context file for a direct `localStorage.setItem(<same key>)`
   call. A hit is the tell, independent of whether the Context itself is correctly implemented.
3. Verify live with a real browser (Playwright), not just a curl round-trip: set the stored
   preference to one value, log in as a user whose SAVED preference is a different value, and
   diff the rendered text immediately after login against the rendered text after a manual
   reload. A difference confirms the bug.

## Session gotchas hit while producing this verification

- **`/coaching` base path requires a reverse proxy** — the built `index.html` references
  `/coaching/assets/*` (vite `base` from `tools/deploy.config.json`), and `Program.cs` has no
  `UsePathBase` — in production an IIS virtual-application strips the prefix; locally with bare
  `dotnet run`/Kestrel it 404s. Worked around it two ways: (a) `page.route()` interception in
  Playwright to rewrite `/coaching/assets/*` → `/assets/*`, then switched to (b) rebuilding the
  frontend with `YYS_BASE=/` via **PowerShell** (not Bash — the repo's own `vite.config.ts`
  comment warns Git Bash/MSYS mangles path-like env values) for a cleaner root-path test.
- **Windows case-insensitive `rm -rf data`** — see [[windows-rm-rf-case-insensitive-tracked-source-deletion]]
  for the near-miss this produced in the same session.
- Data Protection decrypt failures (`CryptographicException: The payload was invalid`) on a
  `/api/deelnemers/{id}` call were a local-environment artifact (ephemeral key ring), unrelated
  to this task's diff (that endpoint file wasn't touched by the commit) — didn't block observing
  the actual language-rendering bug, since the sidebar chrome renders independent of that failing
  data call.

## Resolution used (task 406)

Flagged CHANGES REQUESTED with the one-line fix (call `kiesTaal(resultaat.taal)` in `Login.tsx`
instead of writing localStorage directly), moved task to `todo`. Added this as CHECK
forty-seven to `AgentCoordinator.cs`'s `BuildReviewTaskPrompt` review protocol.

**2026-08-16 follow-up — fix implemented and re-verified.** Pushed the one-line fix
(`b.kiesTaal(resultaat.taal)` in place of the raw `localStorage.setItem`) to the same PR #9
branch (`feat/edino-demo-tenant`, commit `7981113`). Re-ran the exact live-Playwright
before/after-reload comparison this doc describes and it now passes.

### New gotcha hit while RE-verifying the fix (not present in the original review pass)

A deelnemer's personal `taal` only takes effect among the **tenant's own configured working
languages** (`Instellingen.Talen`, a.k.a. `werktalen`) — `BrandingContext`'s derivation is
`actieveTaal = taalKeuze && talen.includes(taalKeuze) ? taalKeuze : (branding.taal ?? 'nl')`.
Forcing a deelnemer's `taal` to `'en'` via `PUT /api/auth/taal` on a tenant whose `talen` list is
still just `['nl']` (the seeded default — no demo tenant sets `Talen` explicitly) silently falls
back to the tenant default and renders Dutch — **this looks identical to the original bug** (Dutch
renders when English was expected) but is actually the CORRECT tenant-scoping behavior working as
designed, not a regression. First verification attempt after the fix produced exactly this false
negative. Fix for the test, not the code: first `PUT /api/instellingen/teksten` as the tenant's
coach with `{"talen": ["nl", "en"]}`, *then* set/verify the deelnemer's own `taal`. Any future
live re-check of this fix (or of any other tenant/deelnemer language-priority claim on this repo)
must enable the language at the tenant level first, or a real fix will look broken and a real
regression could look like "expected tenant-scoping" if reasoned about superficially.

## Connections
- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]]
- [[windows-rm-rf-case-insensitive-tracked-source-deletion]]
