---
title: TaskManager BoardCalendarView date-off-by-one via missing Z suffix, plus a "already fixed by an unrelated PR" false-alarm pattern
source: JengoWork task 3432 (TaskManager board 3), 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [taskmanager, timezone, date-handling, react, false-alarm-verification]
relevance_to_jengo: TaskManager/JengoWork is Jengo's own task tracker — a wrong-day calendar bug there affects every future scheduling feature Jengo builds on top of it, and the "complaint already resolved by an unrelated PR" shape recurs across nearly every project in this ecosystem.
---

# TaskManager BoardCalendarView date-off-by-one + coincidental-fix pattern

## Core Claims

1. TaskManager's API (`TaskManager.Api`) serializes `dueDateUtc`/`meetingAtUtc` WITHOUT a
   trailing `Z` (e.g. `"2026-09-22T09:00:00"`, not `"2026-09-22T09:00:00Z"`) — almost
   certainly because EF Core's Sqlite provider round-trips `DateTime` with `Kind=Unspecified`.
2. `new Date("2026-09-22T09:00:00")` (no `Z`/offset) is parsed by JS as **local** time per
   ECMA-262 date-string rules — NOT UTC, despite the field's own name.
3. `BoardCalendarView.tsx` (the per-board calendar tab, added by PR #100) computed its
   day-grouping key via `date.toISOString().slice(0, 10)` — round-tripping the
   already-local-interpreted `Date` back through UTC. For any timezone AHEAD of UTC
   (confirmed: Europe/Berlin, the owner's own), a task's TIME-bearing field
   (`meetingAtUtc`) shifts to the NEXT calendar day on screen; a DATE-only field
   (`dueDateUtc`, always midnight) happens to survive because midnight minus a positive
   offset still rounds back to the same visual cell as the grid's own equally-shifted key.
4. The sibling global calendar (`CalendarView.tsx`, from the original task 1529 PR #66) never
   had this bug — its `dayKey()` helper reads LOCAL `getFullYear()/getMonth()/getDate()`
   off the `Date` object instead of going through `toISOString()`. Because construction
   (`new Date(isoStringWithNoZ)`) and key-extraction (`d.getFullYear()` etc.) are both
   "local in, local out," the round trip is internally consistent regardless of the missing
   `Z` — sidestepping the whole ambiguity rather than resolving it.

## Key Concepts

- **Missing-`Z` + `toISOString()` round-trip = a silent, timezone-dependent day shift.** This
  bug is invisible in any UTC-timezone test environment (this orchestration host defaults to
  UTC) and only manifests for a user physically ahead of UTC — exactly the owner's own timezone.
  A Playwright check on this host MUST pass `timezone_id="Europe/Berlin"` (or wherever the real
  user is) to `browser.new_context()`, or the bug silently passes as green.
- **Local-component extraction (`getFullYear`/`getMonth`/`getDate`) is immune to the missing-`Z`
  ambiguity**, because it doesn't care whether the original string encoded UTC or local time —
  it just reads back whatever the `Date` object was already interpreted as, symmetrically.

## Architecture / Mechanism

```
Backend DB → EF Core (Kind=Unspecified) → JSON "2026-09-22T09:00:00" (no Z)
                                                    │
                                    new Date(...)  ← JS parses as LOCAL
                                                    │
                    ┌───────────────────────────────┴───────────────────────────────┐
                    │                                                               │
        BAD: d.toISOString().slice(0,10)                        GOOD: `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`
        (re-interprets as UTC → shifts by             (reads back the same local interpretation →
         the local UTC offset)                          always matches, regardless of the missing Z)
```

## Implications for Jengo

- Any FUTURE date-grouping/calendar code added to TaskManager (or any other .NET+React repo
  in this ecosystem serializing `DateTime` the same way) must key days via local Y/M/D
  components, never `toISOString()`. Grep for `toISOString().slice(0, 10)` (or `.slice(0,10)`
  more broadly) near any `DateTime`-sourced field before trusting it groups by the right day.
- Any Playwright verification of date/calendar behavior on this host needs an explicit
  non-UTC `timezone_id` in the browser context, or a real day-shift bug will read as passing.
- The root architectural fix (making the backend emit `Z`, or normalizing `DateTime.Kind` to
  `Utc` before serialization) is more correct than patching every frontend consumer, but out
  of scope for a single-task fix — flagged here so a future date-handling task in this repo
  checks for it rather than rediscovering the local-component workaround from scratch.

## Connections to Existing Knowledge

- `taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526.md` — the
  `extra_http_headers={"Authorization": "tm_..."}` OIDC-bypass technique used to reach the
  live site here; this task additionally needed the LOCAL dev-bypass variant
  (`GET /api/auth/login` with `Auth:DevUser` configured) for an isolated instance, since the
  header-bypass technique only works for reading, not creating/patching test data through the
  browser's own fetch calls under a specific timezone context.
- `taskmanager-dotnet-run-launchsettings-port-5230-override.md` — same "run the built DLL
  directly, not `dotnet run`" fix applied here, PLUS a second gotcha this task surfaced:
  running the DLL from the wrong `cwd` (repo root instead of `TaskManager.Api/`) sets the
  wrong ASP.NET Core content root, so `appsettings.Development.json` (and therefore the
  `Auth:DevUser` bypass) never loads — the server falls back to real OIDC with zero error,
  looking like a credentials problem rather than a working-directory problem.
- Sibling pattern to `predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5.md`
  and `a client-hero-framing-stale-blocker-claim-live-recheck-869etva9w.md`: a live complaint
  ("I can't find X") can be **timing**, not a real gap — task 1529's global calendar (PR #66)
  genuinely lacked per-board discoverability at meeting time; an unrelated UX-overhaul PR (#100)
  added a per-board Calendar tab ~30 minutes later, coincidentally resolving the "not findable"
  half of the complaint before this verification task even started. Always diff the reported
  timestamp against the fix-candidate commit's timestamp before assuming a navigation/wiring
  fix is still needed — but don't stop there: the coincidental fix can itself be incomplete
  relative to the ORIGINAL task's acceptance criteria (here: missing meeting-moment events,
  missing list view), which is exactly the kind of gap a full AC-by-AC live re-verification
  catches and a "already fixed, nothing to do" shortcut would miss.

## Actionable Takeaways

- When live-verifying ANY calendar/date-grouping UI in this ecosystem, always set a real
  non-UTC `timezone_id` on the Playwright context matching the actual user (Netherlands →
  `Europe/Berlin` is the correct IANA zone, not `Europe/Amsterdam` — Chromium/ICU doesn't
  ship a separate Amsterdam zone entry).
- Before trusting a `date.toISOString().slice(0, 10)`-style day key anywhere fed by a
  `DateTime`-sourced JSON field with no confirmed `Z` suffix, check the API response's raw JSON
  for the trailing `Z` first — its absence is the smoking gun for this entire bug class.
