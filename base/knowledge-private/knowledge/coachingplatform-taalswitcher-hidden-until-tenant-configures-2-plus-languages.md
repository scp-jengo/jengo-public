---
title: coachingplatform's language switcher is invisible until the tenant has 2+ configured languages — enable it via the settings API before a live i18n verification
source: JengoWork task 423 (Coaching Platform board 8, <github-org>/coachingplatform PR #9)
type: gotcha
date_integrated: 2026-08-16
tags: [coachingplatform, playwright, i18n, local-verification]
relevance_to_jengo: extends the existing basename+API-prefix local-verification recipe (task 407) with the one remaining step needed to actually exercise the language switch itself
---

# coachingplatform TaalSwitcher visibility gate

## Core Claims
1. `frontend/src/components/TaalSwitcher.tsx` renders `null` whenever
   `branding.talen.length < 2` — the NL/EN toggle is not just styled-away or collapsed, it is
   **not in the DOM at all** unless the tenant has 2+ languages configured in its own
   "Talen & teksten" settings.
2. The default/demo tenant (`manon`, no slug) ships with `talen: ["nl"]` by default (backend
   fallback `d.Talen ?? ["nl"]` in `InstellingenEndpoints.cs`). A fresh local `dotnet run` +
   Playwright session that logs in and looks for the switcher will find **zero** matching
   elements and can wrongly conclude the switcher doesn't exist or isn't wired up.
3. Fix: call the real settings endpoint the "Talen & teksten" admin card itself uses, as the
   logged-in coach, before looking for the switcher:
   ```js
   await fetch('/coaching/api/instellingen/teksten', {
     method: 'PUT',
     headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
     body: JSON.stringify({ talen: ['nl', 'en'] }),
   });
   ```
   then reload the page (`branding` is only fetched once per mount in `BrandingContext`, no
   live-refresh). The switcher's own buttons render the raw language code (`nl`/`en`)
   lowercase — `text-transform: uppercase` is CSS-only, so a Playwright `text=/^(NL|EN)$/`
   locator (case-sensitive) matches zero elements even once the switcher is present; use
   `text=/^(nl|en)$/`.
4. Once visible and clicked, the switcher exercises the exact same `useBranding().t()` i18n
   system every beheer page reads from — a full click-through of every admin nav tab in EN is
   a real, general-purpose live check for any future i18n task on this repo, not just 423.
5. Separately confirmed (not a bug): tenant-owned content — content-category display names
   (e.g. a category literally named "meditaties") and individual class/training titles a coach
   typed in Dutch — correctly stay untranslated by this mechanism. Those have their own
   per-tenant translation UI (task 407's "Categorie-namen per taal" card), which is out of
   scope for a "translate the beheer UI chrome" task and should not be flagged as a leftover
   i18n gap.

## Implications for Jengo
Any future live-browser review of a coachingplatform i18n task should, after logging in as
coach: (a) navigate via `/coaching/...` and rewrite the `/coaching/` prefix (per the existing
407 recipe), (b) PUT `talen: ['nl','en']` via the settings API and reload before searching for
the language switcher, (c) use a lowercase, not uppercase, text pattern when locating it.
Skipping step (b) produces a false "no language switch found" negative that looks like a real
regression until traced to this tenant-config gate.

## Connections to Existing Knowledge
Extends [[coachingplatform-local-verification-basename-and-api-prefix-407]] — same repo, same
review pattern, the missing final step to actually reach the switch instead of just the
translated pages. Same shared-PR#9 review pattern as
[[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]].
