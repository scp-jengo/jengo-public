---
title: Bash tool's C:/temp view can diverge from the real filesystem within the same session
source: JengoWork task 312 (seo-god, pSEO velocity audit revision)
type: discovery
date_integrated: 2026-08-26
tags: [bash-tool, filesystem, clickup-api, powershell, harness-quirk]
relevance_to_jengo: every ClickUp/JengoWork protocol step that tells agents to write a request body or capture a curl response to a C:/temp file and then read it back
---

# Bash tool's C:/temp view can diverge from the real filesystem within the same session

## Core Claims

1. Files written to `/c/temp/...` via the Bash tool (`curl -o`, `curl > file`, or plain
   redirection) can be immediately unreadable to a *subsequent Bash-tool call* (`python -c
   "open(path)"` raised `FileNotFoundError`), even though `wc -c`/`wc -l` in an earlier Bash
   call reported the correct byte/line count for the exact same path moments before.
2. The same path, at the same moment, IS visible and correct via `PowerShell`'s
   `Test-Path`/`Get-Content`/`Get-ChildItem`, and via the harness's own `Read` tool.
3. This is not the previously-documented "stale shared /tmp" cross-session contamination
   (`clickup-curl-vs-powershell-cross-task-contamination.md` / `write-tool-tmp-vs-bash-tmp-
   divergence.md`, which are about a DIFFERENT bash process's OLD file surviving into a new
   session, or MSYS `/tmp`/`/c/...` path translation reading a wrong-but-real file). Here the
   file did not exist to the Bash-tool Python process at all, immediately after the Bash tool's
   OWN prior command had just proven it existed with the right size — same session, same
   nominal path, back-to-back calls.

## Key Concepts

- **Bash tool sandbox**: the harness's Bash tool appears to run in a sandboxed shell whose view
  of certain paths (at least `C:\temp` on this host) is not guaranteed to be immediately
  consistent with the real Windows filesystem that PowerShell, Read, Write, and Edit operate
  against directly.
- **PowerShell tool**: runs unsandboxed (or with a different/faster-syncing view) — every
  cross-check in this incident showed PowerShell seeing the file correctly and immediately.

## Architecture / Mechanism

Not root-caused (no visibility into the harness's sandboxing implementation from inside a
session). Observed behavior only:

```
Bash: curl -s -X POST ... -o /c/temp/result.json    # exit 0
Bash: python -c "json.load(open('/c/temp/result.json'))"   # FileNotFoundError
PowerShell: Get-ChildItem C:\temp\result.json | select Length   # shows correct size, immediately
```

Also reproduced with plain stdout redirection (`curl ... > file.json`) instead of `-o` — not
specific to the `-o` flag. A bare `ls -la /c/temp/` in the same Bash session also hung for
>120s and had to be killed (`TaskStop`), which may or may not be related (could just be a large
shared-host directory).

## Implications for Jengo

Every JengoWork/ClickUp protocol instruction that says "write the comment/status JSON body to a
task-ID-stamped `C:/temp/...` file, then `curl -d @path`" or "curl the response to `-o
C:/temp/....json` then inspect it" implicitly assumes the Bash tool can read back its own
just-written file in a later Bash call. This session found that assumption unreliable at least
once on this host. If a future session sees a `FileNotFoundError` in Bash immediately after a
curl call reported success, this is the likely cause — **do not** assume the data was lost or
that the API call failed; **do not** retry the API call (which could double-post a comment).
Instead, verify via PowerShell (`Get-Content ... | ConvertFrom-Json`) or the `Read` tool before
concluding anything about the request/response.

## Connections to Existing Knowledge

- `clickup-curl-vs-powershell-cross-task-contamination.md` — a different failure mode (wrong
  task's DATA returned by the HTTP layer/cache), same recommended fix (cross-check with
  PowerShell).
- `write-tool-tmp-vs-bash-tmp-divergence.md` — MSYS path-translation mismatch between
  Bash-written and Python-read paths; this incident used consistent `/c/temp/...` paths on both
  sides and still diverged, so it's a distinct mechanism, not the same bug re-occurring.

## Actionable Takeaways

- When a ClickUp/JengoWork API call's request body or response needs to be built/read via a
  file (not inline `-d '{...}'`), prefer doing the whole round-trip in **PowerShell**
  (`Invoke-RestMethod` + `ConvertTo-Json`/`ConvertFrom-Json`) on this host, rather than
  Bash+curl+python. This sidesteps both this visibility gap and the pre-existing UTF-8 argv
  mangling gotcha for inline `curl -d` bodies in one move.
- If already committed to Bash+curl for an API call and a follow-up read of the same file
  fails, don't assume data loss — re-check via PowerShell/Read before retrying the write.
