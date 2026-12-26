---
title: IamDeployService's robocopy /MIR purges the OpenIddict .pfx certificates, and a failed deploy has no rollback
source: JengoWork task 4024 (IAM System, board 44), refinement session 2026-09-24; incident 2026-09-23
type: pattern
date_integrated: 2026-09-24
tags: [iam-system, jengo-agi, deploy, robocopy, rollback, openiddict, outage, zero-tolerance-13]
relevance_to_jengo: Every dashboard "Deploy" of a service-backed project (IAM today, others later) runs this code path; the same trap applies to any /MIR deploy target that also holds runtime-only secrets.
---

# IamDeployService: /MIR purges runtime-only files (certs), no rollback

## Core Claims

1. `Services/IamDeployService.cs` mirrors the publish output into the live folder with
   `robocopy <staging> <target> /MIR /XF appsettings.Production.json`. `/MIR` deletes every file
   in the target that the publish did not produce, EXCEPT files matched by `/XF` (excluded files
   are never purged). Only `appsettings.Production.json` was excluded, so `signing.pfx` and
   `encryption.pfx` (added later by tasks 3160/3314) were deleted on every deploy.
2. The class doc comment says the copy "never deletes anything the publish output doesn't
   produce" - false since the switch to `/MIR`; a stale comment hid the gap when the cert
   files were introduced.
3. Production IAM fails fast without the certs (`Program.cs`: "Production OpenIddict signing
   certificate not configured"), and both cert paths in the live `appsettings.Production.json`
   point INSIDE the deploy folder (the same folder). Result on 2026-09-23: IAM (SSO for
   every app) down ~15 min until certs were hand-restored from a manual folder backup.
4. The deploy does verify (service RUNNING + GET on `HealthCheckUrl`), but only once, 3 s after
   start, and never rolls back. The pre-deploy `BackupService` run covers DB/uploads only, not the
   service folder, so there is no file snapshot to roll back to (the backup
   folders were made by hand).

## Implications for Jengo

- Refinement recommendation (task 4024): add `*.pfx` to `/XF` (no live config edit needed) rather
  than moving the certs; snapshot the folder before the mirror, poll verification, restore on
  failure. Rollback restores files only, not the Postgres DB (EF migrations at startup are a
  separate risk).
- The exclusion list must be applied in the mirror AND the restore phase - see
  [[deploy-rollback-exclusion-list-parity]] (same failure class: partial exclusion list in the
  rollback path). Zero-Tolerance Rule 13 (deploys never overwrite live data, back up first) is the
  parent rule.
- Any time a new runtime-only file is introduced next to a `/MIR` deploy target (cert, key, data
  file, log dir), grep the deploy service for `/MIR`/`/XF` in the same change.

## Connections to Existing Knowledge

- [[iam-system-openiddict-encryption-cert-restart-survival-3314]] - why the encryption cert exists
- [[review-rollback-asymmetric-exclusion-list-869edf3na]] - reviewer-side sibling
- [[jengoagi-selfdeploy-develop-merge-not-manual-redeploy-plus-legacy-clickup-duplicate]] - the fix only goes live once jengo-agi itself is redeployed (needs the owner's permission)

## Actionable Takeaways

- Live check for the eventual fix briefly restarts SSO: needs the owner's OK; prefer a harness on temp folders for the machine check.
- Do not "fix" by editing the live config to move certs: that edits a secrets file for no gain.

## Update 2026-09-24 (implementation, jengo-agi PR #214)

Implemented as recommended (`*.pfx` + `appsettings.Production.json` in /XF for mirror AND restore, snapshot before copy,
60 s polling verify, auto-restore + "rolled back" log) in the new `Services/ServiceFolderDeploy.cs`, with 26 xUnit tests
(real robocopy on temp folders). One thing the refinement missed: /XF does not protect an excluded file inside a
live-only folder - see [[robocopy-mir-xf-does-not-protect-files-inside-purged-live-only-folders-4024]]; the deploy now
aborts before stopping the service in that case. Also: jengo-agi DOES have a test project (tools/JengoAGI.Tests).
Not live until jengo-agi is redeployed (the owner's OK).
