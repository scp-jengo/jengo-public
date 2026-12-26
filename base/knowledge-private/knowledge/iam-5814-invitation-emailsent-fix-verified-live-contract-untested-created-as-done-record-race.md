# IAM 5814 - invitation emailSent/acceptUrl fix: verified live, contract still untested; "created as a done record" task raced its own dispatch

**Date:** 2026-10-18 | **Task:** 5814 (JengoWork board 44) | **Repo:** owner/iam-system, PR #208 (squash fb62a16, develop)
**Dispatch:** BACKLOG refinement, but the task was filed AFTER the work shipped (description = finished write-up, every box ticked).

## What happened
- Task created at `backlog` by the owner's session; the BACKLOG dispatch fired on creation. First GET: `backlog`, scores already filled (value 21 / effort 8 / urgency 13 / intent 95 / impl 90), zero comments.
- ~90 s after creation the creating session set review_confidence 80, test_confidence 75, merged_in_sha, and moved the task to `acceptance` (orderindex 12 >= refined 2). My re-GET before the first write caught it -> LIVE-STATUS GUARD silent exit, no ClickUp write.
- Signal that the task was a done record, not work to refine: Done-when all `[x]`, a "How it was verified live" section, a merged PR number and SHA in Technical notes, scores pre-set.

## What I verified independently (read-only) before the guard fired
- PR #208 MERGED; fb62a16 is an ancestor of origin/develop.
- Source on develop: `EmailService.SendEmailAsync` returns bool and logs `LogError`; `InvitationService.SendInvitationAsync` returns `InvitationSendResult(Invitation, EmailSent)`; `InvitationsController` returns `emailSent` + `acceptUrl`; `OnboardingController` returns `emailSent`; bulk invite adds a per-row error when mail fails.
- Live: the service is Running with DLLs dated after the merge; the served frontend bundle contains the "email could NOT be sent" banner and `acceptUrl`; OIDC discovery 200. Live config has sending enabled and an absolute base URL (so `emailSent` is a real SMTP outcome and `acceptUrl` is absolute).
- Targeted tests in a throwaway detached worktree of develop: `dotnet test tests/IAM.API.Tests --filter "Invitation|Email|Onboarding"` -> 125 passed, 0 failed.

## Gaps found (not in the task text)
1. **No automated test locks the new contract.** `grep -ri "emailSent\|InvitationSendResult" tests/` = 0 hits. The existing tests only had their mocks updated for the changed signature. Nothing asserts `emailSent=false` when SMTP fails, `acceptUrl` always present, or the bulk per-row mail error. A regression back to "swallow and say sent" would pass CI.
2. `SendEmailAsync` returns `true` when `EnableSending=false` (dev mode) without sending, so a dev/staging config with sending off reports `emailSent: true`. Fine for live (EnableSending=True), misleading anywhere else.
3. `acceptUrl` is built from `Email:BaseUrl`; if that key is unset the link is the relative `/accept-invite?token=...`. Live has it set.
4. No live failed-SMTP round trip was done by anyone (it would create a real invitation); behaviour on failure is proven by code read only.

## Reusable bits
- **Prove a deployed .NET service contains a fix without credentials:** `Get-CimInstance Win32_Service -Filter "Name='X'"` -> PathName -> folder; check DLL timestamps; count string literals in the DLL (`python`: `d.count(s.encode('utf-16-le'))` for string constants, plain UTF-8 for type/member names); read ONLY the one config key you need (never print a whole appsettings with SMTP passwords).
- **Dispatch-on-create race:** a task filed as a completion record is dispatched at `backlog` the moment it exists, and its creator promotes it within ~1-2 minutes. Always re-GET status before the first write (see LIVE-STATUS GUARD); a pre-filled score set + all-ticked Done-when + merged PR in the text = done record, do not re-spec.
- The shared knowledge clone was `ahead 668, behind 1491` of origin/main this session; commit via a scratch `--depth 1` clone of origin, not the local checkout.

## Related
- knowledge/backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md
- knowledge/iam-new-user-account-creation-is-invitation-not-userscontroller-894.md
- knowledge/iam-deploy-robocopy-mir-purges-pfx-certs-no-rollback-4024.md
