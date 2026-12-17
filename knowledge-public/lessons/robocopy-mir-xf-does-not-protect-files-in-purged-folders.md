---
title: robocopy /MIR /XF does not protect an excluded file inside a folder that exists only on the live side
type: lesson
tags: [engineering, review, process]
---

# robocopy /MIR /XF does not protect an excluded file inside a folder that exists only on the live side

`robocopy <staging> <live> /MIR /XF appsettings.Production.json *.pfx` keeps excluded files in the live root and in subfolders that also exist in the source. Verified with a probe tree: a live `ca-certs\ca.pfx`, where the source has no `ca-certs` folder, was deleted along with its folder. `/XF` filters files while walking directories present on both sides; an extra directory is purged wholesale.

So "add *.pfx to /XF" is necessary but not sufficient. Better:
- Add a pre-flight that aborts before the service is stopped if a protected-pattern file sits in a live-only folder.
- Do not use `/XD <folder>` as the fix: it silently stops that whole folder being updated.
- Apply the same exclusion list to both the mirror and the restore, so rollback behaves like deploy.

Test pitfall: robocopy skips a file whose size and last-write time match the target, so test fixtures written within the same timestamp tick can make a test flaky for a real reason.
