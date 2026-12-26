---
title: Bash tool silently mangles a double-quoted Windows backslash path passed as a python argv arg — cwd gets prepended to a backslash-stripped remainder
source: JengoWork task 2216 (a client project, TODO session, 2026-09-07)
type: discovery
date_integrated: 2026-09-07
tags: [bash-tool, windows, path-translation, vault-api, powershell, infrastructure-gap]
relevance_to_jengo: affects every session that invokes vault-api.py (or any python script) via the Bash tool using a double-quoted Windows absolute path with backslashes — a very common call shape on this host
---

# Bash tool mangles a backslash Windows path used as a python script argument

## Core Claims

1. Running `python <jengo-root>\jengo-system-private\tools\vault-api.py get taskmanager`
   via the Bash tool on this Windows host failed with:
   `C:\Python312\python.exe: can't open file 'C:\\jengo\\projects\\projectsjengojengo-system-privatetoolsvault-api.py'`
   — note the resulting path is the CURRENT WORKING DIRECTORY (`C:\jengo\projects`, this
   session's cwd) with the backslashes of the intended argument STRIPPED and the remainder
   (`projectsjengojengo-system-privatetoolsvault-api.py`) concatenated directly onto it, with no
   separator. The intended path's own drive letter (`C:`) and every backslash were silently
   dropped before the argument reached `python.exe`.
2. This happened even with the path double-quoted (`python "<jengo-root>\...\vault-api.py"
   get taskmanager`), which should, under plain POSIX quoting rules, have preserved the
   backslashes literally (backslash keeps no special meaning in double quotes except before
   `$`, `` ` ``, `"`, `\`, or newline) — so this is not a simple "forgot to quote" mistake; the
   observed failure mode is stronger than plain POSIX backslash-escaping would predict.
3. The identical command run via the **PowerShell tool** instead (same absolute path, same
   backslashes, no quoting change) succeeded immediately and returned the correct output.
4. This is a DIFFERENT failure mode from the already-documented
   `bash-tool-posix-temp-path-unreliable-across-calls-use-windows-path.md` (that doc covers a
   `/c/temp/...`-style POSIX-mount path becoming unreadable across separate Bash tool calls).
   This one is about a **single call**, with a **plain Windows-style** (`C:\...`) path, being
   corrupted on its way into a python subprocess's argv.

## Implications for Jengo

- When invoking `vault-api.py` (or any python script) with a Windows absolute path containing
  backslashes, prefer the **PowerShell tool** over the Bash tool — confirmed reliable on this
  host, first try, no workaround needed.
- If the Bash tool must be used, convert the path to forward slashes first
  (`<jengo-root>/jengo-system-private/tools/vault-api.py`) rather than trusting
  double-quoting to protect the backslashes — **CONFIRMED as a working mitigation** (JengoWork
  task 3652, 2026-09-18): `python "/c/projects/jengo/jengo-system-private/tools/vault-api.py" get
  taskmanager` via the Bash tool, same host, succeeded first try and returned the correct key,
  right after the identical command with backslashes reproduced the exact mangled-path failure
  described above. Forward-slash-via-Bash is now a confirmed fix, not just plausible.
- Don't assume a `python: can't open file '...'` error naming an implausible, garbled path is a
  typo in the command you wrote — cross-check whether the reported bad path looks like
  "cwd + backslash-stripped-remainder-of-your-real-argument" before re-deriving the fix; that
  shape is the fingerprint of this specific bug, not a genuine missing-file condition.

## Connections to Existing Knowledge

- `bash-tool-posix-temp-path-unreliable-across-calls-use-windows-path.md` — sibling Bash-tool
  Windows-path gotcha on this same host, different root cause (cross-call POSIX-mount-path
  staleness vs. this single-call backslash-stripping-into-python-argv).
