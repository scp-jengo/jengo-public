---
name: taskmanager-worklog-api-returns-utc-without-z-timeline-drawn-hours-off-found-via-overlay-4373
description: TaskManager list/get endpoints serialize stored UTC DateTimes WITHOUT a trailing Z (SQLite loses Kind), so any frontend that does new Date(str) draws times in browser-local time; found when overlaying server-computed schedule windows on the Worklog timeline; fixed at the api.ts boundary (utcify)
metadata:
  type: pattern
---

# UTC times without "Z": the Worklog timeline was hours off, invisible until two sources were overlaid

Task 4373 (Worklog calendar overlay, PR #272). The first live Playwright run showed "Logged in hours 1h 30m"
for a block that was fully inside the working hours. The server data was right (entry 07:30Z-09:30Z inside the
07:00Z-10:00Z window); the browser block sat at 07:30 LOCAL instead of 09:30.

Cause: EF + SQLite read a `DateTime` back as `Kind=Unspecified`, so `GET /api/worklog/entries` and sessions
serialize `"2026-10-03T07:30:00"` with no `Z`. `new Date("2026-10-03T07:30:00")` parses that as local time. A
freshly CREATED entry comes back with its `Kind=Utc` (so with `Z`), which is why create-then-render looked fine
in the unit tests (mocks use `toISOString()`) and a single-source timeline never revealed it - there was no
second, correctly-zoned thing to compare against. Other TaskManager views already know this
(`BoardCalendarView.tsx` comments it, `ApprovalsView.tsx` appends `'Z'`).

Fix used: `utcify()` in `frontend/src/api.ts`, applied with `.then(utcify)` to every worklog entry/session call -
any key ending in `Utc` holding a zone-less ISO string gets a `Z`. Fixing the server (SpecifyKind in the DTO
mappers) would change the JSON for MCP/agent consumers and collides with concurrent PRs editing
`WorklogController` (4376), so the client boundary was the low-risk place.

## How to spot it next time
- A new overlay/feature that compares API times with times computed elsewhere (server-side windows, browser
  `Date`) and is off by exactly the browser's UTC offset.
- Check the raw JSON: no `Z` on `*Utc` fields from list/get endpoints.
- Mocked frontend tests with `toISOString()` cannot catch it; only a real instance can.

Related: [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] (the recipe that
found it), [[taskmanager-resumed-wip-pr-head-has-crlf-working-tree-lf-grep-cr-false-negative-4376]].

## Also learned (same session)
- In permission tests, use the dev-login cookie user as "a plain person" and a seeded key as "an admin".
- Bash tool quoting: a python heredoc containing an odd number of single quotes aborts with "unexpected EOF";
  write the script with the Write tool and run it from the file.
