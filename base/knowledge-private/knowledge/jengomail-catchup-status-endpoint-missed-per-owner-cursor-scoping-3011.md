---
name: jengomail-catchup-status-endpoint-missed-per-owner-cursor-scoping-3011
description: JengoMail task 3011 PR #19 (catch-up status endpoint) had drifted 6 commits behind develop; resolving the merge surfaced a real cross-user data leak the branch's own age created - the new endpoint never knew about task 3215's already-merged per-owner cursor scoping.
metadata:
  type: project
---

## What happened

PR #19 (JengoMail task 3011, read-only `/api/chat/catchup-status` endpoint) was branched
before task 3215 (per-user mailbox scoping) merged to develop. By review time the branch was
6 commits / several sibling tasks behind (3190, 3270, 3215, 1458, and 2 more). Resolving the
merge conflicts themselves (AGENT_PROGRESS.md, `frontend/src/api.ts`, `MailView.tsx`) was
routine - all three were pure additive combines with zero semantic overlap.

The merge then failed to **compile**: `BriefingService.BuildCatchUpInfoAsync` had gained a
required `cursorKey` parameter as part of task 3215's fix (each account owner needed their own
catch-up cursor, so one owner's backlog progress couldn't silently skip another owner's
untriaged mail - see the "task 3215 (review)" entry in this repo's own AGENT_PROGRESS.md
history). `ChatController.CatchUpStatus` - this PR's own new code, written and merged into
this branch *before* 3215 landed on develop - still called the old un-keyed signature and read
`_db.MailAccounts.ToListAsync()` (every account, unscoped) instead of the newly-established
`db.OwnedAccounts(owner)` convention every other controller action already used.

Fixing only the compile error (adding some cursorKey local) would not have been enough: the
real gap was that the status endpoint would have summed EVERY user's unread backlog into one
number and returned it to whichever user happened to load the Mail view - a cross-tenant data
leak, and also a wrong number even for a single-owner deployment, since it wasn't reading the
per-owner cursor BriefingService now writes.

## Fix

- Made the cursor-key format the single shared source of truth: `BriefingService.
  GetCatchUpCursorKey(owner)` (was a private const + inline `$"{key}:{owner}"` string
  interpolation at one call site; now `internal static`, called from both BriefingService
  itself and the new controller action).
- `ChatController.CatchUpStatus` now resolves `CurrentUser.Email(User)`, scopes accounts via
  `db.OwnedAccounts(me)` (the established convention, confirmed via grep across the rest of
  the controller layer), and passes both into `BuildCatchUpStatusAsync`.
- Updated `CatchUpStatusTests.cs` to seed the per-owner key and added a
  `NotLoggedIn_ReturnsUnavailable` case.

## Reuse

This is a concrete instance of a general pattern worth watching for on any task whose PR sat
in review long enough for a sibling **scoping/tenancy** change to merge underneath it: a merge
conflict that resolves cleanly (or even one that just breaks the build with an obvious missing-
parameter compile error) is not proof the fix is complete - trace whether the NEW code this PR
adds needs to participate in whatever scoping convention the sibling task just established
codebase-wide. The tell here was structural: every OTHER action in the same controller already
called `CurrentUser.Email(User)` + `db.OwnedAccounts(...)`; the one action that didn't was
exactly the one written before that convention existed. Grepping sibling actions in the same
file for the established pattern is a fast way to catch this before merging.

## Connections

[[jengomail-3011-rescope-after-own-pr-merged-plus-gh-token-from-remote]],
[[jengomail-3011-catchup-status-vault-token-plus-mocked-playwright-layout-bug]]
