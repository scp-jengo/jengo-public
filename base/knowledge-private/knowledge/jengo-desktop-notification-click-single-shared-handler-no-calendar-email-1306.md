---
name: jengo-desktop-notification-click-single-shared-handler-no-calendar-email-1306
description: jengo-desktop's tray notifications are WinForms NotifyIcon balloons with ONE shared click handler for the whole tray icon, not per-notification; calendar/email notifications don't exist in the app at all yet
metadata:
  type: project
---

# jengo-desktop notification system: architecture + a ticket that assumed features that don't exist

**Repo**: jengo-desktop (`<github-org>/jengo-desktop`, local base clone `C:\Temp\jengo-desktop-base`
— see [[jengo-desktop-base-clone-main-stale-vs-develop-trunk]] for why that clone's checked-out
`main` branch is stale and `origin/develop` must be read instead).

**What exists today** (confirmed live via Explore, 2026-09-03, task 1306 refinement):
- Notification popups are plain WinForms `NotifyIcon` balloon tips (`_trayIcon.ShowBalloonTip(...)`
  in `src/JengoDesktop.Shell/TrayApplicationContext.cs`), NOT Windows Toast/WinRT notifications.
  This matters because Toast natively supports action buttons/launch args and balloon tips do not.
- There is exactly ONE `BalloonTipClicked` handler for the entire `NotifyIcon`, shared across every
  balloon ever shown: it unconditionally does `_launcher.Toggle()`. It has no idea which balloon
  was clicked or what that balloon was about — no per-notification payload exists anywhere.
- Only two notification categories exist: task status changes (Done/Failed/WaitingApproval, from
  `PollTasksAsync`) and consent/extra-access requests (`PollConsentRequestsAsync`). **Calendar
  and email notifications do not exist in the codebase at all** — zero matches for "calendar" or
  "meeting" or "email" outside doc/roadmap files, and `PLAN.md`/`ARCHITECTURE.md` don't plan them
  either. The `JengoTask` model (`Models.cs`) has no `Url`/`Link` field.
- No generic "open URL in default browser" helper exists yet. Every existing `Process.Start` call
  in the repo uses `UseShellExecute = false` for local CLI subprocesses; opening a URL needs the
  opposite (`UseShellExecute = true`).

**The ticket-vs-reality gap this caused**: task 1306's raw (dictated) description read as if
clicking a calendar/email notification to open a link was a small tweak to an existing thing —
"when jengo desktop sends me notifications about calendar meetings email ... I would like to see
a link". Taken literally, calendar/meeting and email notifications would need to be built from
scratch first (a much bigger, backend-dependent scope with no calendar/email data source in this
repo at all). Refining this correctly required recognizing it as the general/boolean-existence
variant of the "unverified ticket-claimed feature" pitfall already documented in
`skills/clickup-refinement.md` pitfall #6 — just applied to a whole feature category, not a count.

**Resolution applied**: scoped the refined ticket to the concrete, buildable-now piece only — make
the tray-icon click handler per-notification and able to open an optional action link (generic
mechanism), explicitly noting in Technical notes that calendar/email notifications don't exist yet
and are out of scope / separate future tickets. This avoids both silently fabricating a feature
that isn't there and silently discarding what the owner actually asked for.

**How to apply**: any future jengo-desktop task touching notifications should assume the balloon
system is dumb/shared-handler by default — check `TrayApplicationContext.cs` directly rather than
assuming a per-notification action mechanism already exists just because the ticket's prose implies
one. And before accepting a ticket's premise that a notification *category* already exists (not
just a count or a single claim), grep for it directly — the same discipline pitfall #6 already
requires for numeric/existence claims applies just as much to "this class of notification is a
thing" claims.
