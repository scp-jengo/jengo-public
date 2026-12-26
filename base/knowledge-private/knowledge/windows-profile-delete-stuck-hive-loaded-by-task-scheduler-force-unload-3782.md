---
name: windows-profile-delete-stuck-hive-loaded-by-task-scheduler-force-unload-3782
description: Why a deleted Windows test account's profile folder can't be removed (Remove/reg unload access denied, no process, no scanner) and the fix - the Task Scheduler service keeps the hive loaded after a schtask password-logon; NtUnloadKey2 with REG_FORCE_UNLOAD frees it
metadata:
  type: project
---

Task 3782 (jengo-cloud-workspace, PR #82). Supersedes the refinement guess in
[[jengo-cloud-workspace-provisioner-acl-race-and-profile-cleanup-gap-3782]]
that the lock was probably an AV/backup scanner or the User Profile Service.

## Root cause (measured on the dev VPS, not inferred)
Every schtask with a password logon (JengoInit and the per-user backend task
the provisioner creates) makes the **Task Scheduler service** load the user's
registry hive. It stays loaded after the task ends, until the Schedule service
or the whole server restarts. Symptoms on a deprovisioned account:
- `Win32_UserProfile.Remove()` -> "The process cannot access the file because it
  is being used by another process" (HRESULT 0x80070020)
- `reg unload HKU\<sid>` -> "Access is denied"
- zero processes owned by the account, Restart Manager shows only System/Registry
  (the kernel holding the hive itself), no scanner involved.
A logon via CreateProcessWithLogonW unloads cleanly; a schtask logon never does.
This is why the manual cleanup of Coretest/CoreE2E/CoreUpg failed in task 3626.

## Fix
`NtUnloadKey2(\Registry\User\<sid>, REG_FORCE_UNLOAD)` (plus `_Classes`) after
RtlAdjustPrivilege for SeRestore/SeBackup, then `Remove()` again succeeds.
Do NOT restart the Schedule service: it also runs every active user's backend.
Guard it: account must be disabled, SID RID >= 1000, deprovisioned registry
entry only. Backoff retries are for transient locks; a loaded hive needs the
unload immediately, waiting never helps.

## Testing pattern that discriminated
A harness that runs the REAL provisioner.js as SYSTEM (only the two external HTTP
calls stubbed via a `node -r` preload) and drives it through the admin API for N
fresh real accounts. Before the unload fix it failed 6/6 on purge; after, 6/6
clean, so a green run means something. `git status`/mtime on the worktree and
`Get-LocalUser` + ProfileList + `C:\Users` are the ground truth for leftovers.

## Honest gap
The EPERM/EBUSY key-write race never fired in 6 live runs (keyDirRetries=0), so
that retry is proven only by a simulated-EPERM test. Say so; don't claim it live.

## Related
[[jengo-cloud-workspace-3626-e2e-both-engines-live-plus-profile-delete-guard]]
