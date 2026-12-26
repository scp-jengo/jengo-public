---
title: jengomail has no "hidden folder" mechanism anywhere — a spec calling for one needs its own filter
task: 1459 (JengoMail, "Auto-reminders + follow-up-drafts + snooze")
date: 2026-09-09
---

## What happened

Task 1459's spec explicitly said snoozed mail should move to a "verborgen folder"
(hidden folder) `JengoMail/Snoozed`. The implementation (PR #9) created that folder
correctly via IMAP (`MailboxService.EnsureSnoozeFolderAsync`, top-level `JengoMail` +
`Snoozed` subfolder, delimiter-aware), but did nothing to actually hide it: IMAP has
no native "hidden folder" concept (no attribute/flag for it), and jengomail's own
`GetFoldersAsync` (`MailboxService.cs`) returns the full personal-namespace folder
tree unfiltered — every consumer (the sidebar tree in `MailView.tsx`, every
folder-picker dropdown that reuses the same list) renders it like any ordinary
folder, complete with rename/delete/drag-drop controls.

Grepped the whole repo for any existing "hide a folder from the UI" convention before
concluding this was a gap — found none. The closest things are `EmbeddingIndexService`'s
own `SkipAttributes` list and `MailSyncService`'s `NoSelect`/`NonExistent` check, but
both only skip *processing* a folder internally; neither one filters what
`GetFoldersAsync` returns to the client.

## Why this matters for future jengomail work

Any future ticket that wants to keep something out of the user's normal folder view
(an "Archived by AI" folder, a staging area for a bulk-import feature, anything in
the same "system folder the user shouldn't manage directly" shape as `JengoMail/*`)
will hit the exact same gap unless it explicitly adds a filter. There is no reusable
mechanism to reach for yet.

## Fix direction (recommended, not yet implemented)

Filter at the single choke point — `MailboxService.GetFoldersAsync`/
`AddFolderTreeAsync` — rather than in each frontend consumer separately, so it's
closed for the sidebar tree AND every folder-picker dropdown at once. A simple
`FullName == "JengoMail" || FullName.StartsWith("JengoMail/")` exclusion (or a
small, extensible "system folder prefixes" list, since more than one feature may
want this) is enough; no server-side IMAP attribute exists to lean on instead.

## Connections
- General review checklist already has a broader "shared field/toggle silently
  unconsumed" family of findings (DUAL-SYSTEM-SETTINGS-TOGGLE-ORPHANED,
  MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED) — this is the same *shape* of bug
  (a spec-named property with zero enforcing code) but the enforcing mechanism
  here doesn't exist at all yet, rather than existing-but-unwired.
