---
name: jengo-cloud-workspace-provisioner-acl-race-and-profile-cleanup-gap-3782
description: Root-cause diagnosis for provisioner.js's intermittent taskmanager.key EPERM (shared-directory icacls race) and confirmation that deprovision never actually deletes the account/profile (manual step only, no Win32_UserProfile/reg unload automation exists)
metadata:
  type: project
---

Refinement of task 3782 (JengoWork board 31, follow-up from
[[jengo-cloud-workspace-3626-e2e-core-basis-both-engines-live]]) pinned both
reported gaps to exact code, so a future TODO session doesn't need to
re-investigate from scratch.

## Root cause of the intermittent taskmanager.key EPERM

`provisionVaultWorkspace` (`portal/provisioner.js:610-638`) and
`provisionTmWorkspace` (`portal/provisioner.js:667-688`) both operate on the
SAME `~/.jengo` key directory, run back-to-back in the same provisioning
flow. The vault-workspace step writes its own files then runs
`icacls "${keyDir}" /inheritance:r /grant ...` at line 636 (breaks
inheritance, rewrites the ACL). The taskmanager-workspace step immediately
reuses that directory and writes `taskmanager.key` at line 676. Windows
ACL/security-descriptor propagation after an `icacls` call is not always
synchronous with the very next `CreateFile` on the same path — this fits the
observed symptom exactly: intermittent, not deterministic, and it happened
for one throwaway account while an identically-provisioned sibling created
minutes earlier succeeded.

No retry/backoff exists anywhere in `provisioner.js` or
`portal/lib/taskmanager-provision.js` (grepped `retry|backoff|EPERM|EBUSY` —
zero hits). The only recovery today is a manual admin-UI action,
`integrations-retry` (`provisioner.js:1369-1385`), which just re-calls
`provisionVaultWorkspace`/`provisionTmWorkspace` idempotently.

## Deprovision never deletes the account or profile — by design, but undocumented as a gap

`deprovision` (`provisioner.js:1386-1392`) only runs `net user /active:no`
(disable, not delete) and revokes vault/taskmanager keys. Actual account
deletion (`net user /delete`) and profile-directory removal are a documented
MANUAL step only (`installer/install-mode1.ps1:87-88`). No
`Win32_UserProfile`/`reg unload` automation exists anywhere in the repo, and
no CHANGELOG/known-issues doc mentions this. The deliberate file-retention
("voor forensiek/herstel") is intentional for deprovision itself — the gap
is that there's no separate, admin-triggered PURGE action for when an
operator genuinely wants a throwaway/test account's profile gone, and even
manually attempting Win32_UserProfile.Remove()/reg unload on the leftover
hive fails with access-denied even with zero processes running under the
account (confirmed twice: task 3623's `Coretest` profile, then again on
3626's `CoreE2E`/`CoreUpg`).

## Reuse

Any future work on `provisioner.js`'s account lifecycle (create/deprovision/
purge) should treat the shared `~/.jengo` directory + per-step `icacls` call
as a known race pattern — either serialize the ACL step to run once after
ALL files in that directory are written, or wrap the write in retry/backoff.
Don't add a new step that writes into that same directory without checking
whether a sibling step's `icacls` call could still be propagating.
