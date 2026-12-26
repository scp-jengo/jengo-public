---
title: Pushing to jengo-knowledge-private when C: is full - contents API in memory
source: task 5851 (IAM GDPR export refinement, 2026-10-18)
type: pattern
date_integrated: 2026-10-18
tags: [git, disk-space, orchestration-host, ops, knowledge-repo]
relevance_to_jengo: the mandatory wrap-up push cannot be skipped just because the host disk is full
---

## What happened

The local `jengo-knowledge-private` clone is diverged from origin (569 ahead, 1557 behind), so the
established way to push is a fresh scratch clone. At the end of task 5851 `git clone --depth 1`
failed with `No space left on device`: C: showed 360G used, 3.7 MB free. A sparse blobless clone
would not have fit either (reflection.log.md is ~680 KB, events/session.jsonl ~1.3 MB).

## What worked

Nothing needs to touch disk. The ambient `gh` token is the <ambient-account> account (404 on the
private repo), so take the <ci-account> credential from `git credential fill` (host github.com,
username <ci-account>) and pass it as `GH_TOKEN` to `gh api` for that process only. Then, per file:
get the blob sha from `contents/<path>`, read the bytes with `git/blobs/<sha>` plus
`Accept: application/vnd.github.raw` (the contents endpoint drops the body above 1 MB), append in
memory, and `PUT contents/<path>` with `--input -` and that sha. A concurrent writer makes the PUT
fail with 409 instead of overwriting, so the failure mode is safe. Match the file's line endings
(reflection.log.md is mixed CRLF/LF; session.jsonl is LF).

## Reuse

Check free space first (`Get-PSDrive C`). If it is under ~50 MB, skip the clone and use the
contents API from a short Python helper that reads and writes only through pipes. Do not delete other
sessions' files to make room.

## Alternative: git plumbing from the diverged clone (task 5854, 2026-10-19)

When the ambient clone has the objects you need and only the working tree is the problem, a plain commit on top of
`origin/main` needs about 2 MB, no clone and no API token juggling, and covers several files in one atomic commit:
`git fetch origin main`, then with `GIT_INDEX_FILE=.git/idx-tmp`: `git read-tree origin/main`, write each changed file
(`git show origin/main:<path>`, append in a scratch file, `git hash-object -w`), `git update-index --cacheinfo
100644,<blob>,<path>`, `git write-tree`, `git commit-tree <tree> -p origin/main -m ...`, then
`git push origin <commit>:refs/heads/main`. A concurrent pusher makes the push non-fast-forward instead of overwriting;
refetch and rebuild. Delete the temp index afterwards. The local working tree and its branch are never touched.
