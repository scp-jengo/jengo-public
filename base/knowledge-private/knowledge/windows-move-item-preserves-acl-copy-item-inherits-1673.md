---
title: Windows Move-Item preserves source ACL, Copy-Item/copyFileSync inherits destination ACL
source: task 1673 (Jengo Cloud Workspace, JengoWork board 31)
type: discovery
date_integrated: 2026-09-07
tags: [windows, ntfs, acl, icacls, powershell, nodejs, iis]
relevance_to_jengo: recurring class of bug — any script that publishes/moves a file into a
  directory served by IIS or another process expecting inherited permissions
---

# Windows Move-Item preserves source ACL, Copy-Item/copyFileSync inherits destination ACL

## Core Claims

1. On NTFS, a same-volume `Move-Item`/`rename()` is a directory-entry rename, not a new
   file object — the moved file KEEPS its original ACL. It does not pick up the
   destination directory's inherited ACEs even if the destination directory itself has
   correct inheritable permissions.
2. A copy (`Copy-Item`, `fs.copyFileSync`/Win32 `CopyFile`, `xcopy`/`robocopy` without
   `/O`/`/SEC`) creates a brand-new file object, which inherits the DESTINATION
   directory's ACL by normal NTFS inheritance rules — the source file's ACL is not
   carried over.
3. This is empirically confirmed on this host (task 1673): a file moved from a
   locked-down outbox directory (Administrators/SYSTEM only) into a directory with
   `IUSR`/`IIS_IUSRS:(RX)` inherited grants kept the SOURCE'S restrictive ACL after
   `Move-Item` — no IUSR/IIS_IUSRS access, hence a 401 when IIS serves it statically.
   The identical scenario via `fs.copyFileSync` (Node) immediately showed
   `IUSR:(I)(RX)`/`IIS_IUSRS:(I)(RX)` inherited from the destination — no fix needed.
4. `icacls "<dir>" /reset /T /Q` re-applies inheritance recursively, fixing an
   already-moved file without needing to re-copy it.

## Key Relations

- Move (same volume) → ACL travels with the file (source ACL wins).
- Copy (any tool) → ACL comes from the destination directory (new file, fresh
  inheritance).
- A correct directory ACL on the destination is necessary but NOT sufficient if the
  publish step uses Move-Item — the directory being right doesn't help a file that
  already carries its own (different) ACL.

## Implications for Jengo

Any "publish/promote a file from user-writable staging into a served/public directory"
script is exactly the shape where this bites, and it bites silently — no error, just a
401/403 on the consumer side days or weeks later. When reviewing or writing such a
script:
- Prefer copy-then-delete over move when the destination has different intended
  permissions than the source, OR explicitly `icacls /reset /T` (or `Copy-Item`
  overwrite of ACL) right after the move.
- Don't assume "the directory ACL is correct" proves the file will be readable — check
  the FILE's own ACL specifically after a move.
- This generalizes beyond IIS: any reverse proxy, Node static-file server that trusts
  filesystem permissions, or SMB share with differing ACLs on source vs. destination has
  the same failure mode.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — this repo's live
  deploy is a manual copy, not CI/CD; the live-only untracked script pattern (see below)
  recurs in this project.

## Actionable Takeaways

- When reviewing any file-publish code path (regardless of language/OS), grep for
  move/rename operations landing in a directory served by a different process (web
  server, CDN origin) than the one that wrote the file, and verify ACL/permission
  behavior explicitly rather than assuming it "just carries over."
- A live-only script with no repo tracking (this task's `publish-watcher.ps1` existed
  only at `C:\jengo-portal\`, never committed) is itself a gap — track it in the repo
  even if the live deploy step still needs a human go-ahead, so the fix is reviewable
  and the live edit becomes a simple, low-risk copy-over once approved.
