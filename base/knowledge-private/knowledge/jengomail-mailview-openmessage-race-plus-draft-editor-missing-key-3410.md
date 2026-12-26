---
title: JengoMail MailView openMessage() async race + DraftEditor missing key prop (task 3410, refined)
date: 2026-09-14
project: JengoMail
task: 3410
---

## Pattern

JengoMail's frontend has no router (`frontend/src/views/MailView.tsx` owns all mail-view state
directly, no `/mail/:id`). Clicking a row calls `openMessage(uid)` (`MailView.tsx:199-219`),
which is a plain `async function` with no request-sequencing guard — no `AbortController`, no
"is this still the latest click" token. Whichever fetch resolves LAST wins the `setMessage()`
call, regardless of click order.

This is normally hard to hit, but JengoMail's own body-cache design (`MailController.cs:61-84`,
`MailCacheService.cs:67-79`, `MailSyncService.FillRecentBodiesAsync`) only pre-caches "recent"
message bodies — an older/draft message is more likely to miss cache and require a slow live
IMAP fetch. Click order: open a draft (slow fetch starts) → click a recent inbox email before
the draft fetch resolves (fast, cache-hit, resolves first, `setMessage` fires) → the draft's slow
fetch finally resolves and silently overwrites the newer selection. Symptom reported by a user:
"I click the next email and the screen stays stuck on the previous one" — looks like a dead
click, is actually a stale-response overwrite.

A second, narrower bug lives in the same render path: `<DraftEditor>` is rendered at
`MailView.tsx:706-713` with no `key` prop. `DraftEditor.tsx:18-21` seeds its editable fields via
`useState(message.to...)` etc. — an initializer that only runs on first mount, not on prop
change. Switching between two different open DRAFTS keeps the same component instance mounted
(the folder-type branch in `MailView.tsx:706-714` doesn't change), so the form silently keeps
showing the previous draft's values. This only reproduces draft→draft, not draft→regular-email
(regular email switches to the `MessageView` branch, which unmounts `DraftEditor` entirely).

## Why this matters generically

Two reusable smells, not specific to JengoMail:
1. **Any click-driven async fetch-then-setState with no sequencing guard is a latent stale-overwrite
   bug**, and it gets MUCH easier to trigger when the app has any per-item cache/fetch-speed
   asymmetry (exactly the situation here: draft vs. recent-cached message). A code reviewer
   should treat "async handler calls setState with no AbortController/token" as a standing
   finding on any list-click-to-detail-pane UI, not just this one.
2. **A stateful child component seeded via `useState(prop...)` initializer needs a `key` tied to
   the entity id whenever the SAME component type can be re-rendered for a DIFFERENT entity
   without unmounting.** This is the classic React "derived state gets stale without a key"
   trap — grep for `useState(props\.` / `useState(message\.` patterns in components that get
   reused across different data items.

## Where else to look

`frontend/src/ComposeModal.tsx` (shared reply/compose modal, task 3416's file) is in the same
file family and worth checking for the same two smells if a related bug surfaces there.

## Disposition

Task 3410 refined with both fixes as Done-when items (request token/AbortController in
`openMessage`, `key={message.uid}` on `<DraftEditor>`). Not treated as an ambiguous
diagnostic fork needing reporter input — both root causes were confirmed directly in the code,
and fixing both closes the reported symptom regardless of which one the user's specific click
sequence actually hit.
