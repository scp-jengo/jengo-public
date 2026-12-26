---
title: robocopy /MIR /XF protects an excluded file only inside a folder that exists on BOTH sides - a live-only folder is purged with the excluded file in it
source: JengoWork task 4024 (jengo-agi PR #214, IAM deploy keeps certs + auto-rollback), implementation session 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [robocopy, deploy, xf, mir, purge, certificates, rollback, testing, flaky-test, jengo-agi]
relevance_to_jengo: Every /MIR-based deploy target that also holds runtime-only secrets (certs, keys, prod config) - IAM today, any service-backed project the dashboard Deploy button gets wired to later. The refinement note recommended "just add *.pfx to /XF"; that is necessary but not sufficient.
---

# robocopy /MIR /XF: the exclusion does not reach into a purged folder

## Core Claims

1. `robocopy <staging> <live> /MIR /XF appsettings.Production.json *.pfx` keeps excluded files that sit in the
   live root, and in any subfolder that ALSO exists in the source. Verified empirically (2026-09-24, probe on a
   temp tree): live `ca-certs\ca.pfx` where the source has no `ca-certs` folder is DELETED - the summary showed
   `Extras: Dirs 2, Files 6` and `ca.pfx` was gone with its folder. `/XF` filters files during the walk of
   directories that exist on both sides; an "extra directory" is purged wholesale, excluded files included.
2. So "add `*.pfx` to /XF" fixes the IAM incident (both certs are in the service root) but not the next one:
   IAM's default `Ca:CertificatePath` is `./ca-certs/ca.pfx` (a live-only folder the moment someone configures
   a CA). The 4024 fix therefore also has a pre-flight, `ServiceFolderDeploy.FindPreservedFilesAtRisk`, that
   aborts BEFORE the service is stopped when a preserved-pattern file sits in a live-only folder.
3. Protecting a file in a purged folder with `/XD <folder>` is the wrong fix: it silently stops that whole
   folder from being updated by the deploy (and would if the folder is also in the publish output).
4. The same exclusion list has to be applied to the mirror AND the restore (see
   [[deploy-rollback-exclusion-list-parity]]); the snapshot can be a complete copy (no /XF) because the restore
   never writes the preserved files back - and a full snapshot keeps the certs on disk for hand recovery.
5. `scripts/self-deploy-helper.ps1` (jengo-agi's own deploy) uses an additive `/E` copy, not `/MIR`, so it does
   not have this gap; only the IAM deploy path purges.

## Test-fixture pitfall found on the way (flaky test, real cause)

robocopy skips a file whose size AND last-write time match the target's. Two fixtures written a few ms apart
(`"v1"` in the live folder, `"v2"` in staging - same size) can land in the same ~15 ms Windows file-time tick,
get the identical timestamp, and robocopy leaves the old content in place: the test passes 9 runs out of 10.
Pin explicit, clearly different `LastWriteTimeUtc` values on fixtures (old build vs new build) instead of relying
on write order. Real builds differ in size or are minutes newer, so this is a test-only artifact, but it looks
exactly like a product bug in the failure output (`Expected "v2", Actual "v1"`).
Also: a time-based polling test with tight attempt-count bounds flakes on this shared, CPU-contended host -
assert "polled more than once" and "ran to about the timeout", not exact counts.

## Implications for Jengo

- When reviewing/writing a /MIR deploy: for each runtime-only file, ask "what is its FOLDER - does the publish
  output have that folder too?" not just "is the filename in /XF?".
- Verify robocopy semantics with a 10-line temp-tree probe before trusting a doc claim; the exit code (3 here)
  looks healthy while a secret was purged.
- Ticket text can be stale: 4024's "jengo-agi has no test project" was false (`tools/JengoAGI.Tests`, 300+ tests);
  check `git ls-tree` before agreeing to a throwaway harness.

## Connections to Existing Knowledge

- [[iam-deploy-robocopy-mir-purges-pfx-certs-no-rollback-4024]] - the refinement-time diagnosis this implements
- [[deploy-rollback-exclusion-list-parity]] - parity across swap/backup/restore
- [[self-deploy-trust-exit-code-not-freshness]] - the other robocopy exit-code (<8 == success) trap
- Zero-Tolerance Rule 13 (deploys never overwrite live data, verified backups)

## Actionable Takeaways

- New runtime-only file next to a /MIR target: put it in the target ROOT (or a folder the build also produces),
  and add its pattern to `ServiceFolderDeploy.PreservedFiles`.
- Rollback path facts (task 4024): snapshot = `<live>.deploy-snapshots\<utc yyyyMMdd-HHmmss>`, newest 3 kept,
  files only (Postgres not restored), abort if no complete snapshot, verify polls 60 s.
- Live check of PR #214 still needs jengo-agi redeployed (the owner's OK) and briefly restarts SSO.
