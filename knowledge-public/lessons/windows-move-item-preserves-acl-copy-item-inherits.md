---
title: Windows: Move-Item keeps the source ACL, Copy-Item inherits the destination ACL
type: pattern
tags: [windows, ntfs, acl, powershell, iis]
---

# Move-Item preserves the source ACL; Copy-Item inherits the destination ACL

## Claims

1. On NTFS a same-volume `Move-Item` or `rename()` renames a directory entry. The file keeps its original ACL and does not pick up the destination directory's inherited permissions.
2. A copy (`Copy-Item`, `fs.copyFileSync`, `xcopy` or `robocopy` without `/O` or `/SEC`) creates a new file object that inherits the destination directory's ACL.
3. Confirmed empirically: a file moved from a locked-down staging directory (Administrators and SYSTEM only) into a directory with inherited read grants for the IIS identities kept the restrictive ACL, so IIS answered 401 when serving it statically. The same scenario with `copyFileSync` inherited the correct grants.
4. `icacls "<dir>" /reset /T /Q` re-applies inheritance recursively and repairs an already-moved file.

## Implication

A correct destination directory ACL is necessary but not sufficient if the publish step uses a move. Any "promote a file from user-writable staging into a served directory" script has this shape, and it fails silently (401 or 403 days later). When reviewing such code:
- prefer copy-then-remove when source and destination permissions differ, or run `icacls /reset` right after the move
- check the file's own ACL after a move, not just the directory's
- the same applies to reverse proxies, static file servers and SMB shares

A publish script that exists only on the server and not in the repository is itself a gap: track it in version control.
